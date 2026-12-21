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
  // A player who lets an announced pass go cannot count possession
  // from an uncontested catch. The same loose continuation applies
  // to leaving, missing and continuing the support job.
  auto warning = incoming(v, a.id);
  double leave = warning
                     ? ep(warning->point, secs(warning->meet - v.clocks.now), 0,
                          Side::Loose)
                     : base;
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
        // Same ball, contact time and action. An extra reach margin
        // cannot make a costlier launch necessary for this meeting.
        if (best.margin >= 0 && form.recovery > best.recovery)
          continue;
        bool jump = form.skill == Skill::Jump,
             dive_low = form.skill == Skill::Dive;
        double arrive = probability(form.margin, sd);
        auto &o = menu.actions.emplace_back();
        o.family = low ? Family::Loose : Family::Meet;
        o.target = x;
        o.heading = facing;
        o.effort = effort;
        o.contest = act;
        o.arrival_velocity = sub(state.v, own.velocity);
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
  // Draw without committing a target. Only the live branch can release.
  if (v.clocks.phase == prism::Phase::Scrimmage && v.clocks.offence != v.team &&
      budget.arrows) {
    if (!b.drawing || now < b.limit) {
      auto saved =
          b.drawing
              ? std::min(secs(b.limit - now),
                         secs(bow_time(l, a, "bow_draw_s", Rating::Strength)))
              : secs(bow_time(l, a, "bow_draw_s", Rating::Strength));
      option(b.drawing ? Family::HoldDraw : Family::Draw, here)
          .score.add(Result::Progress, 1, l.baseline * saved / l.c.drive_s);
    }
    return;
  }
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
      double wait =
          b.drawing && b.target == d.id
              ? secs(std::max<Tick>(0, std::max(b.ready, b.aimed) - now))
          : release    ? 0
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
  return fly_arrow(l, a, b, o, ref.now, rng);
}
Arrow fly_arrow(const League &l, const Athlete &a, const Bow &b,
                const Option &o, Tick now, Cycle &rng) {
  Vec aim = o.target;
  auto ray = axis(sub(aim, a.body.position));
  auto &r = rng.stream("decision.bow", a.id);
  double range = norm(sub(aim, a.body.position)),
         sd = bow_error(l, a, b, now, range);
  aim = add(aim, scale(Vec{-ray[1], ray[0], 0}, sd * normal(r)));
  aim[2] += sd * normal(r);
  return Arrow{a.id,
               a.team,
               o.partner,
               aim,
               now + Tick(std::llround(second * range / l.r["arrow_speed"])),
               a.team == "A" ? 0 : 1,
               a.body.position,
               o.target,
               now,
               o.hit};
}
Strike sweep_arrow(const League &l, const Arrow &a, Tick now,
                   std::span<const contact::Player> people) {
  if (now <= a.released)
    return {};
  auto speed = l.r["arrow_speed"];
  auto velocity = scale(unit(sub(a.aim, a.origin)), speed);
  auto end = add(a.origin, scale(velocity, secs(now - a.released)));
  auto step = std::min(l.law.dt, secs(now - a.released));
  auto first = step;
  Id hit;
  // Clip the relative-motion chord first to body height, then to
  // the horizontal disk. Stable roster order breaks exact ties.
  for (auto &p : people) {
    if (p.a.role == "Archer")
      continue;
    auto &b = p.a.body;
    auto d = sub(end, b.position), v = sub(velocity, b.velocity);
    double radius = b.height * l.p["shoulder_width"] / 2;
    if (std::abs(d[0]) > radius + step * std::abs(v[0]) ||
        std::abs(d[1]) > radius + step * std::abs(v[1]))
      continue;
    double lo = -step, hi = 0;
    if (v[2]) {
      double x = -d[2] / v[2], y = (b.height - d[2]) / v[2];
      lo = std::max(lo, std::min(x, y));
      hi = std::min(hi, std::max(x, y));
    } else if (d[2] < 0 || d[2] > b.height)
      continue;
    if (hi < lo)
      continue;
    auto flat = horizontal(v);
    double A = dot(flat, flat), B = dot(flat, d),
           C = dot(horizontal(d), d) - radius * radius;
    if (A) {
      auto disc = B * B - A * C;
      if (disc < 0)
        continue;
      double root = std::sqrt(disc);
      lo = std::max(lo, (-B - root) / A);
      hi = std::min(hi, (-B + root) / A);
    } else if (C > 0)
      continue;
    if (lo <= hi && lo < first) {
      first = lo;
      hit = p.a.id;
    }
  }
  if (!hit.empty())
    return {add(end, scale(velocity, first)), hit, true, first};
  if (end[2] <= 0)
    return {end, "ground", true};
  if (end[1] < 0 || end[1] > l.pitch.width ||
      (velocity[0] > 0 ? end[0] > l.pitch.length : end[0] < 0))
    return {end, "out", true};
  return {};
}
bool land_arrow(const League &l, const Arrow &arrow,
                const prism::Officials &ref, PublicState &pub, Athlete &victim,
                const Id &holder, Tick now) {
  if (ref.now < arrow.arrival || victim.id != arrow.target)
    return false;
  if (distance(arrow.aim, victim.body.position) >
      victim.body.height * l.p["shoulder_width"] / 2)
    return false;
  return register_strike(l, arrow, {arrow.aim, victim.id, true}, ref, pub,
                         victim, holder, now);
}
bool register_strike(const League &l, const Arrow &arrow, const Strike &hit,
                     const prism::Officials &ref, PublicState &pub,
                     Athlete &victim, const Id &holder, Tick now) {
  if (!hit.done || hit.first != arrow.target || hit.first != victim.id)
    return false;
  auto &budget = pub.budget[arrow.side];
  auto &b = victim.body;
  if (ref.phase != prism::Phase::Live) {
    ++budget.arrows;
    return false;
  }
  auto *s = status_of(pub, victim.id);
  int cost = int(l.r[victim.id == holder ? "cost_carrier" : "cost_offball"]);
  auto position = add(b.position, scale(b.velocity, hit.substep));
  auto dz = (hit.point[2] - position[2]) * l.p["panel_divisor"] / b.height;
  if (!s || !eligible_arrow(l.pitch, *s, ref.offence, position) ||
      now < b.immune_until || budget.points < cost ||
      dz < l.r["strike_low_pct"] || dz > l.r["strike_high_pct"])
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
  contact::lower(league.law, u,
                 action.family == Family::Finish &&
                     action.hand == contact::Act::Wrap && action.height > 0 &&
                     action.height <= b.height * league.c.hip && !action.dive);
  if (load_due >= 0 && now >= load_due) {
    if (b.pose != Pose::Empty && !b.left_pinned && !b.right_pinned)
      b.pose = Pose::Loaded;
    load_due = -1;
  }
  brake_capacity = limits.brake;
  command.jump = false;
  command.holding_set =
      action.contest != Action::Leave &&
      elapsed_set(now) >= std::llround(league.c.set_s * second);
  if (action.family == Family::Guard || action.contest != Action::Leave ||
      (action.family == Family::Run && action.meaning == Meaning::Pass)) {
    // Close the loop on a point command. A held acceleration would
    // drive straight through the target between successive decisions.
    auto dx = horizontal(sub(action.target, b.position));
    if (action.contest == Action::Catch && action.family == Family::Meet &&
        !action.dive) {
      // The foot target is behind the palms, not directly below them.
      auto arm = b.parts[size_t(Part::LArm)].from;
      double r = (b.standing_reach - arm[2]) * (1 - league.c.hand_share / 2);
      double depth = std::sqrt(
          std::max(0., square(r) - square(arm[1]) -
                           square(action.target[2] - b.position[2] - arm[2])));
      auto inbound = horizontal(incoming_path);
      if (norm(inbound) > 0) {
        // Keep lateral alignment without stepping through the hands.
        auto closing = axis(inbound);
        auto behind = dot(dx, closing);
        dx = add(dx, scale(closing, depth / 2));
        if (behind < 0 && behind >= -depth)
          dx = sub(dx, scale(closing, dot(dx, closing)));
      } else if (norm(dx) <= depth)
        dx = {};
    }
    double remaining = norm(dx);
    double speed = norm(horizontal(b.velocity));
    command.direction = remaining ? bearing(dx) : b.travel.angle;
    command.torso = command.direction;
    if (action.contest == Action::Catch) {
      if (norm(horizontal(incoming_path)) > 0)
        command.torso = bearing(scale(incoming_path, -1));
      else if (action.meaning == Meaning::Pass)
        command.torso = command.gaze;
    }
    // When leaving a route for a warned pass, the old heading can
    // be opposite the new one. A brake to zero alone cannot rotate
    // the hips before acceleration resumes. Turn through the brake.
    if (action.meaning == Meaning::Pass && !sighted && remaining)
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
  // End the strike through the ordinary palm actuator. Restoring
  // straight overhead arms in one tick swept them through nearby heads.
  const bool strike_now = (action.family == Family::Finish && now >= engage) ||
                          action.family == Family::Block ||
                          action.family == Family::Shed;
  arms_set = false;
  if (strike_now && strike_clear && !b.prone && !b.diving) {
    auto target = action.target;
    target[2] =
        action.family == Family::Block ? action.target[2] : action.height;
    auto ahead = direction(b.torso.angle, 0);
    auto across = Vec{-ahead[1], ahead[0], 0};
    auto delta = horizontal(sub(target, b.position));
    auto shoulder = b.parts[size_t(Part::LArm)].from;
    auto arm = b.standing_reach - shoulder[2];
    // Do not reach around a player behind us or lead with extended
    // arms on the entire approach. Begin the set one slew before reach.
    auto closing = std::max(0., dot(axis(delta), b.velocity));
    if (dot(ahead, delta) >= 0 &&
        norm(delta) <= arm + std::abs(shoulder[1]) +
                           b.parts[size_t(Part::Torso)].radius +
                           closing * arm / league.c.palm_speed) {
      auto active = palms;
      Vec offset = add(scale(ahead, strike[0]), scale(across, strike[1]));
      offset[2] = strike[2];
      active.error = {offset, offset};
      Handling{league.p}.place(b, active, target, true, league.law.dt,
                               league.c.palm_speed);
      arms_set = true;
    }
  }
  // At launch the perceived meeting can differ from the decision.
  // Do not discard a cheaper reach after a successful servo update.
  if (launch >= 0 && now >= launch && action.dive && meeting > now) {
    Racer runner{b.position,   b.velocity,  limits.top, limits.drive,
                 limits.brake, limits.side, 0};
    auto plan = reach_plan(u.a, league, limits, runner, action.target,
                           secs(meeting - now), u.d.leg_pin);
    if (plan.margin >= 0 &&
        (plan.skill == Skill::Run || plan.skill == Skill::Lunge)) {
      action.dive = false;
      action.lunge = plan.skill == Skill::Lunge;
      launch = action.lunge ? now + std::llround(plan.takeoff * second) : -1;
    }
  }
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
    auto lag = secs(std::max<Tick>(0, v.clocks.now - track.updated));
    auto current = add(track.position, scale(track.velocity, lag));
    command.gaze = bearing(sub(current, body.position));
  }
  for (auto &[id, track] : v.memory.tracks) {
    if (id == attention) {
      auto lag = secs(std::max<Tick>(0, v.clocks.now - track.updated));
      auto current = add(track.position, scale(track.velocity, lag));
      command.gaze = bearing(sub(current, body.position));
    }
    if (id != action.partner || track.captured <= last_body)
      continue;
    last_body = track.captured;
    // During wind-up preserve the solved, signalled palm point.
    // A fresh body-centre extrapolation would erase the route and depth.
    if (action.family == Family::Pass)
      continue;
    bool strike_action = action.family == Family::Finish ||
                         action.family == Family::Block ||
                         action.family == Family::Shed;
    if (strike_action || action.family == Family::Chase ||
        action.family == Family::Mark || action.family == Family::Commit ||
        action.family == Family::Draw || action.family == Family::Aim) {
      if (action.family == Family::Finish && now < engage &&
          !limits.may_revise(now, engage))
        continue;
      auto lead = secs(limits.sense);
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
  // A catch or swat has the same forearm as a block. Foot steering
  // cannot retract it. Anticipate a standing head inside the sweep
  // through one arm slew, using only a delivered build and track.
  guard_reach = false;
  if (l.avoidance && action.contest != Action::Leave && !body.diving &&
      body.jump == Jump::Grounded) {
    auto arm = body.parts[size_t(Part::LArm)].from;
    auto length = body.standing_reach - arm[2];
    auto horizon = length / l.c.palm_speed;
    auto path = horizontal(sub(aim, body.position));
    path = scale(axis(path), std::min(length, norm(path)));
    for (auto &[id, m] : v.memory.tracks) {
      if (m.low_profile)
        continue;
      auto build = v.others.find(id);
      auto height = build != v.others.end() && build->second.build[0] > 0
                        ? build->second.build[0]
                        : l.c.avg_height;
      auto lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
      auto delta = horizontal(
          add(sub(m.position, body.position), scale(m.velocity, lag)));
      auto relative = horizontal(sub(m.velocity, body.velocity));
      auto head = m.position[2] + height * l.c.shoulder;
      double uncertainty = std::sqrt(m.variance[0] + m.variance[1]);
      double width =
          std::abs(arm[1]) + (height + body.height) * l.c.limb_radius;
      if (norm(delta) > length + 2 * width + norm(relative) * horizon)
        continue;
      auto closing = sub(path, scale(relative, horizon));
      auto t = dot(closing, closing)
                   ? fraction(dot(delta, closing) / dot(closing, closing))
                   : 0;
      double high = std::max(body.position[2] + arm[2], aim[2]);
      if (high >= head - width && norm(sub(delta, scale(closing, t))) <=
                                      width + std::min(width, uncertainty)) {
        guard_reach = true;
        break;
      }
    }
  }
  // Hold the hands low through a screened approach. This test only
  // consumes delivered tracks, including the opponent's posture.
  strike_clear = true;
  if (action.family == Family::Block || action.family == Family::Shed ||
      action.family == Family::Finish) {
    auto path = horizontal(sub(action.target, body.position));
    for (auto &[id, m] : v.memory.tracks) {
      if (id == action.partner) {
        if (m.low_profile)
          strike_clear = false;
        continue;
      }
      auto offset = horizontal(sub(m.position, body.position));
      auto t =
          dot(path, path) ? fraction(dot(path, offset) / dot(path, path)) : 0.;
      auto inside = norm(sub(offset, scale(path, t)));
      if (inside <= (body.height + l.c.avg_height) *
                        (l.c.limb_radius + l.p["shoulder_width"] / 2))
        strike_clear = false;
    }
  }
  // The normal steering loop cannot change the direction of a
  // planted step or dive. Recheck the swept envelope at the last
  // reversible instant. A blocked approach continues on foot.
  if (l.avoidance && (action.lunge || action.dive) && launch >= 0 &&
      launch <= now) {
    auto path = horizontal(sub(aim, body.position));
    auto duration = action.dive
                        ? std::sqrt(2 *
                                    (body.com_height -
                                     body.parts[size_t(Part::Torso)].radius) /
                                    l.law.g)
                        : l.law.step_time;
    auto reach = action.dive ? body.standing_reach - body.com_height : 0.;
    auto length = norm(path);
    auto swept =
        scale(axis(path), action.dive ? std::max(length, reach) : length);
    auto blocked = [&](const prism::Motion &m, double height) {
      auto velocity = horizontal(m.velocity);
      auto origin = add(
          horizontal(sub(m.position, body.position)),
          scale(velocity, secs(std::max<Tick>(0, v.clocks.now - m.updated))));
      auto relative = sub(swept, scale(velocity, duration));
      auto t = dot(relative, relative)
                   ? fraction(dot(origin, relative) / dot(relative, relative))
                   : 0;
      // Sweep through the landing, allowing for track uncertainty
      // and the far end of an outstretched body. Radar has no pose.
      double lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
      double radius = (height + body.height) *
                      (l.p["shoulder_width"] / 2 + l.c.limb_radius);
      double var = 0;
      for (int i = 0; i < 2; ++i)
        var +=
            m.variance[i] + square(lag + duration * t) * m.velocity_variance[i];
      radius += std::min(height, std::sqrt(var));
      if (m.low_profile || m.team.empty())
        radius += height * std::max(body.com_height / body.height,
                                    1 - body.com_height / body.height);
      return norm(sub(origin, scale(relative, t))) <= radius;
    };
    for (auto &[id, m] : v.memory.tracks) {
      auto k = v.others.find(id);
      if (blocked(m, k != v.others.end() && k->second.build[0] > 0
                         ? k->second.build[0]
                         : l.c.avg_height))
        launch = -1;
    }
    for (auto &r : v.memory.radar)
      if (blocked(r, l.c.avg_height))
        launch = -1;
  }
  if (action.contest == Action::Leave || !v.memory.ball)
    return;
  auto &m =
      read && read->latest && read->latest->captured == v.memory.ball->captured
          ? *read->latest
          : *v.memory.ball;
  if (action.meaning == Meaning::Pass) {
    if (m.captured <= v.clocks.now - (now - hands_since))
      return;
    // A warning predicts arrival, not release. A newly observed ball
    // still near the sender must not drag the receiver off his route.
    if (!sighted && now < meeting) {
      auto eta = secs(meeting - now);
      // Optical height noise can put the estimated centre under the turf.
      // The warning check must use the same admissible state as interception.
      auto position = m.position;
      position[2] = std::max(position[2], l.flight.material.diameter / 2);
      auto projected = l.table.advance({position, m.velocity, m.spin}, eta);
      if (norm(sub(projected.p, aim)) > norm(sub(m.position, aim)) &&
          dot(sub(aim, m.position), m.velocity) <= 0)
        return;
    }
    // A visible, still carried ball is not a flight. Preserve the
    // announced point while the thrower loads.
    for (auto &[id, t] : v.memory.tracks)
      if (id == action.partner &&
          norm(sub(m.velocity, t.velocity)) * secs(limits.sense) <=
              std::sqrt(m.variance[0] + m.variance[1] + t.variance[0] +
                        t.variance[1]) &&
          distance(t.position, m.position) < body.arm_span / 2)
        return;
    sighted = true;
  }
  if (m.captured == last_sample)
    return;
  last_sample = m.captured;
  auto timing = l.c.clocks(v.self.ratings);
  // Once an interception has passed, its reflex deadline cannot
  // freeze the arms until the next policy tick. Track a later contact
  // on the same ball. A fresh command still needs the full lead.
  if (now <= meeting && !timing.may_revise(now, meeting))
    return;
  auto &b = v.self.body;
  double lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
  State s{m.position, m.velocity, m.spin};
  s.p[2] = std::max(s.p[2], l.flight.material.diameter / 2);
  double dt = now > meeting ? secs(timing.cadence) : secs(meeting - now);
  auto at = l.table.advance(s, lag + dt);
  // The policy may have chosen a rebound while a direct interception
  // is already within reach. First look for a meeting on the inbound
  // leg. Work in the shoulder frame, with the previous palm offsets.
  // Solve only inside the remaining action and reflex horizons.
  auto side = direction(b.torso.angle + std::numbers::pi / 2, 0);
  double floor = secs(timing.latest_lead);
  auto begin = l.table.advance(s, lag);
  auto first = begin;
  auto shoulder = b.parts[size_t(Part::LArm)].from;
  auto centre = b.position;
  centre[2] += shoulder[2];
  auto k = Limits(v.self.ratings, l.p);
  Racer feet{b.position, b.velocity, k.top, k.drive, k.brake, k.side, 0};
  auto error = [&](double t, State x) {
    auto joint = add(centre, scale(horizontal(b.velocity), t));
    // The runner can still steer before interception. Budget only
    // progress beyond coasting on this bearing, inside the part-1
    // acceleration and turning envelope. Never move the actual joint.
    // Do not count a free acceleration when the feet are already
    // braking for the receiving spot. The hand solver uses that same stop.
    if (command.drive < 0 && k.brake > 0) {
      auto speed = norm(horizontal(b.velocity));
      if (speed > 0) {
        auto dt_stop = std::min(t, speed / k.brake);
        joint =
            add(centre, scale(horizontal(b.velocity),
                              dt_stop * (1 - k.brake * dt_stop / (2 * speed))));
      }
    } else if (action.effort > 0 && planted < 0 && !action.jump) {
      Vec path = horizontal(sub(x.p, joint));
      double free = travel(feet, path, t, action.effort) -
                    dot(axis(path), b.velocity) * t;
      if (free > 0)
        joint = add(joint, scale(axis(path), std::min(free, norm(path))));
    }
    double miss = -b.standing_reach;
    for (int i = 0; i < 2; ++i) {
      if (action.hands == Hold::One && bool(i) == attempt(b).left)
        continue;
      auto arm = b.parts[size_t(i ? Part::RArm : Part::LArm)].from;
      auto d = sub(sub(x.p, joint), scale(side, arm[1]));
      auto r = (b.standing_reach - arm[2]) * (1 - l.c.hand_share / 2);
      // The actuator presents a palm to the ball. Its centre is
      // reachable only when the trailing wrist can also get there.
      auto half = (b.standing_reach - arm[2]) * l.c.hand_share / 2;
      auto arriving = sub(b.velocity, x.v);
      auto normal = norm(arriving) ? unit(arriving) : Vec{};
      miss = std::max(miss, norm(sub(d, scale(normal, half))) - (r - half));
      if (palms.active)
        miss =
            std::max(miss, norm(sub(d, palms.offset[i])) - l.c.palm_speed * t);
    }
    return miss;
  };
  double when = dt;
  bool intercepted = false;
  if (action.contest == Action::Catch && !b.diving &&
      b.jump == Jump::Grounded) {
    // Advance in chords no longer than one frame. Find the closest
    // point on each chord then check both arms on the ballistic arc.
    double last = dt + secs(timing.sense);
    double best = std::numeric_limits<double>::infinity();
    double nearest = dt;
    for (double lower = 0; lower < last;) {
      double upper = std::min(last, lower + secs(timing.sense));
      auto next = l.table.advance(first, upper - lower);
      Vec start =
          sub(sub(first.p, centre), scale(horizontal(b.velocity), lower));
      Vec end = sub(sub(next.p, centre), scale(horizontal(b.velocity), upper));
      auto chord = sub(end, start);
      auto u = dot(chord, chord)
                   ? fraction(-dot(start, chord) / dot(chord, chord))
                   : 0;
      double mid = std::max(floor, lower + u * (upper - lower));
      auto span = norm(add(start, scale(chord, u)));
      if (span <= b.arm_span / 2 + l.c.two_window +
                      (k.top + norm(b.velocity)) * mid &&
          mid <= upper) {
        auto near = l.table.advance(s, lag + mid);
        // Do not fold the arms back through the torso chasing
        // an interception already behind the shoulder plane.
        auto inbound = axis(sub(near.v, b.velocity));
        auto relative =
            sub(sub(near.p, centre), scale(horizontal(b.velocity), mid));
        double miss = error(mid, near);
        if (dot(relative, inbound) > 0 && dot(start, inbound) > 0) {
          first = next;
          lower = upper;
          continue;
        }
        // Closest to the shoulder midpoint need not be closest to
        // BOTH palms. Resolve the limiting hand on the stepped clock
        // around a tangent instead of treating a grazing pass as lost.
        auto window =
            action.hands == Hold::One ? l.p["one_window"] : l.c.two_window;
        if (miss > 0 && miss <= window) {
          double left = std::max(lower, floor), right = upper;
          while (right - left > l.law.dt) {
            auto t = (left + right) / 2;
            auto m1 = error(t, l.table.advance(s, lag + t));
            auto next_t = std::min(t + l.law.dt, right);
            auto m2 = error(next_t, l.table.advance(s, lag + next_t));
            if (m1 < miss) {
              miss = m1;
              mid = t;
            }
            if (m2 < miss) {
              miss = m2;
              mid = next_t;
            }
            if (m2 < m1)
              left = t;
            else
              right = t;
          }
        }
        if (miss < best) {
          best = miss;
          nearest = mid;
        }
        if (miss <= 0) {
          double lo = std::max(floor, lower), hi = mid;
          while (hi - lo > l.law.dt) {
            auto t = (lo + hi) / 2;
            if (error(t, l.table.advance(s, lag + t)) <= 0)
              hi = t;
            else
              lo = t;
          }
          when = hi;
          intercepted = true;
          break;
        }
      }
      first = next;
      lower = upper;
    }
    if (!intercepted && best <= (action.hands == Hold::One ? l.p["one_window"]
                                                           : l.c.two_window)) {
      // A centre-line miss smaller than the capture window can
      // still be met by the nearest palm position on the inbound leg.
      when = nearest;
      intercepted = true;
    }
  }
  if (intercepted) {
    meeting = now + std::llround(when * second);
    // The selected catch can be made on foot before the launch.
    if (launch >= now && timing.may_revise(now, launch))
      launch = -1;
  } else {
    auto dv = sub(at.v, b.velocity);
    if (dot(dv, dv) > 0) {
      auto shift =
          dot(sub(add(centre, scale(b.velocity, dt)), at.p), dv) / dot(dv, dv);
      when = std::max(floor, dt + std::clamp(shift, -secs(timing.sense),
                                             secs(timing.sense)));
    }
  }
  at = l.table.advance(s, lag + when);
  incoming_path = sub(at.v, b.velocity);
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
  // A neutral runner does not run with both arms at full overhead
  // extension. Fold idle hands towards the hip line with the same
  // actuator. An inactive palm grants neither a set nor a touch.
  if (!engaged && action.contest == Action::Leave && b.pose == Pose::Empty &&
      !b.diving && !b.prone && b.jump == Jump::Grounded) {
    auto rest = palms;
    rest.error = {};
    auto hip = b.parts[size_t(Part::LLeg)].from;
    auto ready = add(b.position, scale(direction(b.torso.angle, 0),
                                       b.parts[size_t(Part::Torso)].radius));
    ready[2] += hip[2];
    Handling{l.p}.place(b, rest, ready, true, l.law.dt, l.c.palm_speed);
    palms.active = false;
    return;
  }
  // Aim in shoulder space, allowing for progress during the next slew.
  auto target = aim;
  if (engaged && now < meeting && !b.diving) {
    auto dt = secs(meeting - now);
    // Predict the shoulder under an already ordered brake. Linear
    // extrapolation used to pull the hands back through the torso.
    auto speed = norm(horizontal(b.velocity));
    if (command.drive < 0 && speed > 0) {
      auto brake = brake_capacity;
      if (brake > 0) {
        dt = std::min(dt, speed / brake);
        dt *= 1 - brake * dt / (2 * speed);
      }
    }
    auto shift = scale(horizontal(b.velocity), dt);
    target = sub(target, shift);
  }
  if (engaged && !sighted && action.meaning == Meaning::Pass && !b.diving &&
      !b.prone) {
    // Prepare in the incoming half of the shoulder workspace. The
    // announced point is world fixed, so it can pass behind the chest
    // as the receiver runs. A warning conveys no flight measurement.
    auto front = direction(command.gaze, 0);
    auto arm = b.parts[size_t(Part::LArm)].from;
    auto length = (b.standing_reach - arm[2]) * (1 - l.c.hand_share / 2);
    auto depth =
        std::sqrt(std::max(0., square(length) - square(arm[1]) -
                                   square(target[2] - b.position[2] - arm[2])));
    auto offset = dot(front, sub(target, b.position));
    // Once acquired, the interception solver already selected
    // the incoming leg. Re-clamping its solution to an infinite
    // chest plane would push even overhead catches off the arc.
    auto minimum = std::min(depth, b.parts[size_t(Part::Torso)].radius +
                                       l.flight.material.diameter / 2);
    target = add(target, scale(front, std::max(0., minimum - offset)));
  }
  if (engaged && sighted && action.contest == Action::Catch && !b.diving &&
      !b.prone && norm(incoming_path) > 0) {
    // Move upstream along the estimated flight until the palm is
    // ahead of both wrists. Never change the arm length or the window.
    auto front = scale(unit(incoming_path), -1);
    auto arm = b.parts[size_t(Part::LArm)].from;
    auto middle = b.position;
    middle[2] += arm[2];
    auto side = direction(b.torso.angle + std::numbers::pi / 2, 0);
    double wrist = (b.standing_reach - arm[2]) * l.c.hand_share / 2;
    // The wrist and forearm capsule must trail the ball-facing
    // surface, including the near shoulder on a crossing throw.
    auto minimum = wrist + std::abs(dot(side, front) * arm[1]) +
                   b.parts[size_t(Part::LArm)].radius;
    // Intersect the estimated ray with BOTH wrist workspaces. A
    // radial clamp of two outstretched arms can split the palms to
    // opposite sides of a perfectly reachable crossing. Adjust only
    // along the ray and preserve the transverse coordinates.
    auto delta = sub(target, middle);
    auto along = dot(front, delta);
    auto across = sub(delta, scale(front, along));
    auto length = b.standing_reach - arm[2] - 2 * wrist;
    auto upper = length + wrist;
    for (double sign : {-1., 1.}) {
      auto d = sub(across, scale(side, sign * arm[1]));
      auto offset = dot(d, front);
      double transverse = dot(d, d) - square(offset);
      upper = std::min(
          upper, wrist - offset +
                     std::sqrt(std::max(0., square(length) - transverse)));
    }
    target = add(
        middle,
        add(across, scale(front, std::max(minimum, std::min(upper, along)))));
  }
  if (guard_reach && engaged && !b.diving) {
    // Fold toward the midline without resetting the set, changing
    // the chosen action or skipping a segment/capture test.
    target = b.position;
    target[2] += b.parts[size_t(Part::LLeg)].from[2];
  }
  auto incident = norm(incoming_path) ? incoming_path : action.arrival_velocity;
  Vec facing =
      norm(incident) ? scale(unit(incident), -1) : direction(command.gaze, 0);
  Handling{l.p}.place(b, palms, target, engaged, l.law.dt, l.c.palm_speed,
                      facing);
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
