#pragma once
#include "contact.hpp"
#include "perception.hpp"

namespace cx::decision {
enum class Phase { Live, Scrim, Snap40, Toss };
enum class Side { Own, Other, Loose };
enum class Family {
  Carry,
  Pass,
  Shot,
  Exchange,
  Hold,
  Protect,
  Reset,
  Duel,
  Run,
  Block,
  Release,
  Chase,
  Mark,
  Look,
  Signal,
  Count
};
enum class Result {
  Progress,
  Catch,
  Intercept,
  Drop,
  Boundary,
  Immediate,
  Goal,
  Save,
  Block,
  Miss,
  Tackle,
  Strip,
  Break,
  Transfer,
  Failure,
  Minor,
  Major,
  Flagrant,
  Count
};
enum class Arc { Direct, High, Bounce };
enum class Kind { Opportunity, Coordinated, Planned };
enum class Tactic { Continue, Pursue, Mark, Zone, Contest, Count };
template <class T> using Families = std::array<T, size_t(Family::Count)>;
template <class T> using Outcomes = std::array<T, size_t(Result::Count)>;
using Mix = std::array<double, size_t(Tactic::Count)>;
struct Weights {
  Families<double> delta{};
  Weights() = default;
  explicit Weights(const Tendencies &source);
}; // Player and coach share a neutral, additive EP interface.
struct Score {
  Outcomes<double> mass{};
  double value{};
  void add(Result y, double probability, double resulting, double points = 0);
};
struct Option {
  Family family{};
  Id partner;
  Vec target{};
  double heading{}, effort{}, delay{}, flight{};
  Pose pose{};
  contact::Move move{};
  contact::Act hand{};
  bool controlled{};
  Arc arc{};
  Kind kind{};
  air::Request request{};
  prism::Meaning meaning{prism::Meaning::Total};
  Id play;
  Score score{};
  Rating owner{};
  double perceived{}, change{};
  bool planned{};
  int variant{};
  bool same_plan(const Option &) const;
};
struct Rejection {
  Id receiver;
  Arc arc;
  Id reason;
  Tick at;
};
struct Menu {
  std::vector<Option> actions, signals;
  std::vector<Rejection> failures;
  size_t trials{}, refined{}, bounded{}, unsearched{};
  size_t selected{};
  Option choice{};
  Id gaze;
  double gaze_angle{};
  std::optional<prism::Utterance> send;
  bool hurry{};
};
struct League {
  struct Cell {
    double gross, net;
  };
  const Rules p, r;
  const air::Flight flight;
  const contact::Law law;
  const Field pitch;
  std::vector<Cell> cells;
  std::vector<double> disk_angles;
  double baseline{}, best{};
  size_t nx{};
  explicit League(const Match &, const std::string &);
  double at(Vec, int direction, int count, double seconds, Phase = Phase::Live,
            Side = Side::Own, double recovery = 0) const;
  double response(const Id &, double ratio, double uncertainty = 0) const;
};
struct Racer {
  Vec pos, velocity;
  double top, drive, brake, side, uncertainty;
};
double travel(const Racer &, Vec direction, double dt, double effort = 1);
double arrival(const Racer &, Vec point);
struct Projection {
  Vec pos{}, velocity{};
  double sd{};
  bool known{};
};
struct Predictor {
  struct Belief {
    Mix weights{};
    std::array<Vec, size_t(Tactic::Count)> expected{};
    Tick last{-1};
    Vec anchor{};
  };
  std::map<Id, Belief> beliefs;
  mutable std::map<double, Vec> ball_cache;
  void observe(const prism::AthleteView &, const League &);
  Projection forecast(const prism::AthleteView &, const League &, const Id &,
                      double seconds) const;
};
struct Noise {
  struct Error {
    double z{};
    Tick at{-1};
  };
  std::map<Id, Error> history;
  double draw(const League &, const Id &, Tick, Tick, double, Random &);
};
struct Facts {
  // Exact self proprioception and public role/orientation only.
  Id id, role;
  int attack{1};
  bool control{}, engaged{}, leg_pin{}, windup_locked{}, snap_hold{};
};
struct Clock {
  Tick next{}, last_ball{-1};
  size_t signals{}, whistles{};
  std::map<Id, std::pair<Tick, prism::Cue>> delivered;
  bool contact{}, control{};
  prism::Phase phase{};
  void wake(Tick instant, Timing limits);
  bool due(const prism::AthleteView &, const Facts &, Timing);
};
class Policy {
  const League &league;
  Facts identity;
  Cycle rng;
  Noise noise;
  std::optional<Option> plan;
  void rank(const prism::AthleteView &, const Facts &, Menu &);

public:
  Predictor predictor;
  Weights tendencies{};
  Clock clock;
  std::map<std::pair<Id, Arc>, Rejection> failures;
  Policy(const League &, Facts, int64_t seed, const Ratings &);
  // observe() on delivered frames, tick() may also be called between frames.
  std::optional<Menu> tick(const prism::AthleteView &, const Facts &);
  Menu decide(const prism::AthleteView &, const Facts &);
  void remember(Rejection);
  void adopt(const Option &o) { plan = o; }
  static bool switches(double current, double other, double cost,
                       const Rules &);
};
double bearing(Vec);
bool compatible(const Athlete &, const Athlete &, const Option &);
Tick exchange_time(const Athlete &, double seconds, const Rules &, Random &);
double exchange_jitter(const Ratings &, const Rules &);
double probability(double margin, double sd);
double distance(Vec, Vec);
Vec horizontal(Vec);
Vec axis(Vec);
// Command adapter. Only the motor resolves a release, contact or pose.
struct Motor {
  Command command{};
  Option action{};
  Tick due{};
  bool pending{};
  void accept(const Menu &, contact::Player &, Tick, const League &, Cycle &);
};
struct Judge {
  enum End { Live, Tackle, Goal, Boundary, Turnover, ClockExpired };
  static End end(const Field &, Vec previous, Vec ball, int attack,
                 bool tackled, bool changed, bool expired,
                 bool grounded_ball = true);
};
} // namespace cx::decision
