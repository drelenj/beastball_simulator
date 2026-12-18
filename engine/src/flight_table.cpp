#include "cx/flight_table.hpp"
#include <algorithm>
namespace cx::decision {
using namespace air;
FlightTable::FlightTable(const Match &m) : law(m) {
  auto &p = m.standards;
  du = p["flight_grid_mps"];
  // Sum rather than RSS is conservative even at simultaneous takeoff.
  double top = p["top"];
  double peak =
      p["throw_max"] * (1 + p["plant_limit"] / (p["plant_divisor"] * top)) +
      top + std::sqrt(2 * law.gravity * p["leap"]);
  n = int(std::ceil(peak / du));
  int ticks = int(std::llround(p["flight_grid_ms"] * ms / second / law.dt));
  time_step = ticks * law.dt;
  steps = int(std::ceil(p["flight_grid_s"] / time_step));
  if (law.magnus)
    return;
  data.reserve(size_t(n + 1) * (2 * n + 1) * (steps + 1));
  for (int u = 0; u <= n; u++)
    for (int w = -n; w <= n; w++) {
      State s{{}, {du * u, 0, du * w}};
      for (int k = 0; k <= steps; k++) {
        data.push_back({s.p[0], s.p[2], s.v[0], s.v[2]});
        for (int i = 0; i < ticks; i++)
          s = law.free(s, law.dt);
      }
    }
}
namespace {
using Weights4 = std::array<double, 2 + 2>;
Weights4 cubic(double t) {
  // Cardinal cubic interpolation, exact through degree three.
  return {-(t - 1) * (t - 2) * (t - 3) / (2 * 3), t * (t - 2) * (t - 3) / 2,
          -t * (t - 1) * (t - 3) / 2, t * (t - 1) * (t - 2) / (2 * 3)};
}
} // namespace
State FlightTable::path(State s, double t) const {
  double r = std::sqrt(s.v[0] * s.v[0] + s.v[1] * s.v[1]), u = r / du,
         w = s.v[2] / du + n;
  int x = std::clamp(int(u) - 1, 0, n - 3),
      z = std::clamp(int(w) - 1, 0, 2 * n - 3);
  auto a = cubic(u - x), b = cubic(w - z);
  int k = std::min(int(t / time_step), steps - 1);
  Sample p{}, q{};
  for (int i = 0; i <= 3; i++) {
    auto ptr = &data[((x + i) * (2 * n + 1) + z) * (steps + 1) + k];
    for (int j = 0; j <= 3; j++) {
      auto &l = ptr[j * (steps + 1)], &h = ptr[j * (steps + 1) + 1];
      double d = a[i] * b[j];
      p.x += d * l.x;
      p.z += d * l.z;
      p.u += d * l.u;
      p.w += d * l.w;
      q.x += d * h.x;
      q.z += d * h.z;
      q.u += d * h.u;
      q.w += d * h.w;
    }
  }
  double y = t / time_step - k;
  auto sample = [&](double lo, double hi, double v, double e) {
    double slope = (hi - lo) / time_step;
    double f = 3 * slope - 2 * v - e, g = v + e - 2 * slope;
    return std::pair{lo + time_step * y * (v + y * (f + y * g)),
                     v + y * (2 * f + 3 * y * g)};
  };
  auto [dx, v] = sample(p.x, q.x, p.u, q.u);
  auto [dz, vz] = sample(p.z, q.z, p.w, q.w);
  for (int i = 0; i < 2; i++) {
    double d = r ? s.v[i] / r : 0;
    s.p[i] += d * dx;
    s.v[i] = d * v;
  }
  s.p[2] += dz;
  s.v[2] = vz;
  return s;
}
Impact FlightTable::ground(State s) const {
  if (law.magnus || norm(s.v) > extent())
    return law.ground(s);
  auto z = law.material.diameter / 2;
  auto t = (s.v[2] + std::sqrt(s.v[2] * s.v[2] +
                               2 * law.gravity * std::max(0., s.p[2] - z))) /
           law.gravity;
  State h{};
  for (int i = 0; i <= 3; i++) {
    if (!(t >= 0 && t < steps * time_step))
      return law.ground(s);
    h = path(s, t);
    if (h.v[2] >= 0)
      return law.ground(s);
    if (std::abs(h.p[2] - z) <
        std::sqrt(std::numeric_limits<double>::epsilon()))
      break;
    if (i < 3)
      t -= (h.p[2] - z) / h.v[2];
  }
  h.p[2] = z;
  auto out = law.rebound(h);
  if (2 * out.v[2] <= law.gravity * law.dt)
    out.v[2] = 0;
  return {t, h, out};
}
State FlightTable::advance(State s, double dt,
                           std::vector<Impact> *hits) const {
  const double z = law.material.diameter / 2;
  auto start = s;
  double left = dt;
  while (left > 0) {
    if (hits && hits->size() >= 2 && !law.magnus) {
      // This failed proposal already has too many floor contacts.
      // Only the next aiming correction needs its miss vector. Continue
      // short residual hops analytically with the exact impulse. Never
      // return this endpoint as a feasible throw or use it to score one.
      while (left > 0 && s.v[2] > 0) {
        double h = std::min(left, 2 * s.v[2] / law.gravity);
        s.p = add(s.p, scale(s.v, h));
        s.p[2] -= law.gravity * h * h / 2;
        s.v[2] -= law.gravity * h;
        left -= h;
        if (left <= 0)
          return s;
        s.p[2] = z;
        s = law.rebound(s);
        if (2 * s.v[2] <= law.gravity * law.dt)
          s.v[2] = 0;
      }
      return law.advance(s, left);
    }
    if (s.p[2] == z && !s.v[2])
      return law.advance(s, left);
    if (law.magnus || left > steps * time_step || norm(s.v) > extent())
      break;
    auto end = path(s, left);
    if (end.p[2] > z)
      return end;
    auto hit = ground(s);
    if (hit.time > left)
      break;
    left -= hit.time;
    hit.time = dt - left;
    if (hits)
      hits->push_back(hit);
    s = hit.after;
  }
  if (hits)
    hits->clear();
  return law.advance(start, dt, hits);
}
} // namespace cx::decision
