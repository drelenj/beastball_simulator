#pragma once
#include "cx/air.hpp"
namespace cx::air {
// Fixed evaluation order across MSVC and GCC. Log via atanh of a
// range-reduced mantissa, exponential via Taylor on [0, ln 2].
inline double log_positive(double u) {
  int exponent;
  double m = std::frexp(u, &exponent);
  double z = (m - 1) / (m + 1), term = z, sum = z;
  for (int i = 3; i <= std::numeric_limits<double>::digits; i += 2) {
    term *= z * z;
    sum += term / i;
  }
  return exponent * std::numbers::ln2 + 2 * sum;
}
inline double normal(Random &r) {
  for (;;) {
    double a = 2 * r.random() - 1, b = 2 * r.random() - 1, s = a * a + b * b;
    if (s > 0 && s < 1)
      return a * std::sqrt(-2 * log_positive(s) / s);
  }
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
