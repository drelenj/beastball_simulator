#include <limits>
#include "cx/contact.hpp"
#include "air_math.hpp"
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
  jar_share = p["jar_share"];
  low_shoulder = p["low_shoulder"];
  low_stride = p["low_stride"];
  head_fraction = p["head"];
  top = rated(p, Rating::Speed);
  top_floor = rated(p, Rating::Speed, 0);
  hand_floor = p["hand_noise_base"];
  hand_loss = p["hand_noise_loss"];
  jitter_floor = p["hand_jitter_s"];
  jitter_loss = p["hand_jitter_loss_s"];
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
  spin_duration = p["spin_human_s"];
  spin_time = p["spin_time"];
  spin_gain = p["spin_gain"];
  slip = p["slip_q"];
  juke_side=p["juke_side"]; juke_gain=p["juke_gain"]; sell=p["sell_s"];
  knee_base=p["knee_base"]; knee_gain=p["knee_gain"]; absorb=p["truck_absorb"]; stiff_s=p["stiff_s"];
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
  WorldPose pose;
  pose.transform(b);
  Rig result;
  subdivide(result, pose, l);
  return result;
}
namespace {
template <class F> void partition(const Law &l, F put) {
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
}
} // namespace
HeadHistory::HeadHistory(const Law &l, bool compact)
    : interval(l.sample), window(l.rewind) {
  if (interval <= 0 || window % interval || interval % ms)
    throw std::invalid_argument("head grid");
  targets.resize(window / interval + 1);
  if (compact) {
    // One preceding tick for interpolation of the rewind position.
    roots.resize((window + interval) / ms + 1);
    shapes.resize(roots.size());
    size_t i = 0;
    partition(l, [&](Part p, Site s, double from = 0, double to = 1) {
      slices[i++] = {p, s, from, to};
    });
    for (auto &x : targets)
      x.t = std::numeric_limits<Tick>::min();
  } else
    path.resize(window / ms + 1);
}
void subdivide(Rig &result, const WorldPose &pose, const Law &l, bool level) {
  size_t index = 0;
  if (level) {
    // Translation preserves the split heights, vertical velocities,
    // anatomical labels, mass and radii. Retain the two rounded adds.
    partition(l, [&](Part p, Site, double start = 0, double end = 1) {
      const auto &s = pose.parts[size_t(p)];
      const auto &d = pose.axes[size_t(p)];
      auto &out = result[index++];
      for (size_t k = 0; k < 2; ++k) {
        out.a[k] = s.from[k] + d[k] * start;
        out.b[k] = s.from[k] + d[k] * end;
        if (start > 0)
          out.a[k] += s.elbow[k];
        if (end < 1)
          out.b[k] += s.elbow[k];
        out.velocity[k] = s.velocity[k];
      }
    });
    return;
  }
  auto put = [&](Part p, Site site, double start = 0, double end = 1) {
    const auto &s = pose.parts[size_t(p)];
    const auto &delta = pose.axes[size_t(p)];
    auto &out = result[index++];
    out.a = add(s.from, scale(delta, start));
    out.b = add(s.from, scale(delta, end));
    if (start > 0 && s.elbow != Vec{})
      out.a = add(out.a, s.elbow);
    if (end < 1 && s.elbow != Vec{})
      out.b = add(out.b, s.elbow);
    out.velocity = s.velocity;
    out.radius = s.radius;
    out.mass = s.mass * (end - start);
    out.site = site;
    out.part = p;
  };
  partition(l, put);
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
Vec Player::axis() const {
  if (cached_angle != a.body.torso.angle) {
    cached_angle = a.body.torso.angle;
    facing = direction(cached_angle, 0);
  }
  return facing;
}
double Player::traction(const Law &l) const {
  if (air()  || d.grounded)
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
  auto offset = scale(horizontal(sub(b.velocity, p.d.reference)), 1 / omega);
  if (b.stoop > 0)
    offset = add(offset, scale(direction(b.torso.angle,0), b.centre_of_mass[0]));
  auto point = horizontal(add(b.position, offset));
  auto leg = b.parts[size_t(Part::LLeg)];
  double reach =
                 norm(sub(leg.from, leg.to)) *
                       (l.step_base +
                        l.step_balance * skill(p.a.ratings, Rating::Balance));
  // A motor step transports the support with the runner. External
  // translations relative to planted feet still move the COM.
  double dist = p.d.gait || b.position == p.d.base
                    ? norm(offset)
                    : norm(sub(point, horizontal(p.d.base)));
  if (p.d.move==Move::Truck)
    reach *= 1+l.absorb*skill(p.a.ratings,Rating::Truck);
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
      auto dir = d.gait ? horizontal(sub(b.velocity, d.reference))
                        : sub(cp.point, horizontal(d.base));
      b.dive_axis = norm(dir) ? unit(dir) : direction(b.torso.angle, 0);
      b.diving = true;
    } else if (now >= d.next_step) {
      d.step_target = cp.point;
      d.next_step = now + ticks(l.step_time);
    }
  }
  if (!d.falling) {
    {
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
}
// The fall may reach the floor during resolution. Compute only the new
// vertical supports. Never rewrite the tick-start rig, bounds or history.
std::optional<Site> landing_site(const Law &l, const Body &b) {
  if (b.prone)
    return Site::Upper;
  double c = 1 - b.dive_tilt, d = std::sqrt(1 - c * c);
  double z =
      b.position[2] +
      (c * b.com_height + b.dive_tilt * b.parts[size_t(Part::Torso)].radius);
  std::optional<Site> hit;
  partition(l, [&](Part p, Site site, double start = 0, double end = 1) {
    if (hit || site == Site::Foot || p == Part::LHand || p == Part::RHand)
      return;
    auto &part = b.parts[size_t(p)];
    double from = z + (-d * part.from[0] + c * (part.from[2] - b.com_height));
    double delta =
        -d * (part.to[0] - part.from[0]) + c * (part.to[2] - part.from[2]);
    double low = from + start * delta;
    if (site != Site::Shin && site != Site::Forearm)
      low = std::min(low, from + end * delta);
    if (low <= part.radius)
      hit = site;
  });
  return hit;
}
// The first grounding is a rule witness. After that a live, grounded
// noncarrier must still complete the part-2 rise. Never reset its timer
// on persistent floor contact.
void recover(Player &p, const Limits &k, Tick now) {
  auto &b = p.a.body;
  auto &d = p.d;
  if (!d.grounded)
    return;
  p.intent = {};
  b.velocity = {};
  if (!b.prone) {
    b.prone = true;
    b.diving = false;
    b.jump = Jump::Landing;
    if (!norm(b.dive_axis))
      b.dive_axis = direction(b.torso.angle, 0);
    b.rise_remaining = k.rise;
  }
  move(b, k, {});
  if (b.prone)
    return;
  d.grounded = d.falling = false;
  d.fall_speed = 0;
  d.remaining = 0;
  d.next_step = now;
  replan(p);
}
void replan(Player &p) {
  auto &b = p.a.body;
  p.d.gait = true;
  p.d.reference = horizontal(b.velocity);
  p.d.planned = b.travel;
  p.d.base = p.d.step_target = b.position;
}
namespace {
// Part 1's blended traction envelope, with the same speed-dependent
// propulsive limit. A zero rating disables just that correction axis.
Vec correction(Vec dv, Vec velocity, const Heading &heading, const Limits &k) {
  const auto speed = norm(velocity);
  const Vec f = speed ? unit(velocity) : direction(heading.angle, 0);
  const Vec side{-f[1], f[0], 0};
  double x = dot(dv, f), y = dot(dv, side);
  const auto ax =
      k.dt * (x > 0 ? (k.top ? k.drive * std::max(0., 1 - speed / k.top) : 0)
                    : k.brake);
  const auto ay = k.dt * k.side;
  if (!ax)
    x = 0;
  if (!ay)
    y = 0;
  const double a = ax ? std::abs(x) / ax : 0, b = ay ? std::abs(y) / ay : 0;
  const double demand =
      (1 - k.balance) * (a + b) + k.balance * std::sqrt(a * a + b * b);
  return scale(add(scale(f, x), scale(side, y)), 1 / std::max(1., demand));
}
} // namespace
// Shorten the vertical projection of the leg. The existing joint offset
// splits it into two rigid links. Translate the shoulder and hand workspace
// together so lowering never lengthens the reach of a throw or a wrap.
void lower(const Law &l, Player &p, bool request) {
  auto &b = p.a.body;
  if (p.air() || b.prone || b.diving || p.d.grounded ||
      p.d.falling)
    return;
  auto &drop = p.d.crouch;
  double depth =
      b.parts[size_t(Part::LArm)].from[2] + drop - l.low_shoulder * b.height;
  double step = std::max(0., depth) * l.dt / l.step_time;
  double shift = std::clamp((request ? depth : 0) - drop, -step, step);
  if (!shift)
    return;
  drop += shift;
  for (auto part : {Part::Head, Part::Torso, Part::LArm, Part::RArm,
                    Part::LHand, Part::RHand}) {
    auto &s = b.parts[size_t(part)];
    s.from[2] -= shift;
    s.to[2] -= shift;
  }
  for (auto part : {Part::LLeg, Part::RLeg}) {
    auto &leg = b.parts[size_t(part)];
    leg.from[2] -= shift;
    double span = leg.from[2], length = span + drop;
    double thigh = l.knee * length, shin = length - thigh;
    double at = (span * span + thigh * thigh - shin * shin) / (2 * span);
    leg.elbow = drop ? Vec{std::sqrt(std::max(0., thigh * thigh - at * at)), 0,
                           span * l.knee - at}
                     : Vec{};
  }
  b.eye_height -= shift;
  b.standing_reach -= shift;
  for (auto &height : b.hand_height)
    height -= shift;
  double dz = 0;
  for (auto &piece : b.parts)
    dz += piece.mass * (piece.from[2] + piece.to[2]) / 2;
  b.com_height = b.centre_of_mass[2] = dz / b.mass;
}
void locomote(const Law &l, Player &p, Limits k, Command c) {
  auto &b = p.a.body;
  auto &d = p.d;
  if (d.grounded)
    return;
  if (d.falling) {
    d.stance = 0;
    d.braced = false;
    b.position = add(b.position, scale(horizontal(b.velocity), l.dt));
    return;
  }
  if (d.crouch > 0)
    k.top *= l.low_stride;
  // Setting the feet takes a step, and so does coming out of it.
  d.stance = std::clamp(d.stance + (c.plant && !p.air() && !b.diving ? 1 : -1) *
                                       l.dt / l.step_time, 0., 1.);
  if (d.stance > 0 && !p.air() && !b.diving) {
    c.drive = -1;
    c.pace = 0;
    c.jump = false;
  }
  d.braced = d.stance >= 1 && norm(d.reference) <= k.brake * l.dt;
  if (d.leg_pin) {
    c.jump = false;
    k.top *= l.pin;
    for (auto v : {&d.reference, &b.velocity}) {
      double speed = norm(horizontal(*v));
      if (speed > k.top && !p.air())
        *v = scale(*v, k.top / speed);
    }
  }
  d.gait = true;
  if (p.air() || b.diving) {
    move(b, k, c);
    return;
  }
  // Only a leap or dive leaves support. A collision or ball impact
  // supplies a 3D impulse, but the ground absorbs its normal component
  // before horizontal gait correction. Never integrate a planted foot
  // through the pitch (which creates repeated thigh groundings).
  b.velocity[2] = 0;
  const Vec old = b.position, before = b.velocity, ref = d.reference;
  // Run the ordinary part-1 command at reference speed. Preserve
  // heading, stance, leap and all vertical integration from that law.
  b.velocity = ref;
  b.travel = d.planned;
  // advance_move already rotated the hips for this spin tick.
  // Generic locomotion must not turn them back or erase the rate.
  auto spin=b.torso.rate;
  if(d.move==Move::Spin) c.torso=b.torso.angle;
  move(b, k, c);
  if(d.move==Move::Spin) b.torso.rate=spin;
  d.planned = b.travel;
  if (p.air()) {
    b.velocity[0] = before[0];
    b.velocity[1] = before[1];
    b.position = add(b.position, scale(sub(before, ref), k.dt));
    return;
  }
  auto limited = [](Vec change, double budget) {
    double size = norm(change);
    return size > budget ? scale(change, budget / size) : change;
  };
  Vec nominal = limited(sub(b.velocity, ref), p.traction(l) * k.dt / b.mass);
  // Feet land once a step. A man slowed or shoved over several steps puts
  // them under where he is going, not under where he meant to be. With
  // arms round him, or with his feet set, he cannot.
  Vec footing = before == ref || d.stance > 0 || d.wrapped ? Vec{}
                               : scale(sub(before, ref), k.dt / l.step_time);
  d.reference = add(add(ref, nominal), footing);
  Vec request = before == ref ? nominal
                              : correction(sub(d.reference, before), before,
                                           d.planned, k);
  Vec change = before == ref && d.spent == 0
                   ? nominal
                   : limited(request, p.available(l) * k.dt / b.mass);
  b.velocity = add(before, change);
  b.position = add(old, scale(add(before, b.velocity), k.dt / 2));
  d.spent += std::min(p.available(l), norm(change) * b.mass / k.dt);
  // Foot transport is independent of the velocity reference. In the
  // moving support frame the distance to recover is exactly |e|/omega.
  auto shift = sub(b.position, old);
  d.base = add(d.base, shift);
  d.step_target = add(d.step_target, shift);
}
bool set_feet(const Law &l, const Player &p, const Limits &k, Vec him,
              Vec velocity, double girth) {
  auto to = horizontal(sub(him, p.a.body.position));
  const double gap = norm(to);
  if (!gap || p.air())
    return false;
  auto n = unit(to);
  velocity = horizontal(velocity);
  const double closing = -dot(velocity, n);
  const double body = p.a.body.parts[size_t(Part::Torso)].radius + girth;
  // Stay set on a man who is stopped. Go with one who is getting round.
  if (closing <= 0 || norm(velocity) <= k.walk)
    return p.d.stance > 0 && gap <= body && norm(velocity) <= k.walk;
  // He passes this far to the side if neither man turns.
  const double miss = norm(sub(to, scale(velocity, dot(to, velocity) /
                                                       dot(velocity, velocity))));
  const double stop = norm(p.d.reference) / k.brake;
  // Be set before the hands meet, not before the bodies do.
  const double hands = p.a.body.standing_reach -
                       p.a.body.parts[size_t(Part::LArm)].from[2];
  return miss <= body &&
         gap - body - hands <= closing * std::max(l.step_time, stop);
}
// Project a segment's remaining body mass onto the strike normal.
// Model the uncoupled portion as recoil at the striking segment.
double effective(const Law &l, const Player &p, const Capsule &s, Vec n) {
  auto &b = p.a.body;
  bool set = p.d.feet_set && p.d.braced && !p.air();
  double link = set ? 1 : std::abs(dot(p.axis(), n));
  double mass = s.mass + (b.mass - s.mass) * std::min(1., link);
  return p.d.move == Move::Truck
             ? mass * (1 + l.truck * skill(p.a.ratings, Rating::Truck))
             : mass;
}
// A limb is not a strut, the shoulder is. The arm within a trunk's radius
// of its joint has the body behind it. Beyond that it can fold.
bool limb(const Player &p, const Capsule &s, Vec point) {
  if (s.site == Site::Arm)
    return norm(sub(point, s.a)) >
           p.a.body.parts[size_t(Part::Torso)].radius + s.radius;
  return s.site > Site::Arm && s.site <= Site::Foot;
}
// A limb passes on no more than its muscles hold, so a fast hand cannot
// stop a whole man at once.
static double yield(const Law &l, const Player &p, const Capsule &s, Vec point) {
  if (!limb(p, s, point))
    return std::numeric_limits<double>::infinity();
  const double strength = p.a.body.mass * skill(p.a.ratings, Rating::Strength);
  if (s.site != Site::Arm && s.site != Site::Forearm)
    return l.drive * strength;
  const double hold = l.push * strength;
  const auto act = p.d.move == Move::StiffArm ? Act::StiffArm : p.intent.act;
  // What the hand already delivers against the ground is not there twice.
  if (s.hand() && (act == Act::Push || act == Act::Block ||
                   act == Act::StiffArm || act == Act::Rip || act == Act::Swim))
    return std::max(0., hold - push(l, p, act).applied);
  return hold;
}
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
  j = std::min(j, std::min(yield(l, a, t.a, t.point), yield(l, b, t.b, t.point)) *
                      l.dt);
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
void HandMotor::advance(Tick now) {
  if (pending.act != Act::Passive && now >= pending.start) {
    active = pending;
    pending = {};
  }
}
void HandMotor::command(const Law &l, Cycle &streams, const Athlete &a, Act act,
                        Tick now, std::optional<Tick> due) {
  advance(now);
  if (act != Act::Block && act != Act::Refit && act != Act::Rip &&
      act != Act::Swim && act != Act::StiffArm) {
    *this = {};
    return;
  }
  if (act == request && due == at)
    return;
  request = act;
  at = due;
  auto &rng = streams.stream("contact_motor", a.id);
  double miss = 1 - skill(a.ratings, Rating::Blocking);
  double force = 1 + normal(rng) * (l.hand_floor + l.hand_loss * miss);
  double seconds = normal(rng) * (l.jitter_floor + l.jitter_loss * miss);
  auto nominal = due.value_or(now);
  pending = {act, nominal, nominal + ms * std::llround(seconds * second / ms),
             std::max(0., force)};
  advance(now);
}
double HandMotor::multiplier(Act act) const {
  // An uncommanded probe asks for the athlete's intrinsic capacity.
  if (request == Act::Passive || act == Act::Push)
    return 1;
  auto set = [](Act x) { return x == Act::Refit ? Act::Block : x; };
  return set(active.act) == set(act) ? active.factor : 0;
}
Effort push(const Law &l, const Player &p, Act act) {
  double k = (act == Act::Rip || act == Act::Swim) ? l.shed : l.push;
  auto efficiency = l.efficiency(p.a, act == Act::StiffArm ? Rating::StiffArm
                                                           : Rating::Blocking);
  double request = k * p.a.body.mass * skill(p.a.ratings, Rating::Strength) *
                   efficiency * p.hand.multiplier(act);
  auto cp = capture(l, p);
  double support = cp.reach ? clamp(1 - cp.distance / cp.reach) : 0;
  double applied = std::min(request, p.available(l) * support);
  return {request, applied, request > applied};
}
bool begin_move(const Law &l, Player &p, Move move, int side) {
  auto &b = p.a.body;
  auto &d = p.d;
  if (d.remaining  || d.falling || d.grounded || p.air() ||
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
    d.reference = scale(d.reference, l.juke_base + l.juke * r);
    d.cue = ticks(r * l.step_time);
  } else if (move == Move::Spin) {
    double r = skill(p.a.ratings, Rating::Spin);
    d.duration = ticks(l.spin_duration * (l.spin_time - l.spin_gain * r));
    b.velocity = scale(b.velocity, l.spin_base + l.spin * r);
    d.reference = scale(d.reference, l.spin_base + l.spin * r);
  } else if (move == Move::Hurdle) {
    d.cue = ticks((1 - skill(p.a.ratings, Rating::Hurdle)) * l.step_time);
    d.duration = d.cue + ms;
  }
  if(move==Move::StiffArm)d.duration=ticks(l.stiff_s);
  d.remaining = d.duration;
  return true;
}
void advance_move(const Law &l, Player &p, const Limits &k) {
  auto &d = p.d;
  auto &b = p.a.body;
  if (!d.remaining  || d.grounded)
    return;
  // A move needs a planted foot. Once he is falling it is over. A hurdle
  // cued during the fall used to suspend both, and he never landed.
  if (d.falling) {
    d.remaining = 0;
    d.move = Move::None;
    return;
  }
  Tick step = std::min(ms, d.remaining), elapsed = d.duration - d.remaining;
  double dt = double(step) / second;
  if (d.move == Move::Spin) {
    b.torso.rate = d.side * 2 * std::numbers::pi * second / d.duration;
    b.torso.angle += dt * b.torso.rate;
  } else if (d.move == Move::Juke) {
    auto f = direction(b.travel.angle, 0);
    auto a = p.available(l) / b.mass * (l.juke_side+l.juke_gain*skill(p.a.ratings,Rating::Juke));
    Vec step = scale(Vec{-f[1], f[0], 0}, a * d.side * dt);
    b.velocity = add(b.velocity, step);
    d.reference = add(d.reference, step);
    d.spent += a * b.mass;
    b.torso.rate = (elapsed < d.cue ? -1 : 1) * d.side * k.torso;
    b.torso.angle += dt * b.torso.rate;
  } else if (d.move == Move::Hurdle && elapsed >= d.cue && !d.leg_pin) {
    b.velocity[2] = std::sqrt(2 * l.g * k.leap);
    b.jump = Jump::Takeoff;
    b.hurdle_lift = l.knee_base + l.knee_gain*skill(p.a.ratings,Rating::Hurdle);
  }
  d.remaining -= step;
  if (!d.remaining)
    d.move = Move::None;
}
} // namespace cx::contact
