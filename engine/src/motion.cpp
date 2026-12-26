#include "cx/motion.hpp"
#include <numbers>
namespace cx {
constexpr double pi = std::numbers::pi, degree = pi / 180;
double skill(const Ratings &r, Rating k) {
  return r.value.at(size_t(k)).value();
}
// Published maps, including their intercepts. A negative throw ceiling
// represents no capacity. The caller may omit the rating for the maximum.
double rated(const Rules &p, Rating axis, double rating) {
  auto line = [&](const char *a, const char *b) {
    return p[a] + rating * p[b];
  };
  switch (axis) {
  case Rating::Speed:
    return line("top_a", "top_b");
  case Rating::Acceleration:
    return line("drive_a", "drive_b");
  case Rating::Deceleration:
    return line("brake_a", "brake_b");
  case Rating::Agility:
    return line("lateral_a", "lateral_b");
  case Rating::Jump:
    return std::max(p["leap_min"], line("leap_a", "leap_b"));
  case Rating::ThrowPower:
    return std::max(0., line("throw_a", "throw_b"));
  default:
    throw std::invalid_argument("not a physical map");
  }
}
void build_body(Body &b, const Rules &p) {
  double h = b.height, m = b.mass, w = b.arm_span;
  if (!(h >= p["min_height"] && h <= p["max_height"] && b.standing_reach > 0 &&
        m > 0 && std::isfinite(m + w + b.standing_reach)))
    throw std::invalid_argument("body dimensions");
  // Reconcile height-based and overhead measurements with equal weight.
  double breadth = p["shoulder_width"] * h, length = (w - breadth) / 2;
  double shoulder = (h * p["shoulder"] + (b.standing_reach - length)) / 2,
         hip = p["hip"] * h;
  if (!(length > 0 && shoulder > hip && shoulder < h))
    throw std::invalid_argument("invalid span/reach");
  b.centre_of_mass = {};
  auto segment = [&](Part part, Vec start, Vec end, double mass) {
    double span = std::hypot(end[0] - start[0], end[1] - start[1], end[2] - start[2]);
    double radius = std::sqrt(mass * m / (p["body_density"] * std::numbers::pi * span));
    b.parts[size_t(part)] = {start, end, {}, radius, mass * m};
    for (int i = 0; i < 3; i++)
      b.centre_of_mass[i] += mass * (start[i] + end[i]) / 2;
  };
  segment(Part::Head, {0, 0, shoulder}, {0, 0, h}, p["head"]);
  segment(Part::Torso, {0, 0, hip}, {0, 0, shoulder}, p["trunk"]);
  for (int i = 0; i < 2; i++) {
    double sign = i ? 1 : -1, y = sign * breadth / 2,
           z = shoulder + length * (1 - p["hand_fraction"]),
           leg = sign * h * p["hip_width"] / 2;
    segment(i ? Part::RArm : Part::LArm, {0, y, shoulder}, {0, y, z}, p["arm"]);
    segment(i ? Part::RHand : Part::LHand, {0, y, z}, {0, y, shoulder + length},
            p["hand"]);
    segment(i ? Part::RLeg : Part::LLeg, {0, leg, hip}, {0, leg, 0}, p["leg"]);
    segment(i ? Part::RFoot : Part::LFoot, {0, leg, 0},
            {h * p["foot_length"], leg, 0}, p["foot"]);
    b.hand_height[i] = shoulder + length;
  }
  b.standing_reach = b.hand_height[0];
  b.eye_height = shoulder + (h - shoulder) * p["eye_in_head"];
  b.com_height = b.centre_of_mass[2];
}
// Sagittal two-link legs, equal thigh/shin lengths from knee_share.
// Keep the feet planted and the neck upright. Joint offsets, rather
// than the player's world origin, carry the translation of the chest.
Bend::Bend(const Rules &p)
    : knee(p["stoop_knee_deg"]*degree), lean(p["stoop_hip_deg"]*degree-knee/2),
      down(p["stoop_down"]), up(p["stoop_up"]), dt(p["tick_us"]/second),
      hand(p["hand_fraction"]) {}
double Bend::needed(const Body &b, double height, double side, double ball_radius) const {
  const auto &arm=b.parts[size_t(Part::LArm)].from;
  double palm=(b.standing_reach-arm[2])*(1-hand/2);
  // Both palms go to the ball. The far shoulder has the longer way.
  double across=std::abs(side)+std::abs(arm[1]);
  double clear=b.parts[size_t(Part::Torso)].radius+ball_radius;
  double drop=std::sqrt(std::max(0.,palm*palm-clear*clear-across*across));
  if(shoulder(b,0)[2]-height<=drop) return 0;
  if(shoulder(b,1)[2]-height>=drop) return 1;
  double low=0, high=1;
  // Halve to the resolution of one motor tick of the descent.
  while((high-low)*down>dt) {
    double mid=(low+high)/2;
    (shoulder(b,mid)[2]-height>drop ? low : high)=mid;
  }
  return high;
}
Vec Bend::shoulder(const Body &b, double f) const {
  const auto &t=b.parts[size_t(Part::Torso)];
  auto cosine=[](double x){return sine(std::numbers::pi/2-x);};
  double leg=t.from[2]/cosine(knee*b.stoop/2);
  double trunk=std::hypot(t.to[0],t.to[2]-t.from[2]);
  return {trunk*sine(f*lean),0,leg*cosine(f*knee/2)+trunk*cosine(f*lean)};
}
void Bend::apply(Body &b,double f) const {
  f=std::clamp(f,0.,1.);
  b.bend_velocity={};
  for(auto part:{Part::Torso,Part::Head}) b.parts[size_t(part)].velocity={};
  if(f==b.stoop)return;
  auto &t=b.parts[size_t(Part::Torso)];
  auto next=shoulder(b,f);
  auto leg=t.from[2]/sine(std::numbers::pi/2-knee*b.stoop/2);
  auto hip=leg*sine(std::numbers::pi/2-knee*f/2);
  for (auto side:{Part::LLeg,Part::RLeg}) {
    auto &s=b.parts[size_t(side)];
    s.from[2]=hip;
    s.elbow={leg*sine(knee*f/2)/2,0,0};
  }
  for(auto part:{Part::Head,Part::LArm,Part::LHand,Part::RArm,Part::RHand}){
    auto &s=b.parts[size_t(part)];
    for(int i:{0,2}){
      double d=next[i]-t.to[i];
      s.from[i]+=d; s.to[i]+=d;
    }
  }
  if(f>0){
    for(int i:{0,2}) {
      auto v=(next[i]-t.to[i])/dt;
      b.bend_velocity[i]=v;
      b.parts[size_t(Part::Head)].velocity[i]=v;
      t.velocity[i]=(v+(i==2?(hip-t.from[2])/dt:0))/2;
    }
  }
  double dz=next[2]-t.to[2];
  b.eye_height+=dz;
  b.eye_forward=next[0];
  b.standing_reach+=dz;
  for(auto &h:b.hand_height)h+=dz;
  t.from[2]=hip; t.to=next;
  b.centre_of_mass={};
  for(auto &s:b.parts)
    for(int i:{0,1,2})
      b.centre_of_mass[i]+=s.mass*(s.from[i]+s.to[i])/(2*b.mass);
  b.com_height=b.centre_of_mass[2];
  b.stoop=f;
}
Timing timing(const Ratings &r, const Rules &p) {
  double scale = 1 + p["spread"] * (p["centre"] - skill(r, Rating::Reaction));
  auto tick = [](double x) { return ms * std::llround(x); };
  return {tick(p["sense_ms"]), tick(p["cadence_ms"] * scale),
          tick(p["response_ms"] * scale),
          tick(p["reflex_ms"] * (1 - skill(r, Rating::Reflex)))};
}
Limits::Limits(const Ratings &r, const Rules &p)
    : gaze_range(p["gaze_range_deg"] * degree), dt(p["tick_us"] / second),
      top(rated(p, Rating::Speed, skill(r, Rating::Speed))),
      drive(rated(p, Rating::Acceleration, skill(r, Rating::Acceleration))),
      brake(rated(p, Rating::Deceleration, skill(r, Rating::Deceleration))),
      side(rated(p, Rating::Agility, skill(r, Rating::Agility))),
      torso(p["torso_deg"] * degree * skill(r, Rating::Agility)),
      gaze(p["gaze_deg"] * degree), back(p["back"]), shuffle(p["shuffle"]),
      balance(skill(r, Rating::Balance)), gravity(p["gravity"]),
      leap(rated(p, Rating::Jump, skill(r, Rating::Jump))),
      rise(std::llround(p["rise_s"] * second)), dive_share(p["dive_share"]),
      set_run(p["set_run"]), ground_accel(p["gravity"]*p["mu_run"]),
      walk(std::sqrt(p["gravity"] * p["hip"] * p["avg_height"] / 2)) {}
static double wrap(double x) {
  return x - 2 * pi * std::floor((x + pi) / (2 * pi));
}
// Fixed evaluation order for cross-platform bit reproducibility.
double sine(double x) {
  x = wrap(x);
  if (x > pi / 2)
    x = pi - x;
  if (x < -pi / 2)
    x = -pi - x;
  double term = x, sum = x;
  for (int n = 2; n <= sine_terms; n += 2) {
    term *= -x * x / (n * (n + 1));
    sum += term;
  }
  return sum;
}
static void turn(Heading &h, double goal, double limit, double dt) {
  double delta = std::clamp(wrap(goal - h.angle), -limit * dt, limit * dt);
  h.rate = delta / dt;
  h.angle = wrap(h.angle + delta);
}
void move(Body &b, const Limits &l, Command c) {
  double dt = l.dt;
  turn(b.torso, c.torso, l.torso, dt);
  // Limit the requested rotation on the continuous hip-relative arc.
  // Crossing the forbidden rear sector via the shortest yaw is illegal.
  double current = wrap(b.gaze.angle - b.torso.angle);
  double goal =
      std::clamp(wrap(c.gaze - b.torso.angle), -l.gaze_range, l.gaze_range);
  auto delta = std::clamp(goal - current, -l.gaze * dt, l.gaze * dt);
  b.gaze.rate = delta / dt;
  b.gaze.angle = wrap(b.gaze.angle + delta);
  auto &v = b.velocity;
  if (b.prone) {
    b.rise_remaining -= ms;
    if (b.rise_remaining <= 0) {
      b.prone = false;
      b.jump = Jump::Grounded;
      b.dive_tilt = 0;
      b.hand_height.fill(b.standing_reach);
    }
    return;
  }
  if (b.diving) {
    const double floor = b.parts[size_t(Part::Torso)].radius;
    const double fall = b.com_height - floor;
    const double h = (1 - b.dive_tilt) * fall;
    const double t = std::min(
        dt, (v[2] + std::sqrt(v[2] * v[2] + 2 * l.gravity * h)) / l.gravity);
    for (int i = 0; i < 2; i++)
      b.position[i] += t * v[i];
    b.dive_tilt =
        std::clamp(b.dive_tilt + t * (l.gravity * t / 2 - v[2]) / fall, 0., 1.);
    v[2] -= l.gravity * t;
    b.jump = Jump::Airborne;
    if (t < dt || b.dive_tilt >= 1) {
      b.diving = false;
      b.prone = true;
      b.jump = Jump::Landing;
      b.dive_tilt = 1;
      b.rise_remaining = l.rise;
      v = {};
    }
    b.hand_height.fill((1 - b.dive_tilt) * b.standing_reach +
                       b.dive_tilt * floor);
    return;
  }
  if (b.jump == Jump::Landing)
    b.jump = Jump::Grounded;
  if (b.jump == Jump::Grounded && c.jump && l.leap > 0) {
    b.jump = Jump::Takeoff;
    v[2] = std::sqrt(2 * l.gravity * l.leap);
  }
  if (b.jump != Jump::Grounded) {
    if (b.position[2] > 0)
      b.jump = Jump::Airborne;
    b.position[2] += v[2] * dt - l.gravity * dt * dt / 2;
    v[2] -= l.gravity * dt;
    if (b.position[2] <= 0) {
      v[2] = 0;
      b.position[2] = 0;
      b.jump = Jump::Landing;
    }
    if (b.hurdle_lift>0) {
      // Flex at hip and knee. Each half-link keeps its own length.
      double f=b.hurdle_lift*std::clamp(b.position[2]/l.leap,0.,1.);
      for(bool left:{false,true}){
        auto &leg=b.parts[size_t(left?Part::LLeg:Part::RLeg)];
        auto &foot=b.parts[size_t(left?Part::LFoot:Part::RFoot)];
        double L=leg.from[2], lift=f*L;
        leg.to[2]=foot.from[2]=foot.to[2]=lift;
        double forward=L*std::sqrt(f*(1-f));
        double length=foot.to[0]-foot.from[0];
        leg.to[0]=foot.from[0]=forward;
        foot.to[0]=forward+length;
        leg.elbow={forward/2,0,lift/2};
      }
      if(b.jump==Jump::Landing)b.hurdle_lift=0;
    }
    for (int i = 0; i < 2; i++) {
      b.position[i] += v[i] * dt;
      b.hand_height[i] = b.standing_reach + b.position[2];
    }
    return;
  }
  double speed = std::sqrt(v[0] * v[0] + v[1] * v[1]);
  double hip = std::abs(wrap(b.travel.angle - b.torso.angle));
  double fraction = hip < pi / 2 ? 1 - (1 - l.shuffle) * hip / (pi / 2)
                                 : l.shuffle + (l.back - l.shuffle) *
                                                   (hip - pi / 2) / (pi / 2);
  double cap = l.top * std::min(fraction, c.mode == Mode::Forward ? 1.
                                          : c.mode == Mode::Back  ? l.back
                                                                  : l.shuffle);
  if (c.holding_set)
    cap *= l.set_run;
  double request = std::clamp(c.drive, -1., 1.);
  double a = request < 0   ? request * l.brake
             : speed > cap ? -std::min(l.brake, (speed - cap) / dt)
             : cap > 0     ? request * l.drive * (1 - speed / cap)
                           : 0;
  // L1 to L2 traction envelope. Balance changes combined effort only.
  double rate = speed > 0 ? l.side / speed : l.torso;
  double y = rate > 0
                 ? std::min(1., std::abs(wrap(c.direction - b.travel.angle)) /
                                    (dt * rate))
                 : 0;
  double x = a > 0 ? a / l.drive : a < 0 ? -a / l.brake : 0;
  double norm = std::max(1., (1 - l.balance) * (x + y) +
                                 l.balance * std::sqrt(x * x + y * y));
  turn(b.travel, c.direction, rate * y / norm, dt);
  double u = std::max(0., speed + dt * a / norm);
  Vec next = {u * sine(pi / 2 + b.travel.angle), u * sine(b.travel.angle), 0};
  for (int i = 0; i < 2; i++)
    b.position[i] += (v[i] + next[i]) * dt / 2;
  v = next;
}
} // namespace cx
