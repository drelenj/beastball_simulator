#pragma once
// M1 supplementary closed-form controls. Perfect form is the centre
// of the motor distribution. M2 tests the residual even at rating one.
namespace labs6 {
inline void optima(Match &m, const League &l, const Path &out) {
  CSV samples(out / "forms.csv", "case,actual,oracle");
  auto verify = [&](Id label, double actual, double expected) {
    samples.row(label, actual, expected);
    if (std::abs(actual - expected) > 1e-8 || !std::isfinite(actual))
      throw std::runtime_error("M1 " + label + " got " +
                               std::to_string(actual) + " expected " +
                               std::to_string(expected));
  };
  Scene s(m, l);
  const auto &a = s.a;
  const auto &law = l.law;
  Limits k(a.ratings, l.p);
  Cycle c(17);
  // From rest, the maximum vertical displacement equals v0^2/(2g).
  Body jump = a.body;
  Command cmd{};
  cmd.jump = true;
  move(jump, k, cmd);
  verify("jump_apex",
         jump.position[2] + square(jump.velocity[2]) / (2 * k.gravity), k.leap);
  // A horizontal dive at maximum reach expends the complete launch budget.
  Motor diver;
  diver.action.dive = true;
  diver.launch = 0;
  diver.aim = add(a.body.position, {l.pitch.length, 0, 0});
  contact::Player p{a};
  diver.execute(p, 0, l, k);
  verify("dive_speed", p.a.body.velocity[0],
         k.dive_share * std::sqrt(2 * k.leap * k.gravity));

  // The unique maximum projection on a line is the fully extended
  // arm along the requested ray. Include a lower target for the strip.
  for (auto family : {Family::Block, Family::Shed, Family::Finish}) {
    for (bool low : {false, true}) {
      contact::Player striker{a};
      Motor u;
      u.action.family = family;
      u.engage = 0;
      auto &b = striker.a.body;
      b.torso.angle = 0;
      Vec base = b.parts[size_t(Part::RArm)].from;
      double length = b.standing_reach - base[2];
      double z = low ? -length / 2 : 0;
      Vec end = add(base, {std::sqrt(length * length - z * z), 0, z});
      u.action.target = add(b.position, end);
      u.action.height = u.action.target[2];
      // Full extension is an endpoint. Test every actuator step on
      // the way from rest, allowing at most a diameter of travel.
      auto ticks = std::ceil(2 * length / (l.c.palm_speed * l.law.dt));
      for (int t = 0; t <= ticks; ++t) {
        u.execute(striker, t * ms, l, k);
        check(norm(b.parts[size_t(Part::RHand)].velocity) <=
                  l.c.palm_speed + 1e-8, "M1 strike slew");
      }
      verify(family == Family::Block  ? "block"
             : family == Family::Shed ? "shed"
             : low                    ? "strip"
                                      : "wrap",
             norm(sub(b.parts[size_t(Part::RHand)].to, end)), 0);
    }
  }
  // At zero transverse error a full throw puts all available speed
  // along the requested direction. A centred swat maximises recoil.
  Throwing t{l.p};
  auto h = a;
  h.body.pose = Pose::Loaded;
  double maximum = l.p["throw_max"] * skill(a.ratings, Rating::ThrowPower);
  auto launch = t.launch(h, {Style::Over, maximum, 0, 0});
  verify("throw_max", launch.world[0], maximum);
  verify("shot_ray", norm(sub(launch.world, {maximum, 0, 0})), 0);
  Touch hit{};
  hit.id = a.id;
  hit.team = a.team;
  hit.action = Action::Swat;
  hit.normal = {-1, 0, 0};
  hit.ball.v = launch.world;
  auto &material = l.flight.material;
  auto swat = resolve(std::span(&hit, 1), material, l.p, c);
  double hand = l.p["hand_mass"];
  verify("swat_tip", swat.ball.v[0],
         maximum * (material.mass - hand * l.p["swat"]) /
             (material.mass + hand));

  // Compare maximum available drive at balanced rest with the lesser
  // of traction and rated effort. Voluntary descent requires a hold.
  contact::Player runner{a};
  runner.d.base = a.body.position;
  runner.a.body.pose = Pose::Exposed;
  verify("escape_drive", contact::drive(law, runner),
         a.body.mass *
             std::min(law.run * law.g,
                      law.drive * skill(a.ratings, Rating::Strength)));
  runner.intent.controlled = true;
  contact::advance_balance(law, runner, 0);
  verify("unsupported_no_hold", runner.d.fall_speed, 0);
  runner.d.held = true;
  contact::advance_balance(law, runner, ms);
  verify("descent", runner.d.fall_speed, law.g * law.dt);
  for (auto move :
       {Move::Juke, Move::Spin, Move::Hurdle, Move::Truck, Move::StiffArm}) {
    contact::Player q{a};
    q.a.body.pose = Pose::Exposed;
    q.a.body.velocity = {k.top, 0, 0};
    check(contact::begin_move(law, q, move), "M1 move");
    double share = move == Move::Spin   ? law.spin_base + law.spin
                   : move == Move::Juke ? law.juke_base + law.juke
                                        : 1;
    verify("evasion_" + std::to_string(int(move)), q.a.body.velocity[0],
           k.top * share);
  }
  contact::Player archer{a};
  Motor bow;
  Menu draw;
  draw.choice.family = Family::Draw;
  draw.choice.partner = "B:lab";
  draw.actions.push_back(draw.choice);
  bow.accept(draw, archer, 0, l, c);
  auto fastest = [&](const char *key) {
    return std::llround(second * l.c.time_scale * l.p[key] *
                        (1 + l.p["bow_scale"] * (l.c.centre - 1)));
  };
  verify("draw", bow.bow.ready, fastest("bow_draw_s"));
  verify("aim", bow.bow.aimed, bow.bow.ready + fastest("bow_aim_s"));
  auto game = m;
  game.roster = {a, athlete(m, "B")};
  game.roster.back().body.position = add(a.body.position, {1, 0, 0});
  game.ball.position = a.body.position;
  prism::Core core(game, 19);
  core.ref.whistle("A", a.id, "B:lab", true);
  auto now = core.ref.state.now;
  check(core.signal(game, {a.id, "mesh", prism::Meaning::Handoff}),
        "M1 signal");
  for (int i = 0; i < l.c.say_ms + 2; ++i)
    core.step(game);
  auto &board = core.minds.at("B:lab").board;
  check(!board.heard.empty(), "M1 hearing");
  verify("signal", board.heard.front().arrival - now, l.c.say_ms * ms);
}
} // namespace labs6
