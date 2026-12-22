void Suite::pursuit() {
  CSV log(
      out / "approach.csv",
      "path,body,axis,rating,gap,repeat,intercept,"
      "attempt_ms,grip_ms,tackle,grounded,min_gap,"
      "loose_ms,ground_ms,last_credit_ms,loose_site,loose_force,carry_left");
  for (int kind = 0; kind < 3; kind++) {
    sweep(
        "tackling", std::array<Id, 3>{"straight", "curve", "cut"}[kind],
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
              cb.position = {18, m.field.width / 2, 0};
              Limits ck(carrier.ratings, l.p);
              // The rail is obtained with rated acceleration and turn
              // integrators.
              std::vector<Vec> path;
              std::vector<Body> rail;
              auto runner = cb;
              runner.velocity = {ck.top / 2, 0, 0};
              for (int tick = 0; tick < 7924; ++tick) {
                path.push_back(runner.position);
                rail.push_back(runner);
                double angle =
                    kind == 1 ? pi / 3 * sine(tick * ms * 1.262 / second)
                    : kind == 2 && runner.position[0] > 18 + gap / (4. * 1.370)
                        ? pi / 3
                        : 0;
                if (rep % 2)
                  angle = -angle;
                move(runner, ck, {angle, angle, angle, Mode::Forward, 0});
              }
              for (int solve : {0, 1})
                for (bool left : {false, true}) {
                  auto scene = m;
                  a.body.pose = Pose::Empty;
                  a.body.position = {18. + gap / 1.370, m.field.width / 2, 0};
                  a.body.torso.angle = a.body.travel.angle = a.body.gaze.angle =
                      pi;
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
                  for (int i = 0; i < 6339 && ar.live; i++) {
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
                        dot(direction(motor.command.direction, 0), b.velocity) <
                            0)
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
                      frame(i, d.a, ar.ball.position, ar.ball.holder, !ar.live);
                      frame(i, c.a, ar.ball.position, ar.ball.holder, !ar.live);
                    }
                    if (contact >= 0 && i > contact + 1189)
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
                    total += contact < 0 ? 6339 : contact;
                  }
                }
            }
          row(total / tries, -1, contacts, tries, 0, 0, tries, stops);
        });
  }
}
