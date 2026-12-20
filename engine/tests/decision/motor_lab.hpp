#pragma once
#include "optima.hpp"
// Included after the synthetic delivered-evidence Scene fixture.
namespace labs6 {
void motor_lab(Match &m, const League &l, const Path &out) {
  optima(m,l,out);
  using contact::tests::near;
  CSV motor(out / "motor.csv", "case,actual,oracle");
  auto verify = [&](Id label, double actual, double expected) {
    motor.row(label, actual, expected);
    near(actual, expected, 1e-8);
  };
  Scene s(m, l);
  auto &a = s.a;
  auto &b = a.body;
  Limits k(a.ratings, l.p);
  Cycle streams(789);
  // Missing a visual track cannot turn a publicly defended goal into
  // an empty one. The prior has no effect on the delivered view.
  {
    Scene shot(m, l);
    shot.a.body.position = {75, 50, 0};
    shot.track("B:11", {99, 50, 0});
    shot.pub.personnel.back().role = "Keeper";
    shot.mem.tracks.clear();
    for (bool available : {true, false}) {
      shot.pub.personnel.back().on_field = available;
      auto options = shot.pick(25);
      bool save = false;
      check(number(options, Family::Shot) > 0, "D2 shot geometry");
      for (const auto &o : options.actions)
        if (o.family == Family::Shot)
          save |= o.score.mass[size_t(Result::Save)] > 0;
      verify("D2_unsighted", save, available);
      check(shot.mem.tracks.empty(), "D2 prior is not a sighting");
    }
  }
  // Linear full-drive optimum, using the closed form of the discrete
  // speed recurrence. Back and shuffle use the same force law.
  for (auto mode : {Mode::Forward, Mode::Back, Mode::Shuffle}) {
    Body line = b;
    line.velocity = {};
    line.travel.angle = line.torso.angle = 0;
    Command run;
    run.mode = mode;
    for (int frame = 0; frame < 500; frame++)
      move(line, k, run);
    double cap = k.top * (mode == Mode::Forward ? 1
                          : mode == Mode::Back  ? k.back
                                                : k.shuffle);
    double remainder = 1;
    for (int tick = 0; tick < 500; ++tick)
      remainder *= 1 - k.drive * k.dt / cap;
    double best = cap * (1 - remainder);
    verify(mode == Mode::Forward ? "M1_sprint"
           : mode == Mode::Back  ? "M1_back"
                                 : "M1_shuffle",
           line.velocity[0], best);
    run.drive = -1;
    move(line, k, run);
    verify("M1_brake", line.velocity[0], best - k.dt * k.brake);
    run.drive = 0;
    run.direction = run.torso = run.gaze = 1;
    line.gaze.angle = 0;
    auto speed = norm(line.velocity);
    move(line, k, run);
    verify("M1_cut", line.travel.angle, k.side * k.dt / speed);
    verify("M1_torso", line.torso.angle, k.torso * k.dt);
    verify("M1_gaze", line.gaze.angle, k.gaze * k.dt);
  }
  for (double side : {-1., 1.}) {
    auto look = a.body;
    look.gaze.angle = look.torso.angle = 0;
    Command c{};
    c.drive = 0;
    c.gaze = side * (std::numbers::pi + k.gaze_range) / 2;
    for (int tick = 0; tick < 1000; ++tick) {
      if (tick == 500)
        c.torso = -c.gaze;
      move(look, k, c);
      auto yaw = std::remainder(look.gaze.angle - look.torso.angle,
                                2 * std::numbers::pi);
      check(std::abs(yaw) <= k.gaze_range + 1e-12 &&
                std::abs(look.gaze.rate) <= k.gaze + 1e-12,
            "hip-relative gaze");
      if (tick == 499)
        verify("M1_hip_limit", yaw, side * k.gaze_range);
    }
  }
  for (auto from : {Pose::Exposed, Pose::Braced, Pose::Tucked}) {
    contact::Player u{a};
    u.a.body.pose = from;
    Tick end = Throwing{l.p}.load(u.a, Style::Over);
    Motor pose;
    Menu cmd;
    cmd.choice.family = Family::Reset;
    cmd.choice.pose = Pose::Loaded;
    cmd.actions.push_back(cmd.choice);
    pose.accept(cmd, u, 0, l, streams);
    pose.execute(u, end - 1, l, k);
    check(u.a.body.pose == from, "M4 no instant reload");
    pose.execute(u, end, l, k);
    check(u.a.body.pose == Pose::Loaded, "M4 load on schedule");
    verify("M1_pose", double(end),
           std::llround(
               second *
               (from == Pose::Exposed  ? l.c.exposed_s
                : from == Pose::Braced ? l.c.braced_s
                                       : l.c.tucked_s) *
               (1 + l.c.spread * (l.c.centre -
                                  skill(a.ratings, Rating::BallHandling)))));
  }
  CSV errors(out / "precision.csv", "law,rating,n,mean,sd,theory,head_or_neck");
  // The attacker aims the ipsilateral hand at the lower edge of the upper
  // torso. Replay the same draws for every technique level on that path.
  for (auto key : {Rating::Catching, Rating::Tackling, Rating::Blocking}) {
    double prior = 1, last = 1;
    for (double rating : lab::ratings) {
      auto striker = a;
      striker.ratings.set(key, rating);
      auto sd = placement_sd(striker.ratings, key, l.p);
      Cycle noise(908);
      Id label = key == Rating::Catching   ? "motor.palms"
                 : key == Rating::Tackling ? "motor.tackle"
                                           : "motor.block";
      auto &r = noise.stream(label, striker.id);
      constexpr int n = 32768;
      double sum = 0, sum2 = 0;
      int hits = 0;
      auto victim = b;
      double chest = b.height * (l.c.hip + l.c.shoulder) / 2;
      auto shoulder = b.parts[size_t(Part::RArm)].from;
      double len = b.standing_reach - shoulder[2];
      victim.position = add(
          b.position, Vec{std::sqrt(len * len - square(chest - shoulder[2])),
                          shoulder[1], 0});
      auto target = contact::anatomy(victim, l.law);
      // Independent endpoint trials. At fixed shoulders, the linear
      // slew integrated for a full diameter reaches exactly the same
      // endpoint as stepping. M1 verifies that stepping separately.
      auto aim = victim.position;
      aim[2] = chest;
      auto duration = 2 * len / l.c.palm_speed;
      for (int i = 0; i < n; i++) {
        auto e = execution_error(r, sd);
        sum += e[2];
        sum2 += e[2] * e[2];
        if (key == Rating::Catching)
          continue;
        auto body = striker.body;
        Palms active;
        active.error = {e, e};
        Handling{l.p}.place(body, active, aim, true, duration, l.c.palm_speed);
        auto rig = contact::anatomy(body, l.law);
        bool hit = false;
        for (auto &part : rig)
          if (part.part == Part::RHand || part.part == Part::RArm)
            for (auto &head : target)
              if (head.high() && contact::meet(part, head))
                hit = true;
        hits += hit;
      }
      double mean = sum / n, sigma = std::sqrt(sum2 / n - mean * mean),
             share = double(hits) / n;
      errors.row(label, rating, n, mean, sigma, sd, share);
      check(std::abs(mean) < 5 * sd / std::sqrt(n) &&
                std::abs(sigma / sd - 1) < .025 && sigma < prior,
            "M2 normal");
      if (key != Rating::Catching && rating == .4)
        check(hits > 0, "M6 strike exposure");
      check(share <= last, "M6 direction");
      last = share;
      prior = sigma;
    }
  }
  s.f.control = false;
  b.pose = Pose::Empty;
  s.track("B:02", {43, 51, 0});
  auto timing_self = timing(a.ratings, l.p);
  auto t = l.law.step_time;
  auto length = step_length(a, l);
  auto shoulder = b.parts[size_t(Part::LArm)].from[2];
  Racer racer{b.position, {}, k.top, k.drive, k.brake, k.side, 0};
  for (int dir : {-1, 1}) {
    auto test = [&](Vec d, double time, Skill expected) {
      auto x = add(b.position, d);
      auto choice = reach_plan(a, l, k, racer, x, time, false);
      verify("M5", int(choice.skill), int(expected));
      s.mem.ball->position = x;
      s.mem.ball->captured = s.mem.ball->updated = s.ref.now;
      s.pick(19);
    };
    test({dir * .3, 0, shoulder}, t, Skill::Run);
    test({dir * 1.9, 0, shoulder}, t, Skill::Lunge);
    test({0, 0, b.standing_reach + k.leap}, std::sqrt(2 * k.leap / k.gravity),
         Skill::Jump);
    test({dir * 2., 0, .2}, .35, Skill::Dive);
    contact::Player athlete{a};
    athlete.a.body.velocity = {dir * 2., 0, 0};
    auto initial = athlete.a.body;
    Motor step;
    Menu scheduled;
    auto &goal = scheduled.choice;
    goal.family = Family::Meet;
    goal.lunge = true;
    goal.target = add(b.position, {dir * 3., 0, shoulder});
    goal.takeoff = .05;
    goal.flight = .05 + t;
    goal.contest = Action::Catch;
    goal.set_delay = 25 * ms;
    scheduled.actions.push_back(goal);
    step.accept(scheduled, athlete, 0, l, streams);
    for (Tick now = 0; now < 50 * ms + std::llround(second * t); now += ms) {
      if (now == 50 * ms) {
        athlete.a.body = initial;
        contact::replan(athlete);
      }
      step.execute(athlete, now, l, k);
      check((step.planted >= 0) == (now >= 50 * ms), "M4 plant");
      step.stride(athlete, now, l, k, step.command);
      step.place(athlete.a.body, now, l);
      check(step.palms.active == (now >= 25 * ms), "M4 set");
    }
    verify("M1_step", dir * (athlete.a.body.position[0] - b.position[0]),
           length + t * 1.5);
    verify("M1_exit", dir * athlete.a.body.velocity[0], 1);
    check(!athlete.a.body.prone, "M5 standing");
  }
  // Reacquisition is a new measurement, not an inferred velocity.
  FlightRead read;
  auto &m0 = *s.mem.ball;
  m0.position = {41, 50, 3};
  m0.velocity = {2, 0, 4};
  m0.variance = m0.velocity_variance = {1, 1, 1};
  read.observe(s.read(), l);
  auto actual = l.flight.advance({m0.position, m0.velocity, {}}, .126);
  m0.captured += 126 * ms;
  m0.updated = m0.captured;
  m0.position = actual.p;
  m0.velocity = actual.v;
  read.observe(s.read(), l);
  check(read.sightings == 2 && read.latest->variance[0] < 1, "fuse across gap");
  m0.captured += 63 * ms;
  m0.updated = m0.captured;
  m0.velocity = {-30, 0, 0};
  read.observe(s.read(), l);
  verify("discontinuity", read.sightings, 1);
  a.ratings.set(Rating::Reflex, .5);
  auto clock = timing(a.ratings, l.p);
  Tick event = second;
  Motor servo;
  servo.action.family = Family::Meet;
  servo.action.contest = Action::Catch;
  servo.meeting = event;
  for (Tick now : {event - 2 * clock.sense, event - clock.latest_lead,
                   event - clock.latest_lead + ms}) {
    m0.position[1] += 1;
    m0.captured = m0.updated = now;
    s.ref.now = now;
    auto prev = servo.aim;
    servo.track(s.read(), l, now);
    verify("M3_correction", prev != servo.aim,
           now <= event - clock.latest_lead);
  }
  a.ratings.set(Rating::Reflex, 1);
  s.mem.tracks.data.clear();
  for (auto route : {Family::Shot, Family::Carry}) {
    b.position = {85, 50, 0};
    b.pose = Pose::Exposed;
    Agent agent(l, s.f, 77, a.ratings);
    Option catch_plan;
    catch_plan.then = {
        route, route == Family::Shot ? Vec{100, 50, 1.5} : Vec{89, 50, 0}, 1,
        0};
    auto follow = agent.complete(s.read(), catch_plan);
    check(follow && follow->family == route, "M7 valid follow-up");
    if (route == Family::Shot) {
      Throwing arm{l.p};
      auto wind = Windup::begin(a, follow->request, 0, arm);
      Tick expected = arm.load(a, Style::Over) + Tick(l.c.over_s * second);
      Tick released = -1;
      for (Tick now = 0; now < second; now += ms)
        if (wind.finish(a, now, arm, streams)) {
          released = now;
          break;
        }
      verify("M7_shot_us", released, ((expected + ms - 1) / ms) * ms);
    } else {
      contact::Player user{a};
      Motor exec;
      Menu next;
      next.choice = *follow;
      next.actions.push_back(*follow);
      exec.accept(next, user, 0, l, streams);
      exec.execute(user, 0, l, k);
      exec.stride(user, 0, l, k, exec.command);
      check(user.a.body.position[0] > b.position[0], "M7 first stride");
      verify("M7_stride_us", ms, 1000);
      agent.interrupt();
      check(contact::begin_move(l.law, user, Move::Juke, 1), "M7 interruption");
      while (user.d.remaining)
        contact::advance_move(l.law, user, k);
      auto back = agent.resume(s.read(), true, -1);
      verify("M7_resume", back && back->target == follow->target, 1);
      agent.interrupt();
      s.track("B:02", {87, 50, 0});
      verify("M7_invalid", bool(agent.resume(s.read(), true, -1)), 0);
      check(!agent.failures.empty(), "M7 reason");
    }
  }
}
} // namespace labs6
