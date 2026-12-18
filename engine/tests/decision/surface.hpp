// Fixture extensions, compiled in probes.cpp after Scene.
#include "cx/solid.hpp"
namespace labs6 {
void surface_lab(Match m, const League &l, const Path &out) {
  using namespace contact::tests;
  using Site = contact::Site;
  CSV contacts(
      out / "B1.csv",
      "role,dive,part,relative_in,relative_out,impulse,momentum_error");
  CSV calibration(out / "body_calibration.csv", "offset,sd,n,p,observed,se,z");
  auto a = athlete(m, "B", 200);
  a.role = "field";
  {
    auto b = a.body;
    b.diving = true;
    b.velocity[2] = 1.617024;
    move(b, Limits(a.ratings, l.p), {});
    check(b.dive_tilt >= 0 &&
              std::isfinite(centre(at(anatomy(b, l.law), Site::Upper))[2]),
          "upward impulse during dive");
  }
  a.body.position = {55, 50, 0};
  m.ball.holder.clear();
  m.situation.possession = "A";
  for (bool keeper : {false, true})
    for (bool diving : {false, true})
      for (auto site : {Site::Upper, Site::Thigh}) {
        auto k = a;
        if (keeper) {
          k.role = "Keeper";
          k.body.height = k.body.arm_span = 3.048;
          k.body.standing_reach = 3.81;
          build_body(k.body, l.p);
        }
        if (diving) {
          k.body.diving = true;
          k.body.dive_axis = {1, 0, 0};
          k.body.dive_tilt = 1;
          k.body.position[2] = 1;
          k.body.velocity = {1, 2, 0};
        }
        m.roster = {k};
        contact::Arena ar(m);
        ar.prepare(0);
        contact::Solid solid(l.p);
        auto &player = ar.players[0];
        auto &s = at(player.rig, site);
        Vec goal = centre(s);
        auto &b = ar.ball;
        auto r = s.radius + b.material.diameter / 2;
        Vec prev = add(goal, {0, r + .02, 0});
        b.velocity = {0, -50, 0};
        b.position = add(prev, scale(b.velocity, l.law.dt));
        auto omega = b.spin;
        auto shot = b.velocity;
        auto u = player.a.body.velocity;
        auto q = solid.resolve(ar, prev, Window{});
        check(q && q->site == site, "B1 named capsule");
        auto err =
            norm(add(scale(sub(b.velocity, shot), b.material.mass),
                     scale(sub(player.a.body.velocity, u), k.body.mass)));
        check(err < 1e-9, "B1 momentum");
        Credit own{"A", "A:shoot", {50, 50, 2}, 0};
        q->credit(own, ar, ms);
        check(own.actor == "A:shoot" && own.time == 0, "B1 own goal credit");
        Credit tip{"B", "B:shoot", {50, 50, 2}, 0};
        q->credit(tip, ar, ms);
        check(tip.actor == k.id && tip.point == q->centre && tip.time == ms,
              "B1 reprice offensive tip");
        auto j = dot(q->impulse, q->normal);
        auto drag = norm(sub(q->impulse, scale(q->normal, j)));
        check(drag <= j * solid.mu + 1e-9, "B1 friction");
        check(std::abs(norm(sub(b.spin, omega)) * ar.flight.inertia_ratio *
                           b.material.mass * b.material.diameter / 2 -
                       drag) < 1e-9,
              "B1 friction changes spin");
        auto relative = dot(sub(shot, s.velocity), q->normal);
        auto after = dot(sub(b.velocity, s.velocity), q->normal) +
                     dot(q->impulse, q->normal) /
                         contact::effective(l.law, player, s, q->normal);
        check(relative < 0 &&
                  std::abs(after + l.p["ball_body_e"] * relative) < 1e-9,
              "B1 restitution");
        contacts.row(k.role, diving, int(site), relative, after,
                     norm(q->impulse), err);
      }
  m.roster = {a};
  contact::Arena ar(m);
  ar.prepare(0);
  auto &b = ar.ball;
  auto &p = ar.players.front();
  contact::Solid solid(l.p);
  auto &arm = at(p.rig, Site::Forearm);
  auto point = centre(arm);
  auto r = arm.radius + b.material.diameter / 2;
  auto start = add(point, {r + .01, 0, 0});
  auto aim = [&] {
    b.position = add(start, {-.04, 0, 0});
    b.velocity = {-40, 0, 0};
  };
  solid.release(a.id, false);
  aim();
  check(!solid.resolve(ar, start, Window{}), "B1 releasing hand");
  aim();
  solid.resolve(ar, {60, 50, 2}, Window{});
  check(solid.source.empty(), "B1 clears live reach");
  aim();
  check(solid.resolve(ar, start, Window{}).has_value(), "B1 returning ball");
  Window w;
  Cycle draws(6);
  air::Touch capture{a.id,      a.team,
                     0,         Action::Catch,
                     Hold::One, {b.position, b.velocity},
                     {1, 0, 0}, {},
                     1,         1,
                     0};
  check(!w.sample(0, {&capture, 1}, b.material, l.p, draws) && w.pending(),
        "pending capture");
  aim();
  check(!solid.resolve(ar, start, w), "catch beats solid");
  std::optional<Outcome> secured;
  for (int i = 1; !secured && i <= 11; i++)
    secured = w.sample(i * ms, {}, b.material, l.p, draws);
  check(secured && secured->holder == a.id, "secure before rebound");
  capture.chance = 0;
  auto failed = air::resolve({&capture, 1}, b.material, l.p, draws);
  check(failed.holder.empty() && failed.ball.v != capture.ball.v,
        "failed catch deflects");
  aim();
  check(!solid.resolve(ar, start, Window{}, true),
        "no duplicate impulse on failure tick");
  Credit credit{"A", "A:1", {50, 50, 2}, 0};
  credit.touch(capture);
  check(credit.score(m, second, 1).state.at("points") == 4, "defensive touch");
  capture.team = "A";
  capture.id = "A:2";
  capture.ball.p = {96, 50, 2};
  credit.touch(capture);
  check(credit.actor == "A:2" &&
            credit.score(m, second, 1).state.at("points") == 2,
        "tip band");
  // Imposed horizontal pass through a stationary upper torso, hands down.
  // Integrate the same transverse uncertainty as the lane price, then test
  // independent stepped passes with sampled offsets against the actual rig.
  auto chest = at(p.rig, Site::Upper);
  auto origin = centre(chest);
  Random stream("CX-6C/body/conditional");
  double variance = 0, predicted = 0, actual = 0;
  for (double dx : {0., .1, .2, .3, .4, .5})
    for (double sd : {.08, .2}) {
      double prob =
          silhouette(l, dx, origin[2], a.body.height, a.body.standing_reach,
                     chest.radius + b.material.diameter / 2, sd, 0);
      int hits = 0, n = 2048;
      for (int i = 0; i < n; i++) {
        auto s = add(origin, {-.35, stream.gauss(dx, sd), 0});
        p.a.body.velocity = {};
        b.spin = {};
        for (int j = 0; j < 18; j++) {
          b.velocity = {40, 0, 0};
          b.position = add(s, scale(b.velocity, l.law.dt));
          if (solid.resolve(ar, s, Window{})) {
            hits++;
            break;
          }
          s = b.position;
        }
      }
      double se = std::sqrt(prob * (1 - prob) / n);
      calibration.row(dx, sd, n, prob, double(hits) / n, se,
                      (double(hits) / n - prob) / se);
      variance += n * prob * (1 - prob);
      predicted += n * prob;
      actual += hits;
    }
  calibration.out.flush();
  check(std::abs(actual - predicted) <= 2 * std::sqrt(variance),
        "D3 body blocks");
}
void crossing_lab(Match &m, const League &l, const Path &out) {
  CSV data(out / "A1.csv", "mirror,ally,observed,intent,minimum_m,collision");
  for (int side : {-1, 1})
    for (bool ally : {false, true})
      for (bool seen : {false, true})
        for (bool intends : {false, true}) {
          Scene s(m, l);
          s.f.control = false;
          auto &b = s.a.body;
          b.velocity = {4, 0, 0};
          b.pose = Pose::Empty;
          auto other = s.a;
          other.id = ally ? "A:1" : "B:1";
          other.team = ally ? "A" : "B";
          auto &k = other.body;
          k.position = {42, 50. - side * 2, 0};
          k.velocity = {0, side * 4., 0};
          k.travel.angle = k.torso.angle = side * std::numbers::pi / 2;
          if (seen)
            s.track(other.id, k.position, k.velocity);
          auto &tracks = s.mem.tracks;
          s.pick();
          Command cmd{};
          cmd.drive = 0;
          Option o;
          o.family = intends ? Family::Block : Family::Run;
          o.partner = other.id;
          bool touched = false;
          double gap = 100;
          Limits lim(s.a.ratings, l.p);
          for (int t = 0; t < 800 && !touched; t++) {
            if (seen)
              tracks[other.id].position = k.position;
            auto u = steer(s.read(), l, o, cmd);
            auto hidden = other;
            auto saved = other;
            hidden.body.position = {1, 9, 3};
            hidden.ratings.set(Rating::Speed, 0);
            other = hidden;
            auto alt = steer(s.read(), l, o, cmd);
            other = saved;
            check(u.drive == alt.drive && u.direction == alt.direction,
                  "A1 hidden");
            move(b, lim, u);
            k.position = add(k.position, scale(k.velocity, l.law.dt));
            gap = std::min(gap, distance(k.position, b.position));
            auto mine = contact::anatomy(b, l.law),
                 theirs = contact::anatomy(k, l.law);
            for (auto &x : mine)
              for (auto &y : theirs)
                touched |= contact::meet(x, y).has_value();
          }
          data.row(side, ally, seen, intends, gap, touched);
          check(touched == (!seen || intends), "A1 crossing");
        }
}
} // namespace labs6
