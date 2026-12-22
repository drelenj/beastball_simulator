void Suite::duels() {
  using namespace ct::tests;
  auto &law = l.law;
  CSV held(
      out / "engagement.csv",
      "action,body,axis,rating,engaged,retained,attempts,first_site,goal_site");
  for (Id n : {"upper", "lower", "hip", "arm", "wrist", "thigh", "ankle",
               "jersey", "hit", "drag", "contain", "drive", "retention",
               "punch", "rip_strip", "escape", "descent"}) {
    bool strip = n == "punch" || n == "rip_strip", escape = n == "escape",
         down = n == "descent";
    sweep(strip            ? "strips"
          : escape || down ? "evasion"
                           : "tackling",
          n,
          {RATE(Tackling), RATE(Strength), RATE(BallHandling), RATE(Balance)},
          [&](Athlete a, Limits k) {
            auto b = bodies[size];
            b.team = "B";
            b.id = "B:01";
            auto &ab = a.body, &bb = b.body;
            bb.position[0] += ab.height * (n == "ankle" ? .21 : .32);
            if (strip && axis == "BallHandling") {
              b.ratings.set(Rating::BallHandling, r);
              a.ratings.set(Rating::BallHandling, .7);
            }
            if (down) {
              Player p{a};
              p.d.base = ab.position;
              p.d.held = true;
              p.intent.controlled = true;
              int i = 0;
              while (i < 600 && !ct::landing_site(law, p.a.body)) {
                frame(i, p.a, {}, a.id);
                ct::advance_balance(law, p, i * ms);
                i++;
              }
              frame(i, p.a, {}, a.id, true);
              row(p.d.fall_speed, law.g * k.dt * i, p.d.falling && i < 600);
              return;
            }
            if (escape || n == "retention") {
              Player p{a}, rival{b};
              p.d.base = ab.position;
              rival.d.base = bb.position;
              auto limit = ct::grip(law, escape ? rival : p, law.wrap, true);
              auto load = ct::drive(law, escape ? p : rival);
              ct::Hold hold{};
              hold.active = true;
              hold.limit = limit;
              int i = 0;
              for (; i < 120 && hold.active; i++) {
                frame(i, a, {}, escape ? a.id : b.id);
                frame(i, b, {}, escape ? a.id : b.id);
                hold.load(law, load, ms);
              }
              double ideal =
                  escape
                      ? std::min(law.drive * skill(a.ratings, Rating::Strength),
                                 law.g)
                      : l.p["hold_nkg"] * skill(a.ratings, Rating::Strength) *
                            (.6 + .4 * skill(a.ratings, Rating::Tackling));
              row((escape ? load : limit) / ab.mass, ideal,
                  hold.active == (load <= limit));
              return;
            }
            Site site = n == "lower"   ? Site::Lower
                        : n == "hip"   ? Site::Hip
                        : n == "arm"   ? Site::Arm
                        : n == "wrist" ? Site::Forearm
                        : n == "thigh" ? Site::Thigh
                        : n == "ankle" ? Site::Shin
                                       : Site::Upper;
            if (n == "wrist" || n == "arm") {
              // Expose the carrier arm beside the chest for a wrap.
              Palms rest;
              for (int i = 0; i < 240; ++i)
                hplace(bb, rest,
                       add(bb.position, {-ab.height * .12, ab.height * .12,
                                         bb.height * .65}));
            }
            auto target = centre(at(ct::anatomy(bb, law), site));
            if (n != "ankle") target[0] -= ab.height * .05;
            if (strip) {
              target[1] += ab.height * .10;
              bb.pose = Pose::Extended;
            }
            auto scene = m;
            scene.roster = {a, b};
            scene.ball.holder = b.id;
            scene.ball.position = target;
            scene.situation.possession = b.team;
            ct::Arena ar(scene);
            auto &p = ar.players[0];
            auto &q = ar.players[1];
            auto act = n == "punch"     ? Act::Punch
                       : strip          ? Act::Strip
                       : n == "hit"     ? Act::Hit
                       : n == "drive"   ? Act::Drive
                       : n == "contain" ? Act::Contain
                                        : Act::Wrap;
            p.intent = {act, !strip, n == "jersey" || n == "wrist"};
            p.a.body.pose = Pose::Empty;
            Palms palms;
            // Stationary start. Slew into the nominated band before the
            // contact trial. A low reach can run out of arm, which is logged.
            for (int i = 0; i < 349; i++) {
              if (n == "hip" || n == "thigh" || n == "ankle")
                ct::lower(law, p, true);
              hplace(p.a.body, palms, target);
              frame(i, p.a, target, b.id);
              frame(i, q.a, target, b.id);
            }
            if (strip) {
              p.a.body.parts[size_t(Part::RHand)].velocity = {
                  act == Act::Punch ? l.c.palm_speed : 0., 0, 0};
              auto capacity = ct::security(law, q);
              auto force = (act == Act::Punch
                                ? law.hand * l.c.palm_speed / law.punch *
                                      law.efficiency(a, Rating::Tackling)
                                : law.rip * ct::grip(law, p, law.wrap, true));
              ar.step(0);
              frame(349, p.a, ar.ball.position, ar.ball.holder, true);
              frame(349, q.a, ar.ball.position, ar.ball.holder, true);
              bool lost = ar.ball.holder.empty();
              double t = .6 + .4 * skill(a.ratings, Rating::Tackling);
              double expected =
                  (n == "punch"
                       ? l.p["hand_mass"] * l.p["hand_speed"] / l.p["punch_s"]
                       : .15 * l.p["hold_nkg"] * ab.mass *
                             skill(a.ratings, Rating::Strength)) *
                  t /
                  (l.p["secure_nkg"] * bb.mass * .7 *
                   (.5 + .5 * skill(b.ratings, Rating::BallHandling)) * .25);
              row(force / capacity, expected, lost == (force > capacity), 1, 0,
                  0, 1, lost);
              return;
            }
            if (n == "hit" || n == "drag") {
              p.a.body.velocity[0] = n == "drag" ? -k.top / 2 : k.top / 2;
              if (n == "hit")
                p.a.body.position[0] =
                    bb.position[0] - 2 * ab.parts[size_t(Part::Torso)].radius;
            }
            bool acquired = false, correct = false;
            int duration = 0, first = -1;
            for (int i = 0; i < 507 && ar.live; i++) {
              ar.step(i * ms);
              auto &hold = ar.pair(0, 1).hold;
              if (first < 0 && hold.active)
                first = int(hold.held.site);
              acquired |= hold.active;
              correct |= hold.active && hold.held.site == site;
              duration += hold.active;
              frame(349 + i, p.a, ar.ball.position, b.id);
              frame(349 + i, q.a, ar.ball.position, b.id);
              for (auto &pl : ar.players)
                pl.a.body.position =
                    add(pl.a.body.position, scale(pl.a.body.velocity, k.dt));
            }
            auto ideal = l.p["hold_nkg"] * skill(a.ratings, Rating::Strength) *
                         (.6 + .4 * skill(a.ratings, Rating::Tackling));
            double quality =
                ct::quality(law, site, true, n == "jersey" || n == "wrist");
            held.row(n, size, axis, r, acquired, duration, has(ar, "attempt"),
                     first, int(site));
            row(ct::grip(law, p, quality, true) / ab.mass, ideal * quality,
                n == "hit" ? has(ar, "attempt") : correct);
          });
  }
  CSV blocks(out / "blocks.csv",
             "body,axis,rating,n,held_ms_mean,held_past_2500");
  for (Id n : {"engage", "sustain", "steer", "rip", "swim", "refit"}) {
    sweep("blocking", n, {RATE(Blocking), RATE(Strength)},
          [&](Athlete a, Limits k) {
            bool counter = n == "rip" || n == "swim";
            auto other = bodies[size];
            other.team = "B";
            other.id = "B:01";
            Player p{counter ? other : a}, q{counter ? a : other};
            auto &b = p.a.body, &target = q.a.body;
            target.position[0] += b.height * .32;
            p.d.base = b.position;
            q.d.base = target.position;
            p.d.braced = q.d.braced = true;
            auto point = centre(at(ct::anatomy(target, law), Site::Upper));
            point[0] -= .05 * b.height;
            reach(b, point);
            p.refresh(law);
            q.refresh(law);
            auto touch =
                ct::meet(at(p.rig, Site::Forearm), at(q.rig, Site::Upper));
            check(touch.has_value(), "hand band");
            int N = n == "sustain" ? 1024 : 16, held = 0, ok = 0;
            double mean = 0;
            auto cadence = ms * std::llround(l.p["shed_interval_ms"]);
            auto act = n == "swim" ? Act::Swim : Act::Rip;
            Cycle rng(390);
            ct::Block block;
            for (int rep = 0; rep < N; ++rep) {
              block = {};
              p.hand = {};
              q.hand = {};
              p.hand.command(law, rng, p.a, Act::Block, -cadence, 0);
              int end = 0;
              bool engaged = false, cleared = false;
              for (int i = 0; i <= 2536; ++i) {
                Tick t = i * ms;
                if (t % cadence == 0)
                  q.hand.command(law, rng, q.a, act, t, t);
                if (n == "refit" && i == 634) {
                  block.update(law, t, p, q, nullptr, act);
                  p.hand.command(law, rng, p.a, Act::Refit, t, t);
                }
                p.hand.advance(t);
                q.hand.advance(t);
                if (!rep) {
                  frame(i, p.a);
                  frame(i, q.a);
                }
                if (!p.hand.multiplier(Act::Block))
                  continue;
                if (!block.update(law, t, p, q, &*touch, act)) {
                  cleared = true;
                  // Keep consuming the paired attempt rail after a shed,
                  // so an earlier release cannot change the next trial.
                  if (n != "sustain" && n != "refit")
                    break;
                  continue;
                }
                engaged = true;
                end = i;
              }
              if (n == "steer") {
                auto scene = m;
                scene.roster = {p.a, q.a};
                scene.ball.holder = "A:other";
                ct::Arena steer(scene, rep);
                steer.players[0].intent = {Act::Block, false, false,  false,
                                           {0, 1, 0},  1,     -second};
                for (int t = 0; t < 254; t++) {
                  steer.step(t * ms);
                  if (steer.players[1].a.body.velocity[1] > 0) {
                    target.velocity[1] = steer.players[1].a.body.velocity[1];
                    break;
                  }
                }
              }
              held += end > 2500;
              mean += end;
              ok += counter        ? cleared
                    : n == "steer" ? target.velocity[1] > 0
                    : n == "refit" ? end > 634
                                   : engaged;
              target.velocity = {};
            }
            if (n == "sustain")
              blocks.row(size, axis, r, N, mean / N, held);
            auto &actor = counter ? q : p;
            actor.hand = {};
            auto ideal =
                std::min((counter ? law.shed : law.push) *
                             skill(a.ratings, Rating::Strength) *
                             (.6 + .4 * skill(a.ratings, Rating::Blocking)),
                         1.3 * law.g);
            row(ct::push(law, actor, counter ? act : Act::Block).applied /
                    b.mass,
                ideal, ok, N, 0, 0, N, held);
          });
  }
  CSV response(out/"at_contact.csv",
    "move,body,rating,rep,contact_ms,active,elapsed_ms,duration_ms,lateral_m,"
    "lateral_mps,torso_rad,turn_rate,push_request_N,push_capacity_N,pair_force_N,peak_pair_force_N,balance_limit_mps,"
    "balance_deficit_mps,grip_q,wrap_margin_s,success");
  CSV trials(out / "delayed.csv",
             "move,body,rating,rep,trigger_ms,lag_ms,contact_ms,hold_ms,ground_"
             "ms,loss_ms,passed,forward_mps,success");
  CSV moves(out / "escape.csv", "move,body,axis,rating,n,escape");
  for (auto [kind, n] : std::initializer_list<std::pair<ct::Move, Id>>{
           {ct::Move::Juke, "juke"},
           {ct::Move::Spin, "spin"},
           {ct::Move::Hurdle, "hurdle"},
           {ct::Move::StiffArm, "stiff_arm"},
           {ct::Move::Truck, "truck"}}) {
    auto key = kind == ct::Move::Juke     ? Rating::Juke
               : kind == ct::Move::Spin   ? Rating::Spin
               : kind == ct::Move::Hurdle ? Rating::Hurdle
               : kind == ct::Move::Truck  ? Rating::Truck
                                          : Rating::StiffArm;
    sweep(
        "evasion", n, {{key, "technique"}, RATE(Strength), RATE(Balance)},
        [&](Athlete a, Limits k) {
          auto ability = skill(a.ratings, key);
          int success = 0, started = 0;
          double metric = 0, ideal = 0;
          for (int rep = 0; rep < 12; rep++) {
            auto b = bodies[size];
            b.team = "B";
            b.id = "B:01";
            auto scene = m;
            a.body.velocity = {k.top / 2, 0, 0};
            a.body.pose = Pose::Exposed;
            b.body.position = add(a.body.position, {10 / 1.370, 0, 0});
            b.body.torso.angle = b.body.travel.angle = b.body.gaze.angle = pi;
            b.body.velocity = {-k.top / 2, 0, 0};
            scene.roster = {a, b};
            scene.ball.holder = a.id;
            ct::Arena ar(scene, rep);
            auto &p = ar.players[0];
            auto &q = ar.players[1];
            ct::replan(p);
            ct::replan(q);
            q.intent = {Act::Wrap, true};
            auto &x = p.a.body;
            auto &y = q.a.body;
            Limits dk(q.a.ratings, l.p);
            auto clocks = timing(q.a.ratings, l.p);
            int sense = int(clocks.sense / ms),
                lag = int((clocks.sense + clocks.reaction) / ms);
            // Paired left/right starts. Cover one through six perception
            // periods of lead before nominal crossing (relative speed vmax).
            auto reach = y.standing_reach -
                         y.parts[size_t(Part::LArm)].from[2] +
                         y.parts[size_t(Part::RHand)].radius +
                         x.parts[size_t(Part::Torso)].radius;
            int trigger = std::max(0, int((10 / 1.370 - reach) / k.top * 1000) -
                                          sense * (1 + rep / 2));
            int base_lag=lag;
            int side = rep % 2 ? 1 : -1;
            std::vector<Vec> history, velocities, extrapolate;
            Command intercept{pi, pi, pi};
            auto chase = [&](int i) {
              if(kind==ct::Move::Juke && i>=trigger)
                lag=base_lag+std::min(i-trigger,int(std::llround(law.sell*ability*second/ms)));
              history.push_back(x.position);
              velocities.push_back(horizontal(x.velocity));
              if (i % sense == 0) {
                int seen = std::max(0, i - lag);
                extrapolate.clear();
                for (int j = 0; j <= 1585; ++j)
                  extrapolate.push_back(
                      add(history[seen],
                          scale(velocities[seen], (i - seen + j) * k.dt)));
                auto dest = pursuit_path(y, dk, extrapolate, 0.).point;
                auto rad = bearing(horizontal(sub(dest, y.position)));
                intercept = {rad, rad, rad, Mode::Forward, 0};
              }
              return add(history[std::max(0, i - lag)],
                         scale(velocities[std::max(0, i - lag)],
                               std::min(i, lag) * k.dt));
            };
            Palms hands, guard;
            auto track = [&](int i) {
              auto known = chase(i);
              if (kind == ct::Move::Hurdle)
                ct::lower(law, q, true);
              known[2] += kind == ct::Move::Hurdle ? law.low_shoulder * x.height
                                                   : x.com_height;
              hplace(y, hands, known);
            };
            for (int i = 0; i < trigger; i++) {
              p.d.spent = q.d.spent = 0;
              track(i);
              ct::locomote(law, p, k, {0, 0, 0, Mode::Forward, 0});
              ct::locomote(law, q, dk, intercept);
              ar.ball.position = add(x.position, {0, 0, x.com_height});
              ar.step(i * ms);
              check(!has(ar, "attempt"), "defender reached before move");
              if (!rep) {
                frame(i, p.a, ar.ball.position, a.id);
                frame(i, q.a, ar.ball.position, a.id);
              }
            }
            check(ct::begin_move(law, p, kind, side), "move");
            started += p.d.move == kind;
            metric = x.velocity[0];
            ideal = k.top / 2;
            if (n == "juke")
              ideal *= .6 + .3 * ability;
            if (n == "spin")
              ideal *= .5 + .4 * ability;
            if (n == "hurdle") {
              metric = double(p.d.cue) / second;
              ideal = law.step_time * (1 - ability);
            }
            if (n == "stiff_arm") {
              metric = ct::push(law, p, Act::StiffArm).applied / x.mass;
              ideal = std::min(law.push * skill(a.ratings, Rating::Strength) *
                                   (.6 + .4 * ability),
                               law.g);
            }
            if (n == "truck") {
              metric =
                  ct::effective(law, p, at(ct::anatomy(x, law), Site::Upper),
                                {1, 0, 0}) /
                  x.mass;
              ideal = 1 + .3 * ability;
            }
            int contact = -1, hold = -1, ground = -1, lost = -1;
            bool passed = false;
            ct::Effort effort{};
            double lateral=0,vy=0,yaw=0,rate=0,force=0,peak=0,limit=0,deficit=0,quality=0;
            bool active=false;
            auto duration=p.d.duration;
            for (int i = trigger; i < trigger + 1902 && ar.live; i++) {
              p.d.spent = q.d.spent = 0;
              track(i);
              ct::advance_move(law, p, k);
              if (kind == ct::Move::StiffArm)
                hplace(x, guard, add(y.position, {0, 0, y.com_height}));
              // Continue through the gap. Juke and spin exit on the
              // nominated side, then rejoin the downfield heading.
              auto exit = (kind == ct::Move::Juke || kind == ct::Move::Spin) &&
                                  x.position[0] < y.position[0]
                              ? side * pi / 4
                              : 0.;
              if (x.jump != Jump::Grounded)
                move(x, k, {});
              else
                ct::locomote(law, p, k, {exit, exit, exit});
              ct::locomote(law, q, dk, intercept);
              if (ar.ball.holder == a.id)
                ar.ball.position = add(x.position, {0, 0, x.com_height});
              // Sample the motor demand before the collision impulse and
              // wrap loads can overwrite the pair force in the same tick.
              auto demand = kind == ct::Move::StiffArm
                                ? ct::push(law, p, Act::StiffArm)
                                : ct::Effort{};
              ar.step(i * ms);
              peak=std::max(peak,ar.pair(0,1).force);
              if (contact < 0 && has(ar, "attempt")) {
                contact = i;
                effort=demand;
                active=p.d.move==kind;
                auto cp=ct::capture(law,p);
                limit=cp.reach*cp.omega;
                deficit=(cp.distance-cp.reach)*cp.omega;
                lateral=std::abs(x.position[1]-y.position[1]);
                vy=std::abs(x.velocity[1]);
                yaw=std::abs(x.torso.angle);
                rate=std::abs(x.torso.rate);
                force=ar.pair(0,1).force;
                quality=ar.pair(1,0).hold.q;
              }
              auto &grip=ar.pair(1,0).hold;
              if (hold < 0 && grip.active && (n!="stiff_arm" ||
                   (grip.held.site!=Site::Arm && grip.held.site!=Site::Forearm)))
                hold = i;
              if (ground < 0 && p.d.grounded)
                ground = i;
              if (lost < 0 && ar.ball.holder.empty())
                lost = i;
              if (!rep) {
                frame(i, p.a, ar.ball.position, ar.ball.holder);
                frame(i, q.a, ar.ball.position, ar.ball.holder);
              }
              passed = x.position[0] > y.position[0] + x.height;
              if (passed || lost >= 0 ||
                  (n == "stiff_arm" && i + 1 >= trigger + int(law.stiff_s/law.dt)))
                break;
            }
            bool ok = n == "stiff_arm" ? hold < 0
                      : n == "truck"
                          ? ground < 0 && !p.d.falling && lost < 0 &&
                                x.velocity[0] > 0
                          : passed && hold < 0 && ground < 0 && lost < 0;
            success += ok;
            if (axis == "technique")
              response.row(n,size,r,rep,contact,active,contact-trigger,duration/ms,
                lateral,vy,yaw,rate,effort.request,effort.applied,force,peak,limit,deficit,quality,
                hold<0 ? 0. : law.stiff_s-(hold-trigger)*law.dt,ok);
            if (axis == "technique")
              trials.row(n, size, r, rep, trigger, lag, contact, hold, ground,
                         lost, passed, x.velocity[0], ok);
          }
          moves.row(n, size, axis, r, 12, success);
          row(metric, ideal, started, 12, 0, 0, 12, success);
        });
  }
  physics();
}
#include "physics.hpp"
