#include "lab.hpp"
namespace cx::contact::tests {
void heads(Match m, const Path &out) {
  Law l(m);
  CSV rows(out / "head.csv", "case,phase_ms,striking,recipient,flagrant");
  for (Id kind :
       {"still", "moving", "duck", "lunge", "edge", "outside", "between_ticks"})
    for (int phase : {0, 1})
      for (int target : {0, 1})
        for (auto site : {Site::Upper, Site::Forearm}) {
          HeadHistory a(l), b(l), sa(l, true), sb(l, true);
          WorldPose wa{}, wb{};
          LocalPose ka{}, kb{};
          ka.generation = kb.generation = 1;
          Body ba{}, bb{};
          for (auto *pose : {&wa, &wb})
            for (auto &part : pose->parts)
              part.radius = .125;
          check(a.targets.size() == 64, "victim sample count");
          Rig ra{}, rb{};
          // Cross a full buffer rollover and both possible interpolation
          // phases.
          int end = 302 + phase;
          for (int t = 0; t <= end; t++) {
            double remain = (end - t) * .001;
            double x = .249 + remain * 4, y = 0, z = 0, vy = 0;
            double late = std::min(1., remain / .08);
            if (kind == "moving") {
              y = -remain * 3;
              vy = 3;
            }
            if (kind == "duck")
              z = late * .4;
            if (kind == "lunge")
              y = late * .4;
            if (kind == "edge" || kind == "outside" ||
                kind == "between_ticks") {
              // Victim abruptly lunges at the end. The earlier graze is
              // exactly at the left endpoint, just outside, or between samples.
              double d = t - (end - 126);
              x = .25 + std::max(0., d) * .002 +
                  (kind == "outside" ? .001 : 0.);
              if (kind == "between_ticks")
                x = .249999 + std::abs(d - 1.5) * .002;
              if (kind == "between_ticks" && d >= 0 && d <= 4)
                x = .25;
              y = (late - 1) * x;
            }
            Vec p{0, y, z}, q{-x, 0, 0};
            if (kind == "edge" || kind == "outside" || kind == "between_ticks")
              q = {0, -x, 0};
            if (kind == "between_ticks" && t - (end - 126) <= 4)
              q[0] = (t - (end - 126) - 1.5) * .01;
            ra[4] = {q, q, {}, .125, 1, site};
            rb[target] = {p,    p, {0, vy, 0},
                          .125, 1, target ? Site::Neck : Site::Head};
            a.record(t * ms, ra);
            b.record(t * ms, rb);
            // Force re-entry into the recorded set just before contact,
            // including odd-phase interpolation across the inactive gap.
            wa.centre = q;
            wb.centre = p;
            bb.velocity = {0, vy, 0};
            sa.append(t * ms, ba, ka, wa, ra, t + 1 >= end);
            sb.append(t * ms, bb, kb, wb, rb, t + 1 >= end);
          }
          check(bool(meet(ra[4], rb[target])), "real contact");
          bool foul = a.initiated(4, b, target);
          check(foul == sa.initiated(4, sb, target),
                "compressed rewind disagrees with dense C11");
          check(foul ==
                    (kind != "duck" && kind != "lunge" && kind != "outside"),
                "rewind verdict");
          rows.row(kind, phase, int(site), target, foul);
        }
  // Two independently adjudicated strikes. No penalty is enforced here.
  auto s = match(m);
  Arena ar(s);
  std::vector<PairImpulse> solved;
  ar.diagnostic = &solved;
  for (int t = 0; t <= 130; t++) {
    for (int i = 0; i < 2; i++) {
      auto &b = ar.players[i].a.body;
      int sign = i ? 1 : -1;
      b.position = {sign * (.1 + (130 - t) * .005), 0, 0};
      b.velocity = {-5. * sign, 0, 0};
      ar.players[i].d.base = b.position;
      ar.players[i].d.step_target = b.position;
    }
    ar.step(t * ms);
  }
  // Independently count only the winning constraint in each direction.
  double applied = 0, attributed = 0;
  for (auto &q : solved)
    applied +=
        (int(q.contact.a.high()) + int(q.contact.b.high())) * q.impact.impulse;
  for (auto &e : ar.events)
    if (e.name == "head contact") {
      attributed += e.impulse;
      check(e.head_delta_v >= 0 && std::isfinite(e.head_delta_v),
            "head motion");
    }
  check(std::abs(attributed - applied) < 1e-8, "head point impulse accounting");
  int directions = 0;
  for (auto &e : ar.events)
    if (e.name == "head contact" && e.source == Site::Head &&
        e.destination == Site::Head) {
      check(e.verdict == Finding::Flagrant && e.section == "8.3a" &&
                e.force > 0 && e.team == e.actor.substr(0, 1) &&
                e.possession == "B" && e.target != e.actor,
            "clash witness");
      directions |= e.team == "A" ? 1 : 2;
      rows.row("clash_" + e.team, e.time / ms, 0, 0, 1);
    }
  check(directions == 3 && !ar.turnover && ar.possession == "B",
        "independent verdicts");
}
void cost(Match m, const Path &out) {
  m.roster.clear();
  for (int i = 0; i < 28; i++) {
    auto a = athlete(m, i % 2 ? "B" : "A");
    a.id = a.team + ":" + std::to_string(i);
    a.body.torso.angle = i % 2 ? std::numbers::pi : 0;
    reach(a.body, {.78, .02, 2.39});
    m.roster.push_back(a);
  }
  m.ball.holder = m.roster.front().id;
  m.situation.possession = "A";
  m.ball.position = {-1, 0, 1};
  Arena arena(m);
  Stage stats;
  arena.profile = &stats;
  int ticks = 30000;
  Stage::Cost total{};
  for (int t = 0; t < ticks; t++) {
    // Four ranks of seven in opposing pairs. Prescribe motion outside
    // timing so all 28 remain on their feet throughout the load test.
    for (int i = 0; i < 28; i++) {
      auto &p = arena.players[i];
      auto &b = p.a.body;
      double phase = t * .004 + i / 2;
      auto f = direction(phase, 0);
      int sign = i % 2 ? 1 : -1;
      b.position = {(i / 14) * 2.4 + sign * (.71 + .24 * f[1]),
                    (i / 2 % 7) * 1.05 + .1 * f[0], 0};
      b.velocity = {sign * .96 * f[0], -.4 * f[1], 0};
      p.d.base = p.d.step_target = b.position;
      p.intent.act = i % 2 ? Act::Swim : Act::Block;
    }
    auto start = Stage::Clock::now();
    arena.step(t * ms);
    total += Stage::Clock::now() - start;
  }
  check(stats.contacts > 0 && stats.rays > 0, "empty C10 workload");
  CSV rows(out / "cost.csv", "stage,us_per_tick");
  auto log = [&](Id name, Stage::Cost d) {
    double us = std::chrono::duration<double, std::micro>(d).count() / ticks;
    std::cout << "C10 " << name << " " << us << " us/tick\n";
    rows.row(name, us);
  };
  std::cout << "C10 " << ticks << " ticks " << stats.contacts << " contacts "
            << stats.rays << " head checks\n";
  log("pose", stats.pose);
  log("history", stats.history);
  log("broad", stats.detection);
  log("resolution", stats.resolution - stats.verdict);
  log("head", stats.verdict);
  log("balance", stats.balance);
  log("total", total);
}
} // namespace cx::contact::tests
