#pragma once
#include "air_math.hpp"
#include "cx/decision.hpp"
#include <algorithm>
namespace cx::decision {
using namespace air;
using prism::Ability;
using prism::AthleteView;
using prism::Meaning;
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
        timing(v.self.ratings, l.p).cadence + Tick(l.p["say_ms"]) * ms)
      break;
    if (i->sender == id && i->team == v.team &&
        i->probability[size_t(kind)] == 1)
      return true;
  }
  return false;
}
Racer racer(const prism::Motion &, const prism::Knowledge &);
struct TrackView {
  Id id;
  bool own{}, active{}, keeper{}, marked{};
  Racer run;
  Vec build;
  double grip, grip_sd, catching, reach;
  Projection projected;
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
  std::vector<TrackView> people;
  Menu menu;
  Search(const League &, const AthleteView &, const Facts &, const Predictor &);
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
  void passes();
  void throws(const TrackView *, Vec, int, bool);
  void deliver(Option &, const Delivery &, const State &, double, double, Vec,
               const TrackView *, const std::vector<Impact> &);
  void exchange(const TrackView &);
  void contact_price(Option &, Vec, double, const TrackView *, double);
  Score foul(const TrackView &, double, double, double);
};
} // namespace cx::decision
