// Freeze every launch including its spin, declared lead and timing. The
// receiver runs a scripted rail through the announced pocket. No perception,
// route choice or new launch sampling participates in either arm.
void Suite::catches(Path bank) {
  CSV retry(out / "reaim.csv",
            "seed,route,arc,rail_mps,flight_ms,velocity,planned_height,actual_"
            "floor_ms,first,first_ms,site,secure");
  CSV toe(out / "toe.csv",
          "seed,route,site,impact_ms,oracle_ms,floor_ms,arrival_ms,rail_mps,"
          "relative_x,relative_y,height,aim_x_at_arrival");
  CSV file(out / "bank.csv",
           "seed,m,route,arm,reachable,front_plan,first,at_ms,p,secure,aim_ms,"
           "aim_residual,first_floor,oracle_ms,limit_ms,first_site,catching");
  std::ifstream in(bank);
  std::string s;
  getline(in, s);
  int trials = 0;
  while (getline(in, s)) {
    std::replace(s.begin(), s.end(), ',', ' ');
    std::istringstream f(s);
    int seed, d, route;
    Tick lead, eta;
    State ball;
    Vec point;
    f >> seed >> d >> route >> lead >> eta;
    for (auto v : {&ball.p, &ball.v, &ball.spin, &point})
      for (auto &x : *v)
        f >> x;
    check(bool(f) && seed == 100000 + trials++, "launch");
    auto a = bodies[1];
    a.id = "A:02";
    auto &b = a.body;
    b.pose = Pose::Empty;
    b.torso.angle = b.gaze.angle = pi;
    b.position = {15. + d, 50, 0};
    if (route) {
      b.velocity[0] =
          (point[0] + b.height / 6 - b.position[0]) * second / (eta + lead);
      b.position[0] += b.velocity[0] * lead / second;
    }
    auto start = b.position;
    Handling h{l.p};
    Palms prep;
    // At warning, present the hands at chest height; translation is
    // independent of hand slew. Only use measured flight after release.
    Vec ready = start;
    ready[0] -= b.height / 6;
    ready[2] = b.parts[size_t(Part::LArm)].from[2];
    for (Tick i = 0; i < lead; i += ms)
      h.place(b, prep, ready, true, l.law.dt, l.c.palm_speed, {-1, 0, 0});
    std::vector<State> path;
    bool possible = false;
    int floor = -1, oracle = -1;
    Attempt q{Action::Catch, Hold::Two, -lead, true, false, {}, {}, {}, true};
    auto rest = h.arms(b, q);
    for (Tick t = 0; t <= eta + timing(a.ratings, l.p).cadence; t += ms) {
      path.push_back(ball);
      auto target = sub(ball.p, scale(b.velocity, double(t) / second));
      // CX-6M radial + slew oracle, independent of facing and solver.
      bool feasible = true;
      for (auto &arm : rest) {
        auto reach =
            (b.standing_reach - arm.shoulder[2]) * (1 - l.c.hand_share / 2);
        auto palm = scale(add(arm.wrist, arm.tip), .5);
        feasible &= norm(sub(target, arm.shoulder)) <= reach + l.c.two_window &&
                    norm(sub(target, palm)) <=
                        l.c.palm_speed * t / second + l.c.two_window;
      }
      if (feasible && !possible)
        oracle = int(t / ms);
      possible |= feasible;
      if (floor < 0 && path.size() > 1 && path[path.size() - 2].v[2] < 0 &&
          ball.v[2] >= 0)
        floor = int(t / ms);
      ball = l.flight.advance(ball, l.law.dt);
    }
    auto axial = receive_path(b, l, path, Hold::Two, false, false);
    auto tilted = receive_path(b, l, path, Hold::Two, false);
    // Also test the very first edge contact. This can leave no
    // allowance for execution error before the ball passes the hands.
    auto first_edge = receive_path(b, l, path, Hold::Two, false, true, true);
    auto trial = m;
    trial.roster = {a};
    trial.ball.holder.clear();
    bool reaim = false;
    Request replacement{};
    for (int control : {0, 1, 2, 3, 4, 5, 6, 14, 15, 16, 18, 19, 20, 21, 22}) {
      if (control > 20) {
        if (!reaim)
          break;
        // Same start, warning, runner velocity, set and palm error as
        // the lost throw. Isolate the aim with a nominal launch from
        // the recorded point. No access to the result of the new catch.
        int ticks = std::lround(
            (control == 21 ? d / 30. : std::sqrt(2 * d / l.flight.gravity)) /
            l.law.dt);
        auto origin = path.front().p;
        auto pocket = add(start, scale(b.velocity, ticks * l.law.dt));
        pocket[2] = ready[2];
        pocket[0] -= (b.standing_reach - ready[2]) / 2;
        replacement = pocket_throw(l.flight, origin, pocket, ticks);
        auto shooter = bodies[1];
        Throwing arm{l.p};
        shooter.body.position = add(
            shooter.body.position,
            sub(origin,
                arm.release_arm(shooter.body, replacement.style, false).tip));
        auto launch = arm.launch(shooter, replacement).ball();
        check(norm(sub(launch.p, origin)) < 1e-8, "release");
        path.clear();
        while (launch.p[2] > m.ball.material.diameter / 2) {
          path.push_back(launch);
          launch = l.flight.free(launch, l.law.dt);
        }
        check(int(path.size()) > ticks &&
                  norm(sub(path[ticks].p, pocket)) < 1e-6,
              "airborne re-aim");
        tilted = receive_path(b, l, path, Hold::Two, false);
        eta = ticks * ms;
        point = pocket;
      }
      int mode = control < 10 ? control : 3;
      auto plan = mode >= 5 ? first_edge : mode >= 3 ? tilted : axial;
      ct::Arena arena(trial, seed);
      auto &u = arena.players.front();
      auto &body = u.a.body;
      if (control >= 10 && control <= 20)
        u.a.ratings.set(Rating::Catching, (control - 10) / 10.);
      auto rating = skill(u.a.ratings, Rating::Catching);
      Cycle rng(seed);
      auto palms = prep;
      for (auto &e : palms.error)
        e = execution_error(
            rng.stream("motor.palms", a.id),
            (mode == 2 || mode == 4 || mode == 6)
                ? 0
                : placement_sd(u.a.ratings, Rating::Catching, l.p));
      auto j = mode && plan ? plan->index
                            : std::min(path.size() - 1, size_t(eta / ms));
      auto goal = sub(mode && plan ? plan->point : point,
                      scale(b.velocity, j * l.law.dt));
      auto n = unit(sub(b.velocity, path[j].v));
      if (mode >= 3 && plan)
        n = plan->facing;
      Id first = "none";
      bool secure = false;
      double prob = 0;
      int when = -1, site = -1;
      ct::Solid solid(l.p);
      for (size_t i = 0; i < path.size(); ++i) {
        body.position = add(start, scale(b.velocity, i * l.law.dt));
        // Only segment contacts close to the athlete need narrow phase.
        h.place(body, palms, add(goal, sub(body.position, start)), true,
                l.law.dt, l.c.palm_speed, n);
        auto &x = path[i];
        if (control == 3 && seed < 100012) {
          group = "bank";
          name = "launch_" + std::to_string(seed);
          r = .7;
          recording = true;
          size = 1;
          frame(int(i), u.a, x.p);
        }
        if (norm(sub(x.p, body.position)) > b.standing_reach + b.arm_span)
          continue;
        auto hit = h.contact(u.a, q, x, i * ms, m.ball.material);
        if (hit) {
          first = "window";
          when = int(i);
          prob = hit->chance;
          secure =
              resolve({&*hit, 1}, m.ball.material, l.p, rng).holder == a.id;
          break;
        }
        arena.ball.position = x.p;
        arena.ball.velocity = x.v;
        arena.ball.spin = x.spin;
        u.refresh(l.law);
        auto pocket = ct::Pocket::approach(h, u.a, q, arena.ball, i * ms);
        auto touch = solid.resolve(arena, path[i ? i - 1 : 0].p, Window{},
                                   false, {&pocket, 1});
        if (touch) {
          site = int(touch->site);
          first = touch->hand                    ? "hand"
                  : touch->site == Site::Forearm ? "forearm"
                                                 : "body";
          when = int(i);
          break;
        }
      }
      if (control == 3 && seed < 100012 && when >= 0 && when % 32)
        frame(when, u.a, path[when].p, secure ? a.id : Id{}, true);
      if (control == 3 && possible && d == 10 && route && first == "body" &&
          (floor < 0 || floor > when)) {
        auto delta = sub(path[when].p, body.position);
        reaim = true;
        toe.row(seed, route, site, when, oracle, floor, eta / ms, b.velocity[0],
                delta[0], delta[1], delta[2],
                point[0] - start[0] - b.velocity[0] * eta / second);
      }
      if (control > 20) {
        retry.row(seed, route, control == 21 ? "direct" : "loft", b.velocity[0],
                  eta / ms, replacement.speed, point[2], path.size(), first,
                  when, site, secure);
        continue;
      }
      file.row(seed, d, route, mode, possible, bool(plan), first, when, prob,
               secure, j, plan ? plan->residual : -1., floor, oracle,
               path.size(), site, rating);
    }
  }
  check(trials == 1800, "p50 throws");
}
void Suite::pursuit() {
  CSV log(
      out / "approach.csv",
      "path,body,axis,rating,gap,repeat,intercept,"
      "attempt_ms,grip_ms,tackle,grounded,min_gap,"
      "loose_ms,ground_ms,last_credit_ms,loose_site,loose_force,carry_left");
  for (int kind = 0; kind < 3; kind++) {
    sweep("tackling", std::array<Id, 3>{"straight", "curve", "cut"}[kind],
          {{Rating::Speed, "speed"},
           {Rating::Acceleration, "accel"},
           {Rating::Agility, "agility"},
           {Rating::Tackling, "tackling"},
           {Rating::Strength, "strength"}},
          [&](Athlete a, Limits k) {
            int tries = 0, contacts = 0, stops = 0;
            double total = 0;
            for (int gap : {10, 20, 30, 40})
              for (int rep = 0; rep < (r == .7 && axis == "speed" ? 6 : 1);
                   ++rep) {
                auto carrier = bodies[size];
                carrier.id = "B:01";
                carrier.team = "B";
                auto &cb = carrier.body;
                cb.position = {18, 50, 0};
                Limits ck(carrier.ratings, l.p);
                // The rail is obtained with rated acceleration and turn
                // integrators.
                std::vector<Vec> path;
                std::vector<Body> rail;
                auto runner = cb;
                runner.velocity = {ck.top / 2, 0, 0};
                for (int tick = 0; tick < 5000; ++tick) {
                  path.push_back(runner.position);
                  rail.push_back(runner);
                  double angle =
                      kind == 1 ? pi / 3 * sine(tick * ms * 2. / second)
                      : kind == 2 && runner.position[0] > 18 + gap / 4. ? pi / 3
                                                                        : 0;
                  if (rep % 2)
                    angle = -angle;
                  move(runner, ck, {angle, angle, angle, Mode::Forward, 0});
                }
                for (int solve : {0, 1})
                  for (bool left : {false, true}) {
                    auto scene = m;
                    a.body.pose = Pose::Empty;
                    a.body.position = {18. + gap, 50, 0};
                    a.body.torso.angle = a.body.travel.angle =
                        a.body.gaze.angle = pi;
                    cb = rail.front();
                    scene.roster = {a, carrier};
                    scene.ball.holder = carrier.id;
                    scene.situation.possession = "B";
                    ct::Arena ar(scene);
                    auto &d = ar.players[0];
                    auto &c = ar.players[1];
                    c.d.left_ball = left;
                    auto &b = d.a.body;
                    auto &x = c.a.body;
                    ct::replan(d);
                    ct::replan(c);
                    Motor motor;
                    Menu menu;
                    menu.choice.family = Family::Finish;
                    menu.choice.hand = Act::Drive;
                    menu.choice.partner = carrier.id;
                    menu.choice.effort = 1;
                    menu.choice.heading = pi;
                    menu.choice.height = x.com_height;
                    menu.actions.push_back(menu.choice);
                    Cycle rng(100 * gap + rep);
                    motor.accept(menu, d, 0, l, rng);
                    double closest = 1e6;
                    int contact = -1, grip = -1, loose = -1, ground = -1;
                    auto sense = int(timing(a.ratings, l.p).sense / ms);
                    for (int i = 0; i < 4000 && ar.live; i++) {
                      if (i % sense == 0) {
                        auto future = std::span<const Vec>(path).subspan(i);
                        auto p = solve ? pursuit_path(b, k, future, 0.).point
                                       : future[sense];
                        if (contact >= 0)
                          p = x.position;
                        auto delta = sub(p, b.position);
                        double angle = bearing(delta);
                        motor.command = {angle, angle, angle};
                      }
                      motor.action.target = x.position;
                      motor.action.target[2] += x.com_height;
                      motor.execute(d, i * ms, l, k);
                      if (solve &&
                          dot(sub(x.position, b.position), b.velocity) < 0 &&
                          dot(direction(motor.command.direction, 0),
                              b.velocity) < 0)
                        motor.command.drive = -1;
                      motor.stride(d, i * ms, l, k, motor.command);
                      if (contact < 0) {
                        x = rail[i + 1];
                        ct::replan(c);
                      } else
                        ct::locomote(l.law, c, ck,
                                     {x.travel.angle, x.travel.angle,
                                      x.travel.angle, Mode::Forward, 0});
                      if (!ar.ball.holder.empty()) {
                        ar.ball.position = x.position;
                        ar.ball.position[2] += x.com_height;
                      }
                      ar.step(i * ms);
                      closest =
                          std::min(closest, norm(sub(x.position, b.position)));
                      if (loose < 0 && ar.ball.holder.empty())
                        loose = i;
                      if (ground < 0 && c.d.grounded)
                        ground = i;
                      if (contact < 0 && ct::tests::has(ar, "attempt"))
                        contact = i;
                      if (grip < 0 && ar.pair(0, 1).hold.active)
                        grip = i;
                      if (!left && solve && gap == 30 && rep == 0) {
                        frame(i, d.a, ar.ball.position, ar.ball.holder,
                              !ar.live);
                        frame(i, c.a, ar.ball.position, ar.ball.holder,
                              !ar.live);
                      }
                      if (contact >= 0 && i > contact + 750)
                        break;
                    }
                    bool tackled = ct::tests::has(ar, "tackle");
                    int lost_site = -1;
                    double lost_force = 0;
                    for (auto &event : ar.events)
                      if (event.name == "loose") {
                        lost_site = int(event.destination);
                        lost_force = event.force;
                        break;
                      }
                    log.row(name, size, axis, r, gap, rep, solve, contact, grip,
                            tackled, c.d.grounded, closest, loose, ground,
                            ar.pair(0, 1).involved
                                ? int(ar.pair(0, 1).latest / ms)
                                : -1,
                            lost_site, lost_force, left);
                    if (solve) {
                      ++tries;
                      contacts += contact >= 0;
                      stops += tackled;
                      total += contact < 0 ? 4000 : contact;
                    }
                  }
              }
            row(total / tries, -1, contacts, tries, 0, 0, tries, stops);
          });
  }
}
