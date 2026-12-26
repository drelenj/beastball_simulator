#pragma once
#include "core.hpp"
#include <algorithm>
#include <map>
#include <span>
namespace cx {
// Test executable owns the scope. No match, policy or configuration flag.
inline thread_local bool exact_execution = false;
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
  double random() {
    uint64_t upper = next() >> 5;
    return ((upper << 26) | (next() >> 6)) * 0x1p-53;
  }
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
  void twist();
  uint32_t next() {
    if (s.index == s.words.size())
      twist();
    auto &a = s.words;
    uint32_t n = a[s.index++];
    n ^= n >> 11;
    n ^= (n << 7) & 0x9d2c5680U;
    n ^= (n << 15) & 0xefc60000U;
    return n ^ (n >> 18);
  }
};
std::map<Id, Random> streams(int64_t seed, const std::vector<Id> &players);
} // namespace cx
