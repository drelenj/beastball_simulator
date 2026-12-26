#pragma once
#include "footwork.hpp"
#include "contact.hpp"
#include "flight_table.hpp"
#include "perception.hpp"
#include <bit>
#include <memory>

namespace cx::decision {
enum class Phase { Live, Scrim, Snap40, Toss };
enum class Side { Own, Other, Loose, Rebound };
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
  Contain,
  Help,
  Zone,
  Commit,
  Finish,
  Shed,
  Meet,
  Loose,
  Stay,
  Guard,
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
  double value{}, loose_ep{};
  void add(Result y, double probability, double resulting, double points = 0);
};
struct Follow {
  Family family{Family::Count};
  Vec target{};
  double value{}, error{};
  bool operator==(const Follow &) const = default;
};
struct ReceptionEstimate {
  double hear{}, response{}, depth{}, height{}, lateral{}, palm{}, grip{},
      survival{}, route_gap{}, spread{}, window{}, drop{}, first{}, competition{};
};
struct Option {
  Vec lane{}; // offset from the delivered pursuit track, never a world target
  bool closing{};
  ReceptionEstimate forecast{};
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
  double perceived{}, change{}, uncovered{};
  bool planned{}, mouth_run{}, reception{};
  int variant{};
  double collision_cost{}, recovery_cost{}, fall_cost{}, foul_cost{};
  Tick set_delay{};
  double height{}, takeoff{};
  bool stoop{}, lunge{}, dive{}, jump{}, drive{}, drag{};
  air::Action contest{air::Action::Leave};
  air::Hold hands{air::Hold::Two};
  Follow then{};
  Vec arrival_velocity{}; // delivered flight extrapolated to the chosen meeting
  Vec intercept{}; // where the pass is meant to be taken, if not at its aim
  double intercept_s{};
  Tick rendezvous{-1};
  bool retained{};
  double route_seconds{}; // time to the next authored knot at selection
  double scheduled{}, receipt{}, opportunity{}, bend{}, motion_gap{}, mark{},
      route_known{};
  bool same_plan(const Option &) const;
};
struct Rejection {
  Id receiver;
  Arc arc;
  std::string_view reason;
  Tick at;
};
struct Message {
  Id sender, code;
  prism::Meaning meaning;
  bool hand;
  Id key;
  Tick when;
  Vec at;
  Id responsibility;
  bool operator==(const Message &) const = default;
  operator prism::Utterance() const {
    return {sender, code, meaning, hand, key, {{{when, at}}, responsibility}};
  }
};
struct Menu {
  std::array<double, 2> spell{}; // tackle and strip through the carry
  std::vector<Option> actions, signals;
  std::vector<Rejection> failures;
  size_t trials{}, refined{}, bounded{}, unsearched{};
  size_t selected{};
  std::optional<size_t>
      finish; // conditional technique before the Defending comparison
  Option choice{};
  Id gaze;
  double gaze_angle{};
  int attack{1};
  std::optional<Message> send;
  bool hurry{};
  struct Progression {
    Id receiver;
    size_t index{};
    double on_time{}, clear{}, now{}, wait{}, next{};
    bool passed{}, exit{};
    bool operator==(const Progression &) const = default;
  } read;
  bool contested_booking{}; // a rival can touch the ball before the previous meeting
};
// Resolve names once. All searches on a build share immutable numbers.
struct Parameters {
  double hearing, hearing_edge, hearing_full, reflex;
  Timing clocks(const Ratings &r) const {
    const double factor = 1 + spread * (centre - skill(r, Rating::Reaction));
    return {ms * std::llround(sense_ms), ms * std::llround(period * factor),
            ms * std::llround(response_ms * factor),
            ms * std::llround(reflex * (1 - skill(r, Rating::Reflex)))};
  }
  double audible(double distance) const {
    const double portion = distance / hearing;
    return portion > 1
               ? 0
               : 1 - (1 - hearing_edge) * std::max(0., portion - hearing_full) /
                         (1 - hearing_full);
  }
  double hand_jitter, jitter_loss, up, down, period, spread,
      persistence, quality, edge;
  double accuracy_deg;
  double aim_deg;
  double aperture_cols;
  double aperture_rows;
  double arc_samples;
  double avg_height;
  double avg_mass;
  double avg_reach;
  double away_cost;
  double away_loss;
  double braced_s;
  double brake;
  double carry_points;
  double carry_radius;
  double catch_base;
  double catch_slope;
  double catch_width;
  double centre;
  double close_points;
  double correction_steps;
  double cross_cost;
  double cutoff_s;
  double deep_band;
  double deep_points;
  double down_deg;
  double drive;
  double drive_s;
  double ep_bin;
  double ep_early;
  double ep_late;
  double ep_mid;
  double ep_short;
  double ep_wide;
  double exposed_s;
  double extend_s;
  double fan_count;
  double flagrant_award;
  double hip;
  double horizon_steps;
  // Fraction of stature for tracks without measured joint geometry.
  static double prior_radius(const Rules &p,const char *key,double span){
    auto h=p["avg_height"];
    return std::sqrt(p["avg_mass"]*p[key]/(p["body_density"]*std::numbers::pi*h*span))/h;
  }
  double trunk_ratio, head_ratio, arm_ratio;
  double line_min;
  double major_s;
  double mass_error;
  double mean_throw_max;
  double middle_band;
  double middle_points;
  double over_s;
  double plant_cost;
  double plant_divisor;
  double plant_keep;
  double plant_limit;
  double plant_s;
  double play_ms;
  double precision;
  double predict_loss;
  double predict_min;
  double reach_error;
  double refine_steps;
  double response_ms;
  double run_cost;
  double run_loss;
  double say_ms;
  double sense_ms;
  double set_s, palm_speed, innovation, hand_share, exit_share;
  double shoulder;
  double snap40_spot;
  double speed_cost;
  double speed_sd;
  double spin_cost;
  double spin_max;
  double surface_players;
  double tackles;
  double top;
  double touch_sd;
  double tucked_s;
  double two_window;
  double unset_share;
  double up_deg;
  double bearing_sd, velocity_floor, velocity_share, frame_age, palm_base,
      palm_loss;
  double placement_variance(double v50) const {
    double r = std::clamp((v50 - catch_base) / catch_slope, 0., 1.);
    double sd = palm_base + palm_loss * (1 - r);
    return sd * sd;
  }
  Parameters(const Rules &p, const Rules &r)
      : hearing(p["hearing_m"]), hearing_edge(p["hear_edge"]),
        hearing_full(p["hear_full"]), reflex(p["reflex_ms"]),
        hand_jitter(p["hand_jitter_s"]),
        jitter_loss(p["hand_jitter_loss_s"]), up(sine(p["up_deg"] * air::deg)),
        down(sine(p["down_deg"] * air::deg)), period(p["cadence_ms"]),
        spread(p["spread"]), persistence(p["persistence_s"]),
        quality(p["quality_ep"]), edge(p["edge_loss"]),
        accuracy_deg(p["accuracy_deg"]), aim_deg(p["aim_deg"]),
        aperture_cols(p["aperture_cols"]), aperture_rows(p["aperture_rows"]),
        arc_samples(p["arc_samples"]), avg_height(p["avg_height"]),
        avg_mass(p["avg_mass"]), avg_reach(p["avg_reach"]),
        away_cost(p["away_cost"]), away_loss(p["away_loss"]),
        braced_s(p["braced_s"]), brake(rated(p, Rating::Deceleration)),
        carry_points(r["carry_points"]), carry_radius(r["carry_radius"]),
        catch_base(p["catch_base"]), catch_slope(p["catch_slope"]),
        catch_width(p["catch_width"]), centre(p["centre"]),
        close_points(r["close_points"]),
        correction_steps(p["correction_steps"]), cross_cost(p["cross_cost"]),
        cutoff_s(r["cutoff_s"]), deep_band(r["deep_band"]),
        deep_points(r["deep_points"]), down_deg(p["down_deg"]),
        drive(rated(p, Rating::Acceleration)), drive_s(r["drive_s"]), ep_bin(p["ep_bin"]),
        ep_early(p["ep_early"]), ep_late(p["ep_late"]), ep_mid(p["ep_mid"]),
        ep_short(p["ep_short"]), ep_wide(p["ep_wide"]),
        exposed_s(p["exposed_s"]), extend_s(p["extend_s"]),
        fan_count(p["fan_count"]), flagrant_award(r["flagrant_award"]),
        hip(p["hip"]), horizon_steps(p["horizon_steps"]),
        trunk_ratio(prior_radius(p,"trunk",p["shoulder"]-p["hip"])), head_ratio(prior_radius(p,"head",1-p["shoulder"])), arm_ratio(prior_radius(p,"arm",(p["avg_reach"]/p["avg_height"]-p["shoulder"])*(1-p["hand_fraction"]))), line_min(r["line_min"]),
        major_s(r["major_s"]), mass_error(p["mass_error"]),
        mean_throw_max(p["mean_throw_max"]), middle_band(r["middle_band"]),
        middle_points(r["middle_points"]), over_s(p["over_s"]),
        plant_cost(p["plant_cost"]), plant_divisor(p["plant_divisor"]),
        plant_keep(p["plant_keep"]), plant_limit(p["plant_limit"]),
        plant_s(p["plant_s"]), play_ms(p["play_ms"]), precision(p["precision"]),
        predict_loss(p["predict_loss"]), predict_min(p["predict_min"]),
        reach_error(p["reach_error"]), refine_steps(p["refine_steps"]),
        response_ms(p["response_ms"]), run_cost(p["run_cost"]),
        run_loss(p["run_loss"]), say_ms(p["say_ms"]), sense_ms(p["sense_ms"]),
        set_s(p["set_s"]), palm_speed(p["hand_speed"]),
        innovation(p["flight_innovation"]), hand_share(p["hand_fraction"]),
        exit_share(p["step_exit"]), shoulder(p["shoulder"]),
        snap40_spot(r["snap40_spot"]), speed_cost(p["speed_cost"]),
        speed_sd(p["speed_sd"]), spin_cost(p["spin_cost"]),
        spin_max(p["spin_max"]), surface_players(r["surface_players"]),
        tackles(r["tackles"]), top(rated(p, Rating::Speed)), touch_sd(p["touch_sd"]),
        tucked_s(p["tucked_s"]), two_window(p["two_window"]),
        unset_share(p["unset_share"]), up_deg(p["up_deg"]),
        bearing_sd(air::deg *
                   (p["bearing_min"] + p["bearing_loss"] * (1 - centre))),
        velocity_floor((p["motion_min"] + p["motion_loss"] * (1 - centre))),
        velocity_share(p["motion_fraction"]),
        frame_age((sense_ms + sense_ms / 2 + reflex * (1 - centre)) * ms /
                  second),
        palm_base(p["palm_floor"]),
        palm_loss(p["palm_loss"]) {}
};
// Inputs are conditional on a grip and a specified technique, in order
// Drive / Contain then drive / Wrap. The prior belongs to the actor.
struct LanePrior {
  double body_arrival, hands_ready;
};
struct LaneLaw {
  double palm, set, unset;
  double secure(LanePrior prior) const {
    return prior.body_arrival * palm *
           (prior.hands_ready * set + (1 - prior.hands_ready) * unset);
  }
};
struct ContactPrior {
  double acquired, rip;
  std::array<double, 3> actions;
  Tick acquisition;
};
struct ContactLaw {
  std::array<double, 3> tackle;
  double strip, tip, escape;
  std::pair<double, double> mix(ContactPrior prior, Tick horizon) const;
};
struct League {
  struct TackleNode {
    double speed, angle, strength;
    std::array<double, 3> chance;
  };
  std::vector<TackleNode> tackles;
  // Off-line continuation estimates by origin, nearest team, attacking x.
  std::array<std::array<std::vector<double>, 2>, 2> uncontrolled;
  double zone_width{}, bounce_share{};
  std::array<std::pair<double, double>, 3> response_params;
  std::array<double, 3> given_grip(double speed, double angle,
                                   double strength) const;

  struct Cell {
    double gross, net;
  };
  const Rules p, r;
  const Parameters c;
  const air::Flight flight;
  const FlightTable table;
  bool exact{};
  // Ablations for the matched CX-6C lab only.
  bool solid = true, avoidance = true;
  const contact::Law law;
  const Field pitch;
  struct Prior {
    double save{}, commit{}, strip{}, respond{}, tackle_rate{}, loss_rate{};
  };
  std::array<Prior, 2> expectations{};
  // [another tracked outlet][active assigned route][warning heard].
  // Legacy tables without these observations use their pooled response.
  std::array<std::array<std::array<double,2>,2>,2> movement_prior{};
  struct Drift { double position_sd{}, velocity_sd{}, covariance{}; };
  std::array<Drift,2> release_drift{};
  struct Presentation {
    double attempt{}, palm{};
  };
  // Public open-play observations, indexed by receipt before release.
  std::optional<std::array<Presentation,2>> presentation;
  enum Feature {
    Intercept,
    Schedule,
    Notice,
    Spread,
    Offset,
    Bend,
    MotionGap,
    Mark,
    RouteKnown,
    Horizon,
    ScheduledHorizon,
    FeatureCount
  };
  using ResponseFit = std::array<double, FeatureCount>;
  std::optional<std::array<Presentation, 2>> windows;
  std::optional<std::array<ResponseFit, 2>> presentation_model;
  bool fitted{};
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
  bool operator==(const Racer &) const = default;
};
double travel(const Racer &, Vec direction, double dt, double effort = 1);
double arrival(const Racer &, Vec point);
struct Projection {
  Vec pos{}, velocity{};
  double sd{};
  bool known{};
};
template <class T> struct Flat : prism::Rows<T> {
  auto find(const Id &key) const {
    auto i = this->lower(key);
    return i == this->end() || i->first != key ? this->end() : i;
  }
};
struct BallCache {
  struct Entry {
    double dt{-1};
    Vec p{}, v{}, w{}, value{};
  };
  std::array<Entry, std::numeric_limits<double>::digits> data{};
  size_t cursor{};
};
// Private estimate made only from successive delivered ball sightings.
struct FlightRead {
  Vec cross{}; // Cov(position, velocity) in each sensor axis
  Tick discontinuity{-1}, last_word{-1};
  unsigned sightings{};
  std::optional<prism::Motion> latest;
  void observe(const prism::AthleteView &, const League &, const Id & = {});
  // Join one more delivered sighting to what the earlier ones said.
  void take(const std::optional<prism::Motion> &, const League &);

private:
  void follow(const prism::AthleteView &, const League &);
  void expect(const prism::AthleteView &, const League &, const Id &);
};
struct Predictor {
  FlightRead flight;
  struct Horizon {
    Racer athlete{};
    Vec anchor{}, ball{}, future{}, mark{};
    double time{-1};
    std::array<Vec, size_t(Tactic::Count)> points{};
  };
  struct Belief {
    mutable Horizon previous;
    Mix weights{};
    std::array<Vec, size_t(Tactic::Count)> expected{};
    Tick last{-1};
    Vec observed{}; // origin of the five one-frame intent forecasts
    Vec anchor{};
  };
  Flat<Belief> beliefs;
  mutable BallCache ball_cache;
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
  struct Slot {
    uint64_t key{};
    Error error;
  };
  std::vector<Slot> slots;
  Error &sample(uint64_t);
  double perturb(const League &, Error &, Tick, Tick, double, Random &);
  double draw(const League &, const Id &, Tick, Tick, double, Random &);
};
enum class Exercise { Open, Passing, Rushing };
struct Facts {
  // Exact self proprioception and public role/orientation only.
  Id id, role;
  int attack{1};
  bool control{}, engaged{}, leg_pin{}, windup_locked{}, snap_hold{};
  bool silent{};
  Tick unmarked{};
  Tick voice_wait{}, set_elapsed{};
  Exercise exercise{Exercise::Open};
  Id isolated_outlet{}; // test fixture only
  bool angles{true}, outlets{true}, recover{true}; // paired policy ablations
};
struct Clock {
  bool imminent{};
  unsigned pending{}, trigger{};
  Tick next{}, last_ball{-1};
  size_t signals{}, whistles{};
  Flat<std::pair<Tick, prism::Cue>> delivered;
  bool contact{}, control{};
  prism::Phase phase{};
  void wake(Tick instant, Timing limits);
  bool due(const prism::AthleteView &, const Facts &, Timing);
};
struct Workspace;
// Returns false for a genuinely observed scene that needs no prior.
bool expected_people(const prism::AthleteView &, const Facts &, const League &,
                     prism::Tracks &);
class Policy {
  std::shared_ptr<Workspace> work;
  const Menu &build(const prism::AthleteView &, const Facts &);
  Random quality, chain_rng;
  Noise::Error carry_error{}, shot_error{};
  std::optional<Option> suspended;
  void chain(const prism::AthleteView &, const Facts &, Menu &, Tick);

  const League &league;
  Facts identity;
  Cycle rng;
  Noise noise;
  size_t read_index{};
  bool planned_view{};
  prism::Tracks scene; // transient search beliefs, never sensor memory
  Tick read_epoch{-1}, inspected{-1};
  void progress(const prism::AthleteView &, const Facts &, Menu &, Tick);
  std::optional<Option> plan;
  void rank(const prism::AthleteView &, const Facts &, Menu &, const Limits &,
            Tick, const Id *);

public:
  const prism::Tracks &last_tracks(const prism::AthleteView &v) const {
    return planned_view ? scene : v.memory;
  }
  Predictor predictor;
  Weights tendencies{};
  Clock clock;
  struct Reuse {
    size_t trajectories{}, races{}, warm{}, plans{};
  } reuse;
  std::vector<Rejection> failures;
  Policy(const Policy &) = delete;
  Policy(Policy &&) = default;
  Policy(const League &, Facts, int64_t seed, const Ratings &);
  // observe() on delivered frames, tick() may also be called between frames.
  const Menu *tick(const prism::AthleteView &, const Facts &);
  Menu decide(const prism::AthleteView &, const Facts &);
  void remember(Rejection);
  void interrupt();
  const auto &interruption() const { return suspended; }
  bool paused() const { return bool(suspended); }
  std::optional<Option> complete(const prism::AthleteView &, const Option &);
  std::optional<Option> resume(const prism::AthleteView &, bool control,
                               double alternative);
  void adopt(const Option &o) { plan = o; }
  static bool switches(double current, double other, double cost, const Rules &,
                       double rating = 1);
};
double bearing(Vec);
// Mechanical precondition when both actions are supplied. The live
// compatibility test also asks whether the partner is participating.
bool exchange_reachable(const Athlete &, const Athlete &);
bool compatible(const Athlete &, const Athlete &, const Option &);
Tick exchange_time(const Athlete &, double seconds, const Rules &, Random &);
double exchange_jitter(const Ratings &, const Rules &);
double probability(double margin, double sd);
double distance(Vec, Vec);
Vec horizontal(Vec);
Vec axis(Vec);
// Command adapter. Only the motor resolves a release, contact or pose.
void learn_signals(const prism::AthleteView &, prism::MessageBoard &, size_t &,
                   const League &);
double body_chance(double lateral, double height, double extent, double radius,
                   double transverse_sd, double vertical_sd);
Command steer(const prism::AthleteView &, const League &, const Option &,
              Command);
enum class Skill { Run, Lunge, Jump, Stoop, Dive };
struct ReachPlan {
  Skill skill{};
  double margin{}, takeoff{}, recovery{};
};
double step_length(const Athlete &, const League &);
double placement_sd(const Ratings &, Rating, const Rules &);
Vec execution_error(Random &, double);
struct Forms {
  std::array<ReachPlan, size_t(Skill::Dive) + 1> available{};
  size_t count{};
};
ReachPlan reach_plan(const Athlete &, const League &, const Limits &,
                     const Racer &, Vec, double, bool, Forms * = nullptr);

struct CutPath {
  Vec start{}, vertex{}, finish{};
  double advance{}, entry{}, exit{}, miss{};
  Tick arrival{}, stem{};
  bool bends{};
};
CutPath solve_cut(Vec, Vec, Vec, double, const Limits &);
double scoop_lead(const Body &, const League &, Vec incoming);
Vec shoulder_lane(const Body &, Vec target, Vec incoming, const League &);
struct Motor {
  bool full_bend{}, no_bend{};
  footwork::Steps feet{};
  bool stepping{true}, read_chest{true}, allow_sell{true};
  Tick selling_until{-1}, offer_after{-1};
  double sell_yaw{}, sell_net{};
  unsigned sales{};
  void offer(const prism::AthleteView &, const Limits &);
  Tick cut_epoch{-1};
  CutPath bend{};
  bool turning{}, through{};
  double departure{};

  Tick route_due{}, look_epoch{-1};
  bool route_gaze{};
  void run_route(const prism::AthleteView &, const League &, const Limits &,
                 const Id &);
  const char *movement_mode = "idle";
  double brake_capacity{}, wrap_radius{};
  int attack{1};
  bool matching{}, cover_deep{};
  Id cover_id;
  Tick cover_seen{-1};
  unsigned cover_step{};
  Vec cover_request{};
  Command cover_command{};
  Id reading; // whose cut the velocity history below belongs to
  std::optional<Vec> tackle_step; // body displacement of a step into him
  Tick planted{-1}, last_body{-1}, load_due{-1};
  Vec last_velocity{}, turn{}, step_direction{}, entry{}, residual{}, strike{};
  double step_distance{};
  Id attention;
  void stride(contact::Player &, Tick, const League &, const Limits &, Command);

  Command command{};
  Option action{};
  Tick due{};
  bool pending{};
  bool arms_set{}, strike_clear{true}, guard_reach{};
  Tick launch{-1}, hands_since{}, engage{};
  Tick meeting{}, last_sample{-1};
  air::Palms palms{};
  void place(Body &, Tick, const League &);
  Tick elapsed_set(Tick t) const {
    return action.contest == air::Action::Leave
               ? 0
               : std::max<Tick>(0, t - hands_since);
  }
  Vec aim{}, incoming_path{}, palm_normal{};
  Vec oncoming{}; // believed velocity of the man he was sent to block
  bool sighted{};
  void track(const prism::AthleteView &, const League &, Tick,
             const FlightRead * = nullptr);
  void execute(contact::Player &, Tick, const League &, const Limits &);
  air::Attempt attempt(const Body &) const;
  void accept(const Menu &, contact::Player &, Tick, const League &, Cycle &);
};
struct Judge {
  enum End { Live, Tackle, Goal, Boundary, Turnover, ClockExpired };
  static End end(const Field &, Vec previous, Vec ball, int attack,
                 bool tackled, bool changed, bool expired,
                 bool grounded_ball = true);
};
} // namespace cx::decision

namespace cx::decision {
// Samples start at the present instant, one per physics step. A caller
// supplies a forecast in the athlete's frame of knowledge (truth in N).
struct Interception {
  size_t index{};
  Vec point{}, incoming{};
  double residual{};
  Vec facing{};
};
std::optional<Interception> receive_path(const Body &, const League &,
                                         std::span<const air::State>, air::Hold,
                                         bool left, bool incline = true,
                                         bool first_edge = false);
Interception pursuit_path(const Body &, const Limits &, std::span<const Vec>,
                          double reach);
} // namespace cx::decision
