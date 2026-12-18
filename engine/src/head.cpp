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
void HeadHistory::append(Tick t, const Body &b, const LocalPose &local,
                         const WorldPose &pose, const Rig &r, bool nearby) {
  if (!written)
    first = t;
  else if (t - last != ms)
    throw std::logic_error("nonconsecutive motion");
  last = t;
  // Only a joint or rotation change needs another shape. At most one
  // shape per tick, so no live root can refer to an overwritten key.
  if (generation != local.generation) {
    generation = local.generation;
    key = (key + 1) % shapes.size();
    auto &frame = shapes[key];
    frame.origin = local.offset;
    frame.velocity = local.velocity;
    frame.axis = pose.axes;
    for (size_t i = 0; i < frame.radius.size(); i++)
      frame.radius[i] = pose.parts[i].radius;
  }
  roots[written++ % roots.size()] = {pose.centre, b.velocity, key};
  if (!nearby)
    return;
  ++indexed;
  // Strikes use the indexed motion directly instead of expanding all
  // possible striking parts. The victim needs two velocity samples.
  if ((t - first) % interval == 0) {
    targets[((t - first) / interval) % targets.size()] = {t, {r[0], r[1]}};
    ++samples;
  }
}
Capsule HeadHistory::restore(Tick t, size_t index) const {
  const auto &root = roots[((t - first) / ms) % roots.size()];
  const auto &shape = shapes[root.key];
  auto piece = slices[index];
  auto k = size_t(piece.part);
  auto base = add(root.centre, shape.origin[k]);
  // Preserve the two rounded additions of transform + subdivide.
  return {add(base, scale(shape.axis[k], piece.from)),
          add(base, scale(shape.axis[k], piece.to)),
          add(root.velocity, shape.velocity[k]),
          shape.radius[k],
          0,
          piece.site,
          piece.part};
}
Capsule HeadHistory::target(Tick t, size_t i) const {
  const auto &record = targets[((t - first) / interval) % targets.size()];
  return record.t == t ? record.parts[i] : restore(t, i);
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
  auto left = first + sample * interval;
  auto fixed = victim.target(left, struck);
  if (start > left)
    fixed = interpolate(fixed, victim.target(left + interval, struck),
                        double(start - left) / interval);
  auto actual = [&](Tick t) {
    if (!roots.empty())
      return translate(restore(t, striking),
                       scale(fixed.velocity, -double(t - start) / second));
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
