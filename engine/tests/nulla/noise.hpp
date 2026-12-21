// Sample the actuators at the central command, before clipping by
// anatomy. Also record the delivered distribution where speed is clipped.
void Suite::precision() {
  CSV csv(out / "noise.csv", "body,rating,law,n,sigma,mean,sd,z,ratio");
  for (int i = 0; i < 3; ++i)
    for (double rating : lab::ratings) {
      auto a = bodies[i];
      Cycle rng(256);
      auto write = [&](Id label, double sigma, Moments x) {
        csv.row(i, rating, label, x.n, sigma, x.mean(), x.sd(),
                x.mean() * std::sqrt(x.n) / sigma, x.sd() / sigma);
      };
      constexpr int n = 8192;
      for (auto [key, label] :
           {RATE(Catching), RATE(Tackling), RATE(Blocking)}) {
        a.ratings.set(key, rating);
        auto &gen = rng.stream(key == Rating::Catching   ? "motor.palms"
                               : key == Rating::Blocking ? "motor.block"
                                                         : "motor.tackle",
                               a.id);
        Moments xyz[3];
        for (int j = 0; j < n; ++j) {
          auto v = execution_error(gen, placement_sd(a.ratings, key, l.p));
          for (int d = 0; d < 3; d++)
            xyz[d].add(v[d]);
        }
        for (int d = 0; d < 3; ++d)
          write(Id(label) + std::to_string(d),
                1.37 * (key == Rating::Catching ? .01 + .06 * (1 - rating)
                                                : .02 + .10 * (1 - rating)),
                xyz[d]);
        a.ratings.set(key, .7);
      }
      Moments force, delay;
      a.ratings.set(Rating::Blocking, rating);
      for (int j = 0; j < n; j++) {
        ct::HandMotor stroke;
        stroke.command(l.law, rng, a, Act::Block, -second, 0);
        auto s =
            stroke.pending.act == Act::Passive ? stroke.active : stroke.pending;
        force.add(s.factor - 1);
        delay.add(double(s.start) / second);
      }
      write("force", .05 + .20 * (1 - rating), force);
      write("delay", l.c.time_scale * (.02 + .06 * (1 - rating)), delay);
      a.ratings.set(Rating::Blocking, .7);
      for (Id law :
           {"yaw", "pitch", "pace", "full_speed", "spin_rate", "axis"}) {
        bool angular = law == "yaw" || law == "pitch";
        auto key = angular ? Rating::ThrowAccuracy : Rating::Touch;
        a.ratings.set(key, rating);
        auto &gen = rng.stream("throw." + law, a.id);
        Throwing thrower{l.p};
        auto cap = thrower.cap(a, Style::Over);
        auto effort = law == "full_speed" ? 1. : .5;
        Request req{Style::Over, cap * effort, 0, 0};
        bool spin = law == "spin_rate" || law == "axis";
        if (spin) {
          req.spin_rate = l.p["spin_max"] / 2;
          req.spin_axis = {0, 0, 1};
        }
        Moments errors;
        for (int j = 0; j < n; ++j) {
          auto z = thrower.launch(a, req, angular ? &gen : nullptr,
                                  angular || spin ? nullptr : &gen,
                                  law == "spin_rate" ? &gen : nullptr,
                                  law == "axis" ? &gen : nullptr);
          auto &v = z.relative;
          if (angular)
            errors.add(law == "yaw" ? std::atan2(v[1], v[0])
                                    : std::atan2(v[2], norm(horizontal(v))));
          else if (law == "axis") {
            // Tilt is unsigned in 3-D. Use its second moment and test lateral
            // bias separately.
            errors.add(std::atan2(norm(horizontal(z.spin)), z.spin[2]));
          } else
            errors.add(spin ? norm(z.spin) - req.spin_rate
                            : norm(v) - req.speed);
        }
        auto sd = angular ? (.6 + 3 * (1 - rating)) * (.6 + .4 * effort) * deg
                  : law == "axis" ? (5 + 25 * (1 - rating)) * deg
                  : spin          ? (.05 + .25 * (1 - rating)) * req.spin_rate
                                  : (.01 + .08 * (1 - rating)) * req.speed;
        if (law == "axis")
          csv.row(i, rating, law, n, sd, errors.mean(), errors.sd(), 0,
                  std::sqrt(errors.q / n) / sd);
        else
          write(law, sd, errors);
        a.ratings.set(key, .7);
      }
    }
}
