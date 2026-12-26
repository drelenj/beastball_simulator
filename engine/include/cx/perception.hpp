#pragma once
#include "geometry.hpp"
#include <chrono>
#include <deque>
#include <list>
namespace cx::prism {
enum class Ability { Speed, Start, Brake, Side, Leap, Catch, Arm, Grip, Count };
using enum Ability;
template <class T> using Capacities = std::array<T, size_t(Count)>;
struct Normal {
  double mean{}, sd{};
  bool operator==(const Normal &) const = default;
};
struct Knowledge {
  Id team;
  Capacities<Normal> traits{};
  Vec build{};
  size_t samples{};
  double distrust{};
  bool operator==(const Knowledge &) const = default;
};
struct Observed {
  Ability ability;
  double value, sd; // perceived lower bound, or relative speed on a catch
  bool secured{};
  double modifier{1}; // observed technique or hand state
};
// Owned by Core. All values come from the match's immutable standards.
struct BuildLaw {
  Vec mean;
  Capacities<Vec> slope;
  Capacities<double> sd;
  explicit BuildLaw(const Rules &);
};
struct Profiles {
  std::map<Id, Knowledge> known;
  struct Bound {
    Normal prior;
    Observed strongest;
    double instinct;
  };
  std::map<std::pair<Id, Ability>, Bound> bounds;
  void start(const Athlete &, const Athlete &, const Rules &, Random &);
  void see(const Id &, Vec, const Id &own_team, const Rules &);
  void see(const Id &, Vec, const Id &, const Rules &, const BuildLaw &,
           Knowledge &);
  void learn(const Id &, Observed, double instinct, const Rules &);
};
enum Parts : unsigned {
  Head = 1,
  Upper = 2,
  Lower = 1 << 2,
  Full = Head | Upper | Lower
};
enum class Cue { None, Windup, FullDraw, Sprint, ThrowRelease, Secure, Drop };
struct Motion {
  Vec position{}, velocity{}, variance{}, velocity_variance{}, spin{};
  Tick captured{}, updated{};
  Id team;
  unsigned parts{};
  std::optional<double> shoulder;
  double shoulder_sd{};
  bool low_profile{}; // optical posture cue, never attached to radar
  bool operator==(const Motion &) const = default;
};
struct Reading {
  Motion track;
  std::optional<Vec> build;
  Cue cue{};
  // His arms and chest are in view: is there a ball in them?
  std::optional<bool> carrying;
};
struct Camera {
  Vec eye, axis;
  double half, radar, blur;
  Camera(const Athlete &, const Rules &);
  void orient(const Body &);
  double angle(Vec point) const;
};
// Small ordered collections, retaining capacity between frames. Stable
// lexicographic order is significant for drift draws and eviction ties.
template <class T> struct Rows {
  using Pair = std::pair<Id, T>;
  std::vector<Pair> data;
  auto begin() const { return data.begin(); }
  auto end() const { return data.end(); }
  auto begin() { return data.begin(); }
  auto end() { return data.end(); }
  size_t size() const { return data.size(); }
  bool empty() const { return data.empty(); }
  void clear() { data.clear(); }
  void erase(typename std::vector<Pair>::iterator it) { data.erase(it); }
  auto lower(const Id &k) const {
    return std::lower_bound(begin(), end(), k,
                            [](auto &r, auto &id) { return r.first < id; });
  }
  bool contains(const Id &k) const {
    auto i = lower(k);
    return i != end() && i->first == k;
  }
  const T &at(const Id &k) const {
    auto i = lower(k);
    if (i == end() || i->first != k)
      throw std::out_of_range(k);
    return i->second;
  }
  T &operator[](const Id &k) {
    if (empty() || data.back().first < k)
      return data.emplace_back(k, T{}).second;
    auto i = begin() + (lower(k) - begin());
    if (i == end() || i->first != k)
      i = data.emplace(i, k, T{});
    return i->second;
  }
  bool operator==(const Rows &) const = default;
};
struct Frame {
  Tick at{};
  Rows<Reading> seen;
  std::vector<Motion> anonymous;
  std::optional<Motion> ball;
  bool ball_detail{};
};
struct Scene {
  std::map<Id, const Athlete *> players;
  using Volume = WorldPose;
  const GeometryFrame *shared{};
  bool borrowed{};
  const Volume &volume(size_t i) const {
    return shared ? shared->poses[source[i]] : volumes[i];
  }
  void borrow(const GeometryFrame &);
  struct Geometry {
    Vec position{}, dive_axis{};
    double tilt{}, heading{}, centre{}, eyes{};
    bool inclined{};
    std::array<Segment, size_t(Part::Count)> parts{};
    bool same(const Body &) const;
  };
  std::vector<const Athlete *> roster;
  std::vector<size_t> source;
  std::vector<const Id *> keys;
  std::vector<Geometry> previous;
  std::vector<Volume> volumes;
  size_t revision{};
  void bind(const Match &);
  void refresh();
  size_t index(const Id &) const;
  bool clear(Vec, Vec, size_t, size_t) const;
  unsigned visible(const Camera &, size_t, size_t) const;
  explicit Scene(const Match &, bool geometry = true);
  bool clear(Vec from, Vec to, const Id &observer, const Id &target) const;
  unsigned visible(const Camera &, const Id &observer, const Id &target) const;
};
struct Noise {
  double range, bearing, motion, fraction, radar, edge, ball_divisor, fix_angle,
      fix_gain;
  double precision(double angle) const {
    return angle <= fix_angle ? fix_gain : 1;
  }
  Vec build;
  Noise(const Rules &, double blur);
};
struct Rays {
  struct Target {
    unsigned mask;
    double gain;
  };
  std::vector<Target> targets;
  size_t revision{};
  Vec eye{}, axis{}, ball{};
  bool detail{};
  double gain{};
  void project(const Scene &, size_t, const Camera &, Vec, const Noise &);
};
void expose(Frame &, const Match &, const Scene &, size_t, Tick,
            const std::map<Id, Cue> &, Random &, const Camera &, const Noise &,
            const Rays &);
double velocity_sd(const Rules &, double blur, double speed);
Motion sample(const Camera &, Vec, Vec, double multiplier, const Rules &,
              Random &, bool radar = false);
Frame capture(const Match &, const Scene &, const Athlete &, Tick,
              const std::map<Id, Cue> &, Random &);
// The named route knot is the front of a reception window. All authored
// times are relative to the snap until the play is installed.
struct CatchWindow {
  Vec place{};
  Tick opens{}, closes{};
  bool operator==(const CatchWindow &) const = default;
};
struct Read {
  Id receiver;
  size_t window{};
  Vec clear{};
  double radius{};
  bool operator==(const Read &) const = default;
};
enum class Exit { Open, Run, Protect };
struct Assignment {
  std::map<Tick, Vec> route;
  Id responsibility;
  std::vector<CatchWindow> windows;
  bool operator==(const Assignment &) const = default;
};
struct Plan {
  Id name, formation, receiver;
  std::map<Id, Assignment> jobs;
  std::vector<Read> reads;
  Exit exit{};
  bool relative{};
  std::string encode() const;
  static Plan decode(std::string_view);
  std::string digest() const;
  void snap(Tick);
  bool operator==(const Plan &) const = default;
};
struct Playbook {
  Plan play;
  std::map<Id, Plan> alternatives;
  bool operator==(const Playbook &) const = default;
};
struct Tracks {
  Rows<Motion> tracks;
  std::vector<Motion> radar;
  std::map<Id, Cue> cues;
  std::optional<Motion> ball;
  Id held; // the man he last saw it with, empty once he sees it apart
  bool landed{}; // he has seen it on or come up off the turf since a throw or catch
  bool operator==(const Tracks &) const = default;
};
struct Retention {
  size_t limit;
  Tick lifetime;
  double drift, spread;
  Retention(const Athlete &, const Rules &);
};
struct StageCost {
  using Clock = std::chrono::steady_clock;
  using Duration = Clock::duration;
  Duration capture{}, occlusion{}, memory{}, beliefs{}, mesh{}, view{};
};
struct Memory : Tracks {
  void receive(const Frame &, Profiles &, const Athlete &, const Rules &,
               const Retention &, const BuildLaw &, StageCost *);
  void receive(const Frame &, Profiles &, const Athlete &, const Rules &);
  void advance(Tick, bool, const air::Flight &, const Retention &, Random &);
  void advance(Tick, bool live, const air::Flight &, const Athlete &,
               const Rules &, Random &);
  bool operator==(const Memory &) const = default;
};
double growth(double anticipation, double seconds, const Rules &);
Motion forecast(const Motion &, Tick, const Knowledge &, double anticipation,
                const Rules &, const Assignment *prior = nullptr);
Vec estimate_landing(const Motion &, const air::Flight &);
air::State predict_ball(const Motion &, double seconds, const air::Flight &);
enum class Phase { Dead, Scrimmage, Toss, Timeout, Live };
struct Officials {
  Tick now{}, game{}, drive{}, snap{};
  Phase phase{};
  bool radio{}, hurry{};
  Id offence, receiver, defender;
  Tick snapped{-1};
  bool operator==(const Officials &) const = default;
};
enum class Message { Play, Adjustment, Preload };
struct Transmission {
  Tick finished;
  Message kind;
  Plan content;
};
struct Referee {
  const Rules &rules, &p;
  Officials state;
  size_t revision{};
  Tick cutoff, protect;
  std::list<Witness> log;
  std::map<Id, Playbook> coaches;
  std::map<Id, std::pair<Tick, Playbook>> prior;
  std::map<Id, std::deque<Transmission>> pending;
  std::set<Id> warned;
  explicit Referee(const Match &);
  void whistle(Id offence, Id receiver, Id defence, bool fresh,
               bool toss = false);
  bool send(Id team, Message, Plan);
  bool hurry(const Id &);
  bool release(bool set, bool legal);
  void timeout(bool start);
  void step();

private:
  Phase paused{};
  std::list<Witness> terminal;
  Witness blank() const;
  void close();
  void record(Id, Id, Id);
};
struct Candidate {
  Id id;
  bool field, active, excluded;
  double playmaking, defending;
  Tick arrival;
};
Id designate(std::span<const Candidate>, bool attack, Id snapper,
             Tick remaining);
enum class Meaning {
  SwitchPlay,
  ChangeJob,
  Cover,
  Request,
  Pass,
  Handoff,
  Switch,
  Claim,
  Help,
  Total
};
using Distribution = std::array<double, size_t(Meaning::Total)>;
struct Word {
  Id team, sender, code;
  Tick arrival;
  Distribution probability;
  Id subject{}, recipient{}; // only known to teammates
  Vec point{};
  Tick meet{};
  bool operator==(const Word &) const = default;
};
struct MessageBoard {
  std::vector<Word> heard;
  std::map<std::pair<Id, Id>, Distribution> meanings;
  void infer(size_t word, Meaning observed, double instinct, const Rules &);
  bool operator==(const MessageBoard &) const = default;
};
struct Utterance {
  Id sender, code;
  Meaning meaning;
  bool hand{};
  Id key{};
  Assignment job{};
};
double audible(double, const Rules &);
struct Mind {
  Tick next{}, decision{};
  // Delivery lag equals the capture period. Read the old buffer only
  // after all new frames have been captured.
  std::array<Frame, 2> frames;
  size_t write{};
  bool pending{};
  Rays rays;
  Profiles profiles;
  Memory memory;
  MessageBoard board;
  Playbook own;
};
struct AthleteView {
  Id team;
  Self self;
  const Tracks &memory;
  const std::map<Id, Knowledge> &others;
  const Playbook &own;
  const MessageBoard &board;
  const PublicState &public_state;
  const Officials &clocks;
  Motion predict(const Id &, Tick, const Rules &) const;
};
Id stub(AthleteView);
// MSVC allocates a sentinel even in an empty map. Share this one.
inline const std::map<Id, Cue> no_cues;
class Core {
  air::Flight physics;
  Cycle streams;
  std::map<Tick, std::vector<Utterance>> messages;
  std::map<Tick, std::vector<std::pair<Id, Utterance>>> signs;
  Scene scene;
  BuildLaw build;
  struct Slot {
    Mind *mind;
    Random *sense, *drift;
    Timing timing;
    Retention retention;
    Noise noise;
    Camera camera;
  };
  // Whole-tick clocks. Only due slots are visited, in stable id order.
  struct Schedule {
    using Due = std::pair<Tick, size_t>;
    std::vector<Due> heap;
    std::vector<size_t> ready;
    void enqueue(Tick at, size_t i);
    void pop(Tick now);
  } senses, choices;
  std::vector<Slot> slots;
  Rows<Id> decisions;
  std::map<Id, Playbook> copies;
  const Playbook empty;
  mutable PublicState published;
  void publish(const Match &) const;
  AthleteView current_view(const Athlete &) const;
  size_t synced{};
  void dispatch(const Scene &, Tick, const Rules &);
  void sync(const Scene &);
  void broadcast(const Scene &, const Utterance &);

public:
  Referee ref;
  std::map<Id, Mind> minds;
  explicit Core(const Match &, int64_t seed);
  // Fixture supplies the receiver spot, public roster and availability.
  void scrimmage(const Match &, Id offence, Id snapper, Vec receiver_spot,
                 bool fresh, Id chosen = {});
  // A borrowed view, valid until the next publication or tick.
  AthleteView view(const Match &, const Athlete &) const;
  bool signal(const Match &, Utterance, const GeometryFrame *frame = nullptr);
  Core(const Core &) = delete;
  Core &operator=(const Core &) = delete;
  StageCost *profile{};
  // Borrowed until the next tick. Copy to retain the results.
  const Rows<Id> &step(const Match &, const std::map<Id, Cue> &cues = no_cues,
                       Id (*choose)(AthleteView) = stub,
                       const GeometryFrame *frame = nullptr);
};
} // namespace cx::prism
