#include "live.hpp"
namespace labs6 {
// Reduced possession fixture. Impose a run, wrap or punch as in C8/C9.
// The Archer still gets only delayed §3a views, on his own clock.
void drives(Match base, const League &l, const Path &out) {
  using namespace contact::tests;
  CSV results(out / "drives.csv",
              "seed,play,start_x,tackles_before,ms,metres,action,tackle,strip,"
              "change,arrows,freezes,arrows_left,points_left,end");
  CSV head(out / "drive_heads.csv",
           "seed,play,ms,actor,target,state,impulse_Ns,head_delta_v");
  lab_id = "drives";
  for (int seed = 1; seed <= 16; seed++) {
    auto m = match(base, 220, 200);
    m.roster.push_back(athlete(base, "A", 200, seed % 2 ? 1. : .7));
    auto &runner = m.roster[1];
    auto &stop = m.roster[0];
    auto &bow = m.roster[2];
    stop.role = runner.role = "field";
    bow.id = "A:12";
    bow.role = "Archer";
    bow.body.position = {-m.field.setback, 50, m.field.platform_height};
    m.situation.budget[0] = {int(l.r["arrows"]), int(l.r["points_reg"])};
    m.situation.personnel.clear();
    for (auto &a : m.roster)
      m.situation.personnel.push_back({{}, a.id, a.team, a.role, true});
    auto roster = m.roster;
    Cycle cycle(seed);
    prism::Core core(m, seed);
    Agent mind(l, {bow.id, bow.role, 1}, seed, bow.ratings);
    Agent twin(l, {bow.id, bow.role, 1}, seed, bow.ratings);
    contact::Player user{bow};
    double line = 55;
    for (int play = 1; play <= l.law.tackles; play++) {
      bool punch = play == 2 && seed % 4 >= 2;

      double speed = 2, approach = 4;
      auto &ref = core.ref;
      ref.whistle("B", runner.id, stop.id, play == 1);
      runner.body = roster[1].body;
      stop.body = roster[0].body;
      runner.body.pose = punch ? Pose::Extended : Pose::Tucked;
      runner.body.position = {line, 50, 0};
      stop.body.position = {line - (punch ? 1 : .82) - (speed + approach), 50,
                            0};
      runner.body.velocity = {-speed, 0, 0};
      stop.body.velocity = {approach, 0, 0};
      Vec offset = punch ? Vec{-.35, .30, 1.7} : Vec{.35, .22, 1.45};
      if (punch) {
        reach(stop.body, add(stop.body.position, {.65, .30, 1.7}));
        stop.body.parts[size_t(Part::RHand)].velocity = {25, 0, 0};
      } else {
        for (int sign : {-1, 1}) {
          auto z =
              centre(at(anatomy(runner.body, l.law), contact::Site::Upper))[2];
          reach(stop.body, add(stop.body.position, {.70, sign * .06, z}),
                sign < 0);
        }
      }
      m.ball.holder = runner.id;
      m.ball.position = add(runner.body.position, offset);
      m.ball.velocity = runner.body.velocity;
      ref.hurry(runner.id);
      check(ref.release(true, true), "live carry");
      contact::Arena ar(m, seed);
      auto grip = stop.body.parts;
      ar.players[0].a.body.parts = roster[0].body.parts;
      ar.players[1].intent.controlled = !punch;
      Motor motor;
      Facts facts{bow.id, bow.role, 1};
      std::vector<Arrow> arrows;
      int launches = 0, hits = 0;
      bool terminal = false;
      for (Tick t = 0; t < l.c.drive_s * second; t += ms) {
        for (size_t j = 0; j < 2; j++)
          m.roster[j].body = ar.players[j].a.body;
        m.ball = ar.ball;
        core.step(m);
        facts.bow = motor.bow;
        auto v = core.view(m, bow);
        auto menu = mind.tick(v, facts);
        auto hidden = m;
        hidden.roster[1].body.position = {90, 91, 0};
        hidden.roster[1].ratings.set(Rating::Speed, .01);
        hidden.ball.position = {1, 1, 1};
        auto other = twin.tick(core.view(hidden, bow), facts);
        check(bool(menu) == bool(other), "drive hidden timer");
        if (menu) {
          boundary(*menu, *other);
          if (menu->choice.family == Family::ShootArrow) {
            auto launch =
                release_arrow(l, bow, runner, ref.state, motor.bow,
                              menu->choice, m.situation, cycle, false);
            if (launch) {
              arrows.push_back(*launch);
              launches++;
            }
          }
          motor.accept(*menu, user, ref.state.now, l, cycle);
        }
        std::erase_if(arrows, [&](auto &a) {
          if (ref.state.now < a.arrival)
            return false;
          hits += land_arrow(l, a, ref.state, m.situation, ar.players[1].a,
                             ar.ball.holder, t);
          return true;
        });
        // Prescribed decelerating approach, then the C8/C9 fixture.
        if (t < 2 * second) {
          double remaining = 1 - double(t + ms) / (2 * second);
          for (size_t j = 0; j < 2; j++) {
            auto &body = ar.players[j].a.body;
            auto start = j ? -speed : approach;
            body.velocity[0] = start * remaining;
            body.position[0] =
                (j ? runner : stop).body.position[0] +
                start * (remaining + double(ms) / (4 * second)) * l.law.dt;
          }
        }
        if (t + ms == 2 * second) {
          ar.players[0].a.body.parts = grip;
          ar.players[0].intent = {
              punch ? contact::Act::Punch : contact::Act::Wrap, true};
        }
        ar.ball.position = add(ar.players[1].a.body.position, offset);
        auto event_start = ar.events.size();
        std::array<Id, 3> state;
        for (size_t j = 0; j < ar.players.size(); ++j)
          state.at(j) = stance(ar.players[j]);
        ar.step(t);
        for (auto i = event_start; i < ar.events.size(); ++i) {
          auto &e = ar.events[i];
          if (e.name != "head contact")
            continue;
          for (auto &v : ar.players)
            if (v.a.id == e.target) {
              head.row(seed, play, t / ms, e.actor, e.target,
                       state.at(&v - ar.players.data()), e.impulse,
                       e.head_delta_v);
            }
        }
        bool lost = ar.ball.holder.empty(), down = ar.players[1].d.grounded;
        if (!down && !lost && !hits && ref.state.drive > 0)
          continue;
        bool tackle = has(ar, "tackle");
        auto &budget = m.situation.budget[0];
        bool change = ar.turnover || ref.state.drive <= 0;
        results.row(seed, play, line, m.situation.tackles, t / ms,
                    line - ar.players[1].a.body.position[0],
                    punch ? "punch" : "wrap", tackle, lost, change, launches,
                    hits, budget.arrows, budget.points,
                    hits          ? "freeze"
                    : lost        ? "loose"
                    : ar.turnover ? "turnover"
                    : tackle      ? "tackle"
                    : down        ? "ground"
                                  : "clock");
        line = ar.ball.position[0];
        m.situation.tackles = ar.tackles;
        terminal = change || !tackle;
        break;
      }
      if (terminal)
        break;
    }
  }
}
} // namespace labs6
