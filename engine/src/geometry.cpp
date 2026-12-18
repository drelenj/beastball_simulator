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
void WorldPose::transform(const Body &b, LocalPose &cache) {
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
    for (size_t i = 0; i < parts.size(); i++) {
      auto &s = b.parts[i];
      auto &w = parts[i];
      auto origin = s.from;
      origin[2] -= b.com_height;
      cache.offset[i] = rotate(origin);
      axes[i] = rotate(sub(s.to, s.from));
      cache.velocity[i] = rotate(s.velocity);
      w.mass = s.mass;
      w.radius = s.radius;
    }
  }
  centre = b.position;
  centre[2] += cache.rise;
  eye = add(centre, cache.eye);
  bounds.lo = bounds.hi = b.position;
  radius = 0;
  for (size_t i = 0; i < parts.size(); i++) {
    auto &w = parts[i];
    w.from = add(centre, cache.offset[i]);
    w.to = add(w.from, axes[i]);
    w.velocity = add(b.velocity, cache.velocity[i]);
    auto x = sub(w.from, centre), y = sub(w.to, centre);
    radius =
        std::max(radius, w.radius + std::sqrt(std::max(dot(x, x), dot(y, y))));
    for (size_t k = 0; k < 3; k++) {
      bounds.lo[k] =
          std::min(bounds.lo[k], std::min(w.from[k], w.to[k]) - w.radius);
      bounds.hi[k] =
          std::max(bounds.hi[k], std::max(w.from[k], w.to[k]) + w.radius);
    }
  }
}
} // namespace cx
