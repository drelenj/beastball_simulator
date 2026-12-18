#pragma once
#include "decision.hpp"
#include <cmath>

namespace cx::decision {
// Conditional on leading this runner. His mark/zone/pursuit mixture is
// still the prior for other uses. When no timed route is known, temper
// continuation by the directly observed velocity's signal-to-noise ratio.
// A stationary track with zero error is stationary. Do not suppress
// dispersion, including the risk that he changes direction.
inline Projection receiving_point(const Predictor &belief,
                                  const prism::AthleteView &v, const League &l,
                                  const Id &id, double seconds) {
  using namespace air;
  auto q = belief.forecast(v, l, id, seconds);
  if (q.known)
    return q;
  auto &m = v.memory.tracks.at(id);
  double speed2 = m.velocity[0] * m.velocity[0] + m.velocity[1] * m.velocity[1];
  double noise = m.velocity_variance[0] + m.velocity_variance[1];
  double w = noise > 0 ? speed2 / (speed2 + noise) : 1;
  auto path = add(m.position, scale(m.velocity, seconds));
  auto delta = sub(path, q.pos);
  q.sd = std::sqrt(q.sd * q.sd + w * (1 - w) * dot(delta, delta));
  q.pos = add(scale(q.pos, 1 - w), scale(path, w));
  q.velocity = add(scale(q.velocity, 1 - w), scale(m.velocity, w));
  return q;
}
} // namespace cx::decision
