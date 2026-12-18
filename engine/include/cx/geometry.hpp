#pragma once
#include "air.hpp"
namespace cx {
// World-space geometry at the start of the tick. Indices follow the
// supplied roster, never the order in which a consumer iterates it.
struct Bounds {
  Vec lo, hi;
};
struct LocalPose {
  size_t generation{};
  std::array<unsigned char, size_t(Part::Count)> outer{};
  size_t exterior{};
  double radius_limit{};
  double z{}, vz{};
  bool valid{}, inclined{};
  double rise{}, tilt{}, heading{}, com{}, eyes{};
  Vec eye{}, axis{};
  std::array<Segment, size_t(Part::Count)> parts;
  std::array<Vec, size_t(Part::Count)> offset, velocity;
  bool matches(const Body &) const;
};
struct WorldPose {
  std::array<Segment, size_t(Part::Count)> parts;
  std::array<Vec, size_t(Part::Count)> axes;
  Vec centre{}, eye{};
  Bounds bounds;
  double radius{};
  void transform(const Body &);
  // True when only horizontal translation and speed may have changed.
  bool transform(const Body &, LocalPose &);
};
struct GeometryFrame {
  Tick time{-1};
  std::vector<WorldPose> poses;
  std::vector<Id> ids;
};
} // namespace cx
