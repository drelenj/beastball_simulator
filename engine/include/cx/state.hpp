#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <limits>
#include <map>
#include <optional>
#include <stdexcept>
#include <string>
#include <vector>
namespace cx {
static_assert(sizeof(double) == 8 && std::numeric_limits<double>::is_iec559);
using Id = std::string;
using Tick = std::int64_t; // match microseconds
using Values = std::map<std::string, double>;
using Vec = std::array<double, 3>;
struct Rules {
  Values values;
  static Rules load(const std::string &file);
  double operator[](const std::string &k) const { return values.at(k); }
};
enum class Rating {
  Speed,
  Acceleration,
  Deceleration,
  Agility,
  Strength,
  Balance,
  Jump,
  ThrowPower,
  Stamina,
  Durability,
  Injury,
  Vision,
  Awareness,
  Clarity,
  Focus,
  Reaction,
  Instinct,
  Anticipation,
  Reflex,
  Playmaking,
  Defending,
  ZoneCoverage,
  InAirPursuit,
  LiveBallPursuit,
  Passing,
  Finishing,
  Evasion,
  Takedown,
  Tackling,
  Blocking,
  BallHandling,
  ThrowAccuracy,
  Touch,
  Catching,
  Juke,
  Spin,
  Hurdle,
  StiffArm,
  Truck,
  Goalkeeping,
  Count
};
template <class T>
using ByRating = std::array<T, static_cast<size_t>(Rating::Count)>;
struct Ratings {
  ByRating<std::optional<double>> value{};
  void set(Rating key, double r) {
    if (!std::isfinite(r) || r < 0 || r > 1)
      throw std::domain_error("rating");
    value.at(static_cast<size_t>(key)) = r;
  }
};
struct Tendencies {
  Values weights;
  double operator[](const std::string &name) const {
    auto i = weights.find(name);
    return i == weights.end() ? 1. : i->second;
  }
};
enum class Part {
  Head,
  Torso,
  LArm,
  RArm,
  LHand,
  RHand,
  LLeg,
  RLeg,
  LFoot,
  RFoot,
  Count
};
struct Segment {
  Vec from{}, to{}, velocity{};
  double radius{}, mass{};
  Vec elbow{};       // bend offset from shoulder-wrist chord
  Vec palm_normal{}; // world space, hand segments only
};
struct Heading {
  double angle{}, rate{};
};
enum class Jump { Grounded, Takeoff, Airborne, Landing };
enum class Pose { Empty, Exposed, Tucked, Braced, Loaded, Extended };
struct Body {
  double height{}, reach{}, standing_reach{}, arm_span{}, mass{}, eye_height{},
      com_height{};
  std::array<double, 2> hand_height{};
  Vec position{}, velocity{}, centre_of_mass{}, balance_moment{}, bend_velocity{};
  double stoop{}, eye_forward{};
  double hurdle_lift{};
  double balance_load{}, reserve{1};
  std::array<Segment, static_cast<size_t>(Part::Count)> parts{};
  Heading travel, torso, gaze;
  Jump jump{};
  Pose pose{}, next_pose{};
  Tick transition{};
  bool left_pinned{}, right_pinned{}, diving{}, prone{};
  Tick rise_remaining{};
  double dive_tilt{};
  Vec dive_axis{};
};
struct Contact {
  Id first, second;
  Part a{}, b{};
  Vec point{}, force{};
  double grip{};
  Tick start{};
};
struct Estimate {
  double mean{}, uncertainty{};
  bool observed{};
};
struct Track {
  Vec position{}, velocity{}, position_sd{}, velocity_sd{};
  Tick captured{}, delivered{};
  bool known{};
};
struct Belief {
  ByRating<Estimate> ability{};
  Track motion;
};
struct Signal {
  Id sender;
  std::string kind;
  Tick delivered{};
  Vec point{};
};
struct Evidence {
  std::vector<Signal> signals;
  std::map<Id, Belief> others;
  Track ball;
};
struct Athlete {
  Id id, team, role;
  Ratings ratings;
  Body body;
  Evidence perceived;
  Tendencies tendencies;
};
enum class Shape { Unspecified };
struct Material {
  double mass, diameter, drag, horizontal, restitution, roll;
  double cd_low{},cd_high{},begin{},end{};
  double resistance(double speed) const {
 const double w=std::clamp((speed-begin)/(end-begin),0.,1.);
 return drag*(cd_low+w*(cd_high-cd_low));
}
  Shape handling_shape{};
};
struct Ball {
  Vec position{}, velocity{};
  Material material;
  Id holder;
  Vec spin{};
};
struct Throw {
  Vec release{};
  double speed{}, elevation{}, azimuth{};
  Vec spin{};
};
struct Field {
  double length, width, goal_radius, goal_depth, zone_radius;
  // Local goal coordinates, depth behind the line. Front semicircle, side
  // quadrant.
  bool goal_point(double depth, double lateral, double height) const {
    return depth >= 0 && height >= 0 &&
           std::hypot(lateral, height) <= goal_radius &&
           std::hypot(depth / goal_depth, height / goal_radius) <= 1;
  }
};
struct Budget {
  int timeouts{}, reviews{};
};
struct PlayerStatus {
  std::optional<double> observed_workload;
  Id id, team, role;
  bool on_field{}, excluded{};
};
struct Call {
  std::string formation, play, mirror, posture, scheme;
};
struct Play {
  Call attack, defence;
  Id offence;
  int points_for{}, points_against{};
  std::string outcome;
};
struct PublicState {
  Values zone_seconds;
  std::vector<Id> rule_events;
  Values opponent_frequencies; // Derived from published history only.
  std::array<int, 2> score{};
  std::array<Budget, 2> budget{};
  int period{}, tackles{};
  Tick clock{}, play_clock{};
  Id possession;
  std::string restart;
  Vec spot{};
  double distance{};
  std::vector<PlayerStatus> personnel;
  std::vector<Play> history;
};
class Random;
struct Coach {
  double offence{100}, defence{100};
  Tendencies tendencies;
  using Choose = Call (*)(const PublicState &, const Coach &,
                          const std::vector<Call> &, Random &);
  Choose choose{};
};
struct Settings {
  std::optional<bool> coaches_on_roster, call_on_toss, call_on_period_start,
      redirect;
  std::optional<double> long_conversion;
};
struct Match {
  Rules standards;
  Rules rules;
  Settings settings;
  Field field;
  Ball ball;
  PublicState situation;
  std::array<Coach, 2> coaches;
  std::vector<Athlete> roster;
  std::vector<Contact> contacts;
  explicit Match(Rules r, Rules standards);
  void index_roster();
};
} // namespace cx
