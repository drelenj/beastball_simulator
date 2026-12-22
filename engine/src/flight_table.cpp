#include "cx/flight_table.hpp"
#include <algorithm>
namespace cx::decision {
using namespace air;
FlightTable::FlightTable(const Match &m) : law(m) {
  auto &p = m.standards;
  stride = p["forecast_s"];
  du = p["flight_grid_mps"];
  // Sum rather than RSS is conservative even at simultaneous takeoff.
  double top = rated(p, Rating::Speed);
  double peak =
      rated(p, Rating::ThrowPower) * (1 + p["plant_limit"] / (p["plant_divisor"] * top)) +
      top + std::sqrt(2 * law.gravity * rated(p, Rating::Jump));
  n = int(std::ceil(peak / du));
  int ticks = int(std::llround(p["flight_grid_ms"] * ms / second / law.dt));
  time_step = ticks * law.dt;
  steps = int(std::ceil(p["flight_grid_s"] / time_step));
  data.resize(address(0, 0, (steps / tile + 1) * tile));
  for (int u = 0; u <= n; u++)
    for (int w = -n; w <= n; w++) {
      State s{{}, {du * u, 0, du * w}};
      for (int k = 0; k <= steps; k++) {
        data[address(u, w + n, k)] = {s.p[0], s.p[2], s.v[0], s.v[2]};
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
// The four channels of each endpoint can use a packed multiply/add
// without changing the order of the sixteen terms of any one channel.
#if defined(__GNUC__) && !defined(__clang__) && defined(__x86_64__) &&         \
    !defined(__SANITIZE_ADDRESS__)
__attribute__((target_clones("avx2", "default")))
#endif
State FlightTable::path(State s, double t, Interval &cache) const {
  double r = std::sqrt(s.v[0] * s.v[0] + s.v[1] * s.v[1]);
  int k = std::min(int(t / time_step), steps - 1);
  auto &p = cache.lower, &q = cache.upper;
  // All Newton corrections solve for the very same launch. Reuse
  // the 16-term stencil while both bracketing time knots agree.
  if (cache.index != k) {
    cache.index = k;
    p = q = {};
    double u = r / du, w = s.v[2] / du + n;
    int x = std::clamp(int(u) - 1, 0, n - 3),
        z = std::clamp(int(w) - 1, 0, 2 * n - 3);
    auto a = cubic(u - x), b = cubic(w - z);

    auto base = &data[address(x, z, k)];
    auto next = &data[address(x, z, k + 1)];
    for (int i = 0; i <= 3; i++) {
      auto delta = i * (2 * n + 1) * tile;
      for (int j = 0; j <= 3; j++) {
        auto &l = base[delta + j * tile], &h = next[delta + j * tile];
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
namespace {
// Spinning flights leave the vertical plane, so the grid cannot hold them.
// Fourth-order steps: the law is smooth on this scale.

State leap(const air::Flight &f, State s, double h) {
  auto k1 = f.acceleration(s.v, s.spin);
  auto v2 = add(s.v, scale(k1, h / 2));
  auto k2 = f.acceleration(v2, s.spin);
  auto v3 = add(s.v, scale(k2, h / 2));
  auto k3 = f.acceleration(v3, s.spin);
  auto v4 = add(s.v, scale(k3, h));
  auto k4 = f.acceleration(v4, s.spin);
  State e = s;
  for (int i = 0; i < 3; i++) {
    e.p[i] += h * (s.v[i] + 2 * v2[i] + 2 * v3[i] + v4[i]) / 6;
    e.v[i] += h * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i]) / 6;
  }
  return e;
}
Impact crossing(const Flight &law, State original, State s, State e,
                double stride, double z, double t) {
  // Newton from the far end on the falling branch.
  double h = stride;
  for (int j = 0; j < std::numeric_limits<unsigned>::digits && std::abs(e.p[2] - z) > 1e-9; j++) {
    h = std::clamp(h - (e.p[2] - z) / e.v[2], 0., stride);
    e = leap(law, s, h);
    if (e.v[2] >= 0) return law.ground(original);
  }
  if (std::abs(e.p[2]-z)>1e-9) return law.ground(original);
  e.p[2] = z;
  auto out = law.rebound(e);
  if (2 * out.v[2] <= law.gravity * law.dt) out.v[2] = 0;
  return Impact{t + h, e, out};
}
} // namespace
Impact FlightTable::ground(State s) const {
  const auto original = s;
  if (s.spin != Vec{} && norm(s.v) <= extent()) {
    const double z = law.material.diameter / 2;
    double t = 0;
    for (int i = 0; i * stride < steps * time_step; i++) {
      auto e = leap(law, s, stride);
      if (e.p[2] <= z && e.v[2] <= 0) {
        return crossing(law, original, s, e, stride, z, t);
      }
      s = e;
      t += stride;
    }
  }
  if (original.spin!=Vec{} || norm(original.v) > extent())
    return law.ground(original);
  auto z = law.material.diameter / 2;
  auto t = (s.v[2] + std::sqrt(s.v[2] * s.v[2] +
                               2 * law.gravity * std::max(0., s.p[2] - z))) /
           law.gravity;
  State h{};
  Interval cache;
  for (int i = 0; i <= 3; i++) {
    if (!(t >= 0 && t < steps * time_step))
      return law.ground(s);
    h = path(s, t, cache);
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
    if (hits && hits->size() >= 2) {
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
    if (left > steps * time_step || norm(s.v) > extent())
      break;
    if (s.spin != Vec{}) {
      auto e = s;
      double rest = left, t = 0;
      State prev;
      while (rest > 0) {
        prev = e;
        double h = std::min(rest, stride);
        e = leap(law, e, h);
        rest -= h;
        if (e.p[2] <= z) break;
        t += stride;
      }
      if (e.p[2] > z) return e;
      // Ground uses a full final stride even if the query ended
      // partway through it. Keep its Newton seed and exact time sum.
      if (rest == 0) e = leap(law, prev, stride);
      auto hit = e.p[2] <= z && e.v[2] <= 0
                   ? crossing(law, s, prev, e, stride, z, t)
                   : ground(s);
      if (hit.time > left) break;
      left -= hit.time;
      hit.time = dt - left;
      if (hits) hits->push_back(hit);
      s = hit.after;
      continue;
    }
    Interval bracket;
    auto end = path(s, left, bracket);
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
