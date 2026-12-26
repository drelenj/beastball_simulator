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
  return rated(p, Rating::ThrowPower, skill(a.ratings, Rating::ThrowPower)) *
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
  // A previous catch may have flexed the elbow. The hand's
  // instantaneous z projection is not the available arm length.
  double len = b.standing_reach - arm.from[2];
  auto wrist = hand.to[2] == b.standing_reach ? arm.to[2] - arm.from[2]
                                              : len * (1 - p["hand_fraction"]);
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
  return {base, add(base, scale(axis, wrist)), add(base, scale(axis, len)),
          b.velocity};
}
double Throwing::dispersion(double accuracy, double fraction,
                            double speed) const {
  return deg * (p["aim_deg"] + p["accuracy_deg"] * (1 - accuracy)) *
         (p["precision"] + p["speed_cost"] * fraction) *
         (1 + p["run_cost"] * speed / rated(p, Rating::Speed));
}
detail::Motion detail::motion(const Rules &p, const Ratings &ratings,
                              Vec approach, const Request &q) {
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
  double share = u / rated(p, Rating::Speed);
  if (q.mode == ThrowMode::Planted) {
    // Brake along the current bearing until its component toward the
    // target fits the plant. No brake is needed across or retreating.
    double projection = std::min(along, p["plant_limit"]);
    double fraction = along > projection ? projection / along : 1;
    Tick brake = 0;
    if (fraction < 1) {
      double decel = rated(p, Rating::Deceleration, skill(ratings, Rating::Deceleration));
      if (!(decel > 0))
        throw std::invalid_argument("no braking capacity");
      brake = ticks(u * (1 - fraction) / decel);
    }
    Vec entry = {approach[0] * fraction, approach[1] * fraction, approach[2]};
    double gain = std::max(0., projection) / (p["plant_divisor"] * rated(p, Rating::Speed));
    double keep = p["plant_keep"];
    return {scale(entry, keep),
            1 + gain,
            1 + share * fraction * keep * p["plant_cost"] * cost,
            ticks(p["plant_s"]),
            brake,
            entry};
  }
  return {approach, 1 - share * (p["run_loss"] + p["away_loss"] * fade),
          1 + share * cost, 0};
}

Delivery Throwing::launch(const Athlete &a, Request q, Random *aim,
                          Random *pace, Random *rate, Random *axis) const {
  return detail::motor(*this, a, q,
                       detail::motion(p, a.ratings, a.body.velocity, q), aim,
                       pace, rate, axis);
}

Delivery detail::motor(const Throwing &model, const Athlete &a, Request q,
                       Motion step, Random *aim, Random *pace, Random *rate,
                       Random *axis) {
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
  double touch_loss = 1 - skill(a.ratings, Rating::Touch);
  double spin_max = p["spin_max"];
  if (!(q.spin_rate >= 0 && q.spin_rate <= spin_max))
    throw std::invalid_argument("spin rate");
  Vec spin{};
  double rate_sd = 0, axis_sd = 0;
  if (q.spin_rate > 0) {
    if (!std::isfinite(norm(q.spin_axis)))
      throw std::invalid_argument("spin axis");
    auto pole = unit(q.spin_axis);
    rate_sd = q.spin_rate * (p["spin_sd"] + p["spin_touch"] * touch_loss);
    axis_sd = deg * (p["axis_deg"] + p["axis_touch_deg"] * touch_loss);
    double rate_value = q.spin_rate;
    if (rate)
      rate_value += normal(*rate) * rate_sd;
    if (axis && !exact_execution) {
      double tilt = normal(*axis) * axis_sd;
      double bearing = axis->random() * 2 * std::numbers::pi;
      pole = unit(around(pole, tilt, bearing));
    }
    spin = scale(pole, rate_value);
  }
  double share = step.factor * (1 - p["spin_cost"] * q.spin_rate / spin_max);
  double speed = q.speed * share, ceiling = limit * share;
  // Effort is the intended arm speed as a fraction of this release's
  // capacity, before Touch noise and before adding the body velocity.
  if (!(ceiling > 0))
    throw std::invalid_argument("no release capacity");
  const double effort = speed / ceiling;
  double sigma = model.dispersion(ta, effort, 0) * step.movement * mult;
  double sd = speed * (p["speed_sd"] + p["touch_sd"] * touch_loss);
  if (aim) {
    q.azimuth += sigma * normal(*aim);
    q.elevation += sigma * normal(*aim);
  }
  if (pace)
    speed = std::clamp(speed + sd * normal(*pace), 0., ceiling);
  auto relative = scale(direction(q.azimuth, q.elevation), speed);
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
          step.movement,
          step.brake,
          spin,
          rate_sd,
          axis_sd,
          ceiling};
}
Windup Windup::begin(const Athlete &a, Request q, Tick now, const Throwing &t) {
  auto d = t.launch(a, q);
  auto braked = now + d.brake, planted = braked + d.plant,
       loaded = planted + d.load;
  return {q,       a.id, loaded, loaded + d.action,
          planted, now,  braked, a.body.velocity};
}
std::optional<Delivery> Windup::finish(Athlete &a, Tick now, const Throwing &t,
                                       Cycle &c) {
  if (a.id != actor || ended)
    throw std::logic_error("inactive windup");
  if ((!releasing && pinned(a.body, request.left)) ||
      a.body.pose == Pose::Empty || a.body.prone || a.body.diving) {
    ended = true;
    return {};
  }
  if (request.mode == ThrowMode::Planted && !blocked) {
    auto step = detail::motion(t.p, a.ratings, approach, request);
    if (now < braked) {
      double f = double(now - start) / double(braked - start);
      a.body.velocity = add(approach, scale(sub(step.entry, approach), f));
      return {};
    }
    if (now < planted) {
      a.body.velocity = step.entry;
      return {};
    }
    a.body.velocity = step.body;
    blocked = true;
  }
  if (now < loaded)
    return {};
  if (a.body.pose != Pose::Extended)
    a.body.pose = Pose::Loaded;
  // Only a motor that actually crossed the loaded boundary before
  // the grip arrived may finish. A scheduled release alone is insufficient.
  if (now < release) {
    releasing = true;
    return {};
  }
  ended = true;
  auto step = detail::motion(t.p, a.ratings,
                             blocked ? approach : a.body.velocity, request);
  auto release_body = a;
  if (releasing)
    (request.left ? release_body.body.left_pinned
                  : release_body.body.right_pinned) = false;
  auto d = detail::motor(
      t, release_body, request, step, &c.stream("throw.aim", actor),
      &c.stream("throw.touch", actor),
      request.spin_rate ? &c.stream("throw.spin.rate", actor) : nullptr,
      request.spin_rate ? &c.stream("throw.spin.axis", actor) : nullptr);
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
