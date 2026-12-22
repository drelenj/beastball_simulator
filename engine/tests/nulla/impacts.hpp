// §4.1 and §6. These probes use anatomy and actual segment contacts.
void Suite::impacts() {
  using namespace ct::tests;
  auto &law = l.law;
  CSV trace(out / "jar.csv",
            "body,part,struck_left,carry_left,outward,load,expected");
  for (auto &a : bodies) {
    auto &b = a.body;
    ct::Player victim{a};
    for (auto part : {Part::Torso, Part::LArm, Part::LHand, Part::RHand})
      for (bool left : {false, true})
        for (int sign : {-1, 1})
          for (auto site : {Site::Arm, Site::Forearm, Site::Ball}) {
            victim.d.left_ball = left;
            ct::Touch t{};
            t.a.mass = b.mass * .08;
            t.b.part = part;
            t.b.site = site;
            t.point = add(b.position, {1, 0, b.com_height});
            t.a.velocity = {sign * 10., 0, 0};
            t.normal = {double(sign), 0, 0};
            auto force = ct::jar_load(law, victim, t, m.ball.material.mass);
            auto expect =
                sign > 0 && (site == Site::Ball ||
                             (site == Site::Forearm && left == t.b.left()))
                    ? 12. /
                          (1 / t.a.mass + 1 / (b.mass * law.jar_share +
                                               m.ball.material.mass)) /
                          law.punch
                    : 0.;
            trace.row(b.height, int(site), t.b.left(), left, sign, force,
                      expect);
            check(std::abs(force - expect) < 1e-8, "jar load");
          }
    Player p{a};
    Limits k(a.ratings, l.p);
    auto start = b.parts[size_t(Part::LArm)].from[2];
    for (int i = 0; i < 250; i++)
      ct::lower(law, p, true);
    auto &low = p.a.body;
    check(std::abs(low.parts[size_t(Part::LArm)].from[2] - .45 * b.height) <
              1e-10,
          "low shoulder");
    ct::replan(p);
    for (int i = 0; i < 4000; ++i) {
      p.d.spent = 0;
      ct::locomote(law, p, k, {});
    }
    check(std::abs(norm(low.velocity) - k.top * .8) < k.top * .01, "low speed");
    for (int i = 0; i <= 250; i++)
      ct::lower(law, p, false);
    check(std::abs(low.parts[size_t(Part::LArm)].from[2] - start) < 1e-10,
          "recover");
  }
  CSV low(out / "dive_wrap.csv",
          "body,axis,rating,launch_gap,contact_ms,part,pin");
  sweep("tackling", "diving_ankle",
        {RATE(Tackling), RATE(Strength), RATE(Jump)}, [&](Athlete a, Limits k) {
          auto opponent = bodies[size];
          opponent.team = "B";
          opponent.id = "B:01";
          auto &b = a.body;
          b.pose = Pose::Empty;
          // Horizontal extension at the end of an unimpeded dive.
          auto speed = k.dive_share * std::sqrt(2 * k.gravity * k.leap);
          auto fall = std::sqrt(
              2 * (b.com_height - b.parts[size_t(Part::Torso)].radius) /
              k.gravity);
          auto gap = speed * fall + b.standing_reach - b.com_height +
                     b.parts[size_t(Part::RHand)].radius;
          opponent.body.position[0] += gap;
          auto scene = m;
          scene.roster = {a, opponent};
          scene.ball.holder = opponent.id;
          scene.ball.position =
              add(opponent.body.position, {0, 0, opponent.body.com_height});
          ct::Arena ar(scene);
          auto &p = ar.players[0], &q = ar.players[1];
          p.intent = {Act::Wrap, true};
          auto &x = p.a.body;
          dive(x, k, 0, speed);
          int at = -1, part = -1;
          bool pinned = false;
          for (int i = 0; i <= int(fall / k.dt) + 1; i++) {
            frame(i, p.a, ar.ball.position, q.a.id);
            frame(i, q.a, ar.ball.position, q.a.id);
            move(x, k, {});
            ar.step(i * ms);
            auto &lock = ar.pair(0, 1).hold;
            if (lock.active) {
              at = i + 1;
              part = int(lock.held.site);
              pinned = q.d.leg_pin;
              frame(at, p.a, ar.ball.position, q.a.id, true);
              frame(at, q.a, ar.ball.position, q.a.id, true);
              break;
            }
          }
          low.row(size, axis, r, gap, at, part, pinned);
          row(speed, k.dive_share * std::sqrt(2 * k.gravity * k.leap),
              pinned && part == int(Site::Shin));
        });
}
