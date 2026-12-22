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
            other.position[0] += 6 / 1.370;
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
                for (int i = 0; i < 2536 && !touch; i++) {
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
              go.target = {60, m.field.width / 2, 0};
              bool hit = false;
              double closest = 100;
              for (int i = 0; i < 2536; i++) {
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
            for (int i = 0; i < 2377; i++) {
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
