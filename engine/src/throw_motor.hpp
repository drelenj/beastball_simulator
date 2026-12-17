#pragma once
#include "cx/air.hpp"

namespace cx::air::detail {
// T1 and T2 isolate the motor at a prescribed arm speed. All athlete
// commands pass through Throwing::launch, which resolves the power budget.
struct Motion {
  Vec body;
  double factor;
  double movement;
  Tick plant;
};
Motion motion(const Rules &, Vec approach, const Request &);
Delivery motor(const Throwing &, const Athlete &, Request, Motion,
               Random *aim = nullptr, Random *pace = nullptr);
} // namespace cx::air::detail
