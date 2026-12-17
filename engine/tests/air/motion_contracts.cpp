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
        for (double v : {0., 13.41, 22.352})
          for (double effort : {.6, 1.}) {
            double u = v / 22.352;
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
            auto G = effort * cap *
                     (1 + (toward ? .5 * std::min(v, 13.41) / 22.352 : 0));
            check(norm(sub(plant.world, scale(direction(line * deg, 0), G))) <
                          1e-10 &&
                      plant.plant == 63 * ms &&
                      plant.body == scale(a.body.velocity, .5) &&
                      plant.world == add(plant.body, plant.relative),
                  "single momentum contribution");
            check(std::abs(plant.movement - (1 + u * cost / 4)) < 1e-12,
                  "planted accuracy");
            for (auto &d : {run, plant}) {
              double arm = norm(d.relative);
              double style_cost = style == Style::Side ? 1.15 : 1;
              check(std::abs(d.sigma_speed - .01 * arm) < 1e-12 &&
                        std::abs(d.sigma_angle / deg -
                                 .6 * (.6 + .4 * arm / cap) * d.movement *
                                     style_cost) < 1e-12,
                    "arm error");
            }
          }
  Cycle rng(5);
  Request q{Style::Over, t.cap(a, Style::Over), 0, 0,
            false,       ThrowMode::Planted};
  a.body.pose = Pose::Tucked;
  auto w = Windup::begin(a, q, ms, t);
  check(w.planted == 64 * ms && w.loaded == 224 * ms && w.release == 444 * ms,
        "plant plus load plus action");
  a.body.right_pinned = true;
  check(!w.finish(a, w.release, t, rng) && w.ended, "pin cancels plant");
} catch (const std::exception &e) {
  std::cerr << "CX-3B contract failed: " << e.what() << '\n';
  return 1;
}
