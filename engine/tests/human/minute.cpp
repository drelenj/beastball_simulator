// H7 matched load. The live carrier and opponents choose each tick. A scripted
// movement rail keeps the field populated and avoids measuring dead time.
#include "../decision/fixture.hpp"
#include <chrono>
using namespace labs6;
int main(int argc, char **argv) {
  auto base = load_match(argv[1]);
  League l(base, argv[2]);
  CSV out(argv[3], "seconds,wall_s,decisions,players,decisions_per_player_s");
  for (Id team : {"A", "B"})
    for (int i = 0; i < 11; i++) {
      auto a = athlete(base, team);
      a.id = team + ":" + std::to_string(10 + i);
      a.role = "field";
      a.body.position = {base.field.length * (team == "A" ? .4 : .6),
                         base.field.width * (i + 1) / 12, 0};
      a.body.torso.angle = a.body.gaze.angle = a.body.travel.angle =
          team == "A" ? 0 : std::numbers::pi;
      a.body.pose = i == 5 && team == "A" ? Pose::Tucked : Pose::Empty;
      base.roster.push_back(a);
    }
  base.situation.possession = "A";
  base.ball.holder = base.roster[5].id;
  base.ball.position = base.roster[5].body.position;
  base.ball.position[2] += base.roster[5].body.com_height;
  int count = 0;
  auto begin = std::chrono::steady_clock::now();
  for (int scene = 0; scene < 30; scene++) {
    auto m = base;
    prism::Core core(m, scene);
    core.ref.whistle("A", "A:15", "B:15", true);
    core.ref.hurry("A:15");
    check(core.ref.release(true, true), "release");
    contact::Arena arena(m, scene);
    std::vector<Agent> policies;
    std::vector<Facts> facts;
    for (auto &a : m.roster) {
      facts.push_back(
          {a.id, a.role, a.team == "A" ? 1 : -1, a.id == m.ball.holder});
      policies.emplace_back(l, facts.back(), scene, a.ratings);
    }
    for (int tick = 0; tick < 2000; tick++) {
      core.step(m);
      for (size_t i = 0; i < m.roster.size(); i++) {
        auto &a = m.roster[i];
        auto v = core.view(m, a);
        if (policies[i].tick(v, facts[i]))
          count++;
        auto &b = a.body;
        b.velocity = {double(facts[i].attack) * m.field.length / 40, 0, 0};
        b.position = add(b.position, scale(b.velocity, l.law.dt));
        arena.players[i].a.body = b;
      }
      m.ball.position =
          add(m.roster[5].body.position, {0, 0, m.roster[5].body.com_height});
      arena.ball = m.ball;
      arena.step(tick * ms);
    }
  }
  auto duration =
      std::chrono::duration<double>(std::chrono::steady_clock::now() - begin)
          .count();
  out.row(60, duration, count, 22, count / 1320.);
}
