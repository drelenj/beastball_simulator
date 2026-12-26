// CX-H16B. Fixtures prescribe actor, contact technique, target and time.
// Neither Policy nor Search is constructed. A trial cannot change actions.
#include "cx/solid.hpp"
#include "fixture.hpp"
#include "spot.hpp"
#include <sstream>
using namespace labs6;
namespace {
struct Execution {
  bool was = exact_execution;
  explicit Execution(bool perfect) { exact_execution = perfect; }
  ~Execution() { exact_execution = was; }
};
struct Trial {
  std::string map, form, motion;
  double height{}, side{}, speed{};
  int leg{};
  std::string phase;
};
struct Result {
  std::string status, posture;
  double error{}, relative{}, chance{}, at{}, exit_speed{};
  // Single attempt. Continue the actual outgoing ball to the line.
  bool on_frame{}, scored{}, palm{}, held{}, parried{}, saved{};
  int piece{-1};
};
struct Lab {
  Match m;
  const League &l;
  const Rules &p;
  const Flight &f;
  double radius;
  Lab(Match match, const League &league)
      : m(match), l(league), p(l.p), f(l.flight),
        radius(f.material.diameter / 2) {
    auto a = athlete(m, "A");
    a.id = "A:01";
    a.body.pose = Pose::Empty;
    a.body.position = {};
    a.body.velocity = {};
    m.roster = {a};
    m.ball.holder.clear();
  }
  // Keeper starts at the origin facing +x. Compare the incident and
  // post-contact flights at x=0, including any bounce or roll.
  bool scores(State x) const {
    if (x.p[0] <= 0)
      return m.field.goal_point(0, x.p[1], x.p[2]);
    while (x.v[0] < 0 || x.p[2] > radius || x.v[2] > 0) {
      auto next = f.advance(x, f.dt);
      if (next.p[0] <= 0) {
        auto cross =
            add(x.p, scale(sub(next.p, x.p), x.p[0] / (x.p[0] - next.p[0])));
        return m.field.goal_point(0, cross[1], cross[2]);
      }
      if (next.p == x.p && next.v == x.v)
        break;
      x = next;
    }
    return false;
  }
  // Prescribe entry speed, footfall line and meeting time. Solve the
  // launch backwards for an incoming pass; integrate forwards on test.
  Result take(Trial t, Rating key, double value, int seed, int form=0) const {
    contact::Arena arena(m, seed);
    contact::Solid solid(p);
    auto &u = arena.players.front();
    auto &a = u.a;
    auto &b = a.body;
    a.ratings.set(key, value);
    Limits k(a.ratings, p);
    const auto clock = timing(a.ratings, p);
    const bool reach = t.map == "space", keeper = t.map == "save",
               grid = reach || keeper;
    const bool pickup = t.map == "pickup", hop = t.map == "bounce";
    const bool stoop = t.form == "stoop" || t.form == "dip",
               lunging = t.form == "lunge",
               diving = t.form == "dive" || t.form == "high" || t.form == "low";
    const bool jumping = t.form == "jump";
    double run = pickup                ? (t.height < 0    ? 0
                                          : t.height == 0 ? k.walk / 2
                                          : t.height == 1 ? k.top / 2
                                                          : k.top)
                 : t.motion == "stand" ? 0
                                       : k.top / 2;
    b.velocity = {run, 0, 0};
    b.gaze.angle = t.motion == "crossing"          ? std::numbers::pi / 2
                   : t.motion == "away" && !pickup ? k.gaze_range
                                                   : 0;
    contact::replan(u);
    auto &ball = arena.ball;
    State start{};
    int end = grid ? t.leg : 1000;
    const double dt = k.dt;
    Bend bend(p);
    if (hop) {
      start = {{0, 0, 1.7}, {-t.speed, 0, -4}};
      State segment = start;
      double elapsed = 0;
      for (int i = 0; i < t.leg; i++) {
        auto impact = f.ground(segment);
        elapsed += impact.time;
        segment = impact.after;
      }
      auto air = f.ground(segment).time;
      end = int(std::lround((elapsed + air * (t.phase == "rising" ? .2
                                              : t.phase == "top"  ? .5
                                                                  : .8)) /
                            dt));
    }

    const Tick begin = clock.sense + clock.reaction;
    const double fall = std::sqrt(
        2 * (b.com_height - b.parts[size_t(Part::Torso)].radius) / k.gravity);
    int launch = end - int(std::lround((diving ? fall : l.law.step_time) / dt));
    if (grid) {
      if (jumping) {
        // Complete the takeoff in time to put the shoulder at the
        // intended height on ascent, or reach the apex if higher.
        auto peak = std::sqrt(2 * k.leap / k.gravity);
        auto rise = std::clamp(t.height - b.parts[size_t(Part::LArm)].from[2],
                               0., k.leap);
        auto air =
            peak - std::sqrt(2 * std::max(0., k.leap - rise) / k.gravity);
        launch = end - int(std::lround(air / dt)) + 1;
      }
      if (diving && t.form == "high") {
        // Same dive motor. Delay the plant to retain elevation. It
        // grants no vertical impulse under the existing dive law.
        double height = std::clamp(
            t.height, b.parts[size_t(Part::Torso)].radius, b.standing_reach);
        auto portion = (b.standing_reach - height) /
                       (b.standing_reach - b.parts[size_t(Part::Torso)].radius);
        launch =
            end - std::max(1, int(std::lround(fall * std::sqrt(portion) / dt)));
      }
      launch = std::max(int(begin / ms), launch);
    }
    // Deliberately give all three pickup forms the same rolling ball.
    double x = run * end * dt;
    if (pickup) {
      Vec vel = t.motion == "across"
                    ? Vec{0, t.speed, 0}
                    : Vec{t.motion == "towards" ? -t.speed : t.speed, 0, 0};
      start = {{0, 0, radius}, vel, {-vel[1] / radius, vel[0] / radius, 0}};
    }
    // He goes only as low as the ball asks, so the hands are that far out.
    const double drop = bend.needed(b,
                                    pickup ? radius
                                    : hop  ? f.advance(start, end * dt).p[2]
                                           : t.height,
                                    pickup || hop ? 0 : t.side, radius);
    const double low = lunging || diving ? 0 : drop;
    const double palm_depth =
        bend.shoulder(b, low)[0] + low * radius + (1 - low) * .34;
    if (pickup || hop) {
      auto displacement = f.advance(start, end * dt).p;
      start.p[0] += x +
                    (pickup ? bend.shoulder(b, 1)[0] + radius : palm_depth) -
                    displacement[0];
      start.p[1] -= displacement[1];
    } else {
      Vec v = t.motion == "crossing"
                  ? Vec{0, -t.speed, 0}
                  : Vec{t.motion == "away" ? t.speed : -t.speed, 0, 0};
      // A descending ball so the entire incoming leg is above ground.
      v[2] = -f.gravity * end * dt / 2;
      start = {{x + palm_depth, t.side, t.height}, v};
      for (int i = 0; i < end; ++i)
        start = f.free(start, -dt);
    }
    // Separate the one-second rail control from a pickup ordered now.
    // Keep the actual start and the chosen form fixed. Integrate closing
    // distance at entry pace with the set/step constraints. This is a
    // motor schedule, not a decision to pursue another ball.
    const bool volley = !grid && !pickup && !hop && t.height == radius;
    if (volley) {
      auto drop = f.ground(start);
      end = std::max(
          1, int((drop.time - radius / std::abs(drop.before.v[2])) / dt));
    }
    const bool paced = pickup && stoop && t.phase == "paced";
    if (paced && run > 0) {
      // For a slower runner the one-second rail could put a receding
      // ball BEHIND him. Start that ball in front, record the change,
      // and keep the actual initial roll even if it stops before contact.
      if (t.motion == "away" && start.p[0] < palm_depth)
        start.p[0] = palm_depth;
      auto slew = (b.standing_reach - b.parts[size_t(Part::LArm)].from[2]) /
                  l.c.palm_speed;
      auto start_bend =
          bend.down + slew +
          (run <= k.top * sine(std::numbers::pi / 2 - bend.knee / 2)
               ? scoop_lead(b, l, sub(f.advance(start, end * dt).v, b.velocity))
               : 0);
      State at = f.advance(start, end * dt);
      double travel = 0, speed = run;
      for (int i = 1; i <= end; ++i) {
        double progress =
            std::clamp((start_bend - (end - i) * dt) / bend.down, 0., 1.);
        auto cap =
            k.top * sine(std::numbers::pi / 2 - bend.knee * progress / 2);
        if (i * ms >= begin + Tick(l.c.set_s * second))
          cap *= k.set_run;
        double next = std::max(std::min(run, cap), speed - dt * k.brake);
        travel += dt * (speed + next) / 2;
        speed = next;
      }
      // If choosing a later intercept, the time spent with hands
      // set also grows. Extra time cannot earn unencumbered top speed.
      double lost = run * end * dt - travel;
      auto extra_pace = std::min(run, k.top * k.set_run);
      while (norm(horizontal(at.p)) - palm_depth > run * end * dt - lost) {
        at = f.advance(at, dt);
        lost += (run - extra_pace) * dt;
        ++end;
      }
    }
    const Tick goal = end * ms;
    auto intended = f.advance(start, end * dt);
    Motor motor;
    motor.action.family = Family::Meet;
    motor.action.contest = Action::Catch;
    motor.action.stoop = stoop;
    motor.action.dive = diving;
    motor.action.lunge = lunging;
    motor.action.jump = jumping;
    motor.action.target = intended.p;
    motor.brake_capacity = k.brake;
    // Give the bend used to construct this bounce appointment. A
    // partial dip moves the shoulders back from that footfall line.
    motor.full_bend = stoop && hop && t.phase == "rising";
    motor.meeting = goal;
    if (keeper && t.form == "stand")
      motor.no_bend = true;
    motor.hands_since = begin;
    motor.sighted = true;
    Cycle rng(seed);
    auto &palms = rng.stream("motor.palms", a.id);
    for (auto &e : motor.palms.error)
      e = execution_error(palms, placement_sd(a.ratings, Rating::Catching, p));
    Handling hands{p};
    Attempt q{Action::Catch, Hold::Two, begin, true};
    q.placed = true;
    ball.position = start.p;
    ball.velocity = start.v;
    ball.spin = start.spin;
    auto target = intended.p;
    double closest = 1e6;
    // The given decision fixes the place. Delayed visual corrections
    // can refine the hand point, but cannot select another attempt.
    auto incoming = volley ? f.advance(start, (end - 1) * dt).v : intended.v;
    std::optional<prism::Motion> pending;
    // The same reading of successive looks that the players use.
    FlightRead look;
    bool observed = false;
    // A prearranged appointment is known. Only a delivered optical
    // sample confers a sighting. No truth fed back at contact.
    q.sighted = false;
    const auto phase =
        Tick(rng.stream("phase", a.id).choice(clock.sense / ms)) * ms;
    prism::Noise noise(p, 1 - skill(a.ratings, Rating::Clarity));
    std::optional<State> redirected;
    int piece = -1;
    bool crossed = false, already_goal = false;
    auto result = [&](std::string why, int i, double relative = 0,
                      double chance = 0) {
      std::string status = b.diving             ? "diving"
                           : b.prone            ? "prone"
                           : b.stoop            ? "bent"
                           : motor.planted >= 0 ? "lunging"
                                                : "upright";
      Result r{why,
               status,
               closest,
               relative,
               chance,
               i * dt,
               norm(horizontal(b.velocity))};
      r.piece = piece;
      if (keeper) {
        r.on_frame = scores(intended);
        r.palm =
            why == "secured" || why == "capacity_draw" || why == "too_fast";
        r.held = why == "secured" && !crossed;
        r.scored = crossed      ? already_goal
                   : r.held     ? false
                   : redirected ? scores(*redirected)
                                : r.on_frame;
        r.saved = r.on_frame && !r.scored;
        r.parried = r.palm && r.saved && !r.held;
      }
      return r;
    };
    for (int i = 0; i <= end + 100; ++i) {
      auto now = i * ms;
      if (now >= phase && (now - phase) % clock.sense == 0) {
        if (pending) {
          observed = true;
          q.sighted = true;
          if (now >= begin && clock.may_revise(now, goal)) {
            const double ahead = double(goal - now + clock.sense) / second;
            look.take(pending, l);
            const auto &m = *look.latest;
            State known{m.position, m.velocity, m.spin};
            known.p[2] = std::max(known.p[2], radius);
            auto forecast = f.advance(known, ahead);
            target = forecast.p;
            // For a given half-volley face the descending leg. The
            // positive velocity at impact belongs to the next leg.
            incoming = volley && ahead > dt ? f.advance(known, ahead - dt).v
                                            : forecast.v;
            if (volley && incoming[2] > 0 && known.v[2] < 0)
              incoming = f.ground(known).before.v;
          }
        }
        pending.reset();
        prism::Camera camera(a, p);
        auto seen = i ? f.advance({ball.position, ball.velocity, ball.spin}, dt)
                      : start;
        auto angle = camera.angle(seen.p);
        bool radar = angle > camera.half;
        if (!radar || norm(sub(seen.p, camera.eye)) <=
                          camera.radar / noise.ball_divisor) {
          auto ratio = angle / camera.half;
          auto gain =
              radar ? noise.radar
                    : noise.precision(angle) * (1 + noise.edge * ratio * ratio);
          auto read = prism::sample(camera, seen.p, seen.v, gain, p,
                                    rng.stream("sense", a.id), radar);
          // Rolling spin is inferred from planar speed, never read.
          if (pickup) {
            read.position[2] = radius;
            read.velocity[2] = 0;
            read.spin = {-read.velocity[1] / radius, read.velocity[0] / radius,
                         0};
          } else
            read.spin = {};
          read.captured = read.updated = now;
          pending = read;
        }
      }
      if (grid && i == launch && diving && now >= begin) {
        auto delta = horizontal(sub(target, b.position));
        const auto remaining = std::max(dt, (end - i) * dt);
        double fraction = std::min(1., remaining / fall);
        double extent = (b.standing_reach - b.com_height) * fraction *
                        std::sqrt(2 - fraction * fraction);
        dive(b, k, std::atan2(delta[1], delta[0]),
             std::min(k.dive_share * std::sqrt(2 * k.gravity * k.leap),
                      std::max(0., (norm(delta) - extent) / remaining)));
      }
      if (!grid && i == launch && diving && now >= begin)
        dive(b, k, 0,
             std::min(k.dive_share * std::sqrt(2 * k.gravity * k.leap),
                      std::max(0., (target[0] - b.position[0] -
                                    (b.standing_reach - b.com_height)) /
                                       fall)));
      if (i == launch && lunging && now >= begin) {
        motor.planted = now;
        motor.entry = motor.residual = b.velocity;
        motor.step_direction = {1, 0, 0};
        motor.step_distance =
            std::min(step_length(a, l),
                     std::max(0., target[0] - b.position[0] - palm_depth));
      }
      if (grid && lunging && i == launch && now >= begin) {
        Vec remaining = horizontal(sub(target, b.position));
        remaining[0] -= palm_depth;
        remaining =
            sub(remaining, scale(horizontal(b.velocity),
                                 l.law.step_time * (1 + l.c.exit_share) / 2));
        if (norm(remaining))
          motor.step_direction = unit(remaining);
        motor.step_distance = std::min(step_length(a, l), norm(remaining));
      }
      motor.aim = target;
      motor.incoming_path = sub(incoming, b.velocity);
      // Told to pick it up, he watches where he believes it is.
      motor.command.gaze =
          pickup && look.latest
              ? bearing(sub(look.latest->position, b.position))
              : b.gaze.angle;
      motor.command.holding_set = now >= begin + Tick(l.c.set_s * second);
      double pace = run;
      if (now >= begin && i < end)
        pace = std::clamp((target[0] - palm_depth - b.position[0]) /
                              ((end - i) * dt),
                          0., k.top);
      if (paced) {
        auto gap = horizontal(sub(target, b.position));
        motor.command.direction = std::atan2(gap[1], gap[0]);
        motor.command.torso = motor.command.direction;
        pace = run;
      }
      if (now >= begin && t.motion == "away" && !pickup && !hop &&
          t.side == 0 && target[2] > radius) {
        auto delta = shoulder_lane(b, target, motor.incoming_path, l);
        if (norm(delta)) {
          motor.command.direction = std::atan2(delta[1], delta[0]);
          motor.command.torso = motor.command.direction;
        }
      }
      if (grid) {
        motor.command.jump = jumping && i == launch;
        motor.command.gaze =
            std::atan2(target[1] - b.position[1], target[0] - b.position[0]);
        motor.command.torso = 0;
        pace = run;
        if (now >= begin && (reach || t.form == "step")) {
          Vec feet = horizontal(sub(target, b.position));
          feet[0] -= palm_depth;
          double left = std::max(dt, (end - i) * dt);
          auto want = scale(feet, 1 / left);
          if (i < end && norm(want))
            motor.command.direction = std::atan2(want[1], want[0]);
          pace = i < end ? std::min(k.top, norm(want)) : 0.;
        }
      }
      // Paired lab controls only. The current ball, commanded instant,
      // starting bodies and actuator limits stay fixed. 1 squares the
      // shoulders to the receiving side, 2 also takes the feet to that
      // line. Do not advance the appointment or load a preferred result.
      if (form && now >= begin && i < end) {
        double hip=t.motion=="away" ? std::numbers::pi/2 :
                   t.motion=="crossing" ? std::numbers::pi/2 : 0.;
        motor.command.torso=hip;
        if (form==2) {
          auto wish=sub(horizontal(sub(target,b.position)),scale(direction(hip,0),palm_depth));
          if(norm(wish))motor.command.direction=bearing(wish);
          pace=std::min(k.top,norm(wish)/((end-i)*dt));
        }
      }
      motor.command.pace = pace;
      motor.command.drive =
          std::clamp((pace - b.velocity[0]) / (dt * k.drive), -1., 1.);
      if (grid || form==2) {
        double speed = norm(horizontal(b.velocity));
        motor.command.drive = std::clamp(
            (pace - speed) / (dt * (pace < speed ? k.brake : k.drive)), -1.,
            1.);
      }
      u.d.spent = 0;
      if (i)
        motor.stride(u, now, l, k, motor.command);
      motor.place(b, now, l);
      Vec previous = ball.position;
      if (i) {
        auto next = f.advance({previous, ball.velocity, ball.spin}, dt);
        ball.position = next.p;
        ball.velocity = next.v;
        ball.spin = next.spin;
      }
      if(keeper && !crossed && previous[0]>0 && ball.position[0]<=0){
        crossed = true;
        auto cross = add(previous,
                         scale(sub(ball.position, previous),
                               previous[0] / (previous[0] - ball.position[0])));
        already_goal = m.field.goal_point(0, cross[1], cross[2]);
      }
      if (now < begin) {
        if (grid && i == end)
          return result("late_response", i);
        continue;
      }
      auto arms = hands.arms(b, q);
      double far = 0;
      for (const auto &arm : arms)
        far = std::max(
            far, norm(sub(ball.position, scale(add(arm.wrist, arm.tip), .5))));
      closest = std::min(far, closest);
      if (auto hit =
              hands.contact(a, q, {ball.position, ball.velocity, ball.spin},
                            now, f.material)) {
        auto out =
            resolve(std::span<const Touch>(&*hit, 1), f.material, p, rng);
        redirected=out.ball;
        auto why = out.holder == a.id ? "secured"
                   : hit->chance < .5 ? "too_fast"
                                      : "capacity_draw";
        return result(why, i, norm(sub(ball.velocity, hit->velocity)),
                      hit->chance);
      }
      if (norm(sub(ball.position, b.position)) < b.standing_reach + radius) {
        WorldPose pose;
        pose.transform(b);
        contact::subdivide(u.rig, pose, arena.law);
        auto mask = contact::Pocket::approach(hands, a, q, ball, now);
        if (auto block =
                solid.resolve(arena, previous, {}, false,
                              std::span<const contact::Pocket>(&mask, 1))) {
          piece = int(block->site);
          redirected = State{ball.position, ball.velocity, ball.spin};
          return result(block->hand ? "hand_edge" : "body", i);
        }
      }
    }
    return result(!observed                                 ? "not_sighted"
                  : begin + Tick(l.c.set_s * second) > goal ? "too_late"
                  : closest > l.c.two_window                ? "outside_reach"
                                                            : "palm_side",
                  end + 100);
  }
  struct Shot {
    Request q;
    Vec target;
    double time;
  };
  // The target crosses the thrower's line at a prescribed transverse
  // speed. The receiver never chases an inaccurate delivery.
  std::optional<Shot> solve(const Athlete &a, const Trial &t) const {
    Throwing arm{p};
    auto release = arm.release_arm(a.body, Style::Over, false).tip;
    Vec target = add(release, {t.speed, 0, 0});
    target[2] = 1.4;
    Vec drift{0, t.side, 0};
    auto result =
        spot::Inverse{f, arm, a, sub(target, release), drift, 1., Style::Over}
            .solve();
    if (!result.solved)
      return {};
    return Shot{result.request, add(target, scale(drift, result.time)),
                result.time};
  }

  Result send(const Trial &t, Rating key, double value, int seed) const {
    auto a = m.roster[0];
    a.ratings.set(key, value);
    a.body.pose = Pose::Loaded;
    Limits k(a.ratings, p);
    if (t.motion == "run")
      a.body.velocity = {k.top / 2, 0, 0};
    using Key = std::array<double, 4>;
    static std::map<Key, std::optional<Shot>> cache;
    Key id{t.speed, t.side, a.body.velocity[0],
           skill(a.ratings, Rating::ThrowPower)};
    if (!cache.contains(id))
      cache[id] = solve(a, t);
    auto shot = cache[id];
    if (!shot)
      return {"no_solution", "loaded"};
    auto &s = *shot;
    Cycle cycle(seed);
    Throwing arm{p};
    auto wind = Windup::begin(a, s.q, timing(a.ratings, p).reaction, arm);
    auto delivered = wind.finish(a, wind.release, arm, cycle);
    check(bool(delivered), "windup");
    auto ball = delivered->ball();
    auto target = s.target;
    // The field origin for these trials is the approach at release.
    double seconds = 0;
    while (ball.p[0] < target[0] && ball.p[2] > radius && ball.v[0] > 0) {
      auto next = f.free(ball, k.dt);
      double part = next.p[0] > target[0]
                        ? (target[0] - ball.p[0]) / (next.p[0] - ball.p[0])
                        : 1;
      seconds += k.dt * part;
      if (part < 1) {
        ball = f.free(ball, k.dt * part);
        break;
      }
      ball = next;
    }
    target[1] += t.side * (seconds - s.time);
    auto error = norm(sub(target, ball.p));
    return {ball.p[2] <= radius ? "floor"
            : error > radius    ? "miss"
                                : "hit",
            "released",
            error,
            norm(delivered->world),
            0,
            seconds,
            norm(a.body.velocity)};
  }
};
std::string grid(const Lab &lab, int seed, bool perfect, std::ostream *out,
                 bool pickups) {
  Execution scope(perfect);
  std::ostringstream verdict;
  int cell = 0;
  auto one = [&](Trial t, Rating key, const char *name, double value) {
    int pairSeed = 10000 * seed + (++cell);
    if (pickups) {
      if (t.map != "pickup" || t.form != "stoop")
        return;
      t.phase = "paced";
    }
    auto r = t.map == "throw" ? lab.send(t, key, value, pairSeed)
                              : lab.take(t, key, value, pairSeed);
    verdict << r.status << ',' << r.posture << ',' << std::llround(1000 * r.at)
            << ';';
    if (out)
      *out << seed << ',' << perfect << ',' << t.map << ',' << t.form << ','
           << t.motion << ',' << t.height << ',' << t.side << ',' << t.speed
           << ',' << t.leg << ',' << t.phase << ',' << name << ',' << value
           << ',' << r.status << ',' << r.posture << ',' << r.error << ','
           << r.relative << ',' << r.chance << ',' << r.at << ','
           << r.exit_speed << '\n';
  };
  auto &b = lab.m.roster[0].body;
  auto high = b.standing_reach;
  double shoulder = b.parts[size_t(Part::LArm)].from[2];
  for (int v = 5; v <= 10; ++v) {
    cell = 0;
    double rating = v / 10.;
    for (auto motion : {"stand", "crossing", "away"})
      for (int iz = 0; iz <= 5; ++iz)
        for (int iy = -2; iy <= 2; ++iy)
          for (double speed : {5., 15., 25., 35.}) {
            auto z = lab.radius + (high - lab.radius) * iz / 5;
            one({"catch", z < shoulder - (high - shoulder) ? "stoop" : "reach",
                 motion, z, iy * (high - shoulder) / 2, speed},
                Rating::Catching, "Catching", rating);
          }
    for (auto form : {"stoop", "lunge", "dive"})
      for (int gait = -1; gait < 3; ++gait)
        for (double speed : {0., 2., 4., 6.})
          for (auto motion : {"towards", "across", "away"}) {
            if (gait < 0 && speed)
              continue;
            if (!speed && std::string(motion) != "towards")
              continue;
            Trial pickup{"pickup", form, motion, double(gait), 0, speed};
            one(pickup, Rating::Catching, "Catching", rating);
            if (pickup.form == "stoop" || pickup.form == "dive")
              one(pickup, pickup.form == "stoop" ? Rating::Speed : Rating::Jump,
                  pickup.form == "stoop" ? "Speed" : "Jump", rating);
          }
    for (int leg : {1, 2})
      for (auto phase : {"rising", "top", "falling"})
        for (auto motion : {"stand", "crossing", "away"})
          for (auto speed : {6., 12., 18.})
            for (auto form : {"stoop", "reach"})
              one({"bounce", form, motion, 0, 0, speed, leg, phase},
                  Rating::Catching, "Catching", rating);
    for (double stride : {0., 4.})
      for (auto motion : {"stand", "run"})
        for (int distance = 5; distance <= 40; distance += 5) {
          Trial t{"throw", "overhand", motion, 1.4, stride, double(distance)};
          one(t, Rating::ThrowPower, "ThrowPower", rating);
          one(t, Rating::ThrowAccuracy, "ThrowAccuracy", rating);
          one(t, Rating::Touch, "Touch", rating);
        }
    for (auto [key, name] :
         std::initializer_list<std::pair<Rating, const char *>>{
             {Rating::Reaction, "Reaction"},
             {Rating::Reflex, "Reflex"},
             {Rating::Clarity, "Clarity"},
             {Rating::Vision, "Vision"},
             {Rating::Balance, "Balance"},
             {Rating::Acceleration, "Acceleration"},
             {Rating::Deceleration, "Deceleration"},
             {Rating::Agility, "Agility"}}) {
      for (auto motion : {"stand", "away", "crossing"})
        for (auto speed : {10., 20., 30.})
          one({"catch", "reach", motion, shoulder, 0, speed}, key, name,
              rating);
      for (int gait : {0, 1, 2})
        for (double speed : {0., 2., 4., 6.})
          one({"pickup", "stoop", "across", double(gait), 0, speed}, key, name,
              rating);
    }
  }
  return sha256(verdict.str());
}
} // namespace
// Flight centres cross the same plane at the requested time. The
// receiver may move his feet but cannot switch the ordered technique.
void envelope(const Lab &lab, const Path &folder) {
  std::ofstream out(folder / "space.csv"), proof(folder / "space.txt"),
      saves(folder / "saves.csv"), scoreProof(folder / "saves.txt");
  saves << "exact,seed,form,time_ms,z,side,sweep,tenths,first,on_frame,palm,"
           "held,parried,saved,goal,site\n";
  std::string refSave;
  out << "exact,seed,map,form,entry,time_ms,height,side,rating,tenths,result,"
         "posture,gap,relative,chance,at,exit_speed\n";
  std::string first;
  for (int sample = 1; sample <= 9; sample++) {
    bool perfect = sample <= 5;
    Execution scope(perfect);
    const int seed = perfect ? sample : sample - 5;
    std::ostringstream digest, scoreDigest;
    int trial = 0;
    auto one = [&](Trial t, Rating key, std::string name) {
      const int paired = 100000 * seed + (++trial);
      for (int i = 5; i <= 10; i++) {
        auto r = lab.take(t, key, i / 10., paired);
        if (t.map == "save") {
          check(!r.saved || (r.on_frame && !r.scored), "save attribution");
          check(!r.parried || (r.palm && !r.held && r.saved),
                "parry attribution");
          scoreDigest << r.on_frame << r.palm << r.held << r.parried << r.saved
                      << r.scored;
          if (!perfect || sample == 1)
            saves << perfect << ',' << seed << ',' << t.form << ',' << t.leg
                  << ',' << t.height << ',' << t.side << ',' << name << ',' << i
                  << ',' << r.status << ',' << r.on_frame << ',' << r.palm
                  << ',' << r.held << ',' << r.parried << ',' << r.saved << ','
                  << r.scored << ',' << r.piece << '\n';
        }
        digest << r.status << ',' << r.posture << ','
               << std::llround(r.at * 1000) << ';';
        if (!perfect || sample == 1)
          out << perfect << ',' << seed << ',' << t.map << ',' << t.form << ','
              << t.motion << ',' << t.leg << ',' << t.height << ',' << t.side
              << ',' << name << ',' << i << ',' << r.status << ',' << r.posture
              << ',' << r.error << ',' << r.relative << ',' << r.chance << ','
              << r.at << ',' << r.exit_speed << '\n';
      }
    };
    for (int msLeft : {250, 450, 750, 1200}) {
      for (auto motion : {"stand", "run"})
        for (double offset : {-3., -2., -1., -.5, 0., .5, 1., 2., 3.}) {
          for (double z : {.55, 1.55, 2.25, 2.55, 2.9, 3.2}) {
            bool high = z > lab.m.roster.front().body.standing_reach;
            one({"space", high ? "jump" : "step", motion, z, offset, 12.,
                 msLeft},
                high ? Rating::Jump : Rating::Agility,
                high ? "jump" : "agility");
            if (z == 1.55)
              one({"space", "lunge", motion, z, offset, 12., msLeft},
                  Rating::Agility, "agility");
          }
        }
      for (std::string form : {"stand", "dip", "step", "low", "high"})
        for (double z : {.1, .75, 1.5, 2.25, 2.9})
          for (double y : {-2.75, -1.5, -.75, 0., .75, 1.5, 2.75}) {
            if (std::hypot(y, z) > lab.m.field.goal_radius)
              continue;
            bool diving = form == "low" || form == "high";
            auto key = diving           ? Rating::Jump
                       : form == "step" ? Rating::Agility
                                        : Rating::Catching;
            one({"save", form, "stand", z, y, 20., msLeft}, key,
                diving           ? "jump"
                : form == "step" ? "agility"
                                 : "catching");
          }
    }
    if (perfect) {
      auto score = sha256(scoreDigest.str());
      if (refSave.empty())
        refSave = score;
      check(refSave == score, "keeper seed");
      scoreProof << seed << " " << score << "\n";
      auto hash = sha256(digest.str());
      if (first.empty())
        first = hash;
      check(hash == first, "space seed");
      proof << sample << ' ' << hash << '\n';
    }
  }
}
int main(int argc, char **argv) {
  check(argc == 4 || argc == 5, "rules ep output");
  auto match = load_match(argv[1]);
  League league(match, argv[2]);
  Lab lab(match, league);
  Path folder = argv[3];
  std::filesystem::create_directories(folder);
  const bool pickups = argc == 5;
  if(pickups && std::string(argv[4])=="control") {
    std::ofstream out(folder/"clearance.csv"),proof(folder/"clearance.txt");
    out << "exact,seed,control,drill,motion,level,offset,speed,tenths,result,site,closest,at_ms,capacity\n";
    std::string reference;
    const auto &b = lab.m.roster[0].body;
    auto length = b.standing_reach - b.parts[size_t(Part::LArm)].from[2];
    for (int sample = 1; sample <= 9; sample++) {
      bool perfect = sample <= 5;
      Execution scope(perfect);
      int seed = perfect ? sample : sample - 5;
      std::ostringstream digest;
      for (int v = 5; v <= 10; v++) {
        int i = 0;
        for (std::string motion : {"stand", "crossing", "away"})
          for (int level = 0; level <= 5; level++)
            for (int y = -2; y <= 2; y++)
              for (double speed : {5., 15., 25., 35.}) {
                int pair = seed * 10000 + (++i);
                bool turf = !level && speed == 5;
                if (!turf && (motion != "away" || y))
                  continue;
                auto z =
                    lab.radius + (b.standing_reach - lab.radius) * level / 5;
                Trial t{"catch",
                        z < b.standing_reach - 2 * length ? "stoop" : "reach",
                        motion,
                        z,
                        y * length / 2,
                        speed};
                for (int form : {0, 1, 2}) {
                  auto r = lab.take(t, Rating::Catching, v / 10., pair, form);
                  digest << r.status << ',' << r.piece << ','
                         << std::lround(r.at * 1000) << ';';
                  if (sample == 1 || !perfect)
                    out << perfect << ',' << seed << ',' << form << ','
                        << (turf ? "half_volley" : "shoulder") << ',' << motion
                        << ',' << level << ',' << y << ',' << speed << ',' << v
                        << ',' << r.status << ',' << r.piece << ',' << r.error
                        << ',' << std::lround(r.at * 1000) << ',' << r.chance
                        << '\n';
                }
              }
      }
      if (perfect) {
        auto result = sha256(digest.str());
        if (reference.empty())
          reference = result;
        check(result == reference, "clearance by seed");
        proof << seed << " " << result << "\n";
      }
    }
    check(bool(out) && bool(proof), "clearance output");
    return 0;
  }
  if (pickups && std::string(argv[4]) == "space") {
    envelope(lab, folder);
    return 0;
  }
  if (pickups)
    check(std::string(argv[4]) == "pickup", "pickup argument");
  if (!pickups) {
    // Sensitivity of grounded shoulder and return, without modifying
    // league parameters or fitting the joint limits to pickup results.
    CSV joints(folder / "bend.csv",
               "knee_deg,hip_deg,down_s,up_s,lean_deg_s,shoulder_z,eye_z,com_z,"
               "low_top_m_s,arm_m,turf_margin,up_ms");
    for (double knee : {100., 120., league.p["stoop_knee_deg"]})
      for (double hip : {110., 120., league.p["stoop_hip_deg"]})
        for (double down : {.3, .4, .6})
          for (double up : {.35, .5, .75}) {
            auto b = lab.m.roster.front().body;
            auto original = b;
            Bend bend(league.p);
            bend.knee = knee * deg;
            bend.lean = hip * deg - bend.knee / 2;
            for (int i = 1; i <= int(down * 1000); ++i)
              bend.apply(b, i / (down * 1000));
            auto z = b.parts[size_t(Part::LArm)].from[2];
            Limits k(lab.m.roster.front().ratings, league.p);
            auto arm = b.standing_reach - z;
            WorldPose world;
            world.transform(b);
            check(b.eye_height < original.eye_height && world.eye[0] > 0 &&
                      b.com_height < original.com_height,
                  "low pose");
            joints.row(knee, hip, down, up, bend.lean / deg / down, z,
                       b.eye_height, b.com_height,
                       k.top * std::cos(bend.knee / 2), arm,
                       arm + lab.radius - z, int(up * 1000));
            for (int i = 1; i <= int(up * 1000); ++i)
              bend.apply(b, 1 - i / (up * 1000));
            check(!b.stoop &&
                      std::abs(b.standing_reach - original.standing_reach) <
                          1e-8 &&
                      std::abs(b.eye_height - original.eye_height) < 1e-8,
                  "rise");
          }
  }
  std::ofstream out(folder / (pickups ? "pickup.csv" : "maps.csv"));
  out << "seed,perfect,map,form,motion,z_or_gait,side,speed,leg,phase,rating,"
         "value,result,posture,error,relative,chance,at,exit_speed\n";
  // Within each platform compare every reported number, including
  // placement errors and relative speed. Cross builds compare ordered
  // verdict, physical end state and first-contact millisecond.
  std::ofstream proof(folder / (pickups ? "pickup.txt" : "exact.txt"));
  std::string signature, fields;
  for (int seed = 1; seed <= 5; seed++) {
    std::ostringstream full;
    full << std::setprecision(17);
    auto h = grid(lab, seed, true, &full, pickups);
    auto rows = full.str();
    if (seed == 1)
      out << rows;
    for (size_t i = 0; i < rows.size();) {
      rows[i] = '0';
      auto e = rows.find('\n', i);
      if (e == std::string::npos)
        break;
      i = e + 1;
    }
    if (seed > 1)
      check(signature == h && rows == fields, "seed changed exact map");
    signature = h;
    fields = rows;
    proof << seed << " " << signature << "\n";
  }
  check(!exact_execution, "execution escaped");
  for (int i = 1; i <= 8; ++i)
    grid(lab, i, false, &out, pickups);
  check(bool(out) && bool(proof), "map output");
}
