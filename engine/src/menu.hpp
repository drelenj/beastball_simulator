#pragma once
#include "air_math.hpp"
#include "cx/decision.hpp"
#include <algorithm>
namespace cx::decision {
using namespace air;
using prism::Ability;
using prism::AthleteView;
using prism::Meaning;
inline thread_local bool reference_math = false;
struct ReferenceScope {
  bool prev = reference_math;
  explicit ReferenceScope(bool use) { reference_math = use; }
  ~ReferenceScope() { reference_math = prev; }
};
double through_mouth(const League &, Vec, double radius, double lateral, double vertical, double cross);
inline double square(double x) { return x * x; }
inline double quadrature(double x, double y) {
  return std::sqrt(square(x) + square(y));
}
inline double secs(Tick t) { return double(t) / second; }
inline double rad(double x) {
  return x - 2 * std::numbers::pi *
                 std::floor((x + std::numbers::pi) / (2 * std::numbers::pi));
}
inline double fraction(double x) { return std::clamp(x, 0., 1.); }
inline bool called(const AthleteView &v, const Id &id, Meaning kind,
                   const League &l) {
  // Each threatened path can query several signal kinds for every
  // track. Resolve the actor's hearing window once per lookup and
  // ignore unrelated words before touching variable-length IDs.
  auto span =
      ms * std::llround(
               l.c.period *
               (1 + l.c.spread * (l.c.centre -
                                  skill(v.self.ratings, Rating::Reaction)))) +
      Tick(l.c.say_ms) * ms;
  for (auto i = v.board.heard.rbegin(); i != v.board.heard.rend(); ++i) {
    if (v.clocks.now - i->arrival > span)
      break;
    if (i->probability[size_t(kind)] == 1 && i->sender == id &&
        i->team == v.team)
      return true;
  }
  return false;
}
double decay(double);
Vec cover_lane(const Racer &, const Body &, const Limits &, const Timing &, int,
               double * = nullptr);
Racer racer(const prism::Motion &, const prism::Knowledge &);
inline const prism::Word *incoming(const AthleteView &v, const Id &id) {
  for (auto i = v.board.heard.rbegin(); i != v.board.heard.rend(); ++i)
    if (i->probability[size_t(Meaning::Pass)] == 1 && i->team == v.team)
      // One ball. A new pass announcement supersedes the previous addressee.
      return i->subject == id && i->meet > v.clocks.now ? &*i : nullptr;
  return nullptr;
}
enum class PassAim { Current, Window, Space, Arrival, Count };
struct TrackView {
  Id id;
  bool own{}, active{}, keeper{}, marked{};
  Racer run;
  Vec build;
  double grip, grip_sd, catching, reach;
  Projection projected;
  double variance, jump;
  struct Matchup {
    bool ready{};
    double drive{}, impact{}, escape{}, topple{}, gap{};
    std::array<double, 3> grip{};
  };
  mutable Matchup matchup{};
  bool low{};
};
struct Look {
  Id key;
  double yaw, worth, value{};
};
// The lane price is the largest leg probability. The transverse and
// handling factors lie in [0,1], so 'upper' bounds every possible update.
// Test absorption in binary64, never against a chosen tolerance.
inline bool absorbed(double upper, double prior, double live, double largest,
                     double stopped, double held) {
  if (upper <= prior)
    return true;
  double bound = live * upper;
  return bound <= largest && 1 - upper == 1 && stopped + bound == stopped &&
         held + bound == held;
}
struct RaceMemo {
  Racer r{};
  Vec aim{};
  double t{-1};
};
struct Proposal {
  int variant;
  Arc arc;
  Request q;
  double flight, error, elapsed;
  State end;
  Delivery launch;
  Impact hit;
  Vec target{};
  double wait{};
};
struct Target {
  Vec aim, velocity, position;
  Id id;
  double late{}, cap{}, yaw{}, brake{}, clock{};
  Pose pose{};
  bool left{}, present{};
  size_t trials{}, unsearched{}, key{};
  double required{};
  bool expired{};
  std::vector<Proposal> coarse;
};
// All launches at one aim share the catch-zone approach geometry.
constexpr int table_stride = std::numeric_limits<unsigned char>::max() + 1;
struct Curves {
  static constexpr int coefficients = 3 + 1; // cubic, including constant
  using Row =
      std::array<double,
                 (table_stride * std::numeric_limits<double>::digits + 1) *
                     coefficients>;
  Row cdf{}, negexp{};
  Curves();
};
const Curves &curves();
// One independent column per double lane of an AVX-512 register.
using Column = std::array<double, std::numeric_limits<unsigned char>::digits>;
struct Pack {
  Column x, y, z, vx, vy, vz, k, top, side, brake, uncertainty, variance, reach,
      high, low, lift, leap, zvar, catching, palm_var, fall;
};
struct Approach {
  const TrackView *actor;
  double start, turn, range, k;
  double at(double) const;
};
struct Passage {
  double near{}, survival{1}, keeper{}, block{}, secured{}, weight{};
  Vec lost{};
  std::array<Vec, 3> innovations;
  std::array<Vec, 2> initial;
  void account(const TrackView &op, double hazard, double grip, Vec position) {
    double stopped = survival * hazard;
    secured += stopped * grip;
    if (op.keeper)
      keeper += stopped;
    else
      block += stopped;
    if (stopped > weight) {
      lost = position;
      weight = stopped;
    }
    survival *= 1 - hazard;
  }
};
struct Threat {
  Vec y, ray;
  double r, variance, pass, danger;
};
struct Workspace {
  std::vector<Threat> threats;
  std::vector<Approach> approaches;
  std::vector<Pack> packs;
  bool vectorized{};
  std::vector<Passage> passages;
  Vec last_aim{};
  bool prepared{};
  double partner_best{};
  // Own speech, not a delivery receipt. A revised aim at the same
  // runner during one pass plan need not start the warning clock over.
  Id warned;
  Tick speech_start{};
  double voice_offset(const AthleteView &view, const Facts &f, const Id &id) const {
    return warned==id ? double(speech_start-view.clocks.now)/second : secs(f.voice_wait);
  }
  Policy::Reuse *stats{};
  const Option *best{};
  std::vector<Target> sets;
  std::vector<RaceMemo> times;
  std::array<Vec, size_t(Style::Pitch) + 1> tips{};
  std::array<double, 3> abilities{};
  size_t next{};
  std::optional<Limits> dynamics;
  Ratings rated;
  const Limits &resolve(const Ratings &r, const Rules &p) {
    if (!dynamics || r.value != rated.value) {
      rated = r;
      dynamics.emplace(r, p);
    }
    return *dynamics;
  }

  Menu menu;
  std::vector<TrackView> people;
  struct PathPrice {
    Option *action;
    Vec velocity;
  };
  std::vector<PathPrice> moving;
  std::vector<std::pair<Option *, const Option *>> equivalent;
  std::vector<Look> points;
  std::vector<Id> symbols;
  std::vector<Impact> hits;
  Workspace(const League &l) {
    auto n = size_t(l.c.surface_players) * 2 + 2;
    packs.reserve(n * 2 / Column{}.size() + 1);
    approaches.reserve(n * 2);
    passages.reserve(3 * size_t(l.c.arc_samples) + 1);
    symbols.reserve(n * 3);
    people.reserve(n * 2);
    threats.reserve(n * 2);
    points.reserve(n * 2);
    menu.actions.reserve((n * (size_t(PassAim::Count) + 1) +
                          size_t(l.c.aperture_cols * l.c.aperture_rows)) *
                         2 * size_t(l.c.fan_count) * 2);
    moving.reserve(menu.actions.capacity());
    equivalent.reserve(menu.actions.capacity());
    menu.signals.reserve(n * 3);
    menu.failures.reserve(menu.actions.capacity());
    times.resize(n * 2);
    sets.resize((n * (size_t(PassAim::Count) + 1) +
                 size_t(l.c.aperture_cols * l.c.aperture_rows)) *
                2);
    for (auto &set : sets)
      set.coarse.reserve(3 * size_t(l.c.arc_samples) + 1);
    hits.reserve(std::numeric_limits<double>::digits);
  }
};
double silhouette(const League &, double lateral, double z, double height,
                  double reach, double radius, double sx, double sz);
struct Search {
  const League &l;
  const Rules &p;
  const AthleteView &v;
  const Facts &self;
  const Predictor &prediction;

  Athlete a{};
  Limits limits;
  Racer own;
  Vec here, forward, goal, home, ball;
  Timing timing_self;
  double cadence, window, clock;
  int count;
  // A local continuation, discarded when the next view arrives.
  bool rolling{};
  const TrackView *receiving_mate{};
  Vec receive_place{};
  double receive_after{}, receive_chance{};
  Workspace &pool;
  std::vector<TrackView> &people;
  Menu &menu;
  Search(const League &, const AthleteView &, const Facts &, const Predictor &,
         Workspace &);
  double ep(Vec x, double elapsed = 0, int more = 0, Side who = Side::Own,
            Phase phase = Phase::Live) const;
  bool legal(Vec, bool) const;
  bool returning(Vec) const;
  Vec onward(Vec from, Racer runner, double after, double span) const;
  double run_value(Vec, Racer, double) const;
  double progress(Vec from, Racer runner, double after) const;
  double risk(Vec, double) const;
  // Chance that a runner reaches the goal mouth before anyone he races.
  // going: chance he is really on his way to the runner
  struct Stopper { Racer run; double reach, sd, later, going{1}; };
  struct Race { double chance{}, seconds{}; };
  Race breakaway(Racer runner, Vec mouth, double left,
                   std::span<const Stopper>, Vec *cut = nullptr) const;
  double upside(Race, double base, double elapsed) const;
  const TrackView *nearest(Vec, bool teammate = false) const;
  void fail(const Id &, Arc, const char *);
  void price_paths();
  void spell();
  void ground();
  void support(std::optional<double> leaving = {});
  void signals();
  const TrackView *carrier() const;
  bool free_ball() const;
  void defence();
  void defend_signals(const TrackView *);
  void contest();
  void keeper();
  Option &option(Family, Vec, const Id & = {});
  double against(Vec, double = 0, int = 0) const;
  struct StyleData {
    Delivery sample{};
    double mult{};
  };
  std::array<StyleData, size_t(Style::Pitch) + 1> styles{};
  double grow{}, precision{}, error_rate{};
  void passes();
  void throws(const TrackView *, Vec, int, bool, bool lead = false, bool check = false);
  double dive_time(const TrackView &) const;
  void prepare(Vec);
  void batch(const Proposal *, size_t);
  void deliver(Passage &, Option &, const Delivery &, const State &, double,
               double, Vec, const TrackView *, const std::vector<Impact> &);
  void exchange(const TrackView &);
  void contact_price(Option &, Vec, double, const TrackView *, double, const Vec *end_velocity=nullptr);
  Score foul(const TrackView &, double, double, double, double, double);
};
} // namespace cx::decision
