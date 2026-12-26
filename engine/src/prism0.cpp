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
  return (p[palm ? "palm_floor" : "strike_floor"] +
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
  // Lowering shortens the projected supporting leg. The same share
  // limits effective stride in the motor. Include the forward lean.
  if (height < 0) {
    Bend bend(l.p);
    const double depth=bend.needed(b,x[2]-b.position[2],0,l.flight.material.diameter/2);
    double down=bend.down*std::max(0.,depth-b.stoop);
    double settle=(b.standing_reach-shoulder)/l.c.palm_speed;
    if(depth>0 && dt>=down+settle) {
      double stride=sine(std::numbers::pi/2-bend.knee*depth/2);
      auto low=bend.shoulder(b,depth);
      double range=travel(own,delta,dt-(down/2+settle)*(1-stride));
      double left=std::max(0., gap-range-low[0]);
      consider(Skill::Stoop,radius-quadrature(left,x[2]-b.position[2]-low[2]),
               dt-down-settle,bend.up*depth);
    }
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
// Set before the incoming surface can reach the fingertips. At low
// relative speed that is appreciably earlier than centre coincidence.
double scoop_lead(const Body &b, const League &l, Vec v) {
  const auto arm=b.standing_reach-b.parts[size_t(Part::LArm)].from[2];
  const double surface=(arm*l.c.hand_share+l.flight.material.diameter)/2;
  return surface/std::max(norm(v),surface/Bend(l.p).down);
}
// An overtaking ball and the spine cannot occupy the same lane.
// Leave the incident line clear on the gaze side of the head.
Vec shoulder_lane(const Body &b, Vec target, Vec incoming,const League &l) {
  auto dx=horizontal(sub(target,b.position));
  auto ray=horizontal(incoming);
  if (!norm(ray) || dot(ray,b.velocity)<=0) return {};
  auto side=Vec{-ray[1],ray[0],0};
  side=scale(side,1/norm(ray));
  auto clearance=b.parts[size_t(Part::Torso)].radius+l.flight.material.diameter/2;
  if (std::abs(dot(side,dx))>=clearance || dot(dx,ray)<0) return {};
  auto sign=dot(direction(b.gaze.angle,0),side)<0 ? -1 : 1;
  return sub(dx,scale(side,sign*clearance));
}
void Motor::stride(contact::Player &u, Tick now, const League &l,
                   const Limits &limits, Command cmd) {
  auto &b = u.a.body;
  movement_mode = "forward";
  if (matching && (action.family == Family::Mark ||
                   (action.family == Family::Zone && action.play == "deep"))) {
    if (!norm(cover_request))
      movement_mode = "hold";
    else if (cmd.mode == Mode::Back)
      movement_mode = "back";
    else if (cmd.mode == Mode::Shuffle)
      movement_mode = "shuffle";
    else if (std::abs(rad(cmd.torso - bearing(cover_request))) >
             footwork::Steps::epsilon)
      movement_mode = "open";
  }
  if (!action.route_seconds && !matching && !b.diving && !b.prone && !cmd.jump && action.contest == Action::Leave &&
      action.hand == contact::Act::Passive && !pending) {
    // Compare metres available over the run still ahead. Judged over one
    // decision interval, turning round never pays for itself and a man
    // facing the wrong way would run backwards for the whole route. The
    // fixation is needed again at every decision, so looking away costs
    // its recovery each time.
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
    const double run = std::max(
        dt, limits.top ? norm(horizontal(sub(action.target, b.position))) /
                             limits.top
                       : dt);
    const double off = std::abs(wrap(cmd.direction - b.torso.angle));
    const double quarter = std::numbers::pi / 2;
    const double entry_share =
        off < quarter ? 1 - (1 - limits.shuffle) * off / quarter
                      : limits.shuffle + (limits.back - limits.shuffle) *
                                             (off - quarter) / quarter;
    auto consider = [&](double angle, Mode mode, double share,
                        const char *name) {
      auto turn = std::abs(wrap(angle - b.torso.angle));
      auto lost =
          std::max(0., std::abs(wrap(cmd.gaze - angle)) - limits.gaze_range);
      double turn_s = limits.torso ? turn / limits.torso : run;
      // Metres while turning, at the mean of both gaits, then at the new.
      turn_s = std::min(run, turn_s);
      double score = (share + entry_share) / 2 * turn_s +
                     share * (run - turn_s) -
                     share * run * std::min(1., lost / (limits.gaze * dt));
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
  if (stepping && planted < 0 && !u.d.grounded && !u.d.leg_pin &&
      !u.d.held && !u.d.spent && !u.d.falling && !u.air() &&
      !cmd.jump && !b.diving && !b.prone && b.jump == Jump::Grounded &&
      u.d.move == contact::Move::None) {
    if (now < selling_until && (action.family==Family::Run || action.family==Family::Carry))
      cmd.torso = cmd.direction + sell_yaw;
    cmd=footwork::steer(feet,b,limits,cmd);
  } else {
    feet.remaining=0;
    selling_until=-1;
  }
  if (planted < 0 || u.d.grounded || u.d.leg_pin || u.d.falling || 
      u.air()) {
    planted = -1;
    // Bending is how he takes a low ball, whatever form he chose on his
    // feet. He goes only as low as the ball asks.
    Bend bend(l.p);
    const bool receiving=action.contest==Action::Catch && now>=hands_since &&
      !action.jump && !action.dive && !action.lunge;
    const double depth=no_bend ? 0. : full_bend ? 1. : action.stoop || receiving
      ? bend.needed(b,aim[2]-b.position[2],
          dot(sub(aim,b.position),direction(b.torso.angle+std::numbers::pi/2,0)),
          l.flight.material.diameter/2) : 0;
    if(depth>0 || b.stoop>0) {
      const bool down=depth>0 && !u.d.falling && !u.d.grounded &&
        !b.prone && !b.diving && !u.air() && !cmd.jump && !u.d.crouch &&
        secs(meeting-now)<=bend.down*depth+
          (aim[2]<=b.position[2]+l.flight.material.diameter/2 &&
           norm(horizontal(b.velocity))<=limits.top*sine(std::numbers::pi/2-bend.knee/2) ?
           scoop_lead(b,l,incoming_path):0)+(b.standing_reach-b.parts[size_t(Part::LArm)].from[2])/l.c.palm_speed;
      bend.apply(b,down ? (b.stoop<depth ? std::min(depth,b.stoop+limits.dt/bend.down)
                                         : std::max(depth,b.stoop-limits.dt/bend.up))
                        : b.stoop-limits.dt/bend.up);
      if(down && norm(horizontal(sub(aim,b.position)))>0)
        cmd.gaze=bearing(sub(aim,b.position));
      auto low=limits;
      low.top*=sine(std::numbers::pi/2-bend.knee*b.stoop/2);
      // A latched speed can exceed the new gait ceiling. move() takes
      // an explicit negative drive literally, even a one-ulp request.
      // Ask for the deceleration needed, subject to the usual traction.
      auto excess=norm(horizontal(u.d.reference))-low.top*(cmd.holding_set?low.set_run:1);
      if(excess>0 && low.brake>0)
        cmd.drive=std::min(cmd.drive,-std::min(1.,excess/(low.dt*low.brake)));
      contact::locomote(l.law,u,low,cmd);
    } else contact::locomote(l.law, u, limits, cmd);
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

namespace cx::decision {
// Project each wrist on the feasible arm sphere. The common ball point
// must be on the incoming side, with room for BOTH trailing wrists.
// Prefer an exact centre; keep the best tangency on the incoming branch
// if only a capture edge can reach. No random ticket enters this solve.
std::optional<Interception> receive_path(const Body &b, const League &l,
                                         std::span<const State> path, Hold hold,
                                         bool left, bool incline, bool first_edge) {
  Handling h{l.p};
  Attempt q{};
  q.placed = true;
  auto arms = h.arms(b, q);
  std::optional<Interception> edge;
  auto window = hold == Hold::One ? l.p["one_window"] : l.c.two_window;
  auto centre = scale(add(arms[0].shoulder, arms[1].shoulder), 1. / 2);
  for (size_t j = 0; j < path.size(); ++j) {
    auto &x = path[j];
    // An off-centre catch before the ball bounces is taken. A cleaner one
    // off the turf is no reason to pull the hands away from it.
    if (edge && j && path[j - 1].v[2] < 0 && x.v[2] > 0)
      break;
    auto v = sub(x.v, b.velocity);
    if (!norm(v))
      continue;
    auto t = j * l.law.dt;
    auto at = sub(x.p, scale(b.velocity, t));
    if (dot(sub(at, centre), v) > 0)
      continue;
    auto front = scale(unit(v), -1);
    double miss = 0;
    // The incoming direction need not coincide with the hand axis.
    // Stay strictly inside the palm cone. For each candidate normal
    // minimise the larger wrist extension, never the mean. Prefer the
    // smallest tilt when two angles give full extension.
    auto facing = front;
    if (incline) {
      const double length =
          b.standing_reach - b.parts[size_t(Part::LArm)].from[2];
      if (norm(sub(at, centre)) >
          length + window + norm(sub(centre, arms[0].shoulder)))
        continue;
      const double half = length * l.c.hand_share / 2;
      auto excess = [&](Vec n) {
        double need = 0;
        for (int i = 0; i < 2; i++)
          if (hold != Hold::One || i != left)
            need = std::max(
                need, norm(sub(sub(at, scale(n, half)), arms[i].shoulder)));
        return std::max(0., need - (length - 2 * half));
      };
      double best = excess(front);
      const auto limit = l.p["palm_cos"];
      for (auto pivot : {centre, arms[0].shoulder, arms[1].shoulder}) {
        if (!best)
          break;
        auto delta = sub(at, pivot);
        auto tangent = sub(delta, scale(front, dot(delta, front)));
        if (!norm(tangent))
          continue;
        tangent = unit(tangent);
        constexpr int count = std::numeric_limits<double>::digits;
        for (int n = 1; n < count; n++) {
          double cosine = 1 - (1 - limit) * n / count;
          auto candidate = add(scale(front, cosine),
                               scale(tangent, std::sqrt(1 - cosine * cosine)));
          auto cost = excess(candidate);
          if (cost < best) {
            best = cost;
            facing = candidate;
          }
          if (!best)
            break;
        }
      }
    }
    for (int i = 0; i < 2; ++i) {
      if (hold == Hold::One && i == left)
        continue;
      auto length = b.standing_reach -
                    b.parts[size_t(i ? Part::RArm : Part::LArm)].from[2];
      auto palm = length * l.c.hand_share;
      auto wrist = sub(at, scale(facing, palm / 2));
      auto old = scale(add(arms[i].tip, arms[i].wrist), 1. / 2);
      miss =
          std::max({miss, norm(sub(wrist, arms[i].shoulder)) - (length - palm),
                    norm(sub(at, old)) - t * l.c.palm_speed});
    }
    if (miss <= window && (!edge || miss < edge->residual))
      edge = Interception{j, x.p, v, miss, facing};
    if (!miss || (first_edge && edge))
      break;
  }
  return edge;
}
// The acceleration envelope is an upper bound. Actual steering, braking
// and contact remain subject to the movement integrator. With no feasible
// sample retain the least shortfall rather than chasing a past position.
Interception pursuit_path(const Body &b, const Limits &k,
                          std::span<const Vec> path, double reach) {
  if (path.empty())
    throw std::invalid_argument("empty pursuit");
  auto speed = norm(horizontal(b.velocity));
  double run = 0;
  Interception best{0, {}, {}, std::numeric_limits<double>::infinity()};
  for (size_t i = 0; i < path.size(); ++i) {
    auto d = horizontal(sub(path[i], b.position));
    double miss = norm(d) - run - reach;
    if (miss < best.residual)
      best = {i, path[i], {}, miss};
    if (miss <= 0)
      break;
    double next = k.top
                      ? speed + k.dt * k.drive * std::max(0., 1 - speed / k.top)
                      : speed;
    run += (next + speed) * k.dt / 2;
    speed = next;
  }
  return best;
}
} // namespace cx::decision
