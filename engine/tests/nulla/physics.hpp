void Suite::physics() {
  using namespace ct::tests;
  CSV proof(out / "avoid.csv",
            "body,axis,rating,oracle_angle,oracle_gap,minimum,contact,passed");
  for (Id n : {"collision", "fall", "avoidance"}) {
    sweep("physics", n,
          {RATE(Strength), RATE(Balance), RATE(Agility), RATE(Speed)},
          [&](Athlete a, Limits k) {
            Player p{a}, q{bodies[size]};
            auto &b = p.a.body;
            auto &other = q.a.body;
            q.a.id = "B:01";
            q.a.team = "B";
            other.position[0] += 6;
            b.velocity[0] = k.top / 2;
            p.d.base = b.position;
            if (n == "avoidance") {
              // A constructive oracle. A successful rail certifies
              // existence. Failure of the search would remain unknown.
              int witness = 0;
              double gap = 0;
              for (int angle = 1; angle <= 90 && !witness; ++angle) {
                auto test = p;
                double best = 100;
                bool touch = false;
                q.refresh(l.law);
                for (int i = 0; i < 1600 && !touch; i++) {
                  auto rad = angle * deg;
                  move(test.a.body, k, {rad, rad, rad});
                  auto sep = norm(sub(test.a.body.position, other.position));
                  best = std::min(best, sep);
                  if (sep < 2 * b.height) {
                    test.refresh(l.law);
                    for (auto &x : test.rig)
                      for (auto &y : q.rig)
                        touch |= bool(ct::meet(x, y));
                  }
                }
                if (!touch && test.a.body.position[0] > other.position[0]) {
                  witness = angle;
                  gap = best;
                }
              }
              prism::Tracks tracks;
              auto &known = tracks.tracks[q.a.id];
              known.team = q.a.team;
              known.position = other.position;
              prism::Profiles profiles;
              profiles.known[q.a.id].build[0] = other.height;
              prism::Playbook book;
              prism::MessageBoard board;
              PublicState pub;
              prism::Officials clock;
              Option go;
              go.family = Family::Run;
              go.target = {60, 50, 0};
              bool hit = false;
              double closest = 100;
              for (int i = 0; i < 1600; i++) {
                clock.now = known.updated = known.captured = ms * i;
                Command c;
                auto step = steer({a.team,
                                   {b, a.ratings},
                                   tracks,
                                   profiles.known,
                                   book,
                                   board,
                                   pub,
                                   clock},
                                  l, go, c);
                frame(i, p.a);
                frame(i, q.a);
                move(b, k, step);
                closest =
                    std::min(closest, norm(sub(b.position, other.position)));
                if (closest < 2 && norm(sub(b.position, other.position)) < 2) {
                  p.refresh(l.law);
                  q.refresh(l.law);
                  for (auto &x : p.rig)
                    for (auto &y : q.rig)
                      if (ct::meet(x, y))
                        hit = true;
                }
              }
              proof.row(size, axis, r, witness, gap, closest, hit,
                        b.position[0] > other.position[0]);
              row(closest, -1, !hit && b.position[0] > other.position[0]);
              return;
            }
            if (n == "fall") {
              auto cp = ct::capture(l.law, p);
              b.velocity[0] = cp.omega * cp.reach + k.dt;
              int i = 0;
              while (i < 600 && !ct::landing_site(l.law, b)) {
                frame(i, p.a);
                ct::advance_balance(l.law, p, i * ms);
                ++i;
              }
              frame(i, p.a, {}, "", true);
              row(cp.reach, b.height * l.p["hip"] * (.6 + .4 * k.balance),
                  p.d.falling && i < 600);
              return;
            }
            for (int i = 0; i < 1500; i++) {
              frame(i, p.a);
              frame(i, q.a);
              p.refresh(l.law);
              q.refresh(l.law);
              auto touch =
                  ct::meet(at(p.rig, Site::Upper), at(q.rig, Site::Upper));
              if (touch) {
                auto impulse = ct::impact(l.law, p, q, *touch);
                double ideal = (1 + l.law.restitution) * b.velocity[0] /
                               (1 / b.mass + 1 / other.mass);
                b.velocity = add(b.velocity, impulse.dv_a);
                other.velocity = add(other.velocity, impulse.dv_b);
                for (int t = i + 1; t <= i + 200; t++) {
                  b.position = add(b.position, scale(b.velocity, k.dt));
                  other.position =
                      add(other.position, scale(other.velocity, k.dt));
                  frame(t, p.a);
                  frame(t, q.a);
                }
                row(impulse.impulse, ideal, impulse.impulse > 0);
                return;
              }
              b.position = add(b.position, scale(b.velocity, k.dt));
            }
            row(0, 1, 0);
          });
  }
}
void Suite::bow() {
  CSV log(out / "arrows.csv", "size,axis,rating,distance,n,panel,hit");
  for (Id n : {"draw", "hold", "aim", "abort", "release"}) {
    sweep(
        "archer", n, {RATE(BowAccuracy), RATE(Strength)},
        [&](Athlete a, Limits k) {
          a.role = "Archer";
          a.body.position = {-l.pitch.setback, l.pitch.width / 2,
                             l.pitch.platform_height};
          Player p{a}, victim{bodies[size]};
          victim.a.id = "B:01";
          victim.a.team = "B";
          auto &b = victim.a.body;
          Motor motor;
          Menu menu;
          Cycle rng(430);
          auto issue = [&](Family family, Tick t) {
            menu.choice.family = family;
            menu.choice.partner = victim.a.id;
            menu.actions = {menu.choice};
            motor.accept(menu, p, t, l, rng);
          };
          issue(Family::Draw, 0);
          auto ready = motor.bow.ready;
          issue(Family::Aim, ready);
          auto due = motor.bow.aimed;
          auto end = n == "draw"   ? ready
                     : n == "hold" ? motor.bow.limit - ms
                                   : due;
          if (n == "hold")
            issue(Family::HoldDraw, ready);
          if (n == "abort")
            issue(Family::Abort, due);
          auto start = a.body.position;
          b.position = {start[0] + 40, 50, 0};
          for (int t = 0; t < end / ms; t += 32) {
            frame(t, a);
            frame(t, victim.a);
          }
          if (n != "release") {
            auto sec = [&](double t, Rating r, double dir) {
              return std::llround(t * l.c.time_scale * second *
                                  (1 + dir * .6 * (.7 - skill(a.ratings, r))));
            };
            auto value = n == "hold"   ? motor.bow.limit - ready
                         : n == "draw" ? ready
                                       : due - ready;
            auto expected = n == "hold"   ? sec(4.5, Rating::Strength, -1)
                            : n == "draw" ? sec(1, Rating::Strength, 1)
                                          : sec(.8, Rating::BowAccuracy, 1);
            row(double(value) / ms, double(expected) / ms,
                motor.bow.drawing != (n == "abort"));
            return;
          }
          int total = 0, success = 0;
          Moments noise;
          auto bow = motor.bow;
          for (int d = 20; d <= 70; d += 10) {
            b.position = {start[0] + d, 50, 0};
            auto point = b.position;
            point[2] += b.height / 2;
            menu.choice.target = point;
            int hits = 0, panels = 0;
            auto sd = norm(sub(point, start)) * deg *
                      (.6 + 3 * (1 - skill(a.ratings, Rating::BowAccuracy))) *
                      (1 + double(due - ready) / (bow.limit - ready));
            for (int i = 0; i < 256; i++) {
              prism::Officials ref;
              ref.now = due;
              ref.offence = victim.a.team;
              ref.phase = prism::Phase::Live;
              PublicState pub;
              pub.personnel.push_back(
                  {{}, victim.a.id, victim.a.team, "field", true});
              pub.budget[0] = {5, 5};
              menu.choice.family = Family::ShootArrow;
              auto fired = release_arrow(l, a, victim.a, ref, bow, menu.choice,
                                         pub, rng, false);
              check(bool(fired) == eligible_arrow(l.pitch,
                                                  pub.personnel.front(),
                                                  ref.offence, b.position),
                    "arrow legality");
              auto arrow =
                  fired ? *fired : fly_arrow(l, a, bow, menu.choice, due, rng);
              noise.add((arrow.aim[2] - point[2]) / sd);
              // Sweep from launch, including the 20 m bench row.
              for (int j = 1; j <= 1000; j++) {
                auto strike = sweep_arrow(l, arrow, due + j * ms, {&victim, 1});
                if (!i && d == 40) {
                  auto pos = add(start, scale(unit(sub(arrow.aim, start)),
                                              l.r["arrow_speed"] * j * k.dt));
                  int t = int(due / ms) + j;
                  frame(t, a, pos, "", strike.done);
                  frame(t, victim.a, pos, "", strike.done);
                }
                if (!strike.done)
                  continue;
                bool hit = strike.first == victim.a.id;
                hits += hit;
                panels += hit && strike.point[2] >= .2 * b.height &&
                          strike.point[2] <= .8 * b.height;
                break;
              }
            }
            log.row(size, axis, r, d, 256, panels, hits);
            success += panels;
            total += 256;
          }
          issue(Family::ShootArrow, due);
          row(double(success) / total, -1, !motor.bow.drawing, 1, noise.mean(),
              noise.sd(), total, success);
        });
  }
}
