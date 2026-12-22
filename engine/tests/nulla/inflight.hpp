// The clock and hand target are prescribed, so the solution has no
// angle or tactical preference. Integrate, then correct all three axes.
Request pocket_throw(const Flight &flight, Vec origin, Vec pocket, int ticks) {
  double t = ticks * flight.dt;
  auto v = scale(sub(pocket, origin), 1 / t);
  v[2] += flight.gravity * t / 2;
  for (int it = 0; it < 20; it++) {
    State x{origin, v};
    for (int j = 0; j < ticks; ++j)
      x = flight.free(x, flight.dt);
    v = add(v, scale(sub(pocket, x.p), 1 / t));
  }
  return {Style::Over, norm(v), bearing(v),
          bearing({norm(horizontal(v)), v[2], 0})};
}
// Rung N. The script fixes the rail, flight family and arrival clock.
// Throw dispersion and palm placement are independent production draws.
// Stop the oracle and the motor at the first ground encounter.
void Suite::inflight() {
  CSV cells(
      out / "air.csv",
      "arc,distance,route,facing,flight_ms,speed,elevation,attempts,reachable,"
      "window,secure,forearm,hand,body,none,drop,first_floor_short");
  CSV trace(out / "air_trials.csv", "seed,cell,attempt,reach_ms,plan_ms,first_"
                                    "ms,first,secure,site,first_floor_ms");
  Throwing thrower{l.p};
  Handling h{l.p};
  auto sender = bodies[1];
  auto origin = thrower.release_arm(sender.body, Style::Over, false).tip;
  auto trial = m;
  trial.roster = {sender};
  trial.ball.holder.clear();
  ct::Arena ar(trial, 0);
  int cell = 0;
  for (int high : {0, 1})
    for (int d : {5, 10, 15, 20})
      for (int route : {0, 1, 2})
        for (int orientation : {0, 1, 2}) {
          ++cell;
          auto a = bodies[1];
          a.id = "A:02";
          auto &b = a.body;
          b.pose = Pose::Empty;
          Limits k(a.ratings, l.p);
          Vec heading = direction((2 - orientation) * pi / 2, 0);
          b.torso.angle = b.gaze.angle = b.travel.angle =
              (2 - orientation) * pi / 2;
          b.position = {origin[0] + d, origin[1], 0};
          // A lead runs at half rated speed. A timed route is already moving
          // at release and maintains a quarter-rated pace on its crossing.
          b.velocity = scale(heading, route == 1   ? k.top / 2
                                      : route == 2 ? k.top / 4
                                                   : 0);
          double loft = std::sqrt(2 * d / l.flight.gravity);
          if (b.velocity[0] < 0)
            loft = std::min(loft, -d / (2 * b.velocity[0]));
          int ticks = std::lround((high ? loft : d / (30. / 2.170)) / k.dt);
          double t = ticks * k.dt;
          Vec pocket = add(b.position, scale(b.velocity, t));
          double shoulder = b.parts[size_t(Part::LArm)].from[2];
          pocket[2] = shoulder;
          // The ball must enter the hand side of the body's volume. With a
          // crossing runner this is the incoming direction in his moving frame.
          auto toward = unit(horizontal(sub(origin, b.position)));
          pocket =
              add(pocket, scale(toward, (b.standing_reach - shoulder) / 2));
          auto request = pocket_throw(l.flight, origin, pocket, ticks);
          // If running away requires a faster throw than the arm can
          // deliver, search later clocks up to the loft. Keep the rail fixed.
          const auto cap = thrower.cap(sender, Style::Over);
          while (request.speed > cap && ticks < std::lround(loft / k.dt)) {
            ticks++;
            t = ticks * k.dt;
            pocket = add(pocket, scale(b.velocity, k.dt));
            request = pocket_throw(l.flight, origin, pocket, ticks);
          }
          check(request.speed <= cap, "out of arm range");
          auto nominal = thrower.launch(sender, request).ball();
          for (int j = 0; j < ticks; ++j)
            nominal = l.flight.advance(nominal, k.dt);
          check(
              norm(sub(nominal.p, pocket)) < 1e-6 &&
                  l.flight.ground(thrower.launch(sender, request).ball()).time >
                      t,
              "airborne pocket");
          Palms ready;
          Vec present =
              add(b.position, scale(toward, (b.standing_reach - shoulder) / 2));
          present[2] = shoulder;
          Tick lead =
              timing(a.ratings, l.p).cadence + timing(a.ratings, l.p).sense;
          for (int i = 0; i < lead / ms; ++i)
            h.place(b, ready, present, true, k.dt, l.c.palm_speed, toward);
          Attempt q{Action::Catch, Hold::Two, -lead, true, false, {}, {}, {},
                    true};
          auto rest = h.arms(b, q);
          int n = 0, eligible = 0, window = 0, secure = 0, arms = 0, hand = 0,
              other = 0, none = 0, shorts = 0;
          std::vector<State> path;
          while (n < 600 || eligible < 500) {
            check(n < 6000, "insufficient air bank");
            int seed = cell * 10000 + n++;
            Cycle rng(seed);
            auto x = thrower
                         .launch(sender, request,
                                 &rng.stream("throw.aim", sender.id),
                                 &rng.stream("throw.touch", sender.id))
                         .ball();
            path.clear();
            int oracle = -1;
            for (int i = 0; x.p[2] > m.ball.material.diameter / 2; ++i) {
              check(i < 5000, "air flight");
              path.push_back(x);
              auto delta = sub(x.p, scale(b.velocity, i * k.dt));
              bool ok = true;
              for (auto &arm : rest) {
                double r = (b.standing_reach - arm.shoulder[2]) *
                           (1 - l.c.hand_share / 2);
                ok &= norm(sub(delta, arm.shoulder)) <= r + l.c.two_window &&
                      norm(sub(delta, scale(add(arm.tip, arm.wrist), .5))) <=
                          i * k.dt * l.c.palm_speed + l.c.two_window;
              }
              if (ok && oracle < 0)
                oracle = i;
              x = l.flight.free(x, k.dt);
            }
            shorts += int(path.size()) <= ticks;
            if (oracle < 0) {
              trace.row(seed, cell, n, -1, -1, -1, "out_of_reach", 0, -1,
                        path.size());
              continue;
            }
            ++eligible;
            auto plan = receive_path(b, l, path, Hold::Two, false);
            size_t j =
                plan ? plan->index : std::min(path.size() - 1, size_t(ticks));
            auto goal = sub(plan ? plan->point : path[j].p,
                            scale(b.velocity, j * k.dt));
            auto face = plan ? plan->facing : unit(sub(b.velocity, path[j].v));
            auto palms = ready;
            for (auto &e : palms.error)
              e = execution_error(
                  rng.stream("motor.palms", a.id),
                  placement_sd(a.ratings, Rating::Catching, l.p));
            auto &u = ar.players.front();
            u.a = a;
            bool won = false;
            int at = -1, site = -1;
            Id first = "none";
            auto &body = u.a.body;
            ct::Solid solid(l.p);
            recording = d == 15 && eligible == 1 && orientation != 1;
            group = "air_bank";
            name = Id(high ? "loft" : "direct") + "_" + std::to_string(route) +
                   "_" + std::to_string(orientation);
            r = .7;
            size = 1;
            bool settled = false;
            for (size_t i = 0; i < path.size(); ++i) {
              auto shift = scale(b.velocity, i * k.dt);
              body.position = add(b.position, shift);
              if (!settled) {
                h.place(body, palms, add(goal, shift), true, k.dt,
                        l.c.palm_speed, face);
                settled = !norm(body.parts[size_t(Part::LHand)].velocity) &&
                          !norm(body.parts[size_t(Part::RHand)].velocity);
              }
              auto &sample = path[i];
              if (recording)
                frame(int(i), u.a, sample.p);
              if (norm(sub(sample.p, body.position)) >
                  b.standing_reach + b.arm_span)
                continue;
              if (auto hit =
                      h.contact(u.a, q, sample, i * ms, m.ball.material)) {
                first = "window";
                ++window;
                at = int(i);
                won = resolve({&*hit, 1}, m.ball.material, l.p, rng).holder ==
                      a.id;
                secure += won;
                break;
              }
              ar.ball.position = sample.p;
              ar.ball.velocity = sample.v;
              ar.ball.spin = sample.spin;
              u.refresh(l.law);
              auto mask = ct::Pocket::approach(h, u.a, q, ar.ball, i * ms);
              if (auto touch = solid.resolve(ar, path[i ? i - 1 : 0].p,
                                             Window{}, false, {&mask, 1})) {
                site = int(touch->site);
                at = int(i);
                if (touch->hand) {
                  first = "hand";
                  ++hand;
                } else if (touch->site == Site::Forearm) {
                  first = "forearm";
                  ++arms;
                } else {
                  first = "body";
                  ++other;
                }
                break;
              }
            }
            if (at < 0)
              ++none;
            if (recording && at >= 0)
              frame(at, u.a, path[at].p, won ? a.id : Id{}, true);
            trace.row(seed, cell, n, oracle, plan ? int(j) : -1, at, first, won,
                      site, path.size());
          }
          cells.row(high ? "loft" : "direct", d, route, orientation, ticks,
                    request.speed, request.elevation / deg, n, eligible, window,
                    secure, arms, hand, other, none, window - secure, shorts);
        }
}
