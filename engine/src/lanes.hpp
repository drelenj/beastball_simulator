#pragma once
#include "menu.hpp"

// Independent opponent lanes, followed by a scalar left fold in the
// delivered order. No floating-point reassociation, reciprocal estimates,
// or contractions. Other compilers/CPUs use the scalar calculation.
#if defined(__GNUC__) && !defined(__clang__) && defined(__x86_64__)
#define CX_PACKED_LANES
#include <cstdlib>
#include <immintrin.h>
namespace cx::decision::packed {
inline bool available() {
  static const bool ok =
      __builtin_cpu_supports("avx512f") && !std::getenv("CX_SCALAR");
  return ok;
}
#pragma GCC push_options
#pragma GCC target("avx512f")
using V = __m512d;
using Mask = __mmask8;
static_assert(sizeof(V) == sizeof(Column));
inline V load(const Column &c) { return _mm512_loadu_pd(c.data()); }
inline void store(Column &c, V x) { _mm512_storeu_pd(c.data(), x); }
inline V splat(double v) { return _mm512_set1_pd(v); }
inline V sq(V x) { return x * x; }
inline V root(V x) { return _mm512_sqrt_pd(x); }
inline V min(V a, V b) { return _mm512_min_pd(a, b); }
inline V max(V a, V b) { return _mm512_max_pd(a, b); }
inline V pos(V x) { return max(x, splat(0)); }
inline V clamp(V x) { return min(pos(x), splat(1)); }
inline Mask gt(V x, V y) { return _mm512_cmp_pd_mask(x, y, _CMP_GT_OQ); }
inline V choose(Mask m, V a, V b) { return _mm512_mask_blend_pd(m, b, a); }
inline V div0(V a, V b) {
  return _mm512_maskz_div_pd(_mm512_cmp_pd_mask(b, splat(0), _CMP_NEQ_OQ), a,
                             b);
}
struct Point {
  V x, y, z;
};
inline Point point(Vec x) { return {splat(x[0]), splat(x[1]), splat(x[2])}; }
inline Point operator+(Point a, Point b) {
  return {a.x + b.x, a.y + b.y, a.z + b.z};
}
inline Point operator-(Point a, Point b) {
  return {a.x - b.x, a.y - b.y, a.z - b.z};
}
inline Point operator*(Point a, V b) { return {a.x * b, a.y * b, a.z * b}; }
inline V inner(Point a, Point b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V mag(Point a) { return root(inner(a, a)); }
inline V xy(Point a) { return root(sq(a.x) + sq(a.y)); }
inline Point flat(Point a) { return {a.x, a.y, splat(0)}; }
inline Point cross(Point a, Point b) {
  return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x};
}
// Same cubic coefficients as the scalar CDF and exponential. The last
// knot is padded with zeros for all arguments outside table support.
inline V lookup(const double *table, V x) {
  auto y = min(pos(x), splat(std::numeric_limits<double>::digits)) *
           splat(table_stride);
  auto i = _mm512_cvttpd_epi32(y);
  auto t = y - _mm512_cvtepi32_pd(i);
  auto idx = _mm256_slli_epi32(i, 2);
  auto get = [&](int j) {
    return _mm512_i32gather_pd(idx, table + j, sizeof(double));
  };
  return get(0) + t * (get(1) + t * (get(2) + t * get(3)));
}
inline V cdf(V margin, V sd) {
  auto one = splat(1);
  auto tail = lookup(curves().cdf.data(), _mm512_abs_pd(div0(margin, sd)));
  tail = choose(gt(sd, splat(0)), tail, splat(0));
  return choose(gt(splat(0), margin), tail, one - tail);
}
inline V run(const Pack &a, Point toward, V t) {
  auto zero = splat(0), one = splat(1);
  Point vel{load(a.vx), load(a.vy), zero};
  auto u = flat(toward) * div0(one, xy(toward));
  auto start = inner(vel, u);
  auto turn = div0(mag(vel - u * start), load(a.side));
  auto time = pos(t - turn);
  auto brake = load(a.brake);
  auto h = choose(gt(zero, start),
                  min(time, choose(gt(brake, zero), div0(-start, brake), time)),
                  zero);
  auto x = h * (start + brake * h / 2.);
  time -= h;
  start = pos(start);
  auto k = load(a.k), top = load(a.top), kt = k * time;
  auto e = lookup(curves().negexp.data(), kt);
  auto dx = choose(gt(k, zero), top * time - div0((top - start) * (one - e), k),
                   start * time);
  auto ordinary = x + dx;
  if (gt(kt, splat(std::numeric_limits<double>::max_exponent)))
    ordinary = choose(gt(kt, splat(std::numeric_limits<double>::max_exponent)),
                      x + top * time - div0(top - start, k), ordinary);
  return choose(gt(t, zero) & gt(top, zero), ordinary, zero);
}

struct ResultBlock {
  Column hazard, grip, x, y, z;
};
inline void project(const League &l, const Pack &a, const State &start,
                    Vec delta, Vec accel, double elapsed, double from,
                    double until, bool second_leg, bool floor_end, double grow,
                    const std::array<Vec, 3> &innovation, const Impact *bounce,
                    ResultBlock &out) {
  const auto zero = splat(0), one = splat(1);
  Point origin{load(a.x), load(a.y), load(a.z)},
      vel{load(a.vx), load(a.vy), load(a.vz)};
  auto f = clamp(div0(inner(origin - point(start.p), point(delta)),
                      splat(dot(delta, delta))));
  auto span = f * (until - from), tau = span + from;
  auto mid = point(start.v) + point(accel) * (span / 2.);
  auto x = point(start.p) + mid * span;
  auto at = elapsed + from + span;
  auto response = pos(tau - (l.c.sense_ms + l.c.response_ms) * ms / second);
  auto diff = x - (origin + vel * (at - response));
  auto d = root(sq(load(a.variance)) +
                sq(root(sq(load(a.uncertainty) * at) +
                        sq(grow * (at - response) * (at - response) / 2.))));
  auto horizontal = cdf(load(a.reach) + run(a, diff, response) - xy(diff), d);
  V prev = second_leg ? load(out.hazard) : zero;
  if (!gt(horizontal, prev))
    return;

  // Drag at the midpoint speed, lift and gravity from the leg start.
  auto &mat = l.flight.material;
  auto speed_mid = mag(mid);
  auto share = clamp((speed_mid - splat(mat.begin)) * (1. / (mat.end - mat.begin)));
  auto dv = mid * ((share * (mat.cd_low - mat.cd_high) - splat(mat.cd_low)) * speed_mid * mat.drag);
  double s0 = norm(start.v);
  auto rest = add(accel, scale(start.v, mat.resistance(s0) * s0));
  dv.x += splat(rest[0]); dv.y += splat(rest[1]); dv.z += splat(rest[2]);
  auto velocity = point(start.v) + dv * span;
  auto normal = flat(velocity) * div0(one, xy(velocity));
  auto along = inner(velocity, normal);
  auto zvar = load(a.zvar);
  Point error[3];
  Mask floor_mask = (second_leg ? _mm512_cmp_pd_mask(f, zero, _CMP_EQ_OQ) : 0) |
                    (floor_end ? _mm512_cmp_pd_mask(f, one, _CMP_EQ_OQ) : 0);
  for (int i = 0; i < 3; i++) {
    auto b = innovation[i];
    Point e = point(b) * tau;
    if (second_leg) {
      auto in = bounce->before.v, outgoing = bounce->after.v;
      auto dx = scale(b, bounce->time);
      double dt = in[2] ? -dx[2] / in[2] : 0;
      dx = add(dx, scale(sub(in, outgoing), dt));
      auto impulse =
          scale(cx::decision::horizontal(b), l.flight.material.horizontal);
      impulse[2] = -l.flight.material.restitution * b[2] +
                   (1 + l.flight.material.restitution) * l.flight.gravity * dt;
      Point post = point(dx) + point(impulse) * (tau - bounce->time);
      auto after = gt(tau, splat(bounce->time));
      e = {choose(after, post.x, e.x), choose(after, post.y, e.y),
           choose(after, post.z, e.z)};
    }
    error[i] = e;
    zvar += choose(floor_mask, zero,
                   sq(e.z - div0(velocity.z * inner(e, normal), along)));
  }
  auto height = root(zvar);
  auto lift = min(response, load(a.lift));
  auto high =
      load(a.high) + lift * (load(a.leap) - l.flight.gravity * lift / 2.);
  auto chance =
      horizontal *
      clamp(cdf(high - x.z, height) +
            cdf(x.z - choose(gt(load(a.fall), response), load(a.low), zero),
                height) -
            one);
  if (!gt(chance, prev))
    return;

  auto relative = velocity - vel;
  auto speed = mag(relative);
  auto tangent = relative * div0(one, speed);
  V det = zero, trace = zero;
  for (int i = 0; i < 3; i++) {
    auto e = error[i];
    det += sq(inner(tangent, cross(e, error[(i + 1) % 3])));
    trace += sq(mag(e - tangent * inner(e, tangent)));
  }
  V half = trace / 2., spread = root(pos(sq(half) - det)), hit = zero;
  auto observed =
      splat(square(l.p["k_fix"]) * square(l.c.frame_age)) *
      (sq(speed * l.c.bearing_sd) +
       sq(splat(l.c.velocity_floor) + l.c.velocity_share * mag(velocity)));
  auto node = [&](double w) {
    V var = half + spread * (2 * w - 1);
    var = choose(gt(response, zero), var * observed / (var + observed), var) +
          load(a.palm_var);
    V arg = div0(splat(square(l.c.two_window)), 2. * var);
    return choose(gt(var, zero), one - lookup(curves().negexp.data(), arg),
                  one);
  };
  if (l.disk_angles.size() == Column{}.size()) {
    V contribution[Column{}.size()];
    constexpr int node_count = Column{}.size();
#pragma GCC unroll node_count
    for (size_t j = 0; j < Column{}.size(); ++j)
      contribution[j] = node(l.disk_angles[j]);
    for (auto x : contribution)
      hit += x;
  } else
    for (double w : l.disk_angles)
      hit += node(w);
  chance *= hit / double(l.disk_angles.size());
  auto wins = gt(chance, prev);
  if (!wins)
    return;
  auto cap = max(splat(std::numeric_limits<double>::epsilon()),
                 load(a.catching) * choose(gt(splat(l.c.set_s), elapsed + tau),
                                           splat(l.c.unset_share), one));
  auto z = (speed - cap) / (l.c.catch_width * cap);
  auto e = lookup(curves().negexp.data(), _mm512_abs_pd(z));
  auto secure = choose(gt(z, zero), e, one) / (one + e);
  auto set = [&](Column &dest, V v) {
    store(dest, choose(wins, v, second_leg ? load(dest) : zero));
  };
  set(out.hazard, chance);
  set(out.grip, secure);
  set(out.x, x.x);
  set(out.y, x.y);
  set(out.z, x.z);
}
#pragma GCC pop_options
} // namespace cx::decision::packed
#endif
