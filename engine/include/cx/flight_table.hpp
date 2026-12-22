#pragma once
#include "air.hpp"

namespace cx::decision {
// Vertical plane indexed by (speed*cos(elevation), speed*sin(elevation)).
// Height and horizontal translation do not enter the grid. Derivatives
// at the temporal knots are the integrated flight velocities.
class FlightTable {
  struct Sample {
    double x, z, u, w;
  };
  air::Flight law;
  int n, steps;
  double du, time_step, stride;
  // Interleave nearby launch components inside short time tiles.
  static constexpr int tile = 2 * 2;
  std::vector<Sample> data;
  size_t address(int u, int w, int k) const {
    return size_t(((k / tile * (n + 1) + u) * (2 * n + 1) + w) * tile +
                  k % tile);
  }
  struct Interval {
    int index{-1};
    Sample lower{}, upper{};
  };
  air::State path(air::State, double, Interval &) const;

public:
  explicit FlightTable(const Match &);
  air::Impact ground(air::State) const;
  air::State advance(air::State, double,
                     std::vector<air::Impact> * = nullptr) const;
  double extent() const { return n * du; }
};
} // namespace cx::decision
