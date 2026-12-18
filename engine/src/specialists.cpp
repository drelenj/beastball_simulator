#include "cx/core.hpp"
#include "menu.hpp"
namespace cx::decision {
void Search::contest() {
  auto &m = *v.memory.ball;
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
  for (int i = 0; i <= steps; ++i) {
    double dt = i ? i * secs(timing_self.sense)
                  : std::clamp(closest, 0., window + apex);
    if (i == 1)
      state = {ball, m.velocity, m.spin};
    state = l.table.advance(state, i ? secs(timing_self.sense) : dt);
    Vec x = state.p;
    if (!legal(x, false))
      continue;
    double sd = quadrature(
        l.c.two_window,
        std::sqrt(m.variance[0] + m.variance[1] +
                  dt * dt * (m.velocity_variance[0] + m.velocity_variance[1])));
    double range = distance(here, x), top = a.body.standing_reach;
    double span = top - a.body.height * l.c.shoulder;
    double reach = travel(own, sub(x, here), dt) + span;
    bool dive_low = x[2] < top - 2 * span;
    bool jump = x[2] > top && a.body.jump == Jump::Grounded && !self.leg_pin;
    double lift = jump
                      ? limits.gravity * square(apex) / 2 -
                            limits.gravity * square(std::max(0., apex - dt)) / 2
                      : 0;
    double plunge =
        std::sqrt(2 *
                  std::max(0., a.body.com_height -
                                   a.body.parts[size_t(Part::Torso)].radius) /
                  limits.gravity);
    if (dive_low)
      reach = travel(own, sub(x, here), std::max(0., dt - plunge)) + span +
              std::min(dt, plunge) * limits.dive_share * limits.gravity * apex;
    double arrive =
        probability(reach - range, sd) * probability(top + lift - x[2], sd);
    if (dive_low)
      arrive *= fraction(dt / plunge);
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
    if (defend && distance(home, x) <= l.pitch.zone_radius &&
        dot(forward, m.velocity) < 0)
      lost -= l.c.middle_points *
              probability(l.pitch.goal_radius - std::abs(x[1] - home[1]), sd);
    leave = std::min(leave, lost * beaten + base * (1 - beaten));
    for (auto act : {Action::Catch, Action::Swat}) {
      auto &o = option(low ? Family::Loose : Family::Meet, x);
      o.contest = act;
      o.variant = i * 2 + int(act == Action::Swat);
      o.flight = dt;
      o.height = x[2];
      o.jump = jump;
      o.dive = dive_low;
      o.takeoff = std::max(0., dt - (jump ? apex : plunge));
      o.hands = act == Action::Swat || a.body.left_pinned || a.body.right_pinned
                    ? Hold::One
                    : Hold::Two;
      double speed = norm(sub(state.v, own.velocity));
      double cap = two;
      if (dt < l.c.set_s)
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
      o.score.add(Result::Miss, 1 - win, lost);
    }
  }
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
  command.jump = false;
  if (action.family == Family::Finish && now >= engage) {
    u.intent.takedown = true;
    u.intent.act = action.hand;
    if (action.drag && distance(b.position, action.target) <= b.arm_span / 2)
      command.drive = -1;
  }
  // The local arm chain is straight at rest. Rotate it to the selected
  // wrap or strike height, keeping both segment lengths invariant.
  bool extend = action.family == Family::Finish && now >= engage;
  if (extend || arms_set)
    for (bool right : {false, true}) {
      auto &arm = b.parts[size_t(right ? Part::RArm : Part::LArm)];
      auto &hand = b.parts[size_t(right ? Part::RHand : Part::LHand)];
      double length = b.standing_reach - arm.from[2];
      if (length <= 0)
        continue;
      double dz = action.family == Family::Finish && now >= engage
                      ? std::clamp(action.height - arm.from[2], -length, length)
                      : length;
      Vec offset{std::sqrt(std::max(0., length * length - dz * dz)), 0, dz};
      arm.to = hand.from =
          add(arm.from, scale(offset, 1 - league.p["hand_fraction"]));
      hand.to = add(arm.from, offset);
    }
  arms_set = extend;
  if (launch >= 0 && now >= launch && b.jump == Jump::Grounded && !b.diving &&
      !b.prone) {
    launch = -1;
    if (action.jump)
      command.jump = true;
    else if (action.dive)
      dive(b, limits, action.heading,
           limits.dive_share * std::sqrt(2 * limits.gravity * limits.leap));
  }
}
Attempt Motor::attempt(const Body &b) const {
  return {action.contest,
          action.hands,
          hands_since,
          true,
          b.right_pinned,
          action.target,
          axis(sub(action.target, b.position)),
          {}};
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
