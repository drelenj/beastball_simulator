#pragma once
#include "geometry.hpp"
#include <chrono>
namespace cx::contact {
// The fixture supplies joint positions and motor intent. A label is generated
// by anatomy, never supplied as the target of an action.
enum class Site {
  Head,
  Neck,
  Upper,
  Lower,
  Hip,
  Arm,
  Forearm,
  Thigh,
  Shin,
  Foot,
  Ball
};
enum class Act {
  Passive,
  Hit,
  Wrap,
  Contain,
  Drive,
  Block,
  Push,
  Rip,
  Swim,
  Punch,
  Strip,
  StiffArm,
  BlockHold,
  Refit
};
enum class Move { None, Juke, Spin, Hurdle, StiffArm, Truck };
enum class Finding { Legal, Minor = 2, Major, Flagrant, NoCall };
struct Law {
  double juke_side, juke_gain, sell, knee_base, knee_gain, absorb, stiff_s;
  double jar_share, low_shoulder, low_stride;
  double head_fraction, dt, g, run, set, restitution, step_base, step_balance,
      step_time, hold, drive, one, wrap, torso, leg, arm, fabric, base, skill,
      pin, push, shed, security, control, handling, punch, hand, rip, juke_base,
      juke, spin_base, spin, spin_duration, spin_time, spin_gain, slip, truck,
      neck, hip, knee, elbow;
  std::array<double, size_t(Pose::Extended) + 1> poses;
  Tick tear, credit, rewind, sample;
  double top, top_floor, hand_floor, hand_loss, jitter_floor, jitter_loss;
  int tackles;
  explicit Law(const Match &);
  double efficiency(const Athlete &, Rating) const;
};
struct Capsule {
  Vec a{}, b{}, velocity{};
  double radius{}, mass{};
  Site site{};
  Part part{};
  bool left() const;
  bool hand() const { return part == Part::LHand || part == Part::RHand; }
  bool high() const { return site == Site::Head || site == Site::Neck; }
};
constexpr size_t count = size_t(Part::Count) + 1 + 2 + 2 + 2;
using Rig = std::array<Capsule, count>;
Rig anatomy(const Body &, const Law &);
void subdivide(Rig &, const WorldPose &, const Law &, bool level = false);
struct Gap {
  Vec a, b;
  double squared;
};
Gap closest(const Capsule &, const Capsule &);
struct Touch {
  Capsule a, b;
  Vec point, normal;
  double overlap;
  Touch reverse() const;
};
std::optional<Touch> meet(const Capsule &, const Capsule &);
bool band(Site);
struct Intent {
  Act act{};
  bool takedown{}, jersey{}, controlled{};
  Vec direction{};
  double effort{};
  // Set a new nominal instant to issue another action of the same kind.
  std::optional<Tick> hand_at;
};
struct HandStroke {
  Act act{};
  Tick nominal{}, start{};
  double factor{1};
};
struct HandMotor {
  HandStroke active{}, pending{};
  Act request{};
  std::optional<Tick> at;
  // Each command consumes two normal deviates exactly once. The player
  // may schedule the next stroke before its nominal start.
  void command(const Law &, Cycle &, const Athlete &, Act, Tick now,
               std::optional<Tick> at = {});
  void advance(Tick now);
  double multiplier(Act) const;
};
struct Drive {
  bool braced{}, protected_keeper{}, feet_set{true};
  bool held{}, left_ball{}, leg_pin{}, falling{}, grounded{};
  double crouch{};
  bool wrapped{}; // two arms round him, or a leg held
  double stance{}; // share of the step that sets the feet
  double spent{}, support{}, fall_speed{};
  // Velocity reference and heading of the commanded, undisturbed gait.
  Vec reference{};
  bool gait{}; // false for contact-only fixtures with externally planted feet
  Heading planned{};
  Vec base{}, step_target{};
  Tick next_step{};
  Move move{};
  Tick remaining{}, duration{}, cue{};
  int side{1};
};
struct Player {
  Athlete a;
  Drive d;
  Rig rig{};
  Intent intent{};
  HandMotor hand;
  struct Floor {
    size_t generation{};
    double z{};
    bool prone{};
    std::optional<Site> site;
  };
  Floor floor;
  mutable double cached_angle{std::numeric_limits<double>::infinity()};
  mutable Vec facing{};
  Vec axis() const;
  Vec delta{}, offset{};
  void refresh(const Law &);
  double traction(const Law &) const;
  double available(const Law &) const;
  bool air() const;
};
struct Capture {
  Vec point;
  double reach, distance, omega;
  bool outside;
};
Capture capture(const Law &, const Player &);
void advance_balance(const Law &, Player &, Tick);
std::optional<Site> ground(const Player &);
std::optional<Site> landing_site(const Law &, const Body &);
void recover(Player &, const Limits &, Tick);
void replan(Player &);
void locomote(const Law &, Player &, Limits, Command);
bool begin_move(const Law &, Player &, Move, int side = 1);
void advance_move(const Law &, Player &, const Limits &);
struct Impact {
  double impulse{}, reaction_a{}, reaction_b{}, mass_a{}, mass_b{};
  Vec dv_a{}, dv_b{};
};
double effective(const Law &,const Player &,const Capsule &,Vec);
struct PairImpulse {
  size_t i,j;
  Touch contact;
  Impact impact;
};
bool limb(const Player &, const Capsule &, Vec point);
// Is the man coming through me, and soon enough that the feet must stop?
bool set_feet(const Law &, const Player &, const Limits &, Vec him, Vec velocity,
              double girth);
Impact impact(const Law &, const Player &, const Player &, const Touch &);
struct Effort {
  double request, applied;
  bool capped;
};
Effort push(const Law &, const Player &, Act);
double drive(const Law &, const Player &);
double quality(const Law &, Site, bool two, bool jersey = false);
double grip(const Law &, const Player &, double quality, bool two);
void lower(const Law &, Player &, bool);
double jar_load(const Law &, const Player &, const Touch &, double ball_mass);
double security(const Law &, const Player &);
struct Hold {
  Capsule held{};
  double q{}, limit{};
  bool two{}, active{};
  Tick overload{};
  double span{};
  bool first_left{};
  double last_load{};
  // Observation only. Retain the terminating edge until the next acquisition.
  const char *released{};
  void release(const char *reason) {
    if (active) {
      active = false;
      released = reason;
    }
  }
  bool load(const Law &, double, Tick);
  void pin(Player &) const;
};
struct Block {
  bool engaged{}, cleared{};
  Tick start{}, elapsed{};
  double slip{}, speed{};
  bool update(const Law &, Tick, const Player &, const Player &, const Touch *,
              Act shed);
};
struct Event {
  Tick time;
  Id name, section, actor, target, team, possession;
  Site source, destination;
  double force;
  Finding verdict;
  Vec spot;
  std::vector<Id> credit{};
  int tackle_count{};
  bool initiated{};
  double head_delta_v{}; // rule 8.3a severity only, no verdict threshold
  double impulse{}; // accumulated resolved impulse at this head/neck point (N s)
};
struct HeadHistory {
  struct Sample {
    Tick t;
    std::array<Capsule, 2> parts;
  };
  std::vector<Sample> targets;
  struct Strike {
    Vec a, b;
    double radius;
  };
  std::vector<std::array<Strike, count>> path;
  Tick first{}, last{}, interval{}, window{};
  size_t samples{}, written{};
  // For supplied raw rigs, retain the uncompressed C11 reference.
  // Arena stores a pose-change journal. Only near pairs are indexed
  // for contact. Even a teleport can replay a missing index exactly.
  struct Root {
    Vec centre, velocity;
    size_t key;
  };
  struct Shape {
    std::array<Vec, size_t(Part::Count)> origin, axis, velocity;
    std::array<double, size_t(Part::Count)> radius;
  };
  struct Slice {
    Part part;
    Site site;
    double from, to;
  };
  std::array<Slice, count> slices{};
  std::vector<Shape> shapes;
  std::vector<Root> roots;
  size_t generation{}, key{}, indexed{};
  explicit HeadHistory(const Law &, bool compact = false);
  void append(Tick, const Body &, const LocalPose &, const WorldPose &,
              const Rig &, bool nearby);
  Capsule restore(Tick, size_t) const;
  Capsule target(Tick, size_t) const;
  void record(Tick, const Rig &);
  bool initiated(size_t striking, const HeadHistory &victim,
                 size_t struck) const;
};
Finding legality(const Player &, const Player &, Site, bool carrier,
                 bool live = true, bool hold_clear = true);
struct Pair {
  Hold hold;
  Block block;
  bool attempting{}, grabbing{}, touching{};
  Finding previous{};
  Tick latest{};
  bool involved{};
  Site src{}, dst{};
  double force{};
};
struct Stage {
  using Clock = std::chrono::steady_clock;
  using Cost = Clock::duration;
  Cost pose{}, history{}, detection{}, resolution{}, verdict{}, balance{};
  size_t contacts{}, rays{};
};
struct MotionStore {
  GeometryFrame frame;
  std::vector<HeadHistory> paths;
};
class Arena {
  struct Link {
    Pair pair;
    std::array<bool, count * 2> high{};
  };
  size_t carrier_at_start{};
  // Link a continuous segment-pair touch to its opening witness.
  struct HeadSample {
    size_t actor, target, key, event;
    Vec initial;
  };
  std::vector<HeadSample> monitoring;
  struct Neighbours {
    size_t a{}, b{}, used{};
    Vec centre_a{}, centre_b{};
    std::array<std::pair<unsigned char, unsigned char>, count * count> cells;
  };
  std::vector<Neighbours> nearby;
  std::vector<Link> links;
  MotionStore motion;
  std::vector<LocalPose> local;
  struct Range {
    Bounds envelope;
    double x, y, r;
    bool near;
  };
  std::vector<std::pair<size_t, size_t>> possible;
  bool ready{};
  std::vector<Range> ranges;
  Cycle streams;
  bool prepared{};
  std::vector<size_t> order;
  std::vector<std::pair<size_t, size_t>> candidates;
  std::vector<std::pair<size_t, size_t>> active;
  void resolve(size_t, size_t, Tick);
  void action(size_t, size_t, const Touch *, bool, Tick);
  void head(size_t, size_t, size_t, size_t, const Touch &, double, Tick);
  void lose(size_t, size_t, const Touch &, double, Tick);
  void groundings(Tick);
  void witness(size_t, size_t, const Touch &, double, Tick, Finding, Id, Id);

public:
  Law law;
  air::Flight flight;
  std::vector<Player> players;
  Ball ball;
  Id possession;
  int tackles{};
  bool turnover{}, live{true}, hold_clear{true};
  Stage *profile{};
  std::vector<PairImpulse>* head_diagnostic{};
  std::vector<PairImpulse>* diagnostic{}; // optional live observer, one resolved impulse per pair
  struct ContactPoint {
    size_t first, second;
    Site source, destination;
    Vec point, normal;
  };
  std::vector<ContactPoint> contacts; // current tick, indices into players
  std::vector<Event> events;
  explicit Arena(const Match &, int64_t seed = 0);
  Pair &pair(size_t i, size_t j) {
    return links.at(i * players.size() + j).pair;
  }
  // Call after installing the input poses. Consumers borrow this
  // immutable frame until the next tick. step prepares it if necessary.
  const GeometryFrame &prepare(Tick);
  const MotionStore &history() const { return motion; }
  void step(Tick);
};
} // namespace cx::contact
