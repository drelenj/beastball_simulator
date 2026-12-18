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
  for (auto i = v.board.heard.rbegin(); i != v.board.heard.rend(); ++i) {
    if (v.clocks.now - i->arrival >
        ms * std::llround(
                 l.c.period *
                 (1 + l.c.spread * (l.c.centre -
                                    skill(v.self.ratings, Rating::Reaction)))) +
            Tick(l.c.say_ms) * ms)
      break;
    if (i->sender == id && i->team == v.team &&
        i->probability[size_t(kind)] == 1)
      return true;
  }
  return false;
}
double decay(double);
Racer racer(const prism::Motion &, const prism::Knowledge &);
struct TrackView {
  Id id;
  bool own{}, active{}, keeper{}, marked{};
  Racer run;
  Vec build;
  double grip, grip_sd, catching, reach;
  Projection projected;
  double variance, jump;
};
struct Look {
  Id key;
  double yaw, worth;
};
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
struct Workspace {
  Policy::Reuse *stats{};
  const Option *best{};
  std::vector<Target> sets;
  std::vector<RaceMemo> times;
  std::array<Vec, size_t(Style::Pitch) + 1> tips{};
  std::array<double, 3> abilities{};
  size_t next{};

  Menu menu;
  std::vector<TrackView> people;
  std::vector<Look> points;
  std::vector<Id> symbols;
  std::vector<Impact> hits;
  Workspace(const League &l) {
    auto n = size_t(l.c.surface_players) * 2 + 2;
    symbols.reserve(n * 3);
    people.reserve(n * 2);
    points.reserve(n * 2);
    menu.actions.reserve(
        (n * 3 + size_t(l.c.aperture_cols * l.c.aperture_rows)) * 2 *
        size_t(l.c.fan_count) * 2);
    menu.signals.reserve(n * 3);
    menu.failures.reserve(menu.actions.capacity());
    times.resize(n * 2);
    sets.resize((n * 3 + size_t(l.c.aperture_cols * l.c.aperture_rows)) * 2);
    for (auto &set : sets)
      set.coarse.reserve(3 * size_t(l.c.arc_samples) + 1);
    hits.reserve(std::numeric_limits<double>::digits);
  }
};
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
  Workspace &pool;
  std::vector<TrackView> &people;
  Menu &menu;
  Search(const League &, const AthleteView &, const Facts &, const Predictor &,
         Workspace &);
  double ep(Vec x, double elapsed = 0, int more = 0, Side who = Side::Own,
            Phase phase = Phase::Live) const;
  bool legal(Vec, bool) const;
  bool returning(Vec) const;
  double risk(Vec, double) const;
  const TrackView *nearest(Vec, bool teammate = false) const;
  void fail(const Id &, Arc, const char *);
  void ground();
  void support();
  void signals();
  void defence();
  struct StyleData {
    Delivery sample{};
    double mult{};
  };
  std::array<StyleData, size_t(Style::Pitch) + 1> styles{};
  double grow{}, precision{}, error_rate{};
  void passes();
  void throws(const TrackView *, Vec, int, bool);
  void deliver(Option &, const Delivery &, const State &, double, double, Vec,
               const TrackView *, const std::vector<Impact> &);
  void exchange(const TrackView &);
  void contact_price(Option &, Vec, double, const TrackView *, double);
  Score foul(const TrackView &, double, double, double, double, double);
};
} // namespace cx::decision
