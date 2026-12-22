// Search a common-random-number response curve. Hold the command rail and
// the 2.50 s test fixed, vary only the shed coefficient.
void Suite::solve(int interval) {
  using namespace ct::tests;
  check(interval > 0, "missing measured tempo");
  CSV curve(out / "solve.csv", "interval_ms,k_push,k_shed,n,retained");
  auto a = bodies[1], b = a;
  b.team = "B";
  b.id = "B:01";
  b.body.position[0] += a.body.height * .32;
  auto law = l.law;
  auto point = centre(at(ct::anatomy(b.body, law), Site::Upper));
  point[0] -= .05 * a.body.height;
  reach(a.body, point);
  Player p{a}, q{b};
  p.d.base = a.body.position;
  q.d.base = b.body.position;
  p.d.braced = q.d.braced = true;
  p.refresh(law);
  q.refresh(law);
  auto t = ct::meet(at(p.rig, Site::Forearm), at(q.rig, Site::Upper));
  check(t.has_value(), "setup");
  auto period = interval * ms;
  auto evaluate = [&](double shed) {
    law.shed = shed;
    int held = 0;
    Cycle rng(390);
    for (int i = 0; i < 1024; i++) {
      p.hand = {};
      q.hand = {};
      ct::Block block;
      p.hand.command(law, rng, a, Act::Block, -period, 0);
      bool success = false;
      for (int tick = 0; tick <= 2501; tick++) {
        auto now = tick * ms;
        if (tick % interval == 0)
          q.hand.command(law, rng, b, Act::Rip, now, now);
        p.hand.advance(now);
        q.hand.advance(now);
        if (p.hand.multiplier(Act::Block) != 0)
          success = block.update(law, now, p, q, &*t, Act::Rip);
      }
      held += success;
    }
    curve.row(interval, law.push, shed, 1024, held);
    return held;
  };
  if (std::abs(evaluate(law.shed) - 512) <= 51)
    return;
  double hi = law.push, lo = 0;
  check(evaluate(hi) < 512, "root bracket");
  for (int i = 0; i < 12; i++) {
    auto k = (lo + hi) / 2;
    if (evaluate(k) > 512)
      lo = k;
    else
      hi = k;
  }
  evaluate(std::round(hi * 100) / 100);
}
