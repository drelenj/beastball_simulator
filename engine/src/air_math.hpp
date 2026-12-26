#pragma once
#include "cx/air.hpp"
#include <bit>
namespace cx::air {
// Fixed evaluation order across MSVC and GCC. Log via atanh of a
// range-reduced mantissa, exponential via Taylor on [0, ln 2].
inline double log_positive(double u) {
  int exponent;
  double m = std::frexp(u, &exponent);
  double z = (m - 1) / (m + 1), term = z, sum = z;
  for (int i = 3; i <= std::numeric_limits<double>::digits; i += 2) {
    term *= z * z;
    // m in [1/2,1), so each later increment is smaller by at
    // least a factor of nine. Once rounded away, none can change sum.
    auto next = sum + term / i;
    if (next == sum)
      break;
    sum = next;
  }
  return exponent * std::numbers::ln2 + 2 * sum;
}
inline double normal(Random &r) {
  if (exact_execution) return {};
  for (;;) {
    double a = 2 * r.random() - 1, b = 2 * r.random() - 1, s = a * a + b * b;
    if (s > 0 && s < 1)
      return a * std::sqrt(-2 * log_positive(s) / s);
  }
}
// Batch independent polar deviates without consuming the discarded
// partner. This preserves both stream position and summation order. frexp
// gives |z| <= 1/3, so terms after i=33 are below half an ulp of the
// partial sum (3^-34 / 35 < 2^-54). The loop bound is deliberately loose.
template <size_t N> inline std::array<double, N> normals(Random &r) {
  if (exact_execution) return {};
  using Pack = std::array<double, N>;
  Pack a, s, exponent, z2, term, sum;
  for (size_t j = 0; j < N; ++j) {
    do {
      a[j] = 2 * r.random() - 1;
      double b = 2 * r.random() - 1;
      s[j] = a[j] * a[j] + b * b;
    } while (!(s[j] > 0 && s[j] < 1));
    // A nonzero polar radius squared is >= 2^-104 for MT draws.
    // Thus the input is always normal, and field replacement gives
    // exactly the frexp mantissa and exponent.
    constexpr auto shift = std::numeric_limits<double>::digits - 1;
    constexpr auto half = std::bit_cast<uint64_t>(1. / 2);
    auto bits = std::bit_cast<uint64_t>(s[j]);
    int e = int(bits >> shift) - int(half >> shift);
    double m = std::bit_cast<double>((bits % (uint64_t{1} << shift)) | half);
    exponent[j] = e * std::numbers::ln2;
    double z = (m - 1) / (m + 1);
    sum[j] = term[j] = z;
    z2[j] = z * z;
  }
  for (int i = 3; i <= 2 * std::numeric_limits<double>::digits / 3; i += 2)
    for (size_t j = 0; j < N; ++j) {
      term[j] *= z2[j];
      sum[j] += term[j] / i;
    }
  for (size_t j = 0; j < N; ++j)
    a[j] *= std::sqrt(-2 * (exponent[j] + 2 * sum[j]) / s[j]);
  return a;
}
inline double exponential(double x) {
  if (x > std::numeric_limits<double>::max_exponent * std::numbers::ln2)
    return std::numeric_limits<double>::infinity();
  int n = int(std::floor(x / std::numbers::ln2));
  double z = x - n * std::numbers::ln2, term = 1, sum = 1;
  for (int i = 1; i <= std::numeric_limits<double>::digits; i++) {
    term *= z / i;
    if (sum + term == sum)
      break;
    sum += term;
  }
  return std::ldexp(sum, n);
}
inline Vec around(Vec axis, double angle, double bearing) {
  auto cross = [](Vec a, Vec b) {
    return Vec{a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
               a[0] * b[1] - a[1] * b[0]};
  };
  auto u =
      unit(cross(axis, std::abs(axis[0]) < std::abs(axis[1]) ? Vec{1, 0, 0}
                                                             : Vec{0, 1, 0}));
  auto v = cross(axis, u);
  auto d = direction(bearing, angle);
  return add(scale(axis, sine(std::numbers::pi / 2 + angle)),
             scale(add(scale(u, sine(std::numbers::pi / 2 + bearing)),
                       scale(v, sine(bearing))),
                   d[2]));
}
} // namespace cx::air
