// Controlled motor test. The shooter gets the initial motion only. A
// change of direction starts halfway through the forecast flight.
static void arrows_lab(Match &m, const League &l, const Path &out) {
  CSV file(out / "A1_arrow.csv",
           "range,accuracy,route,n,legal,hits,panel,freeze,belief");
  Scene s(m, l);
  defending(s);
  s.a.role = s.f.role = "Archer";
  auto origin =
      Vec{-l.pitch.setback, l.pitch.width / 2, l.pitch.platform_height};
  s.a.body.position = origin;
  s.f.bow = {s.ref.now, s.ref.now + second, s.ref.now, "B:1", true};
  s.track("B:1", {});
  auto &track = s.mem.tracks["B:1"];
  contact::Player runner{};
  runner.a = athlete(m, "B");
  runner.a.id = "B:1";
  runner.a.role = "field";
  auto &body = runner.a.body;
  Limits limits(runner.a.ratings, l.p);
  for (int range = 20; range <= 70; range += 10)
    for (int rate = 4; rate <= 10; ++rate)
      for (int route : {0, 1, 2}) {
        s.a.ratings.set(Rating::BowAccuracy, rate / 10.);
        auto start = Vec{origin[0] + range, origin[1], 0};
        auto motion = Vec{0, route ? limits.top / 2 : 0, 0};
        s.ref.now = second;
        track.position = s.mem.ball->position = start;
        track.velocity = motion;
        s.pub.budget[0] = {5, 5};
        auto menu = s.pick();
        bool legal =
            eligible_arrow(l.pitch, s.pub.personnel.front(), "B", start);
        Option candidate{};
        if (legal)
          candidate = find_action(menu, Family::ShootArrow);
        else {
          // At 20 horizontal metres from the central platform the player
          // is inside the zone. Test dispersion on a bench only.
          candidate.family = Family::ShootArrow;
          candidate.partner = runner.a.id;
          candidate.target =
              add(start, scale(motion, range / l.r["arrow_speed"]));
          candidate.target[2] = body.height / 2;
        }
        Cycle rng(101);
        int hits = 0, panels = 0, frozen = 0;
        constexpr int shots = 500;
        for (int n = 0; n < shots; n++) {
          s.ref.now = second;
          s.pub.budget[0] = {5, 5};
          body.position = start;
          body.velocity = motion;
          body.immune_until = body.thaw = 0;
          auto launch = release_arrow(l, s.a, runner.a, s.ref, s.f.bow,
                                      candidate, s.pub, rng, false);
          check(legal == bool(launch), "A1 zone");
          auto arrow = launch
                           ? *launch
                           : fly_arrow(l, s.a, s.f.bow, candidate, second, rng);
          bool done = false;
          for (Tick t = ms; t <= 2 * second; t += ms) {
            if (route == 2 && 2 * t >= arrow.arrival - second)
              body.velocity[1] = std::max(
                  -motion[1], body.velocity[1] - limits.side * l.law.dt);
            body.position = add(body.position, scale(body.velocity, l.law.dt));
            s.ref.now = second + t;
            auto i = sweep_arrow(l, arrow, s.ref.now, {&runner, 1});
            if (!i.done)
              continue;
            done = true;
            bool hit = i.first == runner.a.id;
            double fraction = i.point[2] / body.height;
            bool panel = hit && fraction >= .2 && fraction <= .8;
            bool froze =
                legal && register_strike(l, arrow, i, s.ref, s.pub, runner.a,
                                         runner.a.id, s.ref.now);
            check(froze == (legal && panel), "A1 strike band");
            hits += hit;
            panels += panel;
            frozen += froze;
            break;
          }
          check(done, "A1 flight termination");
        }
        file.row(range, rate / 10., route, shots, legal, hits, panels, frozen,
                 legal ? candidate.hit : -1);
      }
}
