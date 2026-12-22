// In the bench tests below, separate capture geometry from conditional
// security. A legal window must actually be entered before rolling.
void Suite::hands() {
  CSV exchanges(out / "exchanges.csv",
                "kind,body,axis,rating,n,clean,mechanical,compatible");
  Handling h{l.p};
  for (Id n : {"two_set", "one_set", "two_unset", "one_unset", "moving", "trap",
               "swat", "tip", "pickup", "keeper_catch", "reach", "parry"}) {
    sweep(
        n == "reach" || n == "parry" || n == "keeper_catch" ? "keeper" : "ball",
        n, {RATE(Catching), RATE(BallHandling), RATE(Reflex)},
        [&](Athlete a, Limits k) {
          auto &b = a.body;
          b.pose = Pose::Empty;
          if (group == "keeper")
            a.role = "Keeper";
          bool one = n.starts_with("one"), trap = n == "trap",
               swat = n == "swat" || n == "tip" || n == "parry",
               late = n.ends_with("unset");
          bool low = n == "pickup";
          if (low) {
            dive(b, k, 0, 0);
            while (!b.prone)
              move(b, k, {});
          }
          if (n == "moving")
            b.velocity = {k.top / 2, 0, 0};
          auto shoulder = b.parts[size_t(Part::LArm)].from;
          auto length = b.standing_reach - shoulder[2];
          Vec goal = b.position;
          goal[0] += trap ? b.parts[size_t(Part::Torso)].radius +
                                m.ball.material.diameter / 2 - 1e-8
                          : length / 2;
          goal[2] =
              trap ? (shoulder[2] + b.parts[size_t(Part::Torso)].from[2]) / 2
                   : shoulder[2];
          if (low) {
            goal[2] = m.ball.material.diameter / 2;
            goal[0] += shoulder[2] - b.com_height;
          }
          double speed = (low ? 2 : 25) / 2.170;
          Vec rel = {-speed, 0, 0}, facing = {1, 0, 0};
          Vec swing = swat ? Vec{l.c.palm_speed, 0, 0} : Vec{};
          Attempt cmd{swat ? Action::Swat : Action::Catch,
                      trap  ? Hold::Trap
                      : one ? Hold::One
                            : Hold::Two,
                      late ? 285 * ms : 0,
                      true,
                      true,
                      goal,
                      n == "tip" ? unit(Vec{1, 1, 0}) : facing,
                      swing,
                      true};
          Palms palms;
          // Unset tests isolate readiness. Hands may already be on the line
          // from an earlier job. The new commitment still starts at 285 ms.
          for (int i = 0; i <= 380; ++i) {
            h.place(b, palms, goal, true, k.dt, l.c.palm_speed, facing);
            auto pos = add(goal, scale(rel, (i - 380) * k.dt));
            frame(i, a, pos, "", i == 380);
            b.position = add(b.position, scale(b.velocity, k.dt));
            goal = add(goal, scale(b.velocity, k.dt));
          }
          State x{goal, add(rel, b.velocity)};
          auto touch = h.contact(a, cmd, x, 380 * ms, m.ball.material);
          if (!touch) {
            row(0, 1, 0);
            return;
          }
          Cycle rng(207);
          int done = 0;
          Moments error;
          int count = 1024;
          for (int rep = 0; rep < count; rep++) {
            auto outcome = resolve({&*touch, 1}, m.ball.material, l.p, rng);
            if (!rep && recording) {
              auto after = outcome.ball;
              for (int t = 381; t <= 634; ++t) {
                if (outcome.holder.empty() &&
                    after.p[2] >= l.flight.material.diameter / 2)
                  after = l.flight.advance(after, l.flight.dt);
                else {
                  b.position = add(b.position, scale(b.velocity, k.dt));
                  after.p = add(b.position, {0, 0, b.com_height});
                }
                frame(t, a, after.p, outcome.holder);
              }
            }
            if (swat) {
              auto v = sub(outcome.ball.v, x.v);
              done += dot(v, cmd.normal) > 0;
              auto tangent = unit(Vec{-cmd.normal[1], cmd.normal[0], 0});
              error.add(std::atan2(dot(tangent, v), dot(v, cmd.normal)) /
                        touch->aim_error);
            } else
              done += outcome.holder == a.id;
          }
          auto cap = (l.p["catch_base"] +
                      l.p["catch_slope"] * skill(a.ratings, Rating::Catching)) *
                     (late ? .6 : 1) *
                     (one    ? .6
                      : trap ? .5
                             : 1);
          double expected = 1 / (1 + std::exp((speed - cap) / (.1 * cap)));
          if (swat)
            row(1 / touch->aim_error,
                1 / (Throwing{l.p}.dispersion(
                        skill(a.ratings, Rating::BallHandling),
                        std::min(1., norm(swing) /
                                         Throwing{l.p}.cap(a, Style::Over)),
                        0)),
                done, count, error.mean(), error.sd());
          else
            row(touch->chance, expected, done, count);
        });
  }
  for (Id n : {"load_exposed", "load_tucked", "load_braced", "security",
               "planned", "signalled", "opportunity"}) {
    sweep(
        "carrying", n, {RATE(BallHandling), RATE(Strength)},
        [&](Athlete a, Limits k) {
          if (n == "security") {
            Player p{a};
            int i = 0;
            for (auto pose : {Pose::Braced, Pose::Tucked, Pose::Exposed,
                              Pose::Loaded, Pose::Extended}) {
              p.a.body.pose = pose;
              frame(i, p.a, {}, a.id);
              i += 32;
            }
            p.a.body.pose = Pose::Tucked;
            row(ct::security(l.law, p),
                l.p["secure_nkg"] * a.body.mass *
                    skill(a.ratings, Rating::Strength) *
                    (.5 + .5 * skill(a.ratings, Rating::BallHandling)));
            return;
          }
          if (n.starts_with("load")) {
            a.body.pose = n == "load_exposed"  ? Pose::Exposed
                          : n == "load_braced" ? Pose::Braced
                                               : Pose::Tucked;
            Player p{a};
            Motor motor;
            Menu u;
            u.choice.family = Family::Reset;
            u.choice.pose = Pose::Loaded;
            u.actions.push_back(u.choice);
            Cycle rng(22);
            motor.accept(u, p, 0, l, rng);
            int i = 0;
            while (p.a.body.pose != Pose::Loaded && i < 500) {
              frame(i, p.a, {}, a.id);
              ++i;
              motor.execute(p, i * ms, l, k);
            }
            frame(i, p.a, {}, a.id, true);
            double base = n == "load_exposed"  ? l.p["exposed_s"]
                          : n == "load_braced" ? l.p["braced_s"]
                                               : l.p["tucked_s"];
            row(i,
                std::ceil(base *
                              (1 + .4 * (.7 - skill(a.ratings,
                                                    Rating::BallHandling))) *
                              1000 -
                          1e-8),
                i < 500);
            return;
          }
          auto mate = bodies[size];
          mate.id = "A:02";
          mate.body.pose = Pose::Empty;
          Option run;
          run.family = Family::Run;
          run.planned = n == "planned";
          if (n == "signalled")
            run.meaning = prism::Meaning::Handoff;
          if (n == "opportunity") {
            mate.body.position = add(a.body.position, {1 / 1.370, 0, 0});
            for (double speed : {-k.top, 0., k.top}) {
              mate.body.velocity = {speed, 0, 0};
              check(compatible(a, mate, run), "willing transfer");
              Option unwilling;
              unwilling.family = Family::Block;
              check(!compatible(a, mate, unwilling), "willingness");
            }
          }
          // A symmetric lateral meeting at the scaled separation with a half-speed runner.
          Cycle rng(31);
          auto &noise = rng.stream("decision.exchange", a.id);
          int count = 2048, ok = 0, clean = 0, participation = 0;
          Moments times;
          double jitter = exchange_jitter(a.ratings, l.p);
          for (int j = 0; j < count; j++) {
            auto at = exchange_time(a, .3/.631, l.p, noise);
            times.add((double(at) / second - .3/.631) / jitter);
            mate.body.velocity = {k.top / 2, 0, 0};
            auto travel = [&](double t) {
              mate.body.position =
                  add(a.body.position, {(t - .3/.631) * k.top / 2, 1 / 1.370, 0});
            };
            travel(double(at) / second);
            // Count physical overlap independently of the approach-dot
            // check. The receiving runner is willing in all three scripts.
            auto arm = a.body.standing_reach -
                       a.body.parts[size_t(Part::LArm)].from[2];
            bool overlap =
                norm(sub(a.body.position, mate.body.position)) <= 2 * arm;
            clean += overlap;
            bool success = exchange_reachable(a, mate);
            participation += compatible(a, mate, run);
            check(!success || overlap, "transfer outside reach");
            ok += success;
            if (j == 0 && recording)
              for (int i = 0; i <= 792; i++) {
                travel(i * k.dt);
                bool given = i * ms >= at && success;
                a.body.pose = given ? Pose::Empty : Pose::Tucked;
                mate.body.pose = given ? Pose::Tucked : Pose::Empty;
                auto who = given ? mate : a;
                auto pos = who.body.position;
                pos[2] = who.body.com_height;
                frame(i, a, pos, who.id);
                frame(i, mate, pos, who.id);
                a.body.pose = Pose::Tucked;
                mate.body.pose = Pose::Empty;
              }
          }
          exchanges.row(n, size, axis, r, count, clean, ok, participation);
          row(1 / jitter,
              1 / ((.02 + .06 * (1 - skill(a.ratings, Rating::BallHandling)))),
              ok, clean, times.mean(), times.sd(), count, ok);
        });
  }
}
void Suite::throws() {
  CSV disks(out / "target.csv", "body,axis,rating,range,radius,n,hits");
  Throwing motor{l.p};
  for (Id t : {"over", "side", "touch", "pitch", "spin", "bounce_pass",
               "bounce_shot", "lob", "distribute"}) {
    bool extra = t == "spin" || t.starts_with("bounce") || t == "lob" ||
                 t == "distribute";
    for (Id mode : {"standing", "planted", "running"}) {
      if (extra && mode != "standing")
        continue;
      Style style = t == "side"    ? Style::Side
                    : t == "touch" ? Style::Touch
                    : t == "pitch" ? Style::Pitch
                                   : Style::Over;
      sweep(
          t == "distribute" ? "keeper" : "throwing", extra ? t : t + "_" + mode,
          {RATE(ThrowPower), RATE(ThrowAccuracy), RATE(Touch),
           RATE(BallHandling)},
          [&](Athlete a, Limits k) {
            a.body.pose = Pose::Tucked;
            if (group == "keeper")
              a.role = "Keeper";
            if (mode != "standing")
              a.body.velocity = {k.top / 2, 0, 0};
            double cap = motor.cap(a, style);
            auto origin = motor.release_arm(a.body, style, false).tip;
            Request req{style, cap, 0,
                        t == "lob"                ? 60 * deg
                        : t.starts_with("bounce") ? -5 * deg
                                                  : 10 * deg};
            if (mode == "planted")
              req.mode = ThrowMode::Planted;
            if (t == "spin" || t.starts_with("bounce")) {
              req.spin_rate = l.p["spin_max"] / 2;
              req.spin_axis = {0, 1, 0};
            }
            auto ideal = motor.launch(a, req);
            double u = norm(a.body.velocity);
            auto factor =
                mode == "planted"
                    ? 1 + std::min(l.p["plant_limit"], u) /
                              (l.p["plant_divisor"] * rated(l.p, Rating::Speed))
                    : 1 - l.p["run_loss"] * u / rated(l.p, Rating::Speed);
            double theo = rated(l.p, Rating::ThrowPower,
                                skill(a.ratings, Rating::ThrowPower)) *
                          std::array<double, 4>{1, .85, .60, .40}[int(style)] *
                          factor * (req.spin_rate ? .925 : 1.);
            auto flight = ideal.ball();
            int floors = 0;
            a.body.velocity = ideal.body;
            auto start = a.body.position;
            // Release frame; the flight segment shows constant post-release
            // gait.
            auto arm = motor.release_arm(a.body, style, false);
            auto &upper = a.body.parts[size_t(Part::RArm)],
                 &hand = a.body.parts[size_t(Part::RHand)];
            upper.to = hand.from = sub(arm.wrist, start);
            hand.to = sub(arm.tip, start);
            a.body.pose = Pose::Empty;
            for (int i = 0; i < 5000; ++i) {
              a.body.position = add(start, scale(a.body.velocity, k.dt * i));
              frame(i, a, flight.p);
              auto prev = flight;
              flight = l.flight.advance(flight, k.dt);
              if (prev.v[2] < 0 && flight.v[2] >= 0 &&
                  ++floors > (t.starts_with("bounce") ? 1 : 0))
                break;
            }
            a.body.position = start;
            a.body.pose = Pose::Tucked;
            if (mode != "standing")
              a.body.velocity = {k.top / 2, 0, 0};
            build_body(a.body, l.p);
            Cycle stream(54);
            auto &err = stream.stream("throw.aim", a.id);
            auto &pace = stream.stream("throw.pace", a.id);
            Moments m2;
            for (int i = 0; i < 2048; i++) {
              auto z = motor.launch(a, req, &err, &pace);
              m2.add(std::atan2(z.relative[1], z.relative[0]) /
                     ideal.sigma_angle);
            }
            if (name == "over_standing" && axis == "ThrowAccuracy") {
              auto target = add(origin, {18, 0, 0});
              auto aimed = lab::aim(l.flight, l.p, origin, target, cap);
              check(bool(aimed), "18 m trajectory");
              int large = 0, small = 0;
              for (int i = 0; i < 1024; i++) {
                auto z = motor.launch(a, *aimed, &err, &pace);
                auto crossing = l.flight.plane(z.ball(), target[0]);
                if (!crossing)
                  continue;
                auto dist = norm(sub(crossing->p, target));
                large += dist <= 1;
                small += dist <= .51;
              }
              for (double radius : {.51, 1.})
                disks.row(size, axis, r, 18, radius, 1024,
                          radius == 1 ? large : small);
            }
            auto x = norm(ideal.relative);
            auto y = theo;
            if (axis == "ThrowAccuracy") {
              x = 1 / ideal.sigma_angle;
              y = 1 / ((.6 + 3 * (1 - r)) * deg * ideal.movement *
                       (style == Style::Side    ? 1.15
                        : style == Style::Touch ? 1 + .3 * (1 - r)
                                                : 1));
            }
            if (axis == "Touch") {
              x = theo / ideal.sigma_speed;
              y = 1 / (.01 + .08 * (1 - r));
            }
            if (axis == "BallHandling") {
              x = double(ideal.load) / ms;
              y = std::round(l.p["tucked_s"] * (1 + .4 * (.7 - r)) * 1e6) /
                  1000;
            }
            row(x, y,
                ideal.world == add(ideal.relative, ideal.body) &&
                    floors >= (t.starts_with("bounce") ? 2 : 1),
                1, m2.mean(), m2.sd());
          });
    }
  }
}
