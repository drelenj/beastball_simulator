#pragma once
#include "random.hpp"
#include <cmath>
#include <set>
namespace cx {
constexpr Tick ms = 1000, second = 1000000;
inline constexpr int sine_terms = 22;
double sine(double radians);
// Velocities are finite and bounded by the motor. Keep the same operation
// order in locomotion, stride and drive, including across CRT versions.
inline double ground_speed(const Vec &v) {
  return std::sqrt(v[0] * v[0] + v[1] * v[1]);
}
double skill(const Ratings &, Rating);
double rated(const Rules&, Rating, double rating=1);
void build_body(Body &, const Rules &);
struct Timing {
  Tick sense, cadence, reaction, latest_lead;
  bool may_revise(Tick now, Tick event) const {
    return event >= now && event - now >= latest_lead;
  }
};
Timing timing(const Ratings &, const Rules &);
enum class Mode { Forward, Back, Shuffle };
struct Command {
  double direction{}, torso{}, gaze{};
  Mode mode{};
  double drive{1}; // signed fraction, negative brakes
  bool jump{};
  bool holding_set{};
  bool plant{}; // stop, sink and set the feet to take a hit
  double pace{-1}; // speed a servo is asking for, m/s; negative if it only set drive
};
struct Limits {
  double gaze_range;
  double dt, top, drive, brake, side, torso, gaze, back, shuffle, balance,
      gravity, leap;
  Tick rise;
  double dive_share, set_run, ground_accel;
  double walk; // walk-to-run speed at Froude 1/2 (Alexander 1989), v^2 = g leg / 2
  Limits(const Ratings &, const Rules &);
};
struct Bend {
  double knee, lean, down, up, dt, hand;
  explicit Bend(const Rules &);
  Vec shoulder(const Body &, double fraction) const;
  // The least bend that brings the palms to this height with the ball
  // clear in front of the chest. One if the full bend is needed.
  double needed(const Body &, double height, double side, double ball_radius) const;
  void apply(Body &, double fraction) const;
};
void move(Body &, const Limits &, Command);
struct Self {
  const Body &body;
  const Ratings &ratings;
};
using Policy = Command (*)(Self, const Evidence &, const PublicState &,
                           Random &);
struct Witness {
  Id id, actor;
  Tick instant;
  std::string type, section;
  Values keys, state;
};
struct Event {
  Tick instant;
  Id actor;
  std::string kind;
};
struct Clock {
  Tick capture{}, decision{};
  std::map<Tick, Evidence> observations;
  std::map<Tick, Command> requests;
  Command active{0, 0, 0, Mode::Forward, 0};
};
class Cycle {
  std::map<Id, Clock> clocks;
  std::map<std::pair<Id, Id>, Random> bank;
  std::set<Id> identities;
  Tick now{};
  int64_t seed;

public:
  explicit Cycle(int64_t n) : seed(n) {}
  std::vector<Event> events;
  std::vector<Witness> witnesses;
  void claim(const Id &);
  Random &stream(const Id &, const Id &);
  using Sense = Evidence (*)(const Match &, const Id &, Tick, Random &);
  void step(Match &, Sense, Policy);
  Tick instant() const { return now; }
};
} // namespace cx
