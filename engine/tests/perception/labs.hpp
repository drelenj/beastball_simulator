#pragma once
#include "../air/lab.hpp"
#include "cx/perception.hpp"
#include <algorithm>
#include <chrono>
#include <sstream>
namespace vision {
using namespace lab;
using namespace cx::prism;
using Path = std::filesystem::path;
struct Stats {
  double total{}, ss{}, n{};
  void add(double v) {
    total += v;
    ss += v * v;
    n++;
  }
  double mean() const { return total / n; }
  double sd() const { return std::sqrt(ss / n - mean() * mean()); }
  double z() const { return mean() / sd() * std::sqrt(n); }
  void test(double expected, double tol = .05) {
    check(std::abs(sd() / expected - 1) <= tol, "SD");
    check(std::abs(z()) <= 5, "nonzero mean");
  }
};
inline Athlete athlete(const Match &m, Id name, double h = 2.4) {
  auto a = prototype(m, name.substr(0, 1));
  a.id = name;
  a.body.height = a.body.arm_span = h;
  a.body.standing_reach = h * 1.25;
  build_body(a.body, m.standards);
  return a;
}
void optical(Match, const Path &);
void cognition(Match, const Path &);
void mesh(Match, const Path &);
} // namespace vision
