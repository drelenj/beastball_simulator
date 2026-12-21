#pragma once
#include "cx/air.hpp"
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
namespace lab {
using namespace cx;
using namespace cx::air;
inline void check(bool condition, const char *msg) {
  if (!condition)
    throw std::runtime_error(msg);
}
struct CSV {
  std::ofstream out;
  explicit CSV(const std::filesystem::path &path, const char *header)
      : out(path) {
    out.exceptions(std::ios::badbit | std::ios::failbit);
    out << std::setprecision(17) << header << '\n';
  }
  template <class T, class... Args> void row(T v, Args... args) {
    out << v;
    ((out << ',' << args), ...);
    out << '\n';
  }
};
constexpr double ratings[] = {.4, .5, .6, .7, .8, .9, 1.};
inline Athlete prototype(const Match &m, Id team = "A") {
  Athlete a{};
  a.id = team + ":lab";
  a.team = team;
  for (auto &r : a.ratings.value)
    r = m.standards["centre"];
  auto &b = a.body;
  b.height = m.standards["avg_height"];
  b.arm_span = b.height;
  b.standing_reach = b.height * (m.standards["shoulder"] +
                                 (1 - m.standards["shoulder_width"]) / 2);
  b.mass = m.standards["avg_mass"];
  b.pose = Pose::Loaded;
  build_body(b, m.standards);
  return a;
}
// Aim a no-error trial at a plane. Cancel transverse body velocity,
// find the lower root with the production stepping law.
inline std::optional<Request> aim(const Flight &f, const Rules &p, Vec origin,
                                  Vec target, double speed,
                                  double lateral = 0) {
  Vec delta = sub(target, origin);
  double x = delta[0], y = delta[1];
  double range = std::sqrt(x * x + y * y);
  check(x > 0 && !(lateral != 0 && y != 0), "aim frame");
  auto asin = [](double v) {
    double lo = -std::numbers::pi / 2, hi = -lo;
    for (int i = 0; i < 55; ++i) {
      double mid = (lo + hi) / 2;
      if (sine(mid) < v)
        lo = mid;
      else
        hi = mid;
    }
    return (lo + hi) / 2;
  };
  auto test = [&](double e) {
    double u = speed * sine(std::numbers::pi / 2 + e);
    if (u <= std::abs(lateral))
      return false;
    auto q =
        f.plane({{0, 0, origin[2]},
                 {std::sqrt(u * u - lateral * lateral), 0, speed * sine(e)}},
                range);
    return q && q->p[2] >= target[2];
  };
  double lo = -p["down_deg"] * deg, hi = lo;
  if (test(lo))
    return {};
  while (!test(hi)) {
    if (hi >= p["up_deg"] * deg)
      return {};
    lo = hi;
    hi = std::min(hi + deg, p["up_deg"] * deg);
  }
  for (int i = 0; i < 48; ++i) {
    double mid = (lo + hi) / 2;
    if (test(mid))
      hi = mid;
    else
      lo = mid;
  }
  return Request{Style::Over, speed,
                 asin(y / range) -
                     asin(lateral / (speed * sine(std::numbers::pi / 2 + hi))),
                 hi};
}

void contests(const Match &, const std::filesystem::path &);
void saves(const Match &, const std::filesystem::path &);
} // namespace lab
