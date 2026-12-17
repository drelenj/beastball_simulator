#include "air_math.hpp"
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
Delivery Throwing::launch(const Athlete &a, Request q, Random *aim,
                          Random *pace) const {
  double limit = cap(a, q.style);
  if (!(q.speed > 0 && q.speed <= limit &&
        q.elevation >= -deg * p["down_deg"] &&
        q.elevation <= deg * p["up_deg"] && std::isfinite(q.azimuth)))
    throw std::invalid_argument("throw request");
  auto arm = release_arm(a.body, q.style, q.left);
  double ta = skill(a.ratings, Rating::ThrowAccuracy);
  double mult = p[errors[size_t(q.style)]];
  if (q.style == Style::Touch)
    mult = 1 + mult * (1 - ta);
  double sigma = dispersion(ta, q.speed / limit, norm(a.body.velocity)) * mult;
  double sd = q.speed * (p["speed_sd"] +
                         p["touch_sd"] * (1 - skill(a.ratings, Rating::Touch)));
  if (aim) {
    q.azimuth += sigma * normal(*aim);
    q.elevation += sigma * normal(*aim);
  }
  // The command is bounded. Motor noise is a separate draw.
  if (pace)
    q.speed = std::max(0., q.speed + sd * normal(*pace));
  Vec relative = scale(direction(q.azimuth, q.elevation), q.speed);
  return {arm.tip,
          relative,
          add(relative, a.body.velocity),
          load(a, q.style),
          ticks(p[times[size_t(q.style)]]),
          limit,
          sigma,
          sd};
}
Windup Windup::begin(const Athlete &a, Request q, Tick now, const Throwing &t) {
  auto d = t.launch(a, q);
  return {q, a.id, now + d.load, now + d.load + d.action};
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
  if (now < loaded)
    return {};
  if (a.body.pose != Pose::Extended)
    a.body.pose = Pose::Loaded;
  if (now < release)
    return {};
  ended = true;
  auto d = t.launch(a, request, &c.stream("throw.aim", actor),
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
