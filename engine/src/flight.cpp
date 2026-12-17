#include "cx/air.hpp"
#include <numeric>
namespace cx::air {
Vec add(Vec a, Vec b) {
  for (size_t i = 0; i < a.size(); ++i)
    a[i] += b[i];
  return a;
}
Vec sub(Vec a, Vec b) {
  for (size_t i = 0; i < a.size(); ++i)
    a[i] -= b[i];
  return a;
}
Vec scale(Vec a, double k) {
  for (auto &x : a)
    x *= k;
  return a;
}
double dot(Vec a, Vec b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
double norm(Vec a) { return std::sqrt(dot(a, a)); }
Vec unit(Vec a) {
  auto d = norm(a);
  if (!(d > 0))
    throw std::invalid_argument("zero direction");
  return scale(a, 1 / d);
}
Vec direction(double yaw, double elevation) {
  auto c = sine(std::numbers::pi / 2 + elevation);
  return {c * sine(std::numbers::pi / 2 + yaw), c * sine(yaw), sine(elevation)};
}
Flight::Flight(const Match &m)
    : material(m.ball.material), gravity(m.standards["gravity"]),
      dt(m.standards["tick_us"] / second) {}
State Flight::free(State s, double h) const {
  auto acceleration = [&](Vec v) {
    auto a = scale(v, -material.drag * norm(v));
    a[2] -= gravity;
    return a;
  };
  auto mid = add(s.v, scale(acceleration(s.v), h / 2));
  return {add(s.p, scale(mid, h)), add(s.v, scale(acceleration(mid), h))};
}
static Impact impact(const Flight &f, State s, double step) {
  auto radius = f.material.diameter / 2;
  double lo = 0, hi = step;
  // Root on the descending branch, including launch from the floor.
  for (int i = 0; i < std::numeric_limits<double>::digits; ++i) {
    double t = std::midpoint(lo, hi);
    if (f.free(s, t).p[2] > radius)
      lo = t;
    else
      hi = t;
  }
  auto b = f.free(s, hi);
  b.p[2] = radius;
  auto out = b;
  double rebound = -b.v[2] * f.material.restitution;
  // When another whole arc would fit in one tick, resolve sustained contact.
  if (2 * rebound <= f.dt * f.gravity)
    out.v[2] = 0;
  else {
    out.v = scale(b.v, f.material.horizontal);
    out.v[2] = rebound;
  }
  return {hi, b, out};
}
Impact Flight::ground(State s) const {
  double elapsed = 0;
  for (;;) {
    auto n = free(s, dt);
    if (n.p[2] <= material.diameter / 2) {
      auto hit = impact(*this, s, dt);
      hit.time += elapsed;
      return hit;
    }
    if (!std::isfinite(n.p[2]))
      throw std::domain_error("flight");
    elapsed += dt;
    s = n;
  }
}
State Flight::advance(State s, double duration,
                      std::vector<Impact> *hits) const {
  if (duration < 0 || !std::isfinite(duration) ||
      s.p[2] < material.diameter / 2)
    throw std::domain_error("flight state");
  double left = duration;
  while (left > 0) {
    if (s.p[2] == material.diameter / 2 && s.v[2] == 0) {
      auto u = norm(s.v);
      if (u > 0) {
        auto h = std::min(left, u / material.roll);
        auto final = std::max(0., u - material.roll * h);
        s.p = add(s.p, scale(s.v, h * (u + final) / (2 * u)));
        s.v = scale(s.v, final / u);
      }
      break;
    }
    double h = std::min(left, dt);
    auto n = free(s, h);
    if (n.p[2] > material.diameter / 2) {
      s = n;
      left -= h;
      continue;
    }
    auto hit = impact(*this, s, h);
    hit.time += duration - left;
    if (hits)
      hits->push_back(hit);
    left = std::max(0., duration - hit.time);
    s = hit.after;
  }
  return s;
}
std::optional<State> Flight::plane(State s, double x) const {
  if (x == s.p[0])
    return s;
  double sign = x > s.p[0] ? 1 : -1;
  while (s.v[0] * sign > 0) {
    auto n = free(s, dt);
    if ((n.p[0] - x) * sign >= 0) {
      auto h = dt * (x - s.p[0]) / (n.p[0] - s.p[0]);
      auto at = free(s, h);
      if (at.p[2] >= material.diameter / 2)
        return at;
      return {};
    }
    if (n.p[2] <= material.diameter / 2)
      return {};
    s = n;
  }
  return {};
}
} // namespace cx::air
