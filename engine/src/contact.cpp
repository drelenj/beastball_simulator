#include "cx/contact.hpp"
namespace cx::contact {
using namespace air;
namespace {
Tick ticks(double s) { return std::llround(s * second); }
double clamp(double x) { return std::clamp(x, 0., 1.); }
Vec horizontal(Vec v) {
  v[2] = 0;
  return v;
}
} // namespace
Law::Law(const Match &m) {
  auto &p = m.standards;
  dt = p["tick_us"] / second;
  g = p["gravity"];
  run = p["mu_run"];
  set = p["mu_set"];
  restitution = p["body_restitution"];
  step_base = p["step_base"];
  step_balance = p["step_balance"];
  step_time = p["step_s"];
  hold = p["hold_nkg"];
  drive = p["drive_nkg"];
  one = p["one_grip"];
  wrap = p["wrap_q"];
  torso = p["torso_q"];
  leg = p["leg_q"];
  arm = p["arm_q"];
  fabric = p["fabric_q"];
  base = p["tech_base"];
  skill = p["tech_rating"];
  pin = p["stride_pin"];
  push = p["k_push"];
  shed = p["k_shed"];
  security = p["secure_nkg"];
  control = p["secure_base"];
  handling = p["secure_skill"];
  punch = p["punch_s"];
  hand = p["hand_mass"];
  rip = p["rip_share"];
  juke_base = p["juke_base"];
  juke = p["juke_skill"];
  spin_base = p["spin_base"];
  spin = p["spin_skill"];
  spin_duration = p["lambda_t"] * p["spin_human_s"];
  spin_time = p["spin_time"];
  spin_gain = p["spin_gain"];
  slip = p["slip_q"];
  truck = p["truck_gain"];
  neck = p["neck_share"];
  hip = p["hip_share"];
  knee = p["knee_share"];
  elbow = p["elbow_share"];
  poses = {0,
           p["secure_exposed"],
           p["secure_tucked"],
           p["secure_braced"],
           p["secure_loaded"],
           p["secure_extended"]};
  tear = ticks(p["tear_s"]);
  credit = ticks(p["credit_s"]);
  rewind = ticks(p["rewind_s"]);
  sample = Tick(p["head_sample_ms"]) * ms;
  buffer = ticks(m.rules["buffer_s"]);
  tackles = int(m.rules["tackles"]);
}
double Law::efficiency(const Athlete &a, Rating r) const {
  return base + skill * cx::skill(a.ratings, r);
}
bool Capsule::left() const {
  return part == Part::LHand || part == Part::LArm || part == Part::LLeg ||
         part == Part::LFoot;
}
Rig anatomy(const Body &b, const Law &l) {
  Rig result;
  auto f = (b.prone || b.diving) ? b.dive_axis : direction(b.torso.angle, 0);
  double c = 1 - b.dive_tilt, d = std::sqrt(1 - c * c);
  Vec up{d * f[0], d * f[1], c}, front{c * f[0], c * f[1], -d},
      side{-f[1], f[0], 0};
  auto centre = b.position;
  centre[2] +=
      c * b.com_height + b.dive_tilt * b.parts[size_t(Part::Torso)].radius;
  auto rotate = [&](Vec x) {
    return add(scale(front, x[0]), add(scale(side, x[1]), scale(up, x[2])));
  };
  size_t index = 0;
  auto put = [&](Part p, Site site, double start = 0, double end = 1) {
    auto &s = b.parts[size_t(p)];
    auto origin = s.from;
    origin[2] -= b.com_height;
    Vec a = add(centre, rotate(origin)), delta = rotate(sub(s.to, s.from));
    result[index++] = {add(a, scale(delta, start)),
                       add(a, scale(delta, end)),
                       add(b.velocity, rotate(s.velocity)),
                       s.radius,
                       s.mass * (end - start),
                       site,
                       p};
  };
  put(Part::Head, Site::Head, l.neck);
  put(Part::Head, Site::Neck, 0, l.neck);
  put(Part::Torso, Site::Hip, 0, l.hip);
  put(Part::Torso, Site::Lower, l.hip, 1. / 2);
  put(Part::Torso, Site::Upper, 1. / 2);
  for (bool left : {true, false}) {
    auto arm = left ? Part::LArm : Part::RArm,
         leg = left ? Part::LLeg : Part::RLeg;
    put(arm, Site::Arm, 0, l.elbow);
    put(arm, Site::Forearm, l.elbow);
    put(left ? Part::LHand : Part::RHand, Site::Forearm);
    put(leg, Site::Thigh, 0, l.knee);
    put(leg, Site::Shin, l.knee);
    put(left ? Part::LFoot : Part::RFoot, Site::Foot);
  }
  return result;
}
Gap closest(const Capsule &x, const Capsule &y) {
  auto u = sub(x.b, x.a), v = sub(y.b, y.a), w = sub(x.a, y.a);
  double a = dot(u, u), b = dot(u, v), c = dot(v, v), d = dot(u, w),
         e = dot(v, w);
  double det = a * c - b * b;
  double i = det > 0 ? clamp((b * e - c * d) / det) : 0;
  double j = c ? clamp((b * i + e) / c) : 0;
  if (a)
    i = clamp((b * j - d) / a);
  auto p = add(x.a, scale(u, i)), q = add(y.a, scale(v, j)), r = sub(p, q);
  return {p, q, dot(r, r)};
}
std::optional<Touch> meet(const Capsule &x, const Capsule &y) {
  double r = x.radius + y.radius;
  for (size_t k = 0; k < 3; ++k)
    if (std::max(x.a[k], x.b[k]) + r < std::min(y.a[k], y.b[k]) ||
        std::max(y.a[k], y.b[k]) + r < std::min(x.a[k], x.b[k]))
      return {};
  auto [a, b, d] = closest(x, y);
  if (d > r * r)
    return {};
  auto n = sub(b, a);
  if (!d)
    n = sub(x.velocity, y.velocity);
  n = norm(n) ? unit(n) : Vec{1, 0, 0};
  return Touch{x, y,
               scale(add(add(a, b), scale(n, x.radius - y.radius)), 1. / 2), n,
               r - std::sqrt(d)};
}
Touch Touch::reverse() const {
  return {b, a, point, scale(normal, -1), overlap};
}
bool Player::air() const {
  return a.body.jump == Jump::Airborne || a.body.jump == Jump::Takeoff ||
         a.body.position[2] > 0;
}
void Player::refresh(const Law &l) { rig = anatomy(a.body, l); }
double Player::traction(const Law &l) const {
  if (air() || d.frozen || d.grounded)
    return 0;
  return a.body.mass * l.g *
         (d.feet_set && (d.braced || d.move == Move::Truck) ? l.set : l.run);
}
double Player::available(const Law &l) const {
  return std::max(0., traction(l) - d.spent);
}
Capture capture(const Law &l, const Player &p) {
  auto &b = p.a.body;
  double omega = std::sqrt(l.g / b.com_height);
  auto point = horizontal(add(b.position, scale(b.velocity, 1 / omega)));
  auto leg = b.parts[size_t(Part::LLeg)];
  double reach =
      p.d.frozen ? 0
                 : norm(sub(leg.from, leg.to)) *
                       (l.step_base +
                        l.step_balance * skill(p.a.ratings, Rating::Balance));
  double dist = norm(sub(point, horizontal(p.d.base)));
  return {point, reach, dist, omega, dist > reach};
}
std::optional<Site> ground(const Player &p) {
  if (p.a.body.prone)
    return Site::Upper;
  for (auto &s : p.rig) {
    if (s.site == Site::Foot || s.part == Part::LHand || s.part == Part::RHand)
      continue;
    // The ankle end shares the foot contact patch. Test the knee end for
    // a shin, and the elbow end for the distal arm.
    double z = (s.site == Site::Shin || s.site == Site::Forearm)
                   ? s.a[2]
                   : std::min(s.a[2], s.b[2]);
    if (z <= s.radius)
      return s.site;
  }
  return {};
}
void advance_balance(const Law &l, Player &p, Tick now) {
  auto &b = p.a.body;
  auto &d = p.d;
  if (p.air() || d.grounded || b.prone)
    return;
  auto cp = capture(l, p);
  if (!d.falling) {
    if ((cp.outside || (d.held && p.intent.controlled)) &&
        d.support < b.mass * l.g) {
      d.falling = true;
      auto dir = sub(cp.point, horizontal(d.base));
      b.dive_axis = norm(dir) ? unit(dir) : direction(b.torso.angle, 0);
      b.diving = true;
    } else if (!d.frozen && now >= d.next_step) {
      d.step_target = cp.point;
      d.next_step = now + ticks(l.step_time);
    }
  }
  if (!d.falling) {
    if (!d.frozen) {
      auto fraction = clamp(ms / double(std::max(ms, d.next_step - now)));
      d.base = add(d.base, scale(sub(d.step_target, d.base), fraction));
    }
    return;
  }
  // Once support fails, descend under unsupported weight. Reuse the
  // CX-3 rotation about the centre of mass for surface witnesses.
  double a = std::max(0., l.g - d.support / b.mass);
  b.dive_tilt = clamp(b.dive_tilt +
                      (d.fall_speed * l.dt + a * l.dt * l.dt / 2) /
                          (b.com_height - b.parts[size_t(Part::Torso)].radius));
  d.fall_speed += a * l.dt;
  p.refresh(l);
}
void locomote(const Law &l, Player &p, Limits k, Command c) {
  auto &b = p.a.body;
  if (p.d.frozen || p.d.grounded)
    return;
  if (p.d.falling) {
    b.position = add(b.position, scale(horizontal(b.velocity), l.dt));
    return;
  }
  if (p.d.leg_pin) {
    c.jump = false;
    k.top *= l.pin;
    double speed = norm(horizontal(b.velocity));
    if (speed > k.top && !p.air())
      b.velocity = scale(b.velocity, k.top / speed);
  }
  Vec before = b.velocity, old = b.position;
  bool free = p.air() || b.diving;
  move(b, k, c);
  if (free || p.air())
    return;
  Vec dv = horizontal(sub(b.velocity, before));
  double demand = norm(dv) * b.mass / l.dt;
  if (demand > p.available(l)) {
    auto actual = scale(dv, p.available(l) / demand);
    b.velocity = add(before, actual);
    b.position = add(old, scale(add(before, b.velocity), l.dt / 2));
  }
  p.d.spent += std::min(demand, p.available(l));
}
namespace {
// Project a segment's remaining body mass onto the strike normal.
// Model the uncoupled portion as recoil at the striking segment.
double effective(const Law &l, const Player &p, const Capsule &s, Vec n) {
  auto &b = p.a.body;
  bool set = p.d.feet_set && p.d.braced && !p.air();
  double link = set ? 1 : std::abs(dot(direction(b.torso.angle, 0), n));
  double mass = s.mass + (b.mass - s.mass) * std::min(1., link);
  return p.d.move == Move::Truck
             ? mass * (1 + l.truck * skill(p.a.ratings, Rating::Truck))
             : mass;
}
} // namespace
Impact impact(const Law &l, const Player &a, const Player &b, const Touch &t) {
  Vec n = t.normal;
  double ma = effective(l, a, t.a, n), mb = effective(l, b, t.b, n);
  double speed = std::max(0., dot(sub(t.a.velocity, t.b.velocity), n));
  auto resistance = [&](const Player &p, double sign) {
    if (!speed || !p.d.feet_set || !(p.d.braced || p.d.move == Move::Truck) ||
        dot((sign > 0 ? t.a : t.b).velocity, n) * sign > 0)
      return 0.;
    return p.available(l) * l.dt * norm(horizontal(n));
  };
  double ra = resistance(a, 1), rb = resistance(b, -1);
  // Solve restitution including capped ground impulses. At least one
  // participant approaches, so at most one can be stationary and braced.
  double goal = (1 + l.restitution) * speed;
  double j = (goal + ra / ma + rb / mb) / (1 / ma + 1 / mb);
  if (ra >= j)
    j = goal * mb;
  else if (rb >= j)
    j = goal * ma;
  ra = std::min(j, ra);
  rb = std::min(j, rb);
  return {j,
          ra,
          rb,
          ma,
          mb,
          scale(n, (ra - j) / a.a.body.mass),
          scale(n, (j - rb) / b.a.body.mass)};
}
double drive(const Law &l, const Player &p) {
  auto cp = capture(l, p);
  auto balance = cp.reach ? clamp(1 - cp.distance / cp.reach) : 0;
  return std::min(l.drive * p.a.body.mass *
                      skill(p.a.ratings, Rating::Strength),
                  p.available(l) * balance);
}
Effort push(const Law &l, const Player &p, Act act) {
  double k = (act == Act::Rip || act == Act::Swim) ? l.shed : l.push;
  auto efficiency = l.efficiency(p.a, act == Act::StiffArm ? Rating::StiffArm
                                                           : Rating::Blocking);
  double request =
      k * p.a.body.mass * skill(p.a.ratings, Rating::Strength) * efficiency;
  auto cp = capture(l, p);
  double support = cp.reach ? clamp(1 - cp.distance / cp.reach) : 0;
  double applied = std::min(request, p.available(l) * support);
  return {request, applied, request > applied};
}
bool begin_move(const Law &l, Player &p, Move move, int side) {
  auto &b = p.a.body;
  auto &d = p.d;
  if (d.remaining || d.frozen || d.falling || d.grounded || p.air() ||
      move == Move::None || b.pose == Pose::Empty)
    return false;
  if ((move == Move::Juke || move == Move::Spin) && b.pose != Pose::Exposed &&
      b.pose != Pose::Extended)
    return false;
  if (move == Move::StiffArm && b.pose == Pose::Braced)
    return false;
  if (move == Move::Hurdle && d.leg_pin)
    return false;
  d.side = side < 0 ? -1 : 1;
  d.move = move;
  d.duration = ticks(l.step_time);
  d.cue = 0;
  if (move == Move::Juke) {
    double r = skill(p.a.ratings, Rating::Juke);
    b.velocity = scale(b.velocity, l.juke_base + l.juke * r);
    d.cue = ticks(r * l.step_time);
  } else if (move == Move::Spin) {
    double r = skill(p.a.ratings, Rating::Spin);
    d.duration = ticks(l.spin_duration * (l.spin_time - l.spin_gain * r));
    b.velocity = scale(b.velocity, l.spin_base + l.spin * r);
  } else if (move == Move::Hurdle) {
    d.cue = ticks((1 - skill(p.a.ratings, Rating::Hurdle)) * l.step_time);
    d.duration = d.cue + ms;
  }
  d.remaining = d.duration;
  return true;
}
void advance_move(const Law &l, Player &p, const Limits &k) {
  auto &d = p.d;
  auto &b = p.a.body;
  if (!d.remaining || d.frozen || d.grounded)
    return;
  Tick step = std::min(ms, d.remaining), elapsed = d.duration - d.remaining;
  double dt = double(step) / second;
  if (d.move == Move::Spin) {
    b.torso.rate = d.side * 2 * std::numbers::pi * second / d.duration;
    b.torso.angle += dt * b.torso.rate;
  } else if (d.move == Move::Juke) {
    auto f = direction(b.travel.angle, 0);
    auto a = p.available(l) / b.mass;
    b.velocity = add(b.velocity, scale(Vec{-f[1], f[0], 0}, a * d.side * dt));
    d.spent += a * b.mass;
    b.torso.rate = (elapsed < d.cue ? -1 : 1) * d.side * k.torso;
    b.torso.angle += dt * b.torso.rate;
  } else if (d.move == Move::Hurdle && elapsed >= d.cue && !d.leg_pin) {
    b.velocity[2] = std::sqrt(2 * l.g * k.leap);
    b.jump = Jump::Takeoff;
  }
  d.remaining -= step;
  if (!d.remaining)
    d.move = Move::None;
}
} // namespace cx::contact
