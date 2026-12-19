#pragma once
// Isolated psychophysics. The observer knows neither the launch vector nor
// the crossing. Only the scorer uses the epoch at the 15 m plane.
namespace labs6 {
void fixation_lab(Match &m, const League &l, const Path &out, bool solve) {
  CSV csv(out / "fixation.csv",
          "clarity,k_fix,n,sigma_x,sigma_y,sigma_z,sigma_3d,bias_m");
  Scene scene(m, l);
  scene.a.body.position = {0, 0, 0};
  scene.a.body.gaze.angle = 0;
  const auto period = int(l.p["sense_ms"]);
  const int trials = 64 * period;
  // Low branch, equal heights. Bisect elevation against stepped flight.
  std::vector<State> trajectory;
  double lo = 0, hi = std::numbers::pi / 4;
  for (int k = 0; k < 36; ++k) {
    double angle = (lo + hi) / 2;
    auto v = scale(air::direction(0, angle), 30);
    v[0] = -v[0];
    State x{{15, 0, 2}, v, {}};
    trajectory.clear();
    while (x.p[0] > 0) {
      trajectory.push_back(x);
      x = l.flight.advance(x, l.flight.dt);
    }
    trajectory.push_back(x);
    (x.p[2] > 2 ? hi : lo) = angle;
  }
  int end = int(trajectory.size()) - 1;
  auto measure = [&](double clarity, double gain, bool log) {
    auto p = l.p;
    p.values.at("k_fix") = gain;
    scene.a.ratings.set(Rating::Clarity, clarity);
    prism::Camera camera(scene.a, p);
    Random random("cx6h/fixation");
    Vec sum{}, sq{};
    for (int i = 0; i < trials; ++i) {
      FlightRead filter;
      for (int t = i % period; t + period <= end; t += period) {
        auto &s = trajectory[t];
        auto &obs = scene.mem.ball.emplace(
            prism::sample(camera, s.p, s.v, gain, p, random));
        obs.captured = obs.updated = second + t * ms;
        scene.ref.now = obs.updated + period * ms;
        filter.observe(scene.read(), l);
      }
      auto &last = *filter.latest;
      auto at =
          l.table.advance({last.position, last.velocity, last.spin},
                          double(second + end * ms - last.updated) / second);
      auto err = sub(at.p, trajectory.back().p);
      sum = add(sum, err);
      for (int j = 0; j < 3; ++j)
        sq[j] += err[j] * err[j];
    }
    sum = scale(sum, 1. / trials);
    for (int j = 0; j < 3; ++j)
      sq[j] = std::sqrt(sq[j] / trials - sum[j] * sum[j]);
    if (log) {
      scene.f.control = false;
      scene.pick();
    }
    if (log)
      csv.row(clarity, gain, trials, sq[0], sq[1], sq[2], norm(sq), norm(sum));
    return norm(sq);
  };
  double gain = l.p["k_fix"];
  if (solve) {
    lo = 0;
    hi = 1;
    for (int j = 0; j < 16; ++j) {
      gain = (lo + hi) / 2;
      (measure(.7, gain, false) > .07 ? hi : lo) = gain;
    }
  }
  for (double c : {.4, .7, 1.}) {
    measure(c, 1, true);
    auto sd = measure(c, gain, true);
    if (c == .7)
      check(std::abs(sd - .07) < .07 * .05, "fixation anchor");
  }
}
} // namespace labs6
