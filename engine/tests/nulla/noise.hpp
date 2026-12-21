// Sample the actuators at the central command, before clipping by
// anatomy. Also record the delivered distribution where speed is clipped.
void Suite::precision() {
  CSV ceiling(out / "ceiling.csv",
              "body,rating,effort,n,command_bias,delivered_bias,expected_bias,"
              "delivered_sd,expected_sd");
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
      for (Id law : {"yaw", "pitch", "pace", "pace90", "full_speed",
                     "spin_rate", "axis"}) {
        bool angular = law == "yaw" || law == "pitch";
        auto key = angular ? Rating::ThrowAccuracy : Rating::Touch;
        a.ratings.set(key, rating);
        auto &gen = rng.stream("throw." + law, a.id);
        Throwing thrower{l.p};
        auto cap = thrower.cap(a, Style::Over);
        auto effort = law == "full_speed" ? 1. : law == "pace90" ? .9 : .5;
        Request req{Style::Over, cap * effort, 0, 0};
        bool spin = law == "spin_rate" || law == "axis";
        if (spin) {
          req.spin_rate = l.p["spin_max"] / 2;
          req.spin_axis = {0, 0, 1};
        }
        Moments errors, commands;
        auto shadow = gen;
        bool velocity = !angular && !spin;
        double width = (.01 + .08 * (1 - rating)) * req.speed;
        for (int j = 0; j < n; ++j) {
          auto z = thrower.launch(a, req, angular ? &gen : nullptr,
                                  angular || spin ? nullptr : &gen,
                                  law == "spin_rate" ? &gen : nullptr,
                                  law == "axis" ? &gen : nullptr);
          auto &v = z.relative;
          if (velocity) {
            auto command = width * normal(shadow);
            commands.add(command);
            check(std::abs(std::clamp(req.speed + command, 0., cap) - norm(v)) <
                      1e-10,
                  "saturated speed");
          }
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
        if (velocity) {
          // Z ~ N(0,1), integrate min(Z,c), with a point mass at c.
          // The lower stop is over 17 sigma from every command.
          double cap_z = (cap - req.speed) / width;
          double pdf = std::exp(-cap_z * cap_z / 2) / std::sqrt(2 * pi);
          double tail = std::erfc(cap_z / std::sqrt(2.)) / 2;
          double mean = cap_z * tail - pdf;
          double dev = std::sqrt(1 - tail - cap_z * pdf + cap_z * cap_z * tail -
                                 mean * mean);
          write("command_" + law, width, commands);
          ceiling.row(i, rating, effort, n, commands.mean(), errors.mean(),
                      width * mean, errors.sd(), width * dev);
          csv.row(i, rating, law, n, width * dev, errors.mean(), errors.sd(),
                  (errors.mean() - width * mean) * std::sqrt(n) / (width * dev),
                  errors.sd() / (width * dev));
        } else if (law == "axis")
          csv.row(i, rating, law, n, sd, errors.mean(), errors.sd(), 0,
                  std::sqrt(errors.q / n) / sd);
        else
          write(law, sd, errors);
        a.ratings.set(key, .7);
      }
    }
}
