#pragma once
#include "decision.hpp"
namespace cx::decision {
// Same physical interception primitives for a live Finish and a given wrap.
Vec approach(const Body &, const Limits &, Vec gap, Vec runner, bool beaten,
             double early, double controlled);
std::optional<Vec> step_across(const Body &, Vec gap, Vec runner, double length,
                               double first, double last);
}
