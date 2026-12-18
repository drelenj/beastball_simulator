#include "lab.hpp"
namespace cx::contact::tests {
void collisions(Match m, const Path &out) {
  Law l(m);
  CSV rows(out / "collision.csv",
           "ma,mb,approach,chase,angle,brace,air,impulse,ground_Ns,dp,delta_"
           "energy,restitution");
  for (double ma : {100., 200., 350.})
    for (double mb : {100., 200., 350.})
      for (double u : {2., 10., 20.})
        for (double v : {-5., 0., 1.})
          for (double angle : {0., 30., 60.})
            for (bool brace : {false, true})
              for (bool airborne : {false, true}) {
                Player a{athlete(m, "A", ma)}, b{athlete(m, "B", mb)};
                auto n = direction(angle * deg, 0);
                b.a.body.position = scale(n, .2);
                b.d.braced = brace;
                if (airborne)
                  b.a.body.jump = Jump::Airborne;
                a.a.body.velocity = {u, 0, 0};
                b.a.body.velocity = {v, 0, 0};
                a.refresh(l);
                b.refresh(l);
                auto t = meet(at(a.rig, Site::Upper), at(b.rig, Site::Upper));
                check(t.has_value(), "upper touch");
                auto q = impact(l, a, b, *t);
                double va = dot(t->normal, a.a.body.velocity),
                       vb = dot(t->normal, b.a.body.velocity);
                double post_a = va - (q.impulse - q.reaction_a) / q.mass_a,
                       post_b = vb + (q.impulse - q.reaction_b) / q.mass_b;
                double error =
                    norm(sub(add(scale(q.dv_a, ma), scale(q.dv_b, mb)),
                             scale(t->normal, q.reaction_a - q.reaction_b)));
                double diff = (q.mass_a * (post_a * post_a - va * va) +
                               q.mass_b * (post_b * post_b - vb * vb)) /
                              2;
                double e = (post_b - post_a) / (va - vb);
                near(error, 0);
                near(e, .2);
                check(diff <= 1e-9 && q.impulse > 0 &&
                          q.reaction_b <= b.traction(l) * l.dt + 1e-9,
                      "energy or traction");
                if (airborne || !brace)
                  near(q.reaction_b, 0);
                if (angle == 0 && !brace)
                  near(q.impulse, 1.2 * (u - v) / (1 / ma + 1 / mb));
                rows.row(ma, mb, u, v, angle, brace, airborne, q.impulse,
                         q.reaction_b, error, diff, e);
              }
}
void balance(Match m, const Path &out) {
  Law l(m);
  CSV rows(out / "balance.csv", "mass,balance,run_mps,load_Ns,reachable_m,"
                                "distance_m,falls,critical_error");
  CSV gait(out / "gait.csv",
           "rating,start_mps,command,peak_error,peak_mps,end_mps,falls");
  CSV loads(out / "push.csv",
            "mass,balance,run_mps,push_N,duration_ms,peak_error,falls");
  for (double speed : {0., 5., 10., 15., m.standards["top"]}) {
    for (int j = 0; j <= 35; ++j) {
      int prev[7] = {1, 1, 1, 1, 1, 1, 1};
      for (double mass : {100., 200., 300.}) {
        int prior = 1;
        size_t col = 0;
        for (double r : ratings) {
          Player p{athlete(m, "A", mass)};
          p.a.ratings.set(Rating::Balance, r);
          p.a.ratings.set(Rating::Speed, 1.);
          p.a.body.velocity = {speed, 0, 0};
          replan(p);
          // External impulse after the motor command, including overload
          // at rated top. Check both longitudinal and lateral responses.
          for (size_t axis : {0, 1}) {
            auto test = p;
            test.a.body.velocity[axis] += 60 * j / mass;
            auto c = capture(l, test);
            near(c.reach, m.standards["hip"] * 2.5 * (.6 + .4 * r));
            near(c.distance,
                 (60 * j / mass) / std::sqrt(l.g / test.a.body.com_height));
            advance_balance(l, test, 0);
            check(test.d.falling == (60 * j / mass > c.reach * c.omega) &&
                      int(test.d.falling) <= prior &&
                      int(test.d.falling) <= prev[col],
                  "fall threshold");
            if (axis == 1) {
              rows.row(mass, r, speed, 60 * j, c.reach, c.distance,
                       test.d.falling, c.reach * c.omega);
              prev[col++] = prior = test.d.falling;
            }
          }
        }
      }
    }
    for (double r : ratings)
      for (double kg : {100., 200., 300.}) {
        Player p{athlete(m, "A", kg)};
        p.a.ratings.set(Rating::Balance, r);
        p.a.ratings.set(Rating::Speed, 1.);
        p.a.body.velocity = {speed, 0, 0};
        replan(p);
        Limits k(p.a.ratings, m.standards);
        double threshold = capture(l, p).reach * capture(l, p).omega;
        for (double force : {0., 2000., 4000., 6000., 8000., 10000.}) {
          auto t = p;
          double peak = 0;
          int elapsed = 0;
          Command coast;
          coast.drive = 0;
          while (elapsed < 500 && !t.d.falling) {
            t.d.spent = 0;
            locomote(l, t, k, coast);
            t.a.body.velocity[1] += force * l.dt / kg;
            double error = norm(sub(t.a.body.velocity, t.d.reference));
            peak = std::max(peak, error);
            advance_balance(l, t, elapsed * ms);
            check(t.d.falling == (error > threshold), "sustained push");
            ++elapsed;
          }
          loads.row(kg, r, speed, force, elapsed, peak, t.d.falling);
        }
      }
  }
  for (double r : ratings) {
    Player p{athlete(m, "A", 200, r)};
    Limits k(p.a.ratings, m.standards);
    for (int band = 0; band <= 10; ++band)
      for (Id kind : {"sprint", "cut_left", "cut_right", "stop"}) {
        auto t = p;
        double start = k.top * band / 10;
        t.a.body.velocity = {start, 0, 0};
        replan(t);
        Command cmd;
        if (kind == "stop")
          cmd.drive = -1;
        if (kind.starts_with("cut"))
          cmd.direction = cmd.torso =
              (kind == "cut_left" ? 1 : -1) * std::numbers::pi / 2;
        double peak = 0, high = start;
        for (Tick now = 0; now < 3 * second; now += ms) {
          t.d.spent = 0;
          locomote(l, t, k, cmd);
          auto error = norm(sub(t.a.body.velocity, t.d.reference));
          peak = std::max(peak, error);
          high = std::max(high, norm(t.a.body.velocity));
          advance_balance(l, t, now);
          near(capture(l, t).distance, 0);
          check(!t.d.falling && error < 1e-9, "unopposed gait");
        }
        if (kind == "stop")
          near(norm(t.a.body.velocity), 0);
        if (kind.starts_with("cut"))
          near(t.a.body.travel.angle, cmd.direction);
        gait.row(r, start, kind, peak, high, norm(t.a.body.velocity),
                 t.d.falling);
      }
  }
  Player t{athlete(m, "A")};
  Limits k(t.a.ratings, m.standards);
  Command coast;
  coast.drive = 0;
  t.a.body.velocity = {5, 0, 0};
  replan(t);
  t.a.body.velocity[1] += 2;
  t.d.spent = t.traction(l);
  locomote(l, t, k, coast);
  near(t.a.body.velocity[1], 2);
  near(t.d.reference[1], 0);
  t.d.spent = 0;
  locomote(l, t, k, coast);
  check(t.a.body.velocity[1] < 2 && t.d.reference[1] == 0,
        "recovery without rebasing");
  replan(t);
  check(t.d.reference == t.a.body.velocity, "explicit replan");
  Player p{athlete(m, "A")};
  p.d.frozen = true;
  p.a.body.velocity = {1, 0, 0};
  advance_balance(l, p, 0);
  check(p.d.falling, "frozen topple");
  for (int i = 0; i <= 1000; i++) {
    auto &b = p.a.body;
    b.dive_tilt = i / 1000.;
    b.dive_axis = direction(i * .1, 0);
    p.refresh(l);
    check(landing_site(l, b) == ground(p), "vertical support vs full pose");
  }
  Player mover{athlete(m, "A", 200, 1)};
  k = Limits(mover.a.ratings, m.standards);
  locomote(l, mover, k, {});
  near(norm(mover.a.body.velocity), l.g * l.dt);
  near(push(l, mover, Act::Block).applied, 0);
}
void holds(Match m, const Path &out) {
  Law l(m);
  CSV rows(out / "grip.csv", "site,hands,strength,tackling,quality,capacity");
  Player a{athlete(m, "A")}, b{athlete(m, "B")};
  a.refresh(l);
  b.refresh(l);
  for (auto site : {Site::Upper, Site::Lower, Site::Thigh, Site::Shin,
                    Site::Arm, Site::Forearm})
    for (bool two : {false, true})
      for (bool fabric : {false, true})
        for (double s : ratings)
          for (double tech : ratings) {
            a.a.ratings.set(Rating::Strength, s);
            a.a.ratings.set(Rating::Tackling, tech);
            double q = quality(l, site, two, fabric), f = grip(l, a, q, two);
            double expected = fabric ? .4
                              : site == Site::Upper || site == Site::Lower
                                  ? (two ? 1 : .8)
                              : site == Site::Arm || site == Site::Forearm ? .6
                                                                           : .8;
            near(f,
                 40 * 200 * s * (two ? 1 : .5) * expected * (.6 + .4 * tech));
            Hold h{at(b.rig, site), q, f, two, true};
            check(h.load(l, f, ms) && h.load(l, f + 1, 59 * ms) &&
                      h.load(l, f, ms) && h.load(l, f + 1, 59 * ms) &&
                      !h.load(l, f + 1, ms),
                  "contiguous overload");
            rows.row(int(site), two ? 2 : 1, s, tech, q, f);
          }
  CSV escapes(
      out / "escape.csv",
      "strength,balance,force,holder_strength,tackling,hands,capacity,escaped");
  int escaped = 0, retained = 0;
  double prev[7] = {};
  for (double s : ratings) {
    double last = 0;
    size_t i = 0;
    for (double r : ratings) {
      b.a.ratings.set(Rating::Strength, s);
      b.a.ratings.set(Rating::Balance, r);
      b.a.body.velocity = {1, 0, 0};
      auto f = drive(l, b);
      check(f >= prev[i] && f >= last, "escape order");
      prev[i++] = last = f;
      for (bool both : {false, true}) {
        double q = both ? l.wrap : l.torso;
        double prior[7] = {};
        for (double holder : ratings) {
          a.a.ratings.set(Rating::Strength, holder);
          double prev_capacity = 0;
          size_t col = 0;
          for (double technique : ratings) {
            a.a.ratings.set(Rating::Tackling, technique);
            Hold h{at(b.rig, Site::Lower), q, grip(l, a, q, both), both, true};
            check(h.limit >= prev_capacity && h.limit >= prior[col],
                  "hold order");
            prior[col++] = prev_capacity = h.limit;
            for (int j = 0; j < 59; j++)
              check(h.load(l, f, ms), "early tear");
            check(h.load(l, f, ms) == (f <= h.limit), "escape");
            if (h.active)
              ++retained;
            else
              ++escaped;
            escapes.row(s, r, f, holder, technique, both ? 2 : 1, h.limit,
                        !h.active);
          }
        }
      }
    }
  }
  check(escaped && retained, "escape sweep coverage");
}
void pins(Match m, const Path &out) {
  Law l(m);
  Throwing t{m.standards};
  Cycle rng(2);
  CSV rows(out / "pins.csv", "part,hands,left_pin,right_pin,leg_pin,starts,"
                             "committed_release,velocity");
  for (auto site :
       {Site::Upper, Site::Arm, Site::Forearm, Site::Thigh, Site::Shin})
    for (bool two : {true, false}) {
      Player c{athlete(m, "B")};
      c.refresh(l);
      auto &b = c.a.body;
      Request q{Style::Over, 20, 0, 0};
      auto winding = Windup::begin(c.a, q, 0, t);
      auto releasing = Windup::begin(c.a, q, 0, t);
      check(!releasing.finish(c.a, releasing.loaded, t, rng) &&
                releasing.releasing,
            "release start");
      Hold h{at(c.rig, site), 1, 1, two, true};
      h.pin(c);
      bool denied = false;
      try {
        Windup::begin(c.a, q, 0, t);
      } catch (const std::invalid_argument &) {
        denied = true;
      }
      check(denied == b.right_pinned &&
                b.left_pinned == (site == Site::Upper && two),
            "pin legality");
      auto other = c.a;
      check(winding.finish(other, winding.release, t, rng).has_value() ==
                !denied,
            "pin before release");
      check(releasing.finish(c.a, releasing.release, t, rng).has_value(),
            "late pin");
      Limits k(c.a.ratings, m.standards);
      b.velocity = {k.top, 0, 0};
      replan(c);
      Command cmd;
      cmd.jump = true;
      locomote(l, c, k, cmd);
      if (c.d.leg_pin) {
        near(norm(b.velocity), .3 * k.top);
        check(!c.air(), "pinned jump");
      }
      rows.row(int(site), two ? 2 : 1, b.left_pinned, b.right_pinned,
               c.d.leg_pin, !denied, 1, norm(b.velocity));
    }
}
} // namespace cx::contact::tests
int main(int argc, char **argv) try {
  using namespace cx::contact::tests;
  check(argc >= 3, "usage: cx_contact RULES OUT [--cost]");
  auto m = cx::load_match(argv[1]);
  Path out(argv[2]);
  std::filesystem::create_directories(out);
  if (argc == 4) {
    cost(m, out);
    return 0;
  }
  collisions(m, out);
  balance(m, out);
  holds(m, out);
  pins(m, out);
  interactions(m, out);
  heads(m, out);
  std::cout << "C1-C9 and C11 passed\n";
} catch (const std::exception &e) {
  std::cerr << e.what() << "\n";
  return 1;
}
