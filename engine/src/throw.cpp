#include "air_math.hpp"
#include "throw_motor.hpp"
#include <algorithm>
namespace cx::air {
namespace {
constexpr const char *shares[] = {"over_share", "side_share", "extend_share",
                                  "pitch_share"};
constexpr const char *times[] = {"over_s", "side_s", "extend_s", "pitch_s"};
constexpr const char *errors[] = {"over_error", "side_error", "extend_error",
                                  "pitch_error"};
Tick ticks(double s) { return std::llround(s * second); }
bool pinned(const Body &b, bool left) {
  return left ? b.left_pinned : b.right_pinned;
}
} // namespace
double Throwing::cap(const Athlete &a, Style style) const {
  return p["throw_max"] * skill(a.ratings, Rating::ThrowPower) *
         p[shares[size_t(style)]];
}
Tick Throwing::load(const Athlete &a, Style style) const {
  const char *key;
  switch (a.body.pose) {
  case Pose::Loaded:
    return 0;
  case Pose::Extended:
    if (style == Style::Touch)
      return 0;
    throw std::invalid_argument("retract before loading");
  case Pose::Exposed:
    key = "exposed_s";
    break;
  case Pose::Tucked:
    key = "tucked_s";
    break;
  case Pose::Braced:
    key = "braced_s";
    break;
  default:
    throw std::invalid_argument("no ball pose");
  }
  return ticks(p[key] *
               (1 + p["spread"] * (p["centre"] -
                                   skill(a.ratings, Rating::BallHandling))));
}
Arm Throwing::release_arm(const Body &b, Style style, bool left) const {
  if (pinned(b, left) || b.prone || b.diving)
    throw std::invalid_argument("arm unavailable");
  auto &arm = b.parts[size_t(left ? Part::LArm : Part::RArm)];
  auto &hand = b.parts[size_t(left ? Part::LHand : Part::RHand)];
  double len = hand.to[2] - arm.from[2];
  auto forward = direction(b.torso.angle, 0);
  Vec across = {-forward[1], forward[0], 0};
  auto base = add(b.position, scale(across, arm.from[1]));
  base[2] += arm.from[2];
  Vec axis;
  switch (style) {
  case Style::Over:
    axis = unit(add(forward, {0, 0, 1}));
    break;
  case Style::Side:
    axis = scale(across, left ? -1 : 1);
    break;
  case Style::Pitch:
  case Style::Touch: {
    double drop = arm.from[2] - b.parts[size_t(Part::Torso)].from[2];
    if (style == Style::Touch)
      drop /= 2;
    if (drop > len)
      throw std::invalid_argument("arm length");
    axis = scale(forward, std::sqrt(1 - (drop / len) * (drop / len)));
    axis[2] = -drop / len;
    break;
  }
  }
  return {base, add(base, scale(axis, arm.to[2] - arm.from[2])),
          add(base, scale(axis, len)), b.velocity};
}
double Throwing::dispersion(double accuracy, double fraction,
                            double speed) const {
  return deg * (p["aim_deg"] + p["accuracy_deg"] * (1 - accuracy)) *
         (p["precision"] + p["speed_cost"] * fraction) *
         (1 + p["run_cost"] * speed / p["top"]);
}
detail::Motion detail::motion(const Rules &p, Vec approach, const Request &q) {
  // Phi is a bearing in the field plane. A lob and a line drive in
  // the same direction use the same approach mechanics.
  auto axis = direction(q.azimuth, 0);
  double u = norm({approach[0], approach[1], 0});
  double along = dot(approach, axis);
  double cosine = u ? std::clamp(along / u, -1., 1.) : 1;
  double across =
      u ? std::abs(approach[0] * axis[1] - approach[1] * axis[0]) / u : 0;
  double fade = (1 - cosine) / 2;
  double cost =
      p["run_cost"] + p["cross_cost"] * across + p["away_cost"] * fade;
  double share = u / p["top"];
  if (q.mode == ThrowMode::Planted) {
    double gain =
        p["plant_gain"] * std::clamp(along, 0., p["plant_limit"]) / p["top"];
    auto residual = p["plant_keep"];
    return {scale(approach, residual), 1 + gain,
            1 + share * residual * p["plant_cost"] * cost, ticks(p["plant_s"])};
  }
  return {approach, 1 - share * (p["run_loss"] + p["away_loss"] * fade),
          1 + share * cost, 0};
}

Delivery Throwing::launch(const Athlete &a, Request q, Random *aim,
                          Random *pace) const {
  return detail::motor(*this, a, q, detail::motion(p, a.body.velocity, q), aim,
                       pace);
}

Delivery detail::motor(const Throwing &model, const Athlete &a, Request q,
                       Motion step, Random *aim, Random *pace) {
  auto &p = model.p;
  double limit = model.cap(a, q.style);
  if (!(q.speed > 0 && q.speed <= limit &&
        q.elevation >= -deg * p["down_deg"] &&
        q.elevation <= deg * p["up_deg"] && std::isfinite(q.azimuth)))
    throw std::invalid_argument("throw request");
  auto arm = model.release_arm(a.body, q.style, q.left);
  double ta = skill(a.ratings, Rating::ThrowAccuracy);
  double mult = p[errors[size_t(q.style)]];
  if (q.style == Style::Touch)
    mult = 1 + mult * (1 - ta);
  double commanded = q.speed * step.factor;
  Vec relative = scale(direction(q.azimuth, q.elevation), commanded);
  // The plant specifies ground velocity inclusive of the run-up.
  // Perturb the actual arm vector in both modes.
  bool compensated = q.mode == ThrowMode::Planted && step.body != Vec{};
  if (compensated)
    relative = sub(relative, step.body);
  double speed = compensated ? norm(relative) : commanded;
  double sigma = model.dispersion(ta, speed / limit, 0) * step.movement * mult;
  double sd = speed * (p["speed_sd"] +
                       p["touch_sd"] * (1 - skill(a.ratings, Rating::Touch)));
  if (aim || pace) {
    double yaw = 0, pitch = 0;
    if (aim) {
      yaw = sigma * normal(*aim);
      pitch = sigma * normal(*aim);
    }
    double actual = pace ? std::max(0., speed + sd * normal(*pace)) : speed;
    if (!compensated)
      relative = scale(direction(q.azimuth + yaw, q.elevation + pitch), actual);
    else if (speed > 0) {
      // Rotate in elevation, then about z. Avoid libm atan2 differences.
      double planar = norm({relative[0], relative[1], 0});
      auto bearing = planar ? Vec{relative[0] / planar, relative[1] / planar, 0}
                            : direction(q.azimuth, 0);
      auto rot = direction(yaw, pitch);
      double cp = sine(std::numbers::pi / 2 + pitch);
      double h = (planar * cp - relative[2] * rot[2]) / speed;
      auto turn = direction(yaw, 0);
      relative = scale({h * (bearing[0] * turn[0] - bearing[1] * turn[1]),
                        h * (bearing[1] * turn[0] + bearing[0] * turn[1]),
                        (relative[2] * cp + planar * rot[2]) / speed},
                       actual);
    }
  }
  return {arm.tip,
          relative,
          add(step.body, relative),
          model.load(a, q.style),
          ticks(p[times[size_t(q.style)]]),
          limit,
          sigma,
          sd,
          step.body,
          step.plant,
          step.movement};
}
Windup Windup::begin(const Athlete &a, Request q, Tick now, const Throwing &t) {
  auto d = t.launch(a, q);
  return {q,
          a.id,
          now + d.plant + d.load,
          now + d.plant + d.load + d.action,
          now + d.plant,
          a.body.velocity};
}
std::optional<Delivery> Windup::finish(Athlete &a, Tick now, const Throwing &t,
                                       Cycle &c) {
  if (a.id != actor || ended)
    throw std::logic_error("inactive windup");
  if (pinned(a.body, request.left) || a.body.pose == Pose::Empty ||
      a.body.prone || a.body.diving) {
    ended = true;
    return {};
  }
  if (request.mode == ThrowMode::Planted && !blocked && now >= planted) {
    a.body.velocity = detail::motion(t.p, approach, request).body;
    blocked = true;
  }
  if (now < loaded)
    return {};
  if (a.body.pose != Pose::Extended)
    a.body.pose = Pose::Loaded;
  if (now < release)
    return {};
  ended = true;
  auto step =
      detail::motion(t.p, blocked ? approach : a.body.velocity, request);
  auto d = detail::motor(t, a, request, step, &c.stream("throw.aim", actor),
                         &c.stream("throw.touch", actor));
  a.body.pose = Pose::Empty;
  return d;
}
void dive(Body &b, const Limits &l, double heading, double speed) {
  if (!(speed >= 0 &&
        speed <= l.dive_share * std::sqrt(2 * l.gravity * l.leap) &&
        b.jump == Jump::Grounded &&
        b.com_height > b.parts[size_t(Part::Torso)].radius))
    throw std::invalid_argument("dive request");
  b.diving = true;
  b.dive_axis = direction(heading, 0);
  b.velocity = scale(b.dive_axis, speed);
  b.jump = Jump::Takeoff;
}
} // namespace cx::air
