#include "menu.hpp"
namespace cx::decision {
double step_length(const Athlete &a, const League &l) {
  const auto &leg = a.body.parts[size_t(Part::LLeg)];
  return norm(sub(leg.to, leg.from)) *
         (l.law.step_base +
          l.law.step_balance * skill(a.ratings, Rating::Balance));
}
double placement_sd(const Ratings &r, Rating key, const Rules &p) {
  bool palm = key == Rating::Catching;
  return p["lambda_L"] *
         (p[palm ? "palm_floor" : "strike_floor"] +
          p[palm ? "palm_loss" : "strike_loss"] * (1 - skill(r, key)));
}
Vec execution_error(Random &r, double sd) {
  return {sd * normal(r), sd * normal(r), sd * normal(r)};
}
// Compare a common meeting point and time in shoulder coordinates. The
// capture radius is applied once. An infeasible point can still be chased
// on foot, but cannot commit the body to an irreversible launch.
ReachPlan reach_plan(const Athlete &a, const League &l, const Limits &k,
                     const Racer &own, Vec x, double dt, bool pin,
                     Forms *forms) {
  auto &b = a.body;
  double shoulder = b.parts[size_t(Part::LArm)].from[2];
  double radius =
      (b.standing_reach - shoulder) * (1 - l.c.hand_share / 2) + l.c.two_window;
  auto delta = horizontal(sub(x, b.position));
  double gap = norm(delta), run = travel(own, delta, dt);
  double height = x[2] - b.position[2] - shoulder;
  auto margin = [&](double reach, double rise) {
    return radius - quadrature(std::max(0., gap - reach), height - rise);
  };
  ReachPlan best{Skill::Run, margin(run, 0), 0, 0};
  if (forms && best.margin >= 0)
    forms->available[forms->count++] = best;
  if ((!forms && best.margin >= 0) || pin || b.diving || b.prone ||
      b.jump != Jump::Grounded)
    return best;
  double step = l.law.step_time;
  auto consider = [&](Skill skill, double slack, double launch,
                      double recovery) {
    if (forms && slack >= 0)
      forms->available[forms->count++] = {skill, slack, launch, recovery};
    if (slack >= 0 && (best.margin < 0 || recovery < best.recovery))
      best = {skill, slack, launch, recovery};
  };
  if (dt >= step && std::abs(height) <= radius) {
    double before = travel(own, delta, dt - step);
    double speed =
        dt == step ? std::max(0., dot(horizontal(own.velocity), axis(delta)))
                   : before / (dt - step);
    double drift = step * speed * (1 + l.c.exit_share) / 2;
    consider(Skill::Lunge, margin(before + drift + step_length(a, l), 0),
             dt - step, step);
  }
  double up = std::sqrt(2 * k.leap / k.gravity);
  if (height > 0 && up > 0) {
    double air = std::min(dt, up);
    // Solve the ascending branch. A lower target needs a later takeoff.
    if (height < k.leap)
      air = std::min(air, up - std::sqrt(2 * (k.leap - height) / k.gravity));
    double before = travel(own, delta, dt - air);
    double coast = std::max(0., dot(own.velocity, axis(delta)));
    if (dt > air)
      coast = std::max(coast, before / (dt - air));
    consider(Skill::Jump,
             margin(before + air * coast, k.gravity * air * (up - air / 2)),
             dt - air, 2 * up - air);
  }
  double floor = b.parts[size_t(Part::Torso)].radius;
  double fall = std::sqrt(2 * std::max(0., b.com_height - floor) / k.gravity);
  if (fall > 0 && dt >= fall && std::abs(x[2] - floor) <= radius) {
    double travel_before = travel(own, delta, dt - fall);
    double left = gap - travel_before - k.dive_share * k.gravity * up * fall;
    double slack =
        radius - quadrature(std::max(0., left - (shoulder - b.com_height)),
                            x[2] - floor);
    consider(Skill::Dive, slack, dt - fall, secs(k.rise) + fall);
  }
  return best;
}
// A support step uses a fixed direction, smooth extension with zero
// endpoint speed, and a linear reduction of the entry gait. Leave any
// externally imposed impulse in the velocity error, not the reference.
void Motor::stride(contact::Player &u, Tick now, const League &l,
                   const Limits &limits, Command cmd) {
  auto &b = u.a.body;
  movement_mode = "forward";
  if (!b.diving && !b.prone && !cmd.jump && action.contest == Action::Leave &&
      action.hand == contact::Act::Passive && !pending) {
    // Compare metres available in a decision interval. Credit the
    // time saved by retaining the selected fixation through the turn.
    auto wrap = [](double x) {
      return x -
             2 * std::numbers::pi *
                 std::floor((x + std::numbers::pi) / (2 * std::numbers::pi));
    };
    auto dt = secs(l.c.clocks(u.a.ratings).cadence);
    auto diff = wrap(cmd.gaze - cmd.direction);
    auto hip = wrap(cmd.direction + diff -
                    std::clamp(diff, -limits.gaze_range, limits.gaze_range));
    double best = -std::numeric_limits<double>::infinity();
    auto consider = [&](double angle, Mode mode, double share,
                        const char *name) {
      auto turn = std::abs(wrap(angle - b.torso.angle));
      auto lost =
          std::max(0., std::abs(wrap(cmd.gaze - angle)) - limits.gaze_range);
      double turn_s = limits.torso ? turn / limits.torso : dt;
      double useful =
          dt - std::min(dt, turn_s) * (1 - share) - lost / limits.gaze;
      double score =
          share * useful - std::min(dt, turn_s) * (1 - limits.shuffle);
      if (score > best) {
        best = score;
        cmd.torso = angle;
        cmd.mode = mode;
        movement_mode = name;
      }
    };
    if (cmd.drive <= 0) {
      cmd.torso = b.torso.angle + wrap(cmd.gaze - b.torso.angle) -
                  std::clamp(wrap(cmd.gaze - b.torso.angle), -limits.gaze_range,
                             limits.gaze_range);
      movement_mode = "hold";
    } else {
      consider(cmd.direction, Mode::Forward, 1, "forward");
      consider(hip, Mode::Forward,
               1 - (1 - limits.shuffle) * std::abs(wrap(hip - cmd.direction)) /
                       (std::numbers::pi / 2),
               "open");
      consider(cmd.direction + std::numbers::pi, Mode::Back, limits.back,
               "back");
      for (auto side : {1, -1})
        consider(cmd.direction + side * std::numbers::pi / 2, Mode::Shuffle,
                 limits.shuffle, "shuffle");
    }
  }
  if (planted < 0 || u.d.grounded || u.d.leg_pin || u.d.falling || u.d.frozen ||
      u.air()) {
    planted = -1;
    contact::locomote(l.law, u, limits, cmd);
    return;
  }
  auto dt = limits.dt, duration = l.law.step_time;
  double t = fraction(secs(now - planted) / duration),
         next = fraction(t + dt / duration);
  auto step = [&](double f) { return f * f * (1 + 2 * (1 - f)); };
  auto travel = [&](double f) {
    return scale(entry, 1 - (1 - l.c.exit_share) * f);
  };
  Vec error = sub(horizontal(b.velocity), residual);
  Vec moved =
      add(scale(add(travel(t), travel(next)), dt / 2),
          scale(step_direction, step_distance * (step(next) - step(t))));
  auto pos = add(b.position, add(moved, scale(error, dt)));
  b.velocity = {};
  cmd.jump = false;
  cmd.drive = 0;
  move(b, limits, cmd);
  b.position = pos;
  residual = add(travel(next),
                 scale(step_direction, step_distance * (2 + 2 + 2) * next *
                                           (1 - next) / duration));
  b.velocity = add(residual, error);
  u.d.reference = residual;
  if (next >= 1)
    planted = -1;
}
} // namespace cx::decision
