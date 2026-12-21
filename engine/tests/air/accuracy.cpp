#include "../../src/throw_motor.hpp"
#include "lab.hpp"
namespace lab {
void accuracy(const Match &m, const std::filesystem::path &out, int selection) {
  auto &p = m.standards;
  Throwing model{p};
  Flight f(m);
  auto a = prototype(m);
  a.ratings.set(Rating::ThrowPower, 1);
  a.ratings.set(Rating::Touch, 1);
  auto origin = model.release_arm(a.body, Style::Over, false).tip;
  CSV t(out / "accuracy.csv",
        "ta,share,range_m,lateral_mps,elevation_deg,n,hits,before_plane,hit_"
        "rate,se,angle_sd_deg,speed_sd_mps,nominal");
  for (double share : {.6, .8, 1.})
    for (int range : {10, 20, 25, 30, 40, 50, 60})
      for (double u : {0., rated(p, Rating::Speed) / 2, rated(p, Rating::Speed)}) {
        if (selection && range != selection)
          continue;
        auto target = add(origin, {double(range), 0, 0});
        a.body.velocity = {0, u, 0};
        auto q =
            aim(f, p, origin, target, share * model.cap(a, Style::Over), u);
        bool nominal = q.has_value();
        // Unreachable equal-height targets still get all 10,000 trials.
        // Use the furthest reachable point on the same horizontal ray.
        if (!q) {
          double lo = 0, hi = range;
          for (int i = 0; i < 20; i++) {
            auto mid = (lo + hi) / 2;
            auto attempt = aim(f, p, origin, add(origin, {mid, 0, 0}),
                               share * model.cap(a, Style::Over), u);
            if (attempt) {
              q = attempt;
              lo = mid;
            } else
              hi = mid;
          }
          check(q.has_value(), "range search");
        }
        for (double ta : ratings) {
          a.ratings.set(Rating::ThrowAccuracy, ta);
          // T2 holds the actual arm speed fixed. T9 measures full commands.
          auto step = detail::motion(p, a.ratings, a.body.velocity, *q);
          step.factor = 1;
          auto expected = detail::motor(model, a, *q, step);
          auto crossing = f.plane({expected.point, expected.world}, target[0]);
          check(!nominal || (crossing && norm(sub(crossing->p, target)) < 1e-5),
                "nominal plane");
          // Same standardized draws across the entire grid.
          Cycle bank(1703);
          auto &angles = bank.stream("throw.aim", a.id);
          auto &pace = bank.stream("throw.touch", a.id);
          int hits = 0, shorts = 0;
          constexpr int trials = 10000;
          for (int i = 0; i < trials; i++) {
            auto d = detail::motor(model, a, *q, step, &angles, &pace);
            auto at = f.plane({d.point, d.world}, target[0]);
            if (!at)
              ++shorts;
            else if (norm(sub(at->p, target)) <= .7)
              ++hits;
          }
          double rate = double(hits) / trials;
          t.row(ta, share, range, u, q->elevation / deg, trials, hits, shorts,
                rate, std::sqrt(rate * (1 - rate) / trials),
                expected.sigma_angle / deg, expected.sigma_speed, nominal);
        }
      }
}
} // namespace lab
int main(int argc, char **argv) try {
  lab::check(argc == 3 || argc == 4,
             "usage: cx_accuracy RULES OUTPUT_DIR [RANGE]");
  lab::accuracy(cx::load_match(argv[1]), argv[2],
                argc == 4 ? std::stoi(argv[3]) : 0);
} catch (const std::exception &e) {
  std::cerr << "CX-3 SPEC failed: " << e.what() << '\n';
  return 1;
}
