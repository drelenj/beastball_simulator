#include "lab.hpp"
#include <algorithm>

namespace lab {
namespace {
constexpr double range_m = 25;
constexpr double radius = .7;
const char *label(ThrowMode mode) {
  return mode == ThrowMode::OnRun ? "run" : "plant";
}

// Test arm-direction phi, independent of the selected elevation. Set the disk
// perpendicular to the horizontal *world* trajectory. No credit for a shorter
// throw. Find the lower arc to the same height, including motion and drag.
struct Aim {
  double elevation;
  Vec axis;
  bool reachable;
};
Aim solve(const Athlete &a, const Throwing &t, const Flight &f, Request q) {
  auto test = [&](double e) {
    q.elevation = e;
    auto d = t.launch(a, q);
    auto v = d.world;
    double horizontal = norm({v[0], v[1], 0});
    if (v[0] <= 0)
      return -std::numeric_limits<double>::infinity();
    auto hit = f.plane({{0, 0, d.point[2]}, {horizontal, 0, v[2]}}, range_m);
    return hit ? hit->p[2] - d.point[2]
               : -std::numeric_limits<double>::infinity();
  };
  double lo = 0, hi = 0, limit = t.p["up_deg"] * deg;
  // At the reach boundary a coarse elevation grid can miss a tangent.
  // Maximize height at the disk over the permitted forward arc before
  // bisecting. Ground impacts have no height at that plane.
  double best = -std::numeric_limits<double>::infinity();
  for (double e = 0; e <= limit; e = std::min(e + deg, limit)) {
    auto dz = test(e);
    if (dz > best) {
      best = dz;
      hi = e;
    }
    if (dz >= 0 || e == limit)
      break;
  }
  if (best < 0 && std::isfinite(best)) {
    double l = std::max(0., hi - deg), h = std::min(limit, hi + deg);
    for (int j = 0; j < 40; j++) {
      auto x = (2 * l + h) / 3, y = (l + 2 * h) / 3;
      if (test(x) < test(y))
        l = x;
      else
        h = y;
    }
    hi = (l + h) / 2;
    best = test(hi);
  }
  if (best < 0) {
    // Still throw at the 25 m disk. Pick the longest equal-height flight
    // in the forward half-plane. If even the flat throw goes backwards
    // retain the commanded bearing and measure it as thrown.
    auto reach = [&](double e) {
      q.elevation = e;
      auto d = t.launch(a, q);
      if (d.world[0] <= 0)
        return 0.;
      State b{{0, 0, d.point[2]}, d.world};
      while (true) {
        auto next = f.free(b, f.dt);
        if (next.p[2] <= d.point[2]) {
          double portion = (b.p[2] - d.point[2]) / (b.p[2] - next.p[2]);
          auto p = f.free(b, f.dt * portion).p;
          return norm({p[0], p[1], 0});
        }
        b = next;
      }
    };
    double longest = 0, angle = 0;
    for (double e = 0; e <= limit; e = std::min(limit, e + deg)) {
      auto r = reach(e);
      if (r > longest) {
        longest = r;
        angle = e;
      }
      if (e == limit)
        break;
    }
    if (!longest)
      return {0, {1, 0, 0}, false};
    double l = std::max(0., angle - deg), h = std::min(limit, angle + deg);
    for (int i = 0; i < 36; i++) {
      double x = (2 * l + h) / 3, y = (2 * h + l) / 3;
      if (reach(x) < reach(y))
        l = x;
      else
        h = y;
    }
    q.elevation = (l + h) / 2;
    auto v = t.launch(a, q).world;
    return {q.elevation, unit({v[0], v[1], 0}), false};
  }

  for (int j = 0; j < 48; j++) {
    auto mid = (hi + lo) / 2;
    if (test(mid) >= 0)
      hi = mid;
    else
      lo = mid;
  }
  q.elevation = hi;
  auto v = t.launch(a, q).world;
  return {hi, unit({v[0], v[1], 0}), true};
}

double error(const Flight &f, const Delivery &d, Vec axis) {
  Vec across = {-axis[1], axis[0], 0};
  auto v = d.world;
  auto at = f.plane({{0, 0, d.point[2]}, {dot(axis, v), dot(across, v), v[2]}},
                    range_m);
  return at ? norm({0, at->p[1], at->p[2] - d.point[2]})
            : std::numeric_limits<double>::infinity();
}

void schedule(const Match &m) {
  Throwing model{m.standards};
  auto a = prototype(m);
  a.body.velocity = {18, 3, 0};
  auto before = a.body.velocity;
  auto v = model.cap(a, Style::Over);
  Request q{Style::Over, v, 0, 0, false, ThrowMode::Planted};
  auto w = Windup::begin(a, q, ms, model);
  Cycle c(3);
  auto entry = scale(before, 13.41 / 18);
  auto extra = std::llround(second * norm(sub(before, entry)) / (30.9 * .7));
  check(w.braked == ms + extra && w.planted == extra + 64 * ms &&
            w.release == w.planted + 220 * ms,
        "plant time");
  check(!w.finish(a, ms + extra / 2, model, c) &&
            std::abs(norm(sub(a.body.velocity, before)) -
                     30.9 * .7 * double(extra / 2) / second) < .00002,
        "deceleration");
  check(!w.finish(a, w.planted - 1, model, c) &&
            norm(sub(a.body.velocity, entry)) < 1e-10,
        "approach");
  for (auto now = w.planted; now < w.release; now += ms)
    check(!w.finish(a, now, model, c) &&
              norm(sub(a.body.velocity, scale(entry, .5))) < 1e-10,
          "single plant");
  auto d = w.finish(a, w.release, model, c);
  check(d && d->body == a.body.velocity &&
            d->world == add(d->body, d->relative),
        "release state");
  auto rest = prototype(m);
  Cycle x(3), y(3);
  auto launch = [&](Cycle &bank) {
    return model.launch(rest, q, &bank.stream("throw.aim", rest.id),
                        &bank.stream("throw.touch", rest.id));
  };
  auto planted = launch(x);
  q.mode = ThrowMode::OnRun;
  auto running = launch(y);
  check(planted.world == running.world &&
            planted.sigma_angle == running.sigma_angle,
        "standing identity");
}

// Fixed direction, speed and style except for the release-speed sweep.
// The disk grid compensates lateral motion, so its azimuth is not fixed.
void precision(const Match &m, const std::filesystem::path &out) {
  CSV rows(
      out / "precision.csv",
      "mode,phi,u,technique,ta,touch,share,arm_mps,angle_sd_deg,speed_sd_mps");
  auto a = prototype(m);
  a.ratings.set(Rating::ThrowPower, 1);
  Throwing t{m.standards};
  for (auto mode : {ThrowMode::OnRun, ThrowMode::Planted})
    for (double u : {0., rated(t.p, Rating::Speed) / 2, rated(t.p, Rating::Speed)})
      for (int phi : {0, 90, 180})
        for (auto style :
             {Style::Over, Style::Side, Style::Touch, Style::Pitch})
          for (double ta : ratings)
            for (double touch : {.4, .7, 1.}) {
              a.body.velocity = scale(direction(phi * deg, 0), u);
              a.ratings.set(Rating::ThrowAccuracy, ta);
              a.ratings.set(Rating::Touch, touch);
              for (double share : {.6, .8, 1.}) {
                auto d = t.launch(
                    a, {style, share * t.cap(a, style), 0, 0, false, mode});
                rows.row(label(mode), phi, u, int(style), ta, touch, share,
                         norm(d.relative), d.sigma_angle / deg, d.sigma_speed);
              }
            }
}
} // namespace

void grid(const Match &m, const std::filesystem::path &out, int sector,
          bool matched) {
  Throwing t{m.standards};
  Flight f(m);
  auto a = prototype(m);
  a.ratings.set(Rating::Touch, 1);
  CSV data(
      out / (matched ? "matched.csv" : "moving.csv"),
      "mode,u,phi,tp,ta,standing_mps,arm_mps,ground_mps,ratio,body_mps,plant_"
      "us,M,angle_sd_deg,speed_sd_mps,reachable,elevation_deg,n,hits,rate,se,"
      "brake_us,arm_max,ground_ratio");
  const double top = rated(t.p, Rating::Speed);
  for (auto mode : {ThrowMode::OnRun, ThrowMode::Planted})
    for (double u :
         {0., top / 4, top / 2, t.p["plant_limit"], top * 3 / 4, 22.35, top})
      for (int phi = 0; phi <= 180; phi += 15)
        for (auto tp : ratings) {
          if ((matched && phi % 90) ||
              (sector >= 0 && (phi / 15) % 4 != sector))
            continue;
          a.ratings.set(Rating::ThrowPower, tp);
          double v = t.cap(a, Style::Over);
          a.body.velocity = scale(direction(phi * deg, 0), u);
          Request q{Style::Over, v, 0, 0, false, mode};
          // Same nominal arm speed in each cardinal direction. The
          // backward throw has the lowest ceiling in both modes.
          if (matched) {
            auto away = a;
            away.body.velocity = scale(direction(180 * deg, 0), u);
            double common = t.launch(away, q).arm_limit;
            q.speed *= common / t.launch(a, q).arm_limit;
          }
          auto aim = solve(a, t, f, q);
          q.elevation = aim.elevation;
          for (auto ta : ratings) {
            a.ratings.set(Rating::ThrowAccuracy, ta);
            auto d = t.launch(a, q);
            bool planted = mode == ThrowMode::Planted;
            double c = std::cos(phi * deg), s = std::sin(phi * deg);
            double entry = planted && u * c > 13.41 ? 13.41 / c : u;
            auto extra = std::llround((u - entry) * second / (30.9 * .7));
            check(std::abs(norm(d.body) - entry * (planted ? .5 : 1.)) <
                          1e-10 &&
                      d.plant == (planted ? 63 * ms : 0) &&
                      std::abs(d.brake - extra) <= 1,
                  "plant and brake");
            check(d.world == add(d.body, d.relative), "nominal vector sum");
            double ratio = norm(d.relative) / v;
            double expected =
                planted ? 1 + std::clamp(u * c, 0., 13.41) / (3 * 22.352)
                        : 1 - u / 22.352 * (.2 + .2 * (1 - c) / 2);
            double target =
                matched ? (planted ? 1 : 1 - .4 * u / 22.352) : expected;
            check(std::abs(ratio - target) < 1e-12 &&
                      std::abs(d.arm_limit / v - expected) < 1e-12,
                  "arm speed factor");
            double M = 1 + entry / 22.352 *
                               (.5 + .6 * std::abs(s) + .3 * (1 - c) / 2) *
                               (planted ? .25 : 1.);
            check(std::abs(d.movement - M) < 1e-12, "movement dispersion");
            double effort = target / expected;
            check(std::abs(d.sigma_angle / deg -
                           (.6 + 3 * (1 - ta)) * (.6 + .4 * effort) * M) <
                          1e-11 &&
                      std::abs(d.sigma_speed - .01 * v * target) < 1e-11,
                  "effort and Touch");
            int hits = 0, n = 0;
            if (aim.reachable)
              check(error(f, d, aim.axis) < 1e-7, "nominal hit");
            {
              Cycle bank(1703);
              auto &angles = bank.stream("throw.aim", a.id);
              auto &pace = bank.stream("throw.touch", a.id);
              n = tp == 1 && phi % 90 == 0 ? 10000 : 1000;
              for (int j = 0; j < n; j++) {
                auto trial = t.launch(a, q, &angles, &pace);
                check(norm(trial.relative) <= d.arm_limit + 1e-10 &&
                          trial.world == add(trial.body, trial.relative),
                      "motor vector sum");
                hits += error(f, trial, aim.axis) <= radius;
              }
            }
            double rate = n ? double(hits) / n : 0;
            data.row(label(mode), u, phi, tp, ta, v, norm(d.relative),
                     norm(d.world), ratio, norm(d.body), d.plant, d.movement,
                     d.sigma_angle / deg, d.sigma_speed, int(aim.reachable),
                     q.elevation / deg, n, hits, rate,
                     n ? std::sqrt(rate * (1 - rate) / n) : 0, d.brake,
                     d.arm_limit, norm(d.world) / v);
          }
        }
}
void moving(const Match &m, const std::filesystem::path &out, int sector) {
  schedule(m);
  precision(m, out);
  for (bool matched : {false, true})
    grid(m, out, sector, matched);
}
} // namespace lab
int main(int argc, char **argv) try {
  lab::check(argc == 3 || argc == 4,
             "usage: cx_moving RULES OUTPUT_DIR [SECTOR]");
  lab::moving(cx::load_match(argv[1]), argv[2],
              argc == 4 ? std::stoi(argv[3]) : -1);
} catch (const std::exception &e) {
  std::cerr << "CX-3D SPEC failed: " << e.what() << '\n';
  return 1;
}
