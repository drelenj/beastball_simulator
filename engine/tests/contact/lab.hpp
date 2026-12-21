#pragma once
#include "../air/lab.hpp"
#include "cx/contact.hpp"
#include <cmath>
namespace cx::contact::tests {
using lab::check;
using lab::CSV;
using lab::ratings;
using namespace air;
using Path = std::filesystem::path;
inline void near(double a, double b, double tol = 1e-9) {
  if (!(std::abs(a - b) <= tol)) {
    std::cerr << a << " vs " << b << "\n";
    throw std::runtime_error("contact mismatch");
  }
}
inline Athlete athlete(const Match &m, Id team, double mass = 0,
                       double r = .7) {
  auto a = lab::prototype(m, team);
  for (auto &x : a.ratings.value)
    x = r;
  auto &b = a.body;
  b.height = b.arm_span = m.standards["avg_height"];
  b.standing_reach = m.standards["avg_reach"];
  if (mass) b.mass = mass;
  b.pose = Pose::Tucked;
  build_body(b, m.standards);
  return a;
}
inline Match match(Match m, double ma = 0, double mb = 0) {
  m.roster = {athlete(m, "A", ma), athlete(m, "B", mb)};
  m.ball.holder = m.roster[1].id;
  m.situation.possession = "B";
  m.ball.position = {0, 0, 1};
  return m;
}
inline const Capsule &at(const Rig &r, Site site, bool left = false) {
  for (auto &s : r)
    if (s.site == site && s.left() == left &&
        (site != Site::Forearm || s.hand()))
      return s;
  throw std::runtime_error("missing capsule");
}
inline Vec centre(const Capsule &s) { return scale(add(s.a, s.b), .5); }
// Pose a reaching arm from shoulder to the requested contact point. The
// fixtures may rotate/flex both joints, never extend total arm length.
inline void reach(Body &b, Vec goal, bool left = false) {
  auto &u = b.parts[size_t(left ? Part::LArm : Part::RArm)];
  auto &h = b.parts[size_t(left ? Part::LHand : Part::RHand)];
  auto v = sub(sub(goal, b.position), u.from);
  auto lu = norm(sub(u.to, u.from)), lh = norm(sub(h.to, h.from));
  double len = norm(v);
  check(len >= std::abs(lu - lh) - 1e-9 && len <= lu + lh + 1e-9, "arm reach");
  auto d = unit(v);
  auto across =
      norm(Vec{-d[1], d[0], 0}) ? unit(Vec{-d[1], d[0], 0}) : Vec{1, 0, 0};
  double t = (len * len + lu * lu - lh * lh) / (2 * len);
  u.to = h.from =
      add(u.from, add(scale(d, t),
                      scale(across, std::sqrt(std::max(0., lu * lu - t * t)))));
  h.to = sub(goal, b.position);
}
inline bool has(const Arena &arena, Id name) {
  for (auto &e : arena.events)
    if (e.name == name)
      return true;
  return false;
}
void interactions(Match, const Path &);
void heads(Match, const Path &);
void cost(Match, const Path &);
} // namespace cx::contact::tests
