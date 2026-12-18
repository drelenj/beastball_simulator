#include "cx/contact.hpp"
namespace cx::contact {
using namespace air;
namespace {
Capsule translate(Capsule a, Vec delta) {
  a.a = add(a.a, delta);
  a.b = add(a.b, delta);
  return a;
}
Capsule interpolate(Capsule a, const Capsule &b, double w) {
  auto lerp = [w](Vec a, Vec b) { return add(a, scale(sub(b, a), w)); };
  a.a = lerp(a.a, b.a);
  a.b = lerp(a.b, b.b);
  a.velocity = lerp(a.velocity, b.velocity);
  a.radius += (b.radius - a.radius) * w;
  return a;
}
// In the victim's inertial frame only the strike moves. A moving
// capsule's distance can fall by at most its fastest endpoint travel.
// Subdivide only ambiguous intervals, including rotations and grazing.
bool swept(const Capsule &a, const Capsule &b, const Capsule &target) {
  auto gap = [&](const Capsule &s) {
    return std::sqrt(closest(s, target).squared) - s.radius - target.radius;
  };
  double da = gap(a), db = gap(b);
  if (std::min(da, db) <= 0)
    return true;
  auto u = sub(b.a, a.a), v = sub(b.b, a.b);
  if (u == v && a.radius == b.radius) {
    // A translation sweeps a parallelogram. Check all four edges, a
    // piercing target axis, and endpoint projections onto its interior.
    auto edge = a;
    for (auto p : {a.a, a.b}) {
      edge.a = p;
      edge.b = add(p, u);
      if (gap(edge) <= 0)
        return true;
    }
    auto d = sub(a.b, a.a);
    double dd = dot(d, d), uu = dot(u, u), du = dot(d, u),
           det = dd * uu - du * du;
    if (det <= 0)
      return false;
    auto project = [&](Vec p) {
      auto x = sub(p, a.a);
      double i = (uu * dot(x, d) - du * dot(x, u)) / det,
             j = (dd * dot(x, u) - du * dot(x, d)) / det;
      return sub(x, add(scale(d, i), scale(u, j)));
    };
    Vec r = project(target.a), s = sub(project(target.b), r);
    double t = dot(s, s) ? std::clamp(-dot(r, s) / dot(s, s), 0., 1.) : 0;
    auto x = sub(add(target.a, scale(sub(target.b, target.a), t)), a.a);
    double w = (dd * dot(x, u) - du * dot(x, d)) / det;
    return w >= 0 && w <= 1 && gap(translate(a, scale(u, w))) <= 0;
  }
  double limit = std::max(norm(u), norm(v)) + std::abs(b.radius - a.radius);
  if (da + db > limit)
    return false;
  auto mid = interpolate(a, b, 1. / 2);
  if ((a.a == mid.a && a.b == mid.b) || (b.a == mid.a && b.b == mid.b))
    return gap(mid) <= 0;
  return swept(a, mid, target) || swept(mid, b, target);
}
} // namespace
HeadHistory::HeadHistory(const Law &l) : interval(l.sample), window(l.rewind) {
  if (interval <= 0 || window % interval || interval % ms)
    throw std::invalid_argument("head grid");
  targets.resize(window / interval + 1);
  path.resize(window / ms + 1);
}
void HeadHistory::record(Tick t, const Rig &r) {
  if (!written)
    first = t;
  else if (t - last != ms)
    throw std::logic_error("head history requires consecutive ticks");
  last = t;
  auto &frame = path[written++ % path.size()];
  for (size_t i = 0; i < count; ++i)
    frame[i] = {r[i].a, r[i].b, r[i].radius};
  if ((t - first) % interval == 0) {
    auto &slot = targets[samples++ % targets.size()];
    slot = {t, {r[0], r[1]}};
  }
}
bool HeadHistory::initiated(size_t striking, const HeadHistory &victim,
                            size_t struck) const {
  if (!written || last != victim.last || first != victim.first || struck >= 2 ||
      striking >= count)
    throw std::logic_error("unaligned contact evidence");
  auto start = std::max(first, last - window);
  size_t sample = (start - first) / interval;
  auto &left = victim.targets[sample % targets.size()];
  auto fixed = left.parts[struck];
  if (start > left.t) {
    auto &right = victim.targets[(sample + 1) % targets.size()];
    // For the odd tick at startup the oldest held observation is exact.
    fixed = interpolate(fixed, right.parts[struck],
                        double(start - left.t) / interval);
  }
  auto actual = [&](Tick t) {
    auto &s = path[((t - first) / ms) % path.size()][striking];
    return translate({s.a, s.b, {}, s.radius},
                     scale(fixed.velocity, -double(t - start) / second));
  };
  auto a = actual(start);
  if (meet(a, fixed))
    return true;
  for (Tick t = start + ms; t <= last; t += ms) {
    auto b = actual(t);
    if (swept(a, b, fixed))
      return true;
    a = b;
  }
  return false;
}
} // namespace cx::contact
