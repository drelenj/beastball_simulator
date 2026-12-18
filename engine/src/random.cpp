// Sequence conventions from CPython 3.13 _randommodule.c and Lib/random.py.
// MT19937 init_by_array, version-2 string seeding, Box-Muller and Cheng/GS.
#include "cx/random.hpp"
#include <bit>
#include <numbers>
namespace cx {
Random::Random(int64_t seed) {
  uint64_t n = seed < 0 ? 0 - uint64_t(seed) : uint64_t(seed);
  uint32_t words[] = {uint32_t(n), uint32_t(n >> 32)};
  init(words);
}
Random::Random(std::span<const uint32_t> words) { init(words); }
Random::Random(std::string_view seed) {
  std::string bytes(seed);
  bytes += sha512_bytes(seed);
  std::vector<uint32_t> key((bytes.size() + 3) / 4);
  for (size_t i = 0; i < bytes.size(); i++) {
    auto b = static_cast<unsigned char>(bytes[bytes.size() - 1 - i]);
    key[i / 4] |= uint32_t(b) << (8 * (i % 4));
  }
  init(key);
}
void Random::init(std::span<const uint32_t> key) {
  if (key.empty())
    throw std::invalid_argument("empty seed");
  while (key.size() > 1 && !key.back())
    key = key.first(key.size() - 1);
  auto &a = s.words;
  a[0] = 19650218U;
  auto mix = [](uint32_t n) { return n ^ (n >> 30); };
  for (unsigned i = 1; i < 624; i++)
    a[i] = 1812433253U * mix(a[i - 1]) + i;
  unsigned i = 1, j = 0;
  auto advance = [&] {
    if (++i == 624) {
      a[0] = a[623];
      i = 1;
    }
  };
  for (auto n = std::max(a.size(), key.size()); n; n--) {
    a[i] = (a[i] ^ (mix(a[i - 1]) * 1664525U)) + key[j] + j;
    advance();
    if (++j == key.size())
      j = 0;
  }
  for (int n = 623; n; n--) {
    a[i] = (a[i] ^ (mix(a[i - 1]) * 1566083941U)) - i;
    advance();
  }
  a[0] = 0x80000000U;
  s.index = 624;
}
void Random::setstate(State state) {
  if (state.index > 624)
    throw std::invalid_argument("MT index");
  s = state;
}
uint32_t Random::next() {
  auto &a = s.words;
  if (s.index == 624) {
    // MT19937 twists in place. Split at the wrap so adjacent words
    // and the tapped words are both linear loads in each loop.
    auto twist = [](uint32_t x, uint32_t y, uint32_t tap) {
      auto combined = (x & 0x80000000U) | (y & 0x7fffffffU);
      return tap ^ (combined >> 1) ^ ((0u - (combined & 1u)) & 0x9908b0dfU);
    };
    constexpr size_t wrap = 624 - 397;
    for (size_t i = 0; i < wrap; ++i)
      a[i] = twist(a[i], a[i + 1], a[i + 397]);
    for (size_t i = wrap; i + 1 < a.size(); ++i)
      a[i] = twist(a[i], a[i + 1], a[i - wrap]);
    a.back() = twist(a.back(), a.front(), a[396]);
    s.index = 0;
  }
  uint32_t n = a[s.index++];
  n ^= n >> 11;
  n ^= (n << 7) & 0x9d2c5680U;
  n ^= (n << 15) & 0xefc60000U;
  return n ^ (n >> 18);
}
double Random::random() {
  uint64_t upper = next() >> 5;
  return ((upper << 26) | (next() >> 6)) * 0x1p-53;
}
uint64_t Random::bits(unsigned k) {
  if (k > 64)
    throw std::invalid_argument("draw width");
  if (k == 0)
    return 0;
  if (k <= 32)
    return next() >> (32 - k);
  uint64_t lo = next();
  return lo | (uint64_t(next() >> (64 - k)) << 32);
}
uint64_t Random::choice(uint64_t n) {
  if (!n)
    throw std::invalid_argument("empty sequence");
  uint64_t i;
  do {
    i = bits(std::bit_width(n));
  } while (i >= n);
  return i;
}
double Random::gauss(double mu, double sd) {
  double z;
  if (s.spare) {
    z = *s.spare;
    s.spare.reset();
  } else {
    double angle = random() * (2 * std::numbers::pi);
    double radius = std::sqrt(-2 * std::log(1 - random()));
    z = std::cos(angle) * radius;
    s.spare = std::sin(angle) * radius;
  }
  return mu + sd * z;
}
double Random::gamma(double a, double scale) {
  if (!(a > 0 && scale > 0))
    throw std::invalid_argument("gamma parameters");
  if (a == 1)
    return -std::log(1 - random()) * scale;
  if (a > 1) {
    const double k = std::sqrt(2 * a - 1), b = a - std::log(4.), c = a + k,
                 sg = 1 + std::log(4.5);
    for (;;) {
      double u = random();
      if (u <= 1e-7 || u >= .9999999)
        continue;
      double other = 1 - random();
      double v = std::log(u / (1 - u)) / k, x = a * std::exp(v),
             z = u * u * other, r = b + c * v - x;
      if (r + sg - 4.5 * z >= 0 || r >= std::log(z))
        return x * scale;
    }
  }
  for (;;) {
    double b = (std::numbers::e + a) / std::numbers::e, p = b * random();
    double x = p <= 1 ? std::pow(p, 1 / a) : -std::log((b - p) / a);
    if (random() <= (p > 1 ? std::pow(x, a - 1) : std::exp(-x)))
      return x * scale;
  }
}
std::map<Id, Random> streams(int64_t seed, const std::vector<Id> &players) {
  std::map<Id, Random> result;
  if (seed > INT64_MAX - 409)
    throw std::overflow_error("stream offset");
  for (auto [name, offset] : std::map<Id, int>{{"roster", 1},
                                               {"ball", 101},
                                               {"contact", 211},
                                               {"arrow", 307},
                                               {"policy", 409}})
    result.emplace(name, seed + offset);
  for (auto id : players)
    result.emplace("sensor/" + id,
                   "native/sensor/" + std::to_string(seed) + "/" + id);
  for (std::string team : {"A", "B"})
    result.emplace("atlas/" + team,
                   "beastball/atlas/1/" + std::to_string(seed) + "/" + team);
  result.emplace("coin",
                 "beastball/rb/period-start-coin/" + std::to_string(seed));
  return result;
}
} // namespace cx
