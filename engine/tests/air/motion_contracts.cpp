#include "lab.hpp"
#include <algorithm>
using namespace lab;

int main(int argc, char **argv) try {
  check(argc == 2, "rulebook");
  auto match = load_match(argv[1]);
  Throwing t{match.standards};
  auto a = prototype(match);
  a.ratings.set(Rating::ThrowPower, 1);
  a.ratings.set(Rating::ThrowAccuracy, 1);
  a.ratings.set(Rating::Touch, 1);

  for (auto style : {Style::Over, Style::Side, Style::Touch, Style::Pitch})
    for (double line : {0., 90., 180., -90.})
      for (double phi : {0., 90., 180., -90.})
        for (double v : {0., 6.18, 10.3})
          for (double effort : {.6, 1.}) {
            double u = v / 10.3;
            bool toward = phi == 0, across = std::abs(phi) == 90;
            a.body.velocity = scale(direction((line + phi) * deg, 0), v);
            auto cap = t.cap(a, style);
            Request request{style, effort * cap, line * deg, 0};
            auto run = t.launch(a, request);
            const double loss = toward ? .2 : across ? .3 : .4;
            const double cost = toward ? .5 : across ? 1.25 : .8;
            check(std::abs(norm(run.relative) / (cap * effort) -
                           (1 - u * loss)) < 1e-12 &&
                      run.plant == 0 &&
                      run.world == add(a.body.velocity, run.relative),
                  "run and mirror");
            check(std::abs(run.movement - (1 + u * cost)) < 1e-12,
                  "running accuracy");
            request.mode = ThrowMode::Planted;
            auto plant = t.launch(a, request);
            double entry = toward ? std::min(v, 6.18) : v;
            double arm =
                effort * cap * (1 + (toward ? entry / (8 * 10.3) : 0));
            auto body = scale(direction((line + phi) * deg, 0), entry / 2);
            check(norm(sub(plant.relative,
                           scale(direction(line * deg, 0), arm))) < 1e-10 &&
                      plant.plant == 100 * ms &&
                      norm(sub(plant.body, body)) < 1e-10 &&
                      plant.world == add(plant.body, plant.relative) &&
                      std::abs(plant.movement -
                               (1 + entry / 10.3 * cost / 4)) < 1e-12,
                  "corrected plant");
            for (auto &d : {run, plant}) {
              double arm = norm(d.relative);
              double style_cost = style == Style::Side ? 1.15 : 1;
              check(std::abs(d.sigma_speed - .01 * arm) < 1e-12 &&
                        std::abs(d.sigma_angle / deg - .6 * (.6 + .4 * effort) *
                                                           d.movement *
                                                           style_cost) < 1e-12,
                    "angle follows effort, speed error follows arm speed");
            }
          }
  // At fixed actual speed a stronger thrower spends less effort.
  Request fixed{Style::Over, 10, 0, 0};
  a.body.velocity = {};
  auto weak = a;
  weak.ratings.set(Rating::ThrowPower, .4);
  auto strong_throw = t.launch(a, fixed);
  auto weak_throw = t.launch(weak, fixed);
  check(strong_throw.relative == weak_throw.relative &&
            strong_throw.sigma_speed == weak_throw.sigma_speed &&
            strong_throw.sigma_angle < weak_throw.sigma_angle,
        "power reduces effort at fixed speed");

  for (auto mode : {ThrowMode::OnRun, ThrowMode::Planted})
    for (double u : {2.575,5.15,6.18,7.725,10.29,10.3}) {
      auto cap = t.cap(a, Style::Over);
      a.body.velocity = scale(direction(180 * deg, 0), u);
      double common =
          t.launch(a, {Style::Over, cap, 0, 0, false, mode}).arm_limit;
      double previous_full = 0, previous_matched = 0;
      for (double phi : {0., 180., 90.}) {
        a.body.velocity = scale(direction(phi * deg, 0), u);
        Request request{Style::Over, cap, 0, 0, false, mode};
        auto full = t.launch(a, request);
        check(std::abs(full.sigma_angle / deg - .6 * full.movement) < 1e-12 &&
                  full.sigma_angle > previous_full,
              "full effort order");
        previous_full = full.sigma_angle;
        request.speed *= common / full.arm_limit;
        auto d = t.launch(a, request);
        check(std::abs(norm(d.relative) - common) < 1e-10 &&
                  d.sigma_angle > previous_matched,
              "matched actual speed order");
        previous_matched = d.sigma_angle;
      }
    }
  Cycle rng(5);
  Request q{Style::Over, t.cap(a, Style::Over), 0, 0,
            false,       ThrowMode::Planted};
  for (double decel : ratings) {
    a.body.velocity = {10.3, 0, 0};
    a.ratings.set(Rating::Deceleration, decel);
    auto plant = t.launch(a, q);
    check(std::abs(plant.brake - std::llround(second * (10.3 - 6.18) /
                                              (2.5+6.5*decel))) <= 1 &&
              std::abs(plant.relative[0] - 32.25) < .01 &&
              std::abs(plant.body[0] - 3.09) < 1e-10 &&
              std::abs(plant.world[0] / q.speed - 1.178) < 1e-10,
          "brake-first check");
  }
  a.ratings.set(Rating::Deceleration, 0);
  bool rejected = false;
  try {
    t.launch(a, q);
  } catch (const std::invalid_argument &) {
    rejected = true;
  }
  check(!rejected, "zero rating retains baseline braking");
  a.body.velocity = {};
  a.body.pose = Pose::Tucked;
  auto w = Windup::begin(a, q, ms, t);
  check(w.planted == 101 * ms && w.loaded == w.planted+t.load(a,Style::Over) && w.release == w.loaded+std::llround(t.p["over_s"]*second),
        "plant plus load plus action");
  a.body.right_pinned = true;
  check(!w.finish(a, w.release, t, rng) && w.ended, "pin cancels plant");
} catch (const std::exception &e) {
  std::cerr << "CX-3D contract failed: " << e.what() << '\n';
  return 1;
}
