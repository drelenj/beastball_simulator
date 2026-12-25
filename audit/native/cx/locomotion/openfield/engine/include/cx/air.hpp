#pragma once
#include "motion.hpp"
#include <numbers>
#include <span>
#include <utility>
namespace cx::air {
constexpr double deg = std::numbers::pi / 180;
inline Vec add(Vec a, Vec b) {
  for (size_t i = 0; i < a.size(); ++i)
    a[i] += b[i];
  return a;
}
inline Vec sub(Vec a, Vec b) {
  for (size_t i = 0; i < a.size(); ++i)
    a[i] -= b[i];
  return a;
}
inline Vec scale(Vec a, double k) {
  for (auto &x : a)
    x *= k;
  return a;
}
inline double dot(Vec a, Vec b) {
  return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}
inline double norm(Vec a) { return std::sqrt(dot(a, a)); }
inline Vec unit(Vec a) {
  auto d = norm(a);
  if (!(d > 0))
    throw std::invalid_argument("zero direction");
  return scale(a, 1 / d);
}
Vec direction(double yaw, double elevation);
struct State {
  Vec p, v;
  Vec spin{};
};
struct Impact {
  double time;
  State before, after;
};
struct Flight {
  Material material;
  double gravity, dt, inertia_ratio, friction, tangent, magnus;
  explicit Flight(const Match &);
  // Keep the common spin and material terms visible across RK stages.
#if defined(__GNUC__) && defined(__OPTIMIZE__)
  __attribute__((always_inline))
#elif defined(_MSC_VER)
  __forceinline
#endif
  Vec acceleration(Vec v, Vec w) const {
 double speed=norm(v);
 auto a=scale(v,-material.resistance(speed)*speed);
 if(speed>0 && w!=Vec{}) {
 Vec cross{w[1]*v[2]-w[2]*v[1], w[2]*v[0]-w[0]*v[2], w[0]*v[1]-w[1]*v[0]};
 double cl=std::min(magnus,norm(w)*material.diameter/(2*speed));
 if(double n=norm(cross);n>0)
    a=add(a,scale(cross,material.drag*cl*speed*speed/n));
 }
 a[2]-=gravity;
 return a;
}
  std::optional<State> aim(Vec release,Vec target,double speed,Vec spin={}) const;
  State free(State, double seconds) const;
  State advance(State, double seconds,
                std::vector<Impact> *impacts = nullptr) const;
  // First contact with ground. Plane observations stop before a bounce.
  State rebound(State) const;
  Impact ground(State) const;
  std::optional<State> plane(State, double x) const;
};
enum class Style { Over, Side, Touch, Pitch };
enum class ThrowMode { OnRun, Planted };
struct Request {
  Style style;
  // Chosen standing-equivalent speed. Angles are field-frame radians.
  double speed, azimuth, elevation;
  bool left{};
  ThrowMode mode{ThrowMode::OnRun};
  // Field-frame axis, normalized on use. A zero rate needs no axis.
  Vec spin_axis{};
  double spin_rate{};
};
struct Delivery {
  Vec point, relative, world;
  Tick load, action;
  double cap, sigma_angle, sigma_speed;
  Vec body;
  Tick plant;
  double movement;
  Tick brake;
  Vec spin; // rad/s
  double sigma_rate, sigma_axis, arm_limit;
  State ball() const { return {point, world, spin}; }
};
struct Arm {
  Vec shoulder, wrist, tip, velocity;
};
struct Throwing {
  const Rules &p;
  double cap(const Athlete &, Style) const;
  Tick load(const Athlete &, Style) const;
  Arm release_arm(const Body &, Style, bool left) const;
  double dispersion(double accuracy, double fraction, double body_speed) const;
  Delivery launch(const Athlete &, Request, Random *aim = nullptr,
                  Random *pace = nullptr, Random *rate = nullptr,
                  Random *axis = nullptr) const;
};
struct Windup {
  Request request;
  Id actor;
  Tick loaded, release, planted, start, braked;
  Vec approach;
  bool blocked{};
  static Windup begin(const Athlete &, Request, Tick, const Throwing &);
  std::optional<Delivery> finish(Athlete &, Tick, const Throwing &, Cycle &);
  bool ended{}, releasing{};
};
void dive(Body &, const Limits &, double heading, double speed);
enum class Action { Leave, Catch, Swat };
enum class Hold { Two, One, Trap };
struct Palms { bool active{}; std::array<Vec,2> offset{}, error{}; };
struct Attempt {
  Action action = Action::Leave;
  Hold hold = Hold::Two;
  Tick committed{};
  bool sighted{}, left{};
  Vec target{}, normal{}, swing{};
  bool placed{};
};
struct Touch {
  Id id, team;
  Tick at;
  Action action;
  Hold hold;
  State ball;
  Vec normal, velocity;
  double chance, grip, aim_error;
};
struct Handling {
  const Rules &p;
  double capacity(const Athlete &, Hold, bool ready, bool airborne) const;
  double probability(double speed, double v50) const;
  void place(Body &, Palms &, Vec, bool, double, double, Vec facing = {}) const;
  bool cradled(const Body &, const std::array<Arm, 2> &, const State &,
               const Material &) const;
  bool presented(const Body &, int hand, Vec relative) const;
  std::array<Arm, 2> arms(const Body &, const Attempt &) const;
  std::optional<Touch> contact(const Athlete &, const Attempt &, const State &,
                               Tick, const Material &) const;
};
struct Outcome {
  State ball;
  Id holder;
  std::vector<Id> rolled, secured;
  std::optional<Touch> first;
  Vec recoil{};
};
// Feed complete immutable frames in order. Once a hand touches, retain
// each participant's first point until the simultaneous window closes.
// An earlier swat ends the window immediately. Restart from Outcome.ball.
class Window {
  std::vector<Touch> candidates;
  std::optional<Tick> previous;

public:
  bool pending() const {return !candidates.empty();}
  std::optional<Outcome> sample(Tick, std::span<const Touch>, const Material &,
                                const Rules &, Cycle &,
                                bool final_frame = false);
};
Outcome resolve(std::span<const Touch>, const Material &, const Rules &,
                Cycle &);
struct Credit {
  Id offence, actor;
  Vec point{};
  Tick time{};
  void touch(const Touch &);
  // Call on a plane crossing. Match adjudication supplies eligibility and goal
  // end.
  bool crossing(const Match &, Tick, int goal_end, Vec centre, Cycle &,
                bool carried = false) const;
  Witness score(const Match &, Tick crossing, int goal_end,
                bool carried = false) const;
};
} // namespace cx::air
