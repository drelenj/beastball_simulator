#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
using V = std::array<double, 3>;
__declspec(noinline) double length(V a) {
  return std::sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]);
}
__declspec(noinline) V scale(V a, double n) {
  for (auto &x : a)
    x *= n;
  return a;
}
__declspec(noinline) V plusv(V a, V b) {
  for (int i = 0; i < 3; i++)
    a[i] += b[i];
  return a;
}
__declspec(noinline) V unit(V a) { return scale(a, 1 / length(a)); }

__declspec(noinline) double reach(bool extended, double span, double palm,
                                  V v) {
  return extended ? span : std::min(span, std::max(palm, length(v) + palm / 2));
}
struct Arm {
  V base, wrist, tip, speed;
};
struct Body {
  V shoulder[2], speed;
  double span[2], palm[2];
  bool diving, prone;
};
__declspec(noinline) std::array<Arm, 2> arms(const Body &b, V target, V swing) {
  std::array<Arm, 2> result;
  for (int i = 0; i < 2; i++) {
    V s = b.shoulder[i];
    double span = b.span[i], palm = b.palm[i];
    V delta = plusv(target, scale(s, -1));
    bool extended = b.diving || b.prone;
    V axis = extended || !length(delta) ? V{0, 0, 1} : unit(delta);
    double r = extended
                   ? span
                   : std::min(span, std::max(palm, length(delta) + palm / 2));
    result[i] = {s, plusv(s, scale(axis, r - palm)), plusv(s, scale(axis, r)),
                 plusv(b.speed, swing)};
  }
  return result;
}
int main(int argc, char **) {
  V v{.5, 0, 0};
  if (argc == 1)
    return reach(false, 1, .25, v) != .625;
  Body b{};
  b.span[0] = b.span[1] = 1;
  b.palm[0] = b.palm[1] = .25;
  auto a = arms(b, v, {});
  std::printf("%.6f\n", a[0].tip[0]);
  return a[0].tip[0] != .625;
}
