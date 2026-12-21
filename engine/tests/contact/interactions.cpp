#include "lab.hpp"
namespace cx::contact::tests {
namespace {
// A is reaching from behind B. Flex the trunk and legs for the low
// tackle. Physical intersections determine the held site and hand count.
Match setup(Match m, double ma = 240, double mb = 180, bool low = false,
            bool both = true) {
  m = match(m, ma, mb);
  auto &b = m.roster[0].body;
  b.position = {-.82, 0, 0};
  if (low) {
    // Hinge forward at the hip, with both legs trailing. Rotate the
    // upper chain together, leaving its lengths and attachments intact.
    auto &torso = b.parts[size_t(Part::Torso)];
    double hip = torso.from[2], shoulder = torso.to[2], height = .46;
    b.position[0] -= shoulder - hip;
    for (auto part : {Part::Torso, Part::Head, Part::RArm, Part::LArm,
                      Part::RHand, Part::LHand}) {
      auto &s = b.parts[size_t(part)];
      for (auto v : {&s.from, &s.to})
        *v = {(*v)[2] - hip, (*v)[1], height};
    }
    for (bool side : {true, false}) {
      auto &leg = b.parts[size_t(side ? Part::RLeg : Part::LLeg)];
      auto &foot = b.parts[size_t(side ? Part::RFoot : Part::LFoot)];
      leg.from[2] = height;
      double trail = std::sqrt(hip * hip - height * height);
      leg.to[0] = foot.from[0] = -trail;
      foot.to[0] -= trail;
    }
  }
  auto goal = centre(
      at(anatomy(m.roster[1].body, Law(m)), low ? Site::Shin : Site::Upper));
  for (bool left : {true, false}) {
    if (!both && left)
      continue;
    auto to = goal;
    to[1] = low ? goal[1] : left ? -.06 : .06;
    to[0] = -.12;
    reach(b, to, left);
  }
  m.ball.position = {.35, .22, 1.45};
  return m;
}
void tackles(Match m, const Path &out) {
  CSV rows(out / "tackle.csv",
           "case,holder_kg,carrier_kg,rating,initial_carrier_mps,attempts,"
           "ground_ms,spot_x,turnover");
  // With the same initial pace and no contact, the carrier can
  // complete this interval without falling.
  for (double speed : {0., 3., 5.}) {
    auto trial = match(m);
    Player solo{trial.roster[1]};
    Law l(trial);
    solo.a.body.velocity[0] = speed;
    for (Tick t = 0; t < second; t += ms) {
      solo.a.body.position[0] += speed * l.dt;
      advance_balance(l, solo, t);
      check(!solo.d.falling, "unopposed carrier");
    }
  }
  for (Id kind :
       {"ankle", "drag", "drag_slow", "hit", "high", "contain_drive"}) {
    int grounded = 0;
    for (double speed : {0., 3., 5.})
      for (double mass : {180., 260.})
        for (double rating : {.5, .8, 1.}) {
          auto scene = setup(m, mass, 180, kind == "ankle");
          auto &d = scene.roster[0];
          if (speed && (kind.starts_with("drag") || kind == "hit"))
            continue;
          d.body.velocity[0] = scene.roster[1].body.velocity[0] = speed;
          d.ratings.set(Rating::Strength, rating);
          d.ratings.set(Rating::Tackling, rating);
          if (kind == "hit")
            d.body.velocity = {18, 0, 0};
          if (kind == "drag_slow")
            d.body.velocity = {-8, 0, 0};
          if (kind == "drag")
            d.body.velocity = {-Limits(d.ratings, m.standards).top, 0, 0};
          Arena ar(scene);
          auto &a = ar.players[0];
          auto &b = ar.players[1];
          a.intent = {kind == "hit"              ? Act::Hit
                      : kind.starts_with("drag") ? Act::Wrap
                      : kind == "contain_drive"  ? Act::Contain
                                                 : Act::Drive,
                      true};
          ar.tackles = 2;
          auto &l = ar.law;
          for (Tick t = 0; t < second && ar.live; t += ms) {
            if (kind == "contain_drive" && t >= 100 * ms)
              a.intent.act = Act::Drive;
            if (kind == "contain_drive" && t < 100 * ms)
              check(!b.d.falling, "contain");
            for (auto &p : ar.players)
              p.a.body.position =
                  add(p.a.body.position, scale(p.a.body.velocity, l.dt));
            ar.ball.position = add(b.a.body.position, {.35, .22, 1.45});
            ar.step(t);
            if (kind.starts_with("drag") && ar.pair(0, 1).hold.active) {
              check(norm(sub(a.a.body.position, b.a.body.position)) <=
                        ar.pair(0, 1).hold.span + 1e-9,
                    "closed grip separation");
            }
            if (!t && kind != "hit") {
              check(ar.pair(0, 1).hold.active, "initial wrap");
              if (kind == "ankle")
                check(b.d.leg_pin, "ankle wrap");
              else
                check(b.a.body.left_pinned && b.a.body.right_pinned,
                      "high wrap");
            }
          }
          int attempts = 0;
          Tick when = -1;
          double spot = 0;
          for (auto &e : ar.events) {
            if (e.name == "attempt")
              attempts++;
            if (e.name == "tackle") {
              check(e.spot == ar.ball.position &&
                        e.credit == std::vector<Id>{a.a.id} && ar.turnover &&
                        e.tackle_count == 3,
                    "credit and spot");
              when = e.time / ms;
              spot = e.spot[0];
              grounded++;
            }
          }
          check(attempts >= 1, "committed engagement");
          rows.row(kind, mass, 180, rating, speed, attempts, when, spot,
                   ar.turnover);
        }
    if (!grounded)
      std::cerr << "ungrounded " << kind << "\n";
    check(grounded > 0, "open tackle");
  }
  auto s = setup(m);
  s.roster[0].body.position[0] -= 5;
  Arena miss(s);
  miss.players[0].intent = {Act::Hit, true};
  miss.step(0);
  check(!has(miss, "attempt") && norm(miss.players[1].a.body.velocity) == 0,
        "phantom hit");
  Arena descent(setup(m));
  descent.players[0].intent = {Act::Wrap, true};
  descent.players[1].intent.controlled = true;
  for (int i = 0; i < 500 && descent.live; i++)
    descent.step(i * ms);
  check(has(descent, "tackle") && descent.tackles == 1 && !descent.turnover,
        "voluntary tackle");
  Arena support(setup(m, 350, 150));
  support.players[0].intent = {Act::Contain, true};
  support.players[1].intent.controlled = true;
  support.step(0);
  check(!support.players[1].d.falling, "supported descent");
  support.players[0].intent.act = Act::Drive;
  support.step(ms);
  check(support.players[1].d.falling, "drive down");
  for (auto elapsed : {320, 321}) {
    Arena late(match(m));
    late.players[0].a.body.position = {-3, 0, 0};
    late.players[1].a.body.prone = true;
    auto &link = late.pair(0, 1);
    link.involved = true;
    late.step(elapsed * ms);
    check(has(late, "tackle") == (elapsed == 320), "credit window");
  }
}
void strips(Match m, const Path &out) {
  CSV rows(out / "strip.csv",
           "strength,handling,pose,action,effort,capacity_N,applied_N,loose");
  for (double r : ratings)
    for (double bh : ratings) {
      double last = 1e30;
      for (Pose pose : {Pose::Braced, Pose::Tucked, Pose::Exposed, Pose::Loaded,
                        Pose::Extended}) {
        auto trial = match(m);
        auto &c = trial.roster[1];
        c.ratings.set(Rating::Strength, r);
        c.ratings.set(Rating::BallHandling, bh);
        c.body.pose = pose;
        c.body.parts[size_t(Part::RHand)].velocity = {2, 0, 0};
        auto &a = trial.roster[0];
        a.body.position = {-1, 0, 0};
        trial.ball.position = {-.35, .3, 1.7};
        reach(a.body, trial.ball.position);
        for (auto action : {Act::Punch, Act::Strip})
          for (double speed : {0., 5., 12., 25., 50.}) {
            a.body.parts[size_t(Part::RHand)].velocity = {speed, 0, 0};
            Arena ar(trial);
            ar.players[0].intent.act = action;
            double cap = security(ar.law, ar.players[1]);
            if (action == Act::Punch && !speed) {
              check(cap < last, "pose security");
              last = cap;
            }
            double force =
                (action == Act::Punch ? 3 * speed / .02 : .15 * 40 * 200 * .7) *
                (.6 + .4 * .7);
            ar.step(0);
            bool lost = ar.ball.holder.empty();
            check(lost == (force > cap), "strip boundary");
            if (lost) {
              auto expected = ar.flight.advance(
                  {trial.ball.position, {2, 0, 0}}, ar.law.dt);
              near(norm(sub(expected.p, ar.ball.position)), 0);
              near(norm(sub(expected.v, ar.ball.velocity)), 0);
            }
            rows.row(r, bh, int(pose), int(action), speed, cap, force, lost);
          }
      }
    }
  for (bool left : {false, true}) {
    auto s = match(m);
    auto &b = s.roster[0].body;
    b.position = {-.9, 0, 0};
    b.velocity = {12, 0, 0};
    auto goal = centre(at(anatomy(s.roster[1].body, Law(s)), Site::Arm));
    goal[0] -= .12;
    reach(b, goal);
    s.ball.position = {.7, 0, 1};
    Arena ar(s);
    ar.players[1].d.left_ball = left;
    ar.players[0].intent = {Act::Hit, true};
    ar.step(0);
    check(!ar.ball.holder.empty(), "upper arm cannot jar the ball (§6)");
    check(has(ar, "attempt"), "attempt at impact even on a fumble");
    for (const auto &e : ar.events)
      check(e.actor != ar.players[0].a.id || e.verdict != Finding::Major,
            "carrier at impact");
  }
}
// Conditional on physical contact. Commands are planned in advance so
// signed jitter can land on either side of an engagement or re-fit.
void stroke_lab(const Match &m, const Path &out) {
  Law l(m);
  CSV rows(out / "hand_noise.csv",
           "blocking,n,force_mean,force_sd,timing_mean_s,timing_sd_s");
  for (double r : ratings) {
    auto a = athlete(m, "A", 200, r);
    Cycle streams(42);
    double f = 0, ff = 0, t = 0, tt = 0;
    int n = 0;
    for (int repeat = 0; repeat < 2000; repeat++)
      for (Act act :
           {Act::Block, Act::Rip, Act::Swim, Act::Refit, Act::StiffArm}) {
        HandMotor motor;
        motor.command(l, streams, a, act, -second, 0);
        auto next = motor.pending;
        motor.command(l, streams, a, act, -second + ms, 0);
        check(next.factor == motor.pending.factor &&
                  next.start == motor.pending.start,
              "one draw per hand action");
        motor.advance(next.start - ms);
        check(motor.multiplier(act) == 0, "early hand");
        motor.advance(next.start);
        check(motor.multiplier(act) == next.factor && motor.active.act == act,
              "hand onset");
        double x = next.factor, y = double(next.start) / second;
        f += x;
        ff += x * x;
        t += y;
        tt += y * y;
        ++n;
      }
    f /= n;
    t /= n;
    double sd = std::sqrt(ff / n - f * f), j = std::sqrt(tt / n - t * t);
    double force = .05 + .20 * (1 - r),
           seconds = (.02 + .06 * (1 - r)) * m.standards["lambda_t"];
    near(f, 1, 5 * force / std::sqrt(n));
    near(sd, force, 5 * force / std::sqrt(2 * n));
    near(t, 0, 5 * seconds / std::sqrt(n));
    near(j, seconds, 5 * seconds / std::sqrt(2 * n));
    rows.row(r, n, f, sd, t, j);
  }
}
void blocks(Match m, const Path &out) {
  Law l(m);
  stroke_lab(m, out);
  CSV rows(out / "block.csv",
           "block_kg,shed_kg,strength,blocking,shed_strength,shed_technique,"
           "action,offset,request_N,push_N,traction_cap,shed_N,shed_cap,ms,"
           "disengaged,repeated,seed,set_ms,shed_ms,attempts");
  int seed = 0;
  for (double mass : {150., 200., 250.})
    for (double str : {.4, .7, 1.})
      for (double tech : {.4, .7, 1.})
        for (double rival : {.4, .7, 1.})
          for (double counter : {.4, .7, 1.})
            for (auto act : {Act::Rip, Act::Swim}) {
              auto s = setup(m, mass, 200);
              Player a{s.roster[0]}, b{s.roster[1]};
              a.d.base = a.a.body.position;
              a.d.braced = b.d.braced = true;
              a.a.ratings.set(Rating::Strength, str);
              a.a.ratings.set(Rating::Blocking, tech);
              b.a.ratings.set(Rating::Strength, rival);
              b.a.ratings.set(Rating::Blocking, counter);
              auto cadence = timing(b.a.ratings, m.standards).cadence;
              for (int k = -3; k <= 3; k++) {
                auto i = s.roster[0].body;
                auto goal = centre(at(anatomy(b.a.body, l), Site::Upper));
                goal[0] -= .12;
                goal[1] = k * .05;
                reach(i, goal);
                a.a.body = i;
                a.refresh(l);
                b.refresh(l);
                auto t = meet(at(a.rig, Site::Forearm), at(b.rig, Site::Upper));
                check(bool(t), "block contact");
                ++seed;
                for (bool repeated : {false, true}) {
                  if (repeated && act != Act::Rip)
                    continue;
                  Block block;
                  Cycle streams(seed);
                  a.hand = {};
                  b.hand = {};
                  a.hand.command(l, streams, a.a, Act::Block, -cadence, 0);
                  b.hand.command(l, streams, b.a, act, -cadence, 0);
                  auto first = [](const HandMotor &h) {
                    return h.pending.act == Act::Passive ? h.active : h.pending;
                  };
                  auto sa = first(a.hand), sb = first(b.hand);
                  auto initial = [&](const Player &p, Act action,
                                     HandStroke stroke) {
                    auto applied = p;
                    applied.hand.advance(stroke.start);
                    auto f = push(l, applied, action);
                    double expected =
                        p.a.body.mass *
                        (action == Act::Block ? m.standards["k_push"]
                                              : m.standards["k_shed"]) *
                        skill(p.a.ratings, Rating::Strength) *
                        (.6 + .4 * skill(p.a.ratings, Rating::Blocking)) *
                        stroke.factor;
                    near(f.request, expected);
                    near(f.applied,
                         std::min(expected, 1.3 * l.g * p.a.body.mass));
                    return f;
                  };
                  auto pa = initial(a, Act::Block, sa),
                       pb = initial(b, act, sb);
                  Tick next = cadence;
                  int attempts = 0;
                  for (Tick now = 0; now <= 2 * second; now += ms) {
                    a.hand.advance(now);
                    b.hand.advance(now);
                    if (b.hand.active.act == act)
                      attempts = int(b.hand.active.nominal / cadence) + 1;
                    if (repeated && a.hand.pending.act == Act::Passive &&
                        b.hand.pending.act == Act::Passive &&
                        next <= 2 * second && now >= next - cadence) {
                      a.hand.command(l, streams, a.a, Act::Refit, now, next);
                      b.hand.command(l, streams, b.a, act, now, next);
                      next += cadence;
                    }
                    if (!block.update(l, now, a, b, &*t, act))
                      break;
                  }
                  check(block.engaged || block.slip > 0, "hands off frame");
                  if (!block.engaged)
                    check(!block.update(l, 2 * second, a, b, &*t, act),
                          "no phantom reattachment");
                  rows.row(mass, 200, str, tech, rival, counter, int(act),
                           goal[1], pa.request, pa.applied, pa.capped,
                           pb.applied, pb.capped, block.elapsed / ms,
                           !block.engaged, repeated, seed, sa.start / ms,
                           sb.start / ms, attempts);
                  check(!block.update(l, 2 * second + ms, a, b, nullptr, act),
                        "disconnected block");
                }
              }
            }
}
void evasions(Match m, const Path &out) {
  Law l(m);
  CSV rows(out / "moves.csv", "move,rating,pose,legal,duration_us,cue_us,"
                              "forward,lateral,vertical,torso");
  for (auto move :
       {Move::Juke, Move::Spin, Move::Hurdle, Move::StiffArm, Move::Truck})
    for (double r : ratings)
      for (auto pose : {Pose::Braced, Pose::Tucked, Pose::Exposed, Pose::Loaded,
                        Pose::Extended}) {
        auto s = setup(m);
        Player a{s.roster[0]}, b{s.roster[1]};
        a.d.base = a.a.body.position;
        a.d.left_ball = true;
        auto &body = a.a.body;
        body.pose = pose;
        for (auto key : {Rating::Juke, Rating::Spin, Rating::Hurdle,
                         Rating::Truck, Rating::StiffArm})
          a.a.ratings.set(key, r);
        Limits k(a.a.ratings, m.standards);
        auto ok = begin_move(l, a, move);
        bool legal = (move == Move::Spin || move == Move::Juke)
                         ? pose == Pose::Exposed || pose == Pose::Extended
                         : move != Move::StiffArm || pose != Pose::Braced;
        check(ok == legal, "pose");
        if (ok) {
          a.refresh(l);
          b.refresh(l);
          auto t = meet(at(a.rig, Site::Forearm), at(b.rig, Site::Upper));
          check(bool(t), "reaching defender");
          if (move == Move::Truck) {
            auto unbraced = a;
            unbraced.d.move = Move::None;
            near(impact(l, a, b, *t).mass_a,
                 impact(l, unbraced, b, *t).mass_a * (1 + .3 * r));
            near(a.traction(l), 1.3 * l.g * body.mass);
          }
          if (move == Move::StiffArm)
            near(push(l, a, Act::StiffArm).applied,
                 std::min(l.g, 50 * .7 * (.6 + .4 * r)) * body.mass);
          a.d.move = Move::None;
          a.d.remaining = 0;
          body.velocity = {10, 0, 0};
          begin_move(l, a, move);
          while (a.d.remaining) {
            a.d.spent = 0;
            advance_move(l, a, k);
          }
          if (move == Move::Spin) {
            near(body.torso.angle, 2 * std::numbers::pi);
            near(body.velocity[0], 10 * (.5 + .4 * r));
          }
          if (move == Move::Juke) {
            near(body.velocity[1], l.g * .16);
            near(body.velocity[0], 10 * (.6 + .3 * r));
          }
          if (move == Move::Hurdle)
            near(body.velocity[2], std::sqrt(2 * l.g * k.leap));
        }
        rows.row(int(move), r, int(pose), ok, a.d.duration, a.d.cue,
                 body.velocity[0], body.velocity[1], body.velocity[2],
                 body.torso.angle);
      }
}
void integrated_moves(Match m) {
  for (bool fabric : {false, true}) {
    Arena ar(setup(m));
    ar.players[0].intent = {Act::Wrap, true, fabric};
    auto &carrier = ar.players[1];
    carrier.a.body.pose = Pose::Exposed;
    ar.step(0);
    check(ar.pair(0, 1).hold.active, "initial spin grip");
    check(begin_move(ar.law, carrier, Move::Spin), "spin");
    ar.step(ms);
    check(ar.pair(0, 1).hold.active != fabric, "spin slips weak grip only");
  }
  // Only the free hand can push.
  for (bool carrying_left : {true, false}) {
    auto s = setup(m, 200, 200, false, false);
    s.ball.holder = s.roster[0].id;
    s.situation.possession = "A";
    s.ball.position = {-1, 0, 1};
    Arena ar(s);
    auto &p = ar.players[0];
    p.d.left_ball = carrying_left;
    check(begin_move(ar.law, p, Move::StiffArm), "stiff arm");
    ar.step(0);
    if (p.hand.pending.act == Act::StiffArm) {
      auto onset = p.hand.pending.start;
      for (Tick now = ms; now <= onset; now += ms) {
        near(norm(ar.players[1].a.body.velocity), 0);
        ar.step(now);
      }
    }
    check((norm(ar.players[1].a.body.velocity) > 0) == carrying_left,
          "free hand");
  }
}
void legality_lab(Match m, const Path &out) {
  Law l(m);
  Player a{athlete(m, "A")}, b{athlete(m, "B")};
  b.refresh(l);
  CSV rows(out / "legality.csv", "part,site,carrier,frozen,thaw,verdict");
  for (auto &s : b.rig)
    for (bool carrier : {true, false})
      for (int state = 0; state < 3; state++) {
        b.d.frozen = state == 1;
        b.d.thawing = state == 2;
        auto f = legality(a, b, s.site, carrier);
        auto expected = state == 2                ? Finding::Major
                        : state == 1              ? Finding::Obstacle
                        : s.high()                ? Finding::NoCall
                        : carrier || band(s.site) ? Finding::Legal
                                                  : Finding::Minor;
        check(f == expected, "contact bands");
        rows.row(int(s.part), int(s.site), carrier, b.d.frozen, b.d.thawing,
                 int(f));
      }
  a.intent.takedown = true;
  check(legality(a, Player{athlete(m, "B")}, Site::Shin, false) ==
            Finding::Major,
        "off-ball tackle");
  for (Act act : {Act::Wrap, Act::BlockHold, Act::Block}) {
    auto s = setup(m);
    s.ball.holder.clear();
    s.ball.position = {5, 0, 1};
    Arena ar(s);
    ar.players[0].intent.act = act;
    ar.step(0);
    if (act == Act::Block)
      check(ar.pair(0, 1).block.engaged, "engagement");
    else
      check(has(ar, act == Act::Wrap ? "non-carrier grip" : "holding in block"),
            "minor witness");
  }
  for (int state : {0, 1, 2, 3}) {
    auto s = setup(m);
    s.ball.holder.clear();
    s.ball.position = {5, 0, 1};
    Arena ar(s);
    ar.players[0].intent.act = Act::Block;
    ar.players[1].a.body.thaw = state < 2 ? ms : 0;
    ar.players[1].d.protected_keeper = state == 2;
    ar.live = state != 3;
    ar.step(state == 1 ? ms : 0);
    check(!ar.pair(0, 1).block.engaged, "protected player");
    check(!ar.events.empty() &&
              ar.events.front().verdict ==
                  (state == 0 ? Finding::Obstacle : Finding::Major),
          "protected verdict");
  }
}
} // namespace
void interactions(Match m, const Path &out) {
  tackles(m, out);
  strips(m, out);
  blocks(m, out);
  evasions(m, out);
  integrated_moves(m);
  legality_lab(m, out);
}
} // namespace cx::contact::tests
