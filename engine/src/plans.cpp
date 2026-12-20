#include "menu.hpp"
namespace cx::decision {
namespace {
bool inside(const League &l, Vec p) {
  return p[0] >= 0 && p[0] <= l.pitch.length && p[1] >= 0 &&
         p[1] <= l.pitch.width;
}
bool clear_path(const AthleteView &v, const League &l, Vec from, Vec to,
                double seconds) {
  auto d = horizontal(sub(to, from));
  for (auto &[id, t] : v.memory.tracks) {
    if (t.team == v.team)
      continue;
    auto dx = horizontal(sub(t.position, from));
    auto closing = sub(d, scale(horizontal(t.velocity), seconds));
    double dd = dot(closing, closing);
    double r = dd ? fraction(dot(dx, closing) / dd) : 0;
    // Do the profile lookup only if the projected body can reach
    // this lane. Most tracks miss horizontally, independent of height.
    if (norm(sub(dx, scale(closing, r))) > l.c.limb_radius * l.c.avg_height)
      continue;
    auto at = add(from, scale(sub(to, from), r));
    auto k = v.others.find(id);
    auto h = k != v.others.end() ? k->second.build[1] : l.c.avg_reach;
    if (at[2] <= h)
      return false;
  }
  return true;
}
// Re-solve the chosen aperture from the current release arm, not the
// ball centre that was predicted at the earlier decision.
bool redirect(const AthleteView &v, const League &l, Option &o) {
  Athlete self;
  self.body = v.self.body;
  self.ratings = v.self.ratings;
  self.body.pose = Pose::Exposed;
  auto &b = self.body;
  auto &q = o.request;
  if (b.diving || b.prone || (b.left_pinned && b.right_pinned))
    return false;
  q.left = b.right_pinned;
  Throwing motor{l.p};
  q.style = Style::Over;
  q.speed = motor.cap(self, q.style);
  if (!q.speed)
    return false;
  q.azimuth = bearing(sub(o.target, b.position));
  q.elevation = 0;
  double dt = distance(b.position, o.target) / q.speed;
  for (int j = 0; j <= int(l.c.correction_steps); j++) {
    auto flight = motor.launch(self, q);
    auto delta = sub(o.target, flight.point);
    if (!dt || delta[0] * flight.world[0] <= 0)
      return false;
    dt = delta[0] / flight.world[0];
    auto finish = l.table.advance(flight.ball(), dt);
    auto miss = sub(o.target, finish.p);
    if (norm(miss) <= l.flight.material.diameter / 2) {
      o.flight = dt;
      return clear_path(v, l, flight.point, o.target, dt);
    }
    auto want = add(flight.relative, scale(miss, 1 / dt));
    q.azimuth = bearing(want);
    q.elevation = bearing({norm(horizontal(want)), want[2], 0});
    if (q.elevation > l.c.up_deg * deg || q.elevation < -l.c.down_deg * deg)
      return false;
  }
  return false;
}
} // namespace
void Policy::chain(const AthleteView &v, const Facts &f, Menu &m, Tick dt) {
  if (f.control || f.role == "Archer" || v.team != v.clocks.offence)
    return;
  const auto &c = league.c;
  double speed = c.top * skill(v.self.ratings, Rating::Speed);
  double arm =
      league.p["throw_max"] * skill(v.self.ratings, Rating::ThrowPower);
  Vec goal{f.attack > 0 ? league.pitch.length : 0, league.pitch.width / 2,
           league.pitch.goal_radius / 2};
  auto quality_error = [&](Noise::Error &e, Rating r) {
    return noise.perturb(league, e, v.clocks.now, dt, skill(v.self.ratings, r),
                         chain_rng);
  };
  for (auto &o : m.actions) {
    double catch_p = o.score.mass[size_t(Result::Catch)];
    if (o.contest != Action::Catch || !catch_p || o.dive ||
        !inside(league, o.target))
      continue;
    auto origin = o.target;
    auto run = origin;
    run[0] = std::clamp(run[0] + f.attack * speed * secs(dt), 0.,
                        league.pitch.length);
    double left = secs(v.clocks.drive) - o.flight;
    double base = league.at(origin, f.attack, v.public_state.tackles, left);
    double carry =
        league.at(run, f.attack, v.public_state.tackles, left - secs(dt));
    auto delta = distance(origin, goal);
    if (!clear_path(v, league, origin, run, secs(dt)))
      carry = league.at(origin, f.attack, v.public_state.tackles + 1,
                        left - secs(dt), Phase::Scrim);
    o.then = {Family::Carry, run, carry,
              quality_error(carry_error, Rating::Playmaking)};
    if (f.role != "Keeper" && arm > 0 && delta > 0 && left > c.over_s &&
        square(arm) >= delta * league.flight.gravity) {
      // Conditional shot proxy. The real motor solves the selected lane
      // on possession, including any change of body velocity.
      double duration = delta / arm;
      double spread =
          delta * deg *
          (c.aim_deg +
           c.accuracy_deg * (1 - skill(v.self.ratings, Rating::ThrowAccuracy)));
      double chance = probability(league.pitch.goal_radius / 2, spread);
      if (!clear_path(v, league, origin, goal, duration))
        chance = 0;
      double points = delta < c.carry_radius  ? c.carry_points
                      : delta < c.middle_band ? c.close_points
                      : delta < c.deep_band   ? c.middle_points
                                              : c.deep_points;
      double shot = chance * points +
                    (1 - chance) * league.at(goal, f.attack, 0, c.drive_s,
                                             Phase::Snap40, Side::Other);
      double err = quality_error(shot_error, Rating::Finishing);
      if (shot + err > carry + o.then.error)
        o.then = {Family::Shot, goal, shot, err};
    }
    o.score.value += catch_p * (o.then.value - base);
  }
}
std::optional<Option> Policy::complete(const AthleteView &v, const Option &o) {
  auto &next = o.then;
  auto reject = [&](std::string_view reason) -> std::optional<Option> {
    remember({o.partner, o.arc, reason, v.clocks.now});
    clock.wake(v.clocks.now, league.c.clocks(v.self.ratings));
    plan.reset();
    return {};
  };
  if (next.family == Family::Count)
    return reject("no follow-up");
  Option act;
  act.family = next.family;
  act.target = next.target;
  act.heading = bearing(sub(act.target, v.self.body.position));
  act.score.value = next.value;
  act.perceived = next.value + next.error;
  if (v.clocks.drive <= 0 || !inside(league, next.target))
    return reject("expired or outside");
  if (next.family == Family::Shot) {
    if (!redirect(v, league, act))
      return reject("aperture unavailable");
    act.pose = Pose::Loaded;
    act.owner = Rating::Finishing;
  } else {
    if (!clear_path(v, league, v.self.body.position, next.target,
                    secs(league.c.clocks(v.self.ratings).cadence)))
      return reject("carry lane closed");
    act.pose = Pose::Tucked;
    act.effort = 1;
    act.owner = Rating::Playmaking;
  }
  plan = act;
  return act;
}
void Policy::interrupt() {
  if (!suspended && plan &&
      (plan->family == Family::Carry || plan->family == Family::Run))
    suspended = plan;
}
std::optional<Option> Policy::resume(const AthleteView &v, bool control,
                                     double alternative) {
  if (!suspended)
    return {};
  auto route = *suspended;
  suspended.reset();
  auto dt = secs(league.c.clocks(v.self.ratings).cadence);
  auto direction = sub(route.target, v.self.body.position);
  double heading = bearing(direction);
  double time = norm(horizontal(v.self.body.velocity)) *
                std::abs(sine(heading - v.self.body.travel.angle));
  double lost = league.baseline * time /
                std::max(std::numeric_limits<double>::epsilon(),
                         league.c.drive_s * league.p["lateral"] *
                             skill(v.self.ratings, Rating::Agility));
  auto current = league.at(route.target, identity.attack,
                           v.public_state.tackles, secs(v.clocks.drive) - dt);
  if ((route.family == Family::Carry) != control ||
      !inside(league, route.target) || v.clocks.drive <= 0 ||
      !clear_path(v, league, v.self.body.position, route.target, dt) ||
      switches(current, alternative, lost, league.p,
               skill(v.self.ratings, route.owner))) {
    remember({route.partner, route.arc, "invalid or superseded suspended route",
              v.clocks.now});
    clock.wake(v.clocks.now, league.c.clocks(v.self.ratings));
    return {};
  }
  route.heading = heading;
  route.score.value = current;
  route.perceived = current;
  plan = route;
  return route;
}
} // namespace cx::decision
