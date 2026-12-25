#pragma once
// Isolated tracking drill. Identical route instructions on each paired
// start. No tackle resolution, no physical interference, no ball target.
namespace labs6 {
inline void coverage_lab(const Match &source, const League &l,
                         const Path &out) {
  bool rl=std::getenv("CX_RL1");
  CSV feet(out/"gaits.csv","seed,route,rating,hold_ms,pedal_ms,shuffle_ms,open_ms,run_ms");
  CSV rlrows(out/"release.csv","seed,route,mirror,cushion,rating,foot,allow,sep,contact,sales,bid,miss,value");
  CSV rows(out / "cv1.csv", "seed,route,mirror,cushion,rating,opening,sep,goal_"
                            "side,along,reach,corner,min_mps,peak_in,exit_mps,"
                            "window_gap,turn_in,entry_cap,clock_margin");
  for (int route = 0; route < 8; route++)
    for (int mirror : {-1, 1})
      for (double initial : {0., 1., 3., 6.})
        for (int rating : {5, 7, 9}) {
          double cushion = initial;
          if (rl && (route>=2 || !cushion)) continue;
          if (rl && cushion!=1) cushion=cushion==3 ? 2.2 : 3.1;
          if ((route >= 6 && cushion) || (!cushion && rating != 7))
            continue;
          if(!cushion || !std::getenv("QUICK14")) for (int foot:{-1,1}) for(int allow:{0,1})
          for (int rep = 0; rep < (cushion ? (rl?8:24) : 1); rep++) {
            if(!rl && (foot==1 || allow==0)) continue;
            int seed = 53000000 + (std::getenv("CX_FRESH") ? std::atoi(std::getenv("CX_FRESH")) : 0) + route * 100000 + (mirror == 1 ? 50000 : 0) +
                       int(cushion) * 1000 + rating * 100 + rep;
            Match m = source;
            m.roster = {athlete(m, "A"), athlete(m, "B", 0, rating / 10.)};
            auto &a = m.roster[0], &d = m.roster[1];
            a.id = "A:00";
            d.id = "B:00";
            m.situation.personnel.clear();
            for (auto &p : m.roster) {
              p.body.pose = Pose::Empty;
              m.situation.personnel.push_back(
                  {{}, p.id, p.team, "field", true, false});
            }
            m.ball = {};
            m.ball.material = source.ball.material;
            m.ball.position = {l.pitch.length, l.pitch.width,
                               l.flight.material.diameter /
                                   2}; // parked outside both jobs
            m.situation.spot = {15, l.pitch.width / 2, 0};
            prism::Plan play;
            stand11(a, 2 * (route % 2), mirror, l, play, route / 2);
            auto &j = play.jobs.at(a.id);
            auto &w = j.windows.front();
            Vec vertex = std::next(j.route.begin())->second;
            auto &body = d.body;
            body.position = a.body.position;
            body.position[0] += cushion ? cushion : l.pitch.length / 2;
            body.travel.angle = body.gaze.angle = body.torso.angle =
                std::numbers::pi;
            Limits kr(a.ratings, l.p), kd(d.ratings, l.p);
            auto q = solve_cut(a.body.position, vertex, w.place, 0, kr);
            prism::Core core(m, seed);
            core.ref.state.offence = "A";
            core.ref.state.phase = prism::Phase::Live;
            core.ref.state.snapped = 0;
            core.ref.state.drive = 30 * second;
            core.minds.at(a.id).own.play = play;
            Motor run, cover;
            run.action.family = Family::Run;
            run.action.play = a.id;
            run.action.route_seconds = double(w.opens) / second;
            cover.attack = -1;
            cover.action.family = Family::Mark;
            cover.action.partner = cover.attention = a.id;
            cover.command = {std::numbers::pi, std::numbers::pi,
                             std::numbers::pi, Mode::Forward, 0};
            run.feet.support=foot;
            run.allow_sell=rl && allow;
            cover.read_chest=!std::getenv("CX_BLIND");
            contact::Arena arena(m,seed);
            auto &attack=arena.players[0], &defend=arena.players[1];
            bool contacted=false;
            contact::replan(attack);
            contact::replan(defend);
            auto clocks = l.c.clocks(d.ratings);
            std::array<int,5> planned{};
            Tick next = clocks.reaction;
            double low = 1e6, high = 0, near = 1e6;
            for (Tick t = 0; t < w.opens; t += ms) {
              core.step(m);
              // No ball in CV1. Discard the obligatory match placeholder before
              // sensory delivery.
              for (auto &[id, mind] : core.minds)
                for (auto &frame : mind.frames)
                  frame.ball.reset();
              auto va = core.view(m, a), vd = core.view(m, d);
              check(vd.own.play.jobs.empty(), "CV1 defender got the route");
              run.action.target = j.route.upper_bound(t)->second;
              run.run_route(va, l, kr, a.id);
              if (rl) run.offer(va,kr);
              if (t >= next && vd.memory.tracks.contains(a.id)) {
                auto &z = vd.memory.tracks.at(a.id);
                Vec x = add(z.position,
                            scale(z.velocity, double(clocks.cadence) / second));
                auto &build = vd.others.at(a.id).build;
                auto toward = sub(Vec{l.pitch.length, l.pitch.width / 2, 0}, x);
                double reach = build[1] - l.c.shoulder * build[0];
                cover.action.target =
                    add(x, scale(toward, std::min(reach, l.r["mark_distance"]) /
                                             norm(toward)));
                auto h = bearing(sub(cover.action.target, body.position));
                cover.command = {h, h, h};
                next = t + clocks.cadence;
              }
              if (t >= clocks.reaction) {
                if (rep==0 && !vd.memory.tracks.contains(a.id) && t==clocks.reaction) {
                  auto twin=cover; auto hidden=m;
                  hidden.roster[0].body.torso.angle+=std::numbers::pi;
                  twin.track(core.view(hidden,d),l,t);
                  cover.track(vd,l,t);
                  check(twin.command.direction==cover.command.direction && twin.command.drive==cover.command.drive,"hidden shoulder");
                } else cover.track(vd,l,t);
              }
              attack.d.spent = defend.d.spent = 0;
              run.stride(attack, t, l, kr, run.command);
              cover.stride(defend, t, l, kd, cover.command);
              if (cover.matching) {
                std::string_view mode=cover.movement_mode;
                ++planned[mode=="hold"?0:mode=="back"?1:mode=="shuffle"?2:mode=="open"?3:4];
              }
              if (rl) {
                arena.step(t);
                contacted |= !arena.contacts.empty();
              }
              a.body = attack.a.body;
              body = defend.a.body;
              auto speed = norm(a.body.velocity);
              if (low > 1e5)
                high = std::max(high, speed);
              if (run.command.drive < 0 || run.turning || low < 1e5)
                low = std::min(low, speed);
              near = std::min(near, distance(a.body.position, vertex));
            }
            if(cushion && !rl)
              feet.row(seed,route,rating/10.,planned[0],planned[1],planned[2],planned[3],planned[4]);
            auto gap = sub(body.position, a.body.position);
            if(rl) {
              double miss=distance(a.body.position,w.place);
              // Net open metres after the route correction still required.
              double usable=norm(gap)-miss;
              rlrows.row(seed,route,mirror,cushion,rating/10.,foot,allow,norm(gap),
                         contacted,run.sales,run.sell_net,miss,usable);
            }
            rows.row(seed, route, mirror, cushion, rating / 10., w.opens / ms,
                     norm(gap), gap[0] >= 0, gap[0],
                     d.body.standing_reach - l.c.shoulder * d.body.height, near,
                     low > 1e5 ? norm(a.body.velocity) : low, high,
                     norm(a.body.velocity), distance(a.body.position, w.place),
                     q.advance, q.entry, (w.opens - q.arrival) / ms);
          }
        }
}
} // namespace labs6
