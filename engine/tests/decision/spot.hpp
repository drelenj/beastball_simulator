#pragma once
#include "fixture.hpp"
#include <numeric>

// Given a place, invert drag for a trial time, subtract the athlete's
// velocity, then ask the throw motor how much the resulting bearing costs.
// Do not confuse ground speed with arm speed on a crossing throw.
namespace labs6::spot {
struct Solution {
  Request request{Style::Over};
  double time{}, need{}, limit{}, residual{};
  bool solved{};
  std::string reason = "unsearched";
};
struct Inverse {
  const Flight &f;
  const Throwing &arm;
  const Athlete &actor;
  Vec delta, drift;
  double share;
  Style style;
  struct Point {
    double t, demand, error;
    Request command;
  };
  Point evaluate(double t, double dt) const {
    Vec goal = add(delta, scale(drift, t));
    Vec v = scale(goal, 1 / t);
    v[2] += f.gravity * t / 2;
    double error = 0;
    for (int it = 0; it < 32; it++) {
      State s{{}, v};
      for (double time = 0; time < t; time += dt)
        s = f.free(s, std::min(dt, t - time));
      auto miss = sub(goal, s.p);
      error = norm(miss);
      if (error < 1e-9)
        break;
      v = add(v, scale(miss, 1 / t));
    }
    auto relative = sub(v, actor.body.velocity);
    double elevation =
        std::atan2(relative[2], std::hypot(relative[0], relative[1]));
    auto capacity = arm.cap(actor, style) * share;
    Request q{style, capacity, std::atan2(relative[1], relative[0]), elevation};
    if (elevation < -deg * arm.p["down_deg"] ||
        elevation > deg * arm.p["up_deg"] || !std::isfinite(error) ||
        error > 1e-5)
      return {t, 1e10, error, q};
    double factor = norm(arm.launch(actor, q).relative) / capacity;
    return {t, norm(relative) / factor, error, q};
  }
  Solution solve() const {
    // Isotropic, no-spin material. Horizontal travel is monotone and
    // decelerating. Search both branches through the minimum effort.
    const double cap = arm.cap(actor, style) * share;
    const double upper = cap + norm(actor.body.velocity);
    const double start = delta[0] / upper;
    const double last =
        2 * (upper + std::sqrt(2 * f.gravity * std::abs(delta[2]))) / f.gravity;
    double dt = 16 * f.dt;
    double step = (last - start) / 96;
    Point best{0, 1e10, 0, {style}};
    for (int i = 0; i <= 96; i++) {
      auto p = evaluate(start + i * step, dt);
      if (p.demand < best.demand)
        best = p;
    }
    Solution s;
    s.limit = cap;
    if (best.demand == 1e10) {
      s.reason = "no_legal_angle";
      return s;
    }
    double lo = std::max(start, best.t - step),
           hi = std::min(last, best.t + step);
    for (int i = 0; i < 24; i++) {
      auto a = evaluate((2 * lo + hi) / 3, dt),
           b = evaluate((lo + 2 * hi) / 3, dt);
      if (a.demand < b.demand)
        hi = b.t;
      else
        lo = a.t;
    }
    best = evaluate((lo + hi) / 2, f.dt);
    if (best.demand == 1e10) {
      s.reason = "solver";
      return s;
    }
    s.need = best.demand;
    if (best.demand > cap) {
      s.reason = "arm_short";
      return s;
    }
    // Earliest legal root. If elevation binds before power, take the
    // lower legal endpoint at its actual submaximal effort.
    lo = start;
    hi = best.t;
    for (int i = 0; i < 25; i++) {
      auto p = evaluate((lo + hi) / 2, dt);
      (p.demand > cap ? lo : hi) = p.t;
    }
    auto x = evaluate(hi, f.dt);
    for (int i = 0;
         i < 7 && (x.demand == 1e10 || std::abs(x.demand - cap) > 1e-8); i++) {
      auto y = evaluate(std::min(best.t, x.t + f.dt), f.dt);
      if (x.demand == 1e10) {
        x = y;
        continue;
      }
      if (y.demand >= x.demand)
        break;
      double next =
          x.t + (x.demand - cap) * (y.t - x.t) / (x.demand - y.demand);
      if (next < start || next > best.t)
        break;
      auto nextPoint = evaluate(next, f.dt);
      if (nextPoint.demand == 1e10)
        break;
      x = nextPoint;
    }
    if (x.demand > cap + 1e-7)
      x = best;
    x.command.speed = std::min(x.demand, cap);
    s.time = x.t;
    s.request = x.command;
    s.residual = x.error;
    s.solved = true;
    s.reason = "released";
    return s;
  }
};
struct Arrival {
  Vec miss;
  double time;
  bool floor;
};
inline Arrival arrive(const Flight &f, State ball, Vec target, Vec drift) {
  double dt = 0;
  const double floor = f.material.diameter / 2;
  while (ball.p[0] < target[0] && ball.p[2] > floor && ball.v[0] > 0) {
    auto next = f.free(ball, f.dt);
    if (next.p[0] >= target[0] || next.p[2] <= floor) {
      double lo = 0, hi = f.dt;
      for (int i = 0; i < 32; i++) {
        auto mid = (lo + hi) / 2;
        auto hit = f.free(ball, mid);
        (hit.p[0] >= target[0] || hit.p[2] <= floor ? hi : lo) = mid;
      }
      ball = f.free(ball, hi);
      dt += hi;
      break;
    }
    dt += f.dt;
    ball = next;
  }
  return {sub(ball.p, add(target, scale(drift, dt))), dt, ball.p[2] <= floor};
}
} // namespace labs6::spot
