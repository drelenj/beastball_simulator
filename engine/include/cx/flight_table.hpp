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
  double du, time_step;
  std::vector<Sample> data;
  air::State path(air::State, double) const;

public:
  explicit FlightTable(const Match &);
  air::Impact ground(air::State) const;
  air::State advance(air::State, double,
                     std::vector<air::Impact> * = nullptr) const;
  double extent() const { return n * du; }
};
} // namespace cx::decision
