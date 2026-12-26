#include "cx/geometry.hpp"
#include <cstring>
namespace cx {
using namespace air;
bool LocalPose::matches(const Body &b) const {
  // Only translation and uniform body velocity may vary on a cache hit.
  // Any changed local joint, including its velocity, invalidates the pose.
  return valid && tilt == b.dive_tilt && heading == b.torso.angle &&
         inclined == (b.prone || b.diving) && axis == b.dive_axis &&
         com == b.com_height && eyes == b.eye_height &&
         std::memcmp(parts.data(), b.parts.data(), sizeof(parts)) == 0;
}
void WorldPose::transform(const Body &b) {
  LocalPose temp;
  transform(b, temp);
}
bool WorldPose::transform(const Body &b, LocalPose &cache) {
  // The cache belongs to this athlete and this output pose. The stored
  // axes and radii are already in the output when only translation changed.
  bool changed = !cache.matches(b);
  if (changed) {
    auto f = (b.prone || b.diving) ? b.dive_axis : direction(b.torso.angle, 0);
    double c = 1 - b.dive_tilt, d = std::sqrt(1 - c * c);
    Vec up{d * f[0], d * f[1], c}, front{c * f[0], c * f[1], -d},
        side{-f[1], f[0], 0};
    auto rotate = [&](Vec x) {
      return add(scale(front, x[0]), add(scale(side, x[1]), scale(up, x[2])));
    };
    ++cache.generation;
    cache.valid = true;
    cache.parts = b.parts;
    cache.axis = b.dive_axis;
    cache.heading = b.torso.angle;
    cache.tilt = b.dive_tilt;
    cache.inclined = b.prone || b.diving;
    cache.com = b.com_height;
    cache.eyes = b.eye_height;
    cache.rise =
        c * b.com_height + b.dive_tilt * b.parts[size_t(Part::Torso)].radius;
    cache.eye = scale(up, b.eye_height - b.com_height);
    if(b.eye_forward) cache.eye=add(cache.eye,scale(front,b.eye_forward));
    for (size_t i = 0; i < parts.size(); i++) {
      auto &s = b.parts[i];
      auto &w = parts[i];
      auto origin = s.from;
      origin[2] -= b.com_height;
      cache.offset[i] = rotate(origin);
      axes[i] = rotate(sub(s.to, s.from));
      cache.velocity[i] = rotate(s.velocity);
      w.elbow = rotate(s.elbow);
      w.palm_normal = s.palm_normal;
      w.mass = s.mass;
      w.radius = s.radius;
    }
    // Only endpoints on the outer shell can define the sphere after
    // translation. Include ties and near-ties. For the fast path, the
    // translation is bounded by eps^(-1/4) times the local scale.
    // The sqrt(eps) guard exceeds the rounding of both additions,
    // subtraction and norm even at that limit.
    std::array<double, size_t(Part::Count)> extent{};
    double outer = 0;
    for (size_t i = 0; i < parts.size(); i++) {
      auto x = cache.offset[i], y = add(x, axes[i]);
      extent[i] = parts[i].radius + std::sqrt(std::max(dot(x, x), dot(y, y)));
      outer = std::max(outer, extent[i]);
    }
    auto guard = std::sqrt(std::numeric_limits<double>::epsilon());
    cache.radius_limit = (1 + outer) / std::sqrt(guard);
    cache.exterior = 0;
    for (size_t i = 0; i < extent.size(); i++)
      if (outer - extent[i] <= (1 + outer) * guard)
        cache.outer[cache.exterior++] = static_cast<unsigned char>(i);
  }
  centre = b.position;
  centre[2] += cache.rise;
  eye = add(centre, cache.eye);
  bool level =
      !changed && cache.z == b.position[2] && cache.vz == b.velocity[2];
  cache.z = b.position[2];
  cache.vz = b.velocity[2];
  auto update = [&]<size_t N>() {
    for (size_t k = 0; k < N; k++)
      bounds.lo[k] = bounds.hi[k] = b.position[k];
    for (size_t i = 0; i < parts.size(); i++) {
      auto &w = parts[i];
      for (size_t k = 0; k < N; k++) {
        w.from[k] = centre[k] + cache.offset[i][k];
        w.to[k] = w.from[k] + axes[i][k];
        w.velocity[k] = b.velocity[k] + cache.velocity[i][k];
        bounds.lo[k] =
            std::min(bounds.lo[k], std::min(w.from[k], w.to[k]) - w.radius);
        bounds.hi[k] =
            std::max(bounds.hi[k], std::max(w.from[k], w.to[k]) + w.radius);
      }
    }
  };
  if (level)
    update.template operator()<2>();
  else
    update.template operator()<3>();
  radius = 0;
  auto extend = [&](const Segment &w) {
    auto x = sub(w.from, centre), y = sub(w.to, centre);
    radius =
        std::max(radius, w.radius + std::sqrt(std::max(dot(x, x), dot(y, y))));
  };
  if (std::max({std::abs(centre[0]), std::abs(centre[1]),
                std::abs(centre[2])}) <= cache.radius_limit) {
    for (size_t j = 0; j < cache.exterior; j++)
      extend(parts[cache.outer[j]]);
  } else
    for (auto &w : parts)
      extend(w);
  for (auto i : {Part::LArm, Part::RArm}) {
    auto &s = parts[size_t(i)];
    if (s.elbow == Vec{})
      continue;
    auto elbow = add(scale(add(s.from, s.to), 1. / 2), s.elbow);
    radius = std::max(radius, norm(sub(elbow, centre)) + s.radius);
    for (int j = 0; j < 3; j++) {
      bounds.lo[j] = std::min(bounds.lo[j], elbow[j] - s.radius);
      bounds.hi[j] = std::max(bounds.hi[j], elbow[j] + s.radius);
    }
  }
  return level;
}
} // namespace cx
