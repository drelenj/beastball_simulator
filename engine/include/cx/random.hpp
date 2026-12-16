#pragma once
#include "core.hpp"
#include <algorithm>
#include <map>
#include <span>
namespace cx {
class Random {
public:
  struct State {
    std::array<uint32_t, 624> words;
    unsigned index;
    std::optional<double> spare;
  };
  explicit Random(int64_t);
  explicit Random(std::string_view);
  // Absolute value of an arbitrary Python integer, little endian.
  explicit Random(std::span<const uint32_t>);
  State getstate() const { return s; }
  void setstate(State state);
  double random();
  double uniform(double a, double b) { return a + (b - a) * random(); }
  double gauss(double mu = 0, double sd = 1);
  double gamma(double alpha, double beta);
  uint64_t bits(unsigned k);
  uint64_t choice(uint64_t size);
  template <class T> void shuffle(std::span<T> a) {
    for (auto n = a.size(); n > 1; --n)
      std::swap(a[n - 1], a[choice(n)]);
  }

private:
  State s{};
  void init(std::span<const uint32_t>);
  uint32_t next();
};
std::map<Id, Random> streams(int64_t seed, const std::vector<Id> &players);
} // namespace cx
