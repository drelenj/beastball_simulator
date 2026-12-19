#include "cx/core.hpp"
#include "menu.hpp"
namespace cx::decision {
void FlightRead::observe(const prism::AthleteView &v, const League &l) {
  // A cue can be visible without the ball. Remember its epoch until
  // the next measurement. Never consult the world's touch ledger.
  for (auto &[id, cue] : v.memory.cues)
    if (cue == prism::Cue::Secure || cue == prism::Cue::Drop ||
        cue == prism::Cue::ThrowRelease)
      for (auto &[who, m] : v.memory.tracks)
        if (id == who)
          discontinuity = std::max(discontinuity, m.captured);
  const auto &sample = v.memory.ball;
  if (!sample) {
    latest.reset();
    sightings = 0;
    cross = {};
    return;
  }
  if (latest && latest->captured == sample->captured)
    return;
  const auto last = latest;
  auto previous = cross;
  latest = sample;
  cross = {};
  auto count = sightings;
  sightings = 1;
  if (!last || last->captured < discontinuity ||
      sample->updated <= last->updated)
    return;
  double dt = secs(sample->updated - last->updated);
  State start{last->position, last->velocity, last->spin};
  double floor = l.flight.material.diameter / 2;
  start.p[2] = std::max(start.p[2], floor);
  if (start.p[2] == floor && start.v[2] <= 0)
    return;
  auto predicted = l.table.advance(start, dt);
  // A floor impulse invalidates the free-flight linearisation.
  if (predicted.p[2] <= floor || predicted.v[2] > start.v[2] ||
      (start.v[2] < 0 && sample->velocity[2] > 0 &&
       sample->position[2] <= floor + std::sqrt(sample->variance[2])))
    return;
  // Three two-state Kalman updates. Integrate the nonlinear mean by
  // the flight law. Linearise the drag locally on each measured axis.
  // A sighting gives position AND velocity, never a finite difference.
  auto next = *sample;
  Vec covariance{};
  double nis = 0, speed = norm(start.v);
  for (int i = 0; i < 3; i++) {
    double slope = l.flight.material.drag *
                   (speed + (speed ? square(start.v[i]) / speed : 0));
    double f = 1 - dt * slope, h = dt * (1 + f) / 2;
    double var = last->velocity_variance[i];
    double pp = last->variance[i] + 2 * h * previous[i] + square(h) * var;
    double pv = f * (previous[i] + h * var), vv = square(f) * var;
    double z = sample->position[i] - predicted.p[i];
    double w = sample->velocity[i] - predicted.v[i];
    double r = sample->variance[i], s = sample->velocity_variance[i];
    double a = pp + r, b = vv + s, det = a * b - pv * pv;
    if (!(det > 0))
      return;
    double x = (b * z - pv * w) / det, y = (a * w - pv * z) / det;
    nis += z * x + w * y;
    next.position[i] -= r * x;
    next.velocity[i] -= s * y;
    next.variance[i] = std::max(0., r * (1 - r * b / det));
    next.velocity_variance[i] = std::max(0., s * (1 - s * a / det));
    covariance[i] = r * s * pv / det;
  }
  if (nis > l.c.innovation)
    return;
  latest = next;
  cross = covariance;
  sightings = count + 1;
}
void Search::contest() {
  auto m = prediction.flight.latest.value_or(*v.memory.ball);
  ball = m.position;
  // Perception and decision clocks have independent phases. A newly
  // delivered sample can still be at capture time on an event wake-up.
  const double lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
  if (lag) {
    ball[2] = std::max(ball[2], l.flight.material.diameter / 2);
    auto advance = l.table.advance({ball, m.velocity, m.spin}, lag);
    ball = advance.p;
    m.velocity = advance.v;
    m.spin = advance.spin;
    for (size_t j = 0; j < 3; ++j)
      m.variance[j] += square(lag) * m.velocity_variance[j];
  }
  const double two =
      l.c.catch_base + l.c.catch_slope * skill(a.ratings, Rating::Catching);
  const double air_factor =
      p["air_base"] + p["air_balance"] * skill(a.ratings, Rating::Balance);
  const double one = p["one_share"];

  double ground = l.flight.material.diameter / 2;
  ball[2] = std::max(ground, ball[2]); // noisy measurements below turf
  bool low =
      ball[2] <= ground + l.c.two_window &&
      std::abs(m.velocity[2]) <= limits.gravity * secs(timing_self.sense);
  double apex = std::sqrt(2 * limits.leap / limits.gravity);
  bool defend = v.clocks.offence != v.team;
  double base = defend ? against(ball) : ep(ball);
  double leave = base;
  // Sample each capture interval and the closest horizontal pass, including
  // the intervening bounce. The flight table is the observer's law.
  auto delta = sub(ball, here);
  auto vel = horizontal(m.velocity);
  double closest = dot(vel, vel) ? -dot(delta, vel) / dot(vel, vel) : 0;
  int steps = int(std::ceil((window + apex) / secs(timing_self.sense)));
  State state{ball, m.velocity, m.spin};
  const double shoulder = a.body.height * l.c.shoulder;

  // Missing the same ball has the same continuation as leaving it.
  // Value the threat at its projected plane crossing, not once at every
  // point in the zone or only when an opposing receiver is nearby.
  double concede = 0;
  if (defend && dot(forward, m.velocity) < 0) {
    double cross = (home[0] - ball[0]) / m.velocity[0];
    if (cross >= 0 && cross <= window + apex) {
      auto at = l.table.advance(state, cross);
      if (at.v[0] * m.velocity[0] > 0) {
        cross += (home[0] - at.p[0]) / at.v[0];
        if (cross >= 0 && cross <= window + apex) {
          at = l.table.advance(state, cross);
          const double spread =
              std::sqrt(m.variance[1] + m.variance[2] +
                        square(cross) *
                            (m.velocity_variance[1] + m.velocity_variance[2]));
          Vec edge = sub(at.p, home);
          // Existing midfield-band estimate when the release was unseen.
          concede = l.c.middle_points *
                    probability(l.pitch.goal_radius - norm(edge), spread);
        }
      }
    }
  }
  // Refine the three-dimensional closest pass to a reachable palm,
  // including the change of direction or speed at a bounce.
  double palm = std::clamp(closest, 0., window + apex);
  if (!low && closest > 0 && closest <= window + apex) {
    for (int j = 0; j < 2; j++) {
      auto q = l.table.advance(state, palm);
      auto centre = add(here, scale(horizontal(own.velocity), palm));
      centre[2] += shoulder;
      Vec dv = sub(q.v, horizontal(own.velocity));
      if (!dot(dv, dv))
        break;
      palm = std::clamp(palm + dot(sub(centre, q.p), dv) / dot(dv, dv), 0.,
                        window + apex);
    }
  } else
    palm = 0;
  for (int i = 0; i <= steps + 1; ++i) {
    double dt = i ? i * secs(timing_self.sense)
                  : std::clamp(closest, 0., window + apex);
    if (i == steps + 1) {
      if (!palm || palm == closest)
        continue;
      dt = palm;
      state = {ball, m.velocity, m.spin};
    }
    if (i == 1)
      state = {ball, m.velocity, m.spin};
    state =
        l.table.advance(state, i && i <= steps ? secs(timing_self.sense) : dt);
    Vec x = state.p;
    if (!legal(x, false))
      continue;
    double sd = quadrature(
        l.c.two_window,
        std::sqrt(m.variance[0] + m.variance[1] +
                  dt * dt * (m.velocity_variance[0] + m.velocity_variance[1])));
    Forms forms;
    auto best = reach_plan(a, l, limits, own, x, dt, self.leg_pin, &forms);
    if (!forms.count)
      forms.available[forms.count++] = best;
    auto *rival = nearest(x);
    double beaten = 0;
    if (rival) {
      double margin = rival->reach +
                      travel(rival->run, sub(x, rival->run.pos), dt) -
                      distance(rival->run.pos, x);
      beaten = probability(margin, quadrature(sd, rival->projected.sd)) *
               probability(rival->build[1] + rival->jump - x[2], sd);
    }
    double own_ep = ep(x, dt), lost = against(x, dt);

    leave = std::min(leave, lost * beaten + base * (1 - beaten));
    const auto facing = bearing(sub(x, here));
    const auto effort = fraction(
        distance(here, x) /
        std::max(limits.top * cadence, std::numeric_limits<double>::epsilon()));
    const auto speed = norm(sub(state.v, own.velocity));
    for (auto act : {Action::Catch, Action::Swat}) {
      for (size_t j = 0; j < forms.count; ++j) {
        auto form = forms.available[j];
        bool jump = form.skill == Skill::Jump,
             dive_low = form.skill == Skill::Dive;
        double arrive = probability(form.margin, sd);
        auto &o = menu.actions.emplace_back();
        o.family = low ? Family::Loose : Family::Meet;
        o.target = x;
        o.heading = facing;
        o.effort = effort;
        o.contest = act;
        o.variant = i * 2 + int(act == Action::Swat);
        o.flight = dt;
        o.height = x[2];
        // Chase a later opportunity without launching at a point
        // outside even full arm and leap reach. Never put the legs into
        // an irreversible dive ahead of the last steering opportunity.
        if (!low && form.margin < 0 && dt < cadence)
          o.effort = 0;
        o.jump = jump;
        o.dive = dive_low;
        o.lunge = form.skill == Skill::Lunge;
        o.takeoff = form.takeoff;
        o.recovery_cost = l.baseline * form.recovery / l.c.drive_s;
        o.score.value -= o.recovery_cost;
        o.hands =
            act == Action::Swat || a.body.left_pinned || a.body.right_pinned
                ? Hold::One
                : Hold::Two;

        double cap = two;
        if (dt + secs(self.set_elapsed) < l.c.set_s)
          cap *= l.c.unset_share;
        if (o.hands == Hold::One)
          cap *= one;
        if (jump || dive_low)
          cap *= air_factor;
        double win = arrive * (1 - beaten / 2);
        double secure =
            act == Action::Catch
                ? win * (1 / (1 + exponential((speed - cap) /
                                              (l.c.catch_width * cap))))
                : 0;
        double second_leg = (own_ep + lost) / 2;
        double swat = second_leg + skill(a.ratings, Rating::BallHandling) *
                                       (own_ep - second_leg) / 2;
        o.score.add(Result::Catch, secure, own_ep);
        o.score.add(Result::Drop, win - secure,
                    act == Action::Swat ? swat : second_leg);
        o.score.add(Result::Miss, 1 - win, 0);
      }
    }
  }
  leave -= concede;
  for (auto &o : menu.actions)
    o.score.value += leave * o.score.mass[size_t(Result::Miss)];
  auto &stay = option(Family::Stay, here);
  stay.score.add(Result::Progress, 1, leave);
  if (a.role == "Keeper" && v.team != v.clocks.offence)
    defend_signals(nullptr);
}
void Search::keeper() {
  auto radius = l.pitch.zone_radius;
  auto *t = carrier();
  auto &threats = pool.threats;
  threats.clear();
  for (auto &d : people)
    if (!d.own && d.active && !d.keeper) {
      auto y = d.run.pos;
      double r = distance(home, y);
      double pass = &d == t ? 1
                            : l.pitch.goal_radius /
                                  (l.pitch.goal_radius + distance(ball, y));
      double danger = pass *
                      (r < l.c.middle_band ? l.c.close_points
                       : r < l.c.deep_band ? l.c.middle_points
                                           : l.c.deep_points) /
                      (1 + r / radius);
      threats.push_back({y, axis(sub(y, home)), r, d.variance, pass, danger});
    }
  auto spot = [&](Vec x, const Id &who, int variant) {
    x[0] = std::clamp(x[0], 0., l.pitch.length);
    x[1] = std::clamp(x[1], 0., l.pitch.width);
    x[2] = 0;
    double shift = distance(here, x), cost = 0, weight = 0;
    for (auto &[y, ray, r, variance, pass, danger] : threats) {
      double depth = dot(sub(x, home), ray);
      double off =
          std::abs((x[0] - home[0]) * ray[1] - (x[1] - home[1]) * ray[0]);
      double available = std::max(0., (r - depth) / l.c.mean_throw_max -
                                          secs(timing_self.reaction));
      double spread =
          l.pitch.goal_radius *
              fraction(1 - depth / std::max(r, l.pitch.goal_radius)) +
          variance;
      double cover = probability(a.body.arm_span / 2 +
                                     travel(own, sub(y, x), available) - off,
                                 spread);
      double over = fraction((depth - r + spread) / (radius + spread));
      cost += danger * (1 - cover * (1 - over));
      weight += pass;
    }
    auto &o = option(Family::Guard, x, who);
    o.variant = variant;
    double exposure =
        distance(home, x) > radius
            ? l.baseline * fraction(distance(home, x) / l.pitch.length)
            : 0;
    double late =
        l.baseline * shift / (limits.top * l.c.drive_s + a.body.height);
    o.score.add(Result::Progress, 1,
                -cost / std::max(1., weight) - exposure - late);
  };
  spot(home, {}, 0);
  spot(here, {}, 1);
  for (auto &d : people)
    if (!d.own && d.active) {
      auto ray = axis(sub(d.run.pos, home));
      int i = 0;
      for (double depth : {l.pitch.goal_radius, radius / 2, radius,
                           radius + l.pitch.goal_radius})
        spot(add(home, scale(ray, depth)), d.id, ++i);
    }
  if (t && v.team != v.clocks.offence)
    defend_signals(t);
}
bool eligible_arrow(const Field &field, const PlayerStatus &s,
                    const Id &offence, Vec x) {
  return s.team == offence && s.role != "Keeper" && s.role != "KPR" &&
         s.role != "ARC" && s.role != "Archer" && s.on_field && !s.excluded &&
         !s.frozen && !s.immune &&
         distance(x, {0, field.width / 2, 0}) > field.zone_radius &&
         distance(x, {field.length, field.width / 2, 0}) > field.zone_radius;
}
static const PlayerStatus *status_of(const PublicState &pub, const Id &target) {
  for (auto &s : pub.personnel)
    if (s.id == target)
      return &s;
  return nullptr;
}
static double bow_error(const League &l, const Athlete &a, const Bow &b,
                        Tick now, double distance) {
  double hold =
      b.drawing && now > b.ready
          ? fraction(double(now - b.ready) / double(b.limit - b.ready))
          : 0;
  return distance * deg *
         (l.c.aim_deg +
          l.c.accuracy_deg * (1 - skill(a.ratings, Rating::BowAccuracy))) *
         (1 + hold + 1 - a.body.reserve);
}
static Tick bow_time(const League &l, const Athlete &a, const char *stage,
                     Rating rating, int direction = 1) {
  return std::llround(second * l.c.time_scale * l.p[stage] *
                      (1 + direction * l.p["bow_scale"] *
                               (l.c.centre - skill(a.ratings, rating))));
}
void Search::archer() {
  auto now = v.clocks.now;
  auto &b = self.bow;
  auto budget = v.public_state.budget[v.team == "A" ? 0 : 1];
  bool live =
      v.clocks.phase == prism::Phase::Live && v.clocks.offence != v.team;
  option(b.drawing ? Family::Abort : Family::Stay, here)
      .score.add(Result::Progress, 1, 0);
  if (!live || !budget.arrows || (b.drawing && now >= b.limit))
    return;
  if (b.drawing)
    option(Family::HoldDraw, here)
        .score.add(Result::Progress, 1,
                   l.baseline * secs(b.limit - now) / l.c.drive_s);
  auto *t = carrier();
  double speed = l.r["arrow_speed"], duration = l.r["freeze_s"];
  double draw = secs(bow_time(l, a, "bow_draw_s", Rating::Strength)),
         aim = secs(bow_time(l, a, "bow_aim_s", Rating::BowAccuracy));
  double cycle = draw + aim;
  double per = l.r["period_s"], ratio = p["panel_divisor"];
  for (auto &d : people)
    if (!d.own && d.active) {
      auto *s = status_of(v.public_state, d.id);
      if (!s || !eligible_arrow(l.pitch, *s, v.clocks.offence, d.run.pos))
        continue;
      bool primary = &d == t;
      auto cost = l.r[primary ? "cost_carrier" : "cost_offball"];
      bool release = b.drawing && b.target == d.id && now >= b.aimed &&
                     now >= b.ready && !self.snap_hold;
      double wait = release      ? 0
                    : !b.drawing ? cycle
                                 : secs(std::max<Tick>(0, b.ready - now)) + aim;
      auto x = d.run.pos;
      x[2] += d.build[0] * (l.r["strike_high_pct"] + l.r["strike_low_pct"]) /
              (2 * ratio);
      auto aimpoint = x;
      for (int i = 0; i < l.c.correction_steps; i++)
        aimpoint = add(
            x, scale(d.run.velocity, wait + norm(sub(aimpoint, here)) / speed));
      double range = norm(sub(aimpoint, here)), flight = range / speed;
      double sd = bow_error(l, a, b, now, range);
      double drift =
          quadrature(d.variance, (wait + flight) * d.run.uncertainty);
      double half = d.build[0] *
                    (l.r["strike_high_pct"] - l.r["strike_low_pct"]) /
                    (2 * ratio);
      double hit =
          (2 * probability(d.build[0] * p["shoulder_width"] / 2,
                           quadrature(sd, drift)) -
           1) *
          (2 * probability(half, quadrature(sd, d.build[0] * l.c.reach_error)) -
           1);
      double value = -against(d.run.pos);
      double involvement =
          primary ? 1
                  : duration / (duration + distance(d.run.pos, ball) /
                                               std::max(d.run.top, l.c.drive));
      double gain = primary ? value + ep(d.run.pos) : value * involvement;
      double opportunities = std::max(0., clock - flight) / cycle;
      double period = std::max(0., secs(v.clocks.game) - flight) / per;
      double shadow =
          l.baseline * (opportunities / (1 + opportunities) / budget.arrows +
                        hit * cost * period / std::max(1, budget.points));
      auto &o = option(!b.drawing ? Family::Draw
                       : release  ? Family::ShootArrow
                                  : Family::Aim,
                       aimpoint, d.id);
      o.flight = flight;
      o.hit = hit;
      o.controlled = primary;
      o.shadow = shadow;
      o.score.add(Result::Progress, 1,
                  (budget.points >= cost ? hit * gain : 0) - shadow);
    }
}
std::optional<Arrow> release_arrow(const League &l, const Athlete &a,
                                   const Athlete &victim,
                                   const prism::Officials &ref, const Bow &b,
                                   const Option &o, PublicState &pub,
                                   Cycle &rng, bool hold) {
  int side = a.team == "A" ? 0 : 1;
  auto &budget = pub.budget[side];
  auto *s = status_of(pub, victim.id);
  if (o.family != Family::ShootArrow || o.partner != victim.id ||
      a.role != "Archer" || victim.team == a.team || !s ||
      !eligible_arrow(l.pitch, *s, ref.offence, victim.body.position) ||
      !b.drawing || b.target != victim.id ||
      ref.now < std::max(b.ready, b.aimed) || ref.now >= b.limit || hold ||
      ref.phase != prism::Phase::Live || budget.arrows <= 0)
    return {};
  --budget.arrows;
  Vec aim = o.target;
  auto ray = axis(sub(aim, a.body.position));
  auto &r = rng.stream("decision.bow", a.id);
  double range = norm(sub(aim, a.body.position)),
         sd = bow_error(l, a, b, ref.now, range);
  aim = add(aim, scale(Vec{-ray[1], ray[0], 0}, sd * normal(r)));
  aim[2] += sd * normal(r);
  return Arrow{a.id,
               a.team,
               victim.id,
               aim,
               ref.now +
                   Tick(std::llround(second * range / l.r["arrow_speed"])),
               side};
}
bool land_arrow(const League &l, const Arrow &arrow,
                const prism::Officials &ref, PublicState &pub, Athlete &victim,
                const Id &holder, Tick now) {
  if (ref.now < arrow.arrival || victim.id != arrow.target)
    return false;
  auto &budget = pub.budget[arrow.side];
  auto &b = victim.body;
  if (ref.phase != prism::Phase::Live) {
    ++budget.arrows;
    return false;
  }
  auto *s = status_of(pub, victim.id);
  int cost = int(l.r[victim.id == holder ? "cost_carrier" : "cost_offball"]);
  auto dz = (arrow.aim[2] - b.position[2]) * l.p["panel_divisor"] / b.height;
  if (!s || !eligible_arrow(l.pitch, *s, ref.offence, b.position) ||
      now < b.immune_until || budget.points < cost ||
      dz < l.r["strike_low_pct"] || dz > l.r["strike_high_pct"] ||
      distance(arrow.aim, b.position) > b.height * l.p["shoulder_width"] / 2)
    return false;
  budget.points -= cost;
  auto times = freeze(l.r, now);
  b.thaw = times[0];
  b.immune_until = times[1];
  b.velocity = {};
  return true;
}
void Motor::execute(contact::Player &u, Tick now, const League &league,
                    const Limits &limits) {
  auto &b = u.a.body;
  if (load_due >= 0 && now >= load_due) {
    if (b.pose != Pose::Empty && !b.left_pinned && !b.right_pinned)
      b.pose = Pose::Loaded;
    load_due = -1;
  }
  command.jump = false;
  command.holding_set =
      action.contest != Action::Leave &&
      elapsed_set(now) >= std::llround(league.c.set_s * second);
  if (action.family == Family::Guard || action.contest != Action::Leave ||
      (action.family == Family::Run && action.meaning == Meaning::Pass)) {
    // Close the loop on a point command. A held acceleration would
    // drive straight through the target between successive decisions.
    auto dx = horizontal(sub(action.target, b.position));
    double remaining = norm(dx);
    double speed = norm(horizontal(b.velocity));
    command.direction = remaining ? bearing(dx) : b.travel.angle;
    command.torso = command.direction;
    auto stop = limits.brake ? square(speed) / (2 * limits.brake) : 0;
    const double buffer = b.height * league.p["foot_length"];
    const double outward = std::max(0., std::abs(b.velocity[0]));
    const double launch_time =
        action.jump ? 2 * std::sqrt(2 * limits.leap / limits.gravity) : 0;
    const double landing = b.position[0] + launch_time * b.velocity[0];
    Vec braking =
        add(b.position, scale(axis(b.velocity), stop + speed * limits.dt));
    bool edge =
        braking[0] <= buffer || braking[0] >= league.pitch.length - buffer ||
        braking[1] <= buffer || braking[1] >= league.pitch.width - buffer;
    if (action.jump && outward &&
        (landing <= buffer || landing >= league.pitch.length - buffer))
      launch = -1;
    if (!action.effort || !remaining || remaining <= stop + speed * limits.dt ||
        (speed && dot(dx, b.velocity) < 0) || (edge && speed))
      command.drive = -1;
    else
      command.drive = action.effort;
  }
  if (action.family == Family::Finish && now >= engage) {
    u.intent.takedown = true;
    u.intent.act = action.hand;
    if (action.drag && distance(b.position, action.target) <= b.arm_span / 2)
      command.drive = -1;
  }
  // The local arm chain is straight at rest. Rotate it to the selected
  // wrap or strike height, keeping both segment lengths invariant.
  bool extend = (action.family == Family::Finish && now >= engage) ||
                action.family == Family::Block || action.family == Family::Shed;

  if (extend || arms_set)
    for (bool right : {false, true}) {
      auto &arm = b.parts[size_t(right ? Part::RArm : Part::LArm)];
      auto &hand = b.parts[size_t(right ? Part::RHand : Part::LHand)];
      arm.velocity = hand.velocity = {};
      double length = b.standing_reach - arm.from[2];
      if (length <= 0)
        continue;
      double z =
          action.family == Family::Block ? action.target[2] : action.height;
      Vec offset{0, 0, length};
      if (extend) {
        auto side = direction(b.torso.angle + std::numbers::pi / 2, 0);
        auto delta = horizontal(sub(action.target, b.position));
        double lateral = dot(delta, side) - arm.from[1] + strike[1];
        double forward =
            std::sqrt(std::max(0., square(length) - square(z - arm.from[2])));
        offset = scale(
            unit(Vec{std::max(std::numeric_limits<double>::epsilon(),
                              forward + strike[0]),
                     lateral, z - b.position[2] - arm.from[2] + strike[2]}),
            length);
      }
      arm.to = hand.from =
          add(arm.from, scale(offset, 1 - league.p["hand_fraction"]));
      hand.to = add(arm.from, offset);
    }
  arms_set = extend;
  if (launch >= 0 && now >= launch && b.jump == Jump::Grounded && !b.diving &&
      !b.prone) {
    launch = -1;
    if (action.lunge && planted < 0 && !u.d.leg_pin) {
      planted = now;
      entry = residual = horizontal(b.velocity);
      auto need = horizontal(sub(action.target, b.position));
      step_direction = axis(need);
      step_distance = std::min(step_length(u.a, league), norm(need));
    } else if (action.jump && planted < 0)
      command.jump = true;
    else if (action.dive && planted < 0) {
      // Drive the palm, not the COM, to the chosen spot. A compulsory
      // full-speed dive would overshoot low balls already within reach.
      double fall =
          std::sqrt(2 * (b.com_height - b.parts[size_t(Part::Torso)].radius) /
                    limits.gravity);
      double reach = b.standing_reach - b.com_height;
      double required = std::max(0., distance(b.position, aim) - reach) / fall;
      dive(b, limits, bearing(sub(aim, b.position)),
           std::min(required, limits.dive_share *
                                  std::sqrt(2 * limits.gravity * limits.leap)));
    }
  }
}
// Fine control of an already chosen reach. The latest delivered sample
// replaces an obsolete hand point, subject to the same reflex deadline.
// No new action, body translation or hidden ball data in this controller.
void Motor::track(const prism::AthleteView &v, const League &l, Tick now,
                  const FlightRead *read) {
  // Servo a selected target. Positions here are delivered beliefs, never
  // reconstructed from the arena. A changing heading is not a new intent.
  auto &body = v.self.body;
  const auto limits = l.c.clocks(v.self.ratings);
  if (attention == "ball" && v.memory.ball) {
    auto &track = read && read->latest ? *read->latest : *v.memory.ball;
    command.gaze = bearing(sub(track.position, body.position));
  }
  for (auto &[id, track] : v.memory.tracks) {
    if (id == attention)
      command.gaze = bearing(sub(track.position, body.position));
    if (id != action.partner || track.captured <= last_body)
      continue;
    last_body = track.captured;
    bool strike_action = action.family == Family::Finish ||
                         action.family == Family::Block ||
                         action.family == Family::Shed;
    if (strike_action || action.family == Family::Chase ||
        action.family == Family::Mark || action.family == Family::Commit ||
        action.family == Family::Draw || action.family == Family::Aim ||
        action.family == Family::Pass) {
      if (action.family == Family::Finish && now < engage &&
          !limits.may_revise(now, engage))
        continue;
      auto lead =
          action.family == Family::Pass ? action.flight : secs(limits.sense);
      Vec aim_at =
          add(track.position,
              scale(track.velocity, lead + secs(v.clocks.now - track.updated)));
      if (action.family == Family::Draw || action.family == Family::Aim) {
        // The archer can update a drawn aim, never the target or release
        // command, between decisions. All offsets use delivered build.
        auto plane = track.position;
        plane[2] += v.others.at(id).build[0] *
                    (l.r["strike_high_pct"] + l.r["strike_low_pct"]) /
                    (2 * l.p["panel_divisor"]);
        auto wait = secs(std::max<Tick>(0, bow.aimed - now) +
                         std::max<Tick>(0, v.clocks.now - track.updated));
        auto predicted = plane;
        for (int i = 0; i < l.c.correction_steps; i++)
          predicted =
              add(plane, scale(track.velocity,
                               wait + norm(sub(predicted, body.position)) /
                                          l.r["arrow_speed"]));
        action.target = predicted;
        command.gaze = bearing(sub(predicted, body.position));
        continue;
      }
      if (action.family == Family::Pass) {
        if (action.family == Family::Pass && pending &&
            limits.may_revise(now, due)) {
          auto shift = rad(bearing(sub(aim_at, body.position)) -
                           bearing(sub(action.target, body.position)));
          action.request.azimuth += shift;
          aim_at[2] = action.target[2];
          action.target = aim_at;
        }

        continue;
      }
      if (action.hand == contact::Act::Strip ||
          action.hand == contact::Act::Punch) {
        if (v.memory.ball)
          action.height = v.memory.ball->position[2];
      }
      aim_at[2] = action.target[2];
      action.target = aim_at;
      command.direction = command.torso =
          bearing(sub(action.target, body.position));
    }
  }
  if (action.contest == Action::Leave || !v.memory.ball || now > meeting)
    return;
  auto &m =
      read && read->latest && read->latest->captured == v.memory.ball->captured
          ? *read->latest
          : *v.memory.ball;
  if (action.meaning == Meaning::Pass) {
    if (m.captured <= v.clocks.now - (now - hands_since))
      return;
    sighted = true;
  }
  if (m.captured == last_sample)
    return;
  last_sample = m.captured;
  auto timing = l.c.clocks(v.self.ratings);
  if (!timing.may_revise(now, meeting))
    return;
  auto &b = v.self.body;
  double lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
  State s{m.position, m.velocity, m.spin};
  s.p[2] = std::max(s.p[2], l.flight.material.diameter / 2);
  double dt = secs(meeting - now);
  auto at = l.table.advance(s, lag + dt);
  // Correct the time along the observed trajectory within the action's
  // sampling interval. Do not retime takeoff or change technique.
  auto dv = sub(at.v, b.velocity);
  auto centre = add(b.position, scale(b.velocity, dt));
  centre[2] += b.parts[size_t(Part::LArm)].from[2];
  if (dot(dv, dv) > 0) {
    // Approach the incoming side of the reachable path. Aiming
    // at the closest point to the chest can put the palms behind
    // a torso hit. Intersect the actual shoulder envelopes first.
    double shift = dot(sub(centre, at.p), dv) / dot(dv, dv);
    auto side = direction(b.torso.angle + std::numbers::pi / 2, 0);
    double enter = -std::numeric_limits<double>::infinity(), leave = -enter;
    for (auto part : {Part::LArm, Part::RArm}) {
      if (action.hands == Hold::One && (part == Part::LArm) != attempt(b).left)
        continue;
      auto origin = b.parts[size_t(part)].from;
      auto offset = sub(add(centre, scale(side, origin[1])), at.p);
      double radius =
          (b.standing_reach - origin[2]) * (1 - l.p["hand_fraction"] / 2);
      double mid = dot(offset, dv) / dot(dv, dv);
      auto miss = sub(offset, scale(dv, mid));
      double d = square(radius) - dot(miss, miss);
      if (d < 0) {
        enter = std::numeric_limits<double>::infinity();
        break;
      }
      double half = std::sqrt(d / dot(dv, dv));
      enter = std::max(enter, mid - half);
      leave = std::min(leave, mid + half);
    }
    if (enter <= leave)
      shift = enter;
    shift = std::clamp(shift, -secs(timing.sense), secs(timing.sense));
    double when = std::max(dt + shift, secs(timing.latest_lead));
    at = l.table.advance(s, lag + when);
  }
  aim = at.p;
  if (launch < 0 || (now <= launch && timing.may_revise(now, launch))) {
    action.target = aim;
    if (action.jump && launch >= now) {
      double rise = std::max(0., aim[2] - b.standing_reach);
      double peak = l.p["leap"] * skill(v.self.ratings, Rating::Jump);
      double air = std::sqrt(2 * peak / l.flight.gravity) -
                   std::sqrt(2 * std::max(0., peak - rise) / l.flight.gravity);
      launch = std::max(now, meeting - Tick(std::llround(air * second)));
    }
  }
}
void Motor::place(Body &b, Tick now, const League &l) {
  bool engaged = action.contest != Action::Leave && now >= hands_since;
  if (arms_set) {
    palms.active = false;
    return;
  }
  // Aim in shoulder space, allowing for progress during the next slew.
  auto target = aim;
  if (engaged && now < meeting && !b.diving) {
    auto shift = scale(horizontal(b.velocity), secs(meeting - now));
    if (dot(shift, sub(aim, b.position)) > 0)
      target = sub(target, shift);
  }
  Handling{l.p}.place(b, palms, target, engaged, l.law.dt, l.c.palm_speed);
}
Attempt Motor::attempt(const Body &b) const {
  return {action.contest,
          action.hands,
          hands_since,
          sighted,
          b.right_pinned ||
              (!b.left_pinned &&
               dot(sub(aim, b.position),
                   direction(b.torso.angle + std::numbers::pi / 2, 0)) < 0),
          aim,
          norm(sub(aim, b.position)) ? unit(sub(aim, b.position))
                                     : direction(b.torso.angle, 0),
          {},
          true};
}
void motor_bow(Bow &b, const League &l, const Athlete &a, const Option &o,
               Tick now) {
  if (o.family == Family::Draw) {
    b.drawing = true;
    b.ready = now + bow_time(l, a, "bow_draw_s", Rating::Strength);
    b.limit = b.ready + bow_time(l, a, "bow_limit_s", Rating::Strength, -1);
  }
  if (o.family == Family::Draw || o.family == Family::Aim) {
    if (b.target != o.partner || o.family == Family::Draw)
      b.aimed = std::max(now, b.ready) +
                bow_time(l, a, "bow_aim_s", Rating::BowAccuracy);
    b.target = o.partner;
  }
  if (o.family == Family::Abort || o.family == Family::ShootArrow)
    b = {};
}
} // namespace cx::decision
