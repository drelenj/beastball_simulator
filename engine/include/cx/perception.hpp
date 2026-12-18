#pragma once
#include "air.hpp"
#include <deque>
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
  bool operator==(const Knowledge &) const = default;
};
struct Observed {
  Ability ability;
  double value, sd; // perceived lower bound, or relative speed on a catch
  bool secured{};
  double modifier{1}; // observed technique or hand state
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
  bool operator==(const Motion &) const = default;
};
struct Reading {
  Motion track;
  std::optional<Vec> build;
  Cue cue{};
};
struct Camera {
  Vec eye, axis;
  double half, radar, blur;
  Camera(const Athlete &, const Rules &);
  double angle(Vec point) const;
};
struct Frame {
  Tick at{};
  std::map<Id, Reading> seen;
  std::vector<Motion> anonymous;
  std::optional<Motion> ball;
  bool ball_detail{};
};
struct Scene {
  std::map<Id, const Athlete *> players;
  struct Volume {
    std::array<Segment, size_t(Part::Count)> parts;
    Vec centre{};
    double radius{};
  };
  std::map<Id, Volume> volumes;
  explicit Scene(const Match &, bool geometry = true);
  bool clear(Vec from, Vec to, const Id &observer, const Id &target) const;
  unsigned visible(const Camera &, const Id &observer, const Id &target) const;
};
double velocity_sd(const Rules &, double blur, double speed);
Motion sample(const Camera &, Vec, Vec, double multiplier, const Rules &,
              Random &, bool radar = false);
Frame capture(const Match &, const Scene &, const Athlete &, Tick,
              const std::map<Id, Cue> &, Random &);
struct Assignment {
  std::map<Tick, Vec> route;
  Id responsibility;
  bool operator==(const Assignment &) const = default;
};
struct Plan {
  Id name, formation, receiver, archer;
  std::map<Id, Assignment> jobs;
  bool operator==(const Plan &) const = default;
};
struct Playbook {
  Plan play;
  std::map<Id, Plan> alternatives;
  bool operator==(const Playbook &) const = default;
};
struct Tracks {
  std::map<Id, Motion> tracks;
  std::vector<Motion> radar;
  std::map<Id, Cue> cues;
  std::optional<Motion> ball;
  bool operator==(const Tracks &) const = default;
};
struct Memory : Tracks {
  void receive(const Frame &, Profiles &, const Athlete &, const Rules &);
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
  std::vector<Witness> log;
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
  void close();
  void record(Id, Id, Id);
};
struct Candidate {
  Id id;
  bool field, active, frozen, excluded;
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
  std::deque<Frame> frames;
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
  PublicState public_state;
  const Officials &clocks;
  Motion predict(const Id &, Tick, const Rules &) const;
};
Id stub(AthleteView);
class Core {
  air::Flight physics;
  Cycle streams;
  std::map<Tick, std::vector<Utterance>> messages;
  std::map<Tick, std::vector<std::pair<Id, Utterance>>> signs;
  std::map<Id, Playbook> copies;
  void sync(const Scene &);
  void broadcast(const Scene &, const Utterance &);

public:
  Referee ref;
  std::map<Id, Mind> minds;
  explicit Core(const Match &, int64_t seed);
  // Fixture supplies the receiver spot, public roster and availability.
  void scrimmage(const Match &, Id offence, Id snapper, Vec receiver_spot,
                 bool fresh, Id chosen = {});
  AthleteView view(const Match &, const Athlete &) const;
  bool signal(const Match &, Utterance);
  std::map<Id, Id> step(const Match &, const std::map<Id, Cue> &cues = {},
                        Id (*choose)(AthleteView) = stub);
};
} // namespace cx::prism
