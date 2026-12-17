#pragma once
#include "state.hpp"
#include <string_view>
namespace cx {
std::string sha256(std::string_view bytes);
std::string sha512_bytes(std::string_view bytes);
struct Projection {
  std::map<Id, Vec> players;
  Vec ball;
  double radius;
};
struct Snapshot {
  Projection geometry() const;
  std::string reference, extension;
  static Snapshot read(std::string_view data);
  std::string write() const;
  std::string state_hash() const { return sha256(reference); }
  std::string hash() const { return sha256(write()); }
};
int zone(const Field &, double x, double y);
bool goal(const Field &, double y, double z, double radius);
std::array<Tick, 2> freeze(const Rules &, Tick);
Vec landing(const Throw &, const Material &, double step, double gravity);
Match load_match(const std::string &);
} // namespace cx
