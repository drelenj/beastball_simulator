#include <ctime>
// H7 matched load. The live carrier and opponents choose each tick. A scripted
// movement rail keeps the field populated and avoids measuring dead time.
#include "../decision/fixture.hpp"
#include <chrono>
using namespace labs6;
int main(int argc, char **argv) {
  auto startup = std::clock();
  bool front=argc>4 && std::string(argv[4])=="front";
  int repeats=argc>5?std::stoi(argv[5]):30;
  auto base = load_match(argv[1]);
  League l(base, argv[2]);
  CSV out(argv[3], "seconds,wall_s,decisions,players,decisions_per_player_s,startup,cpu_s");
  for (Id team : {"A", "B"})
    for (int i = 0; i < 11; i++) {
      auto a = athlete(base, team);
      a.id = team + ":" + std::to_string(10 + i);
      a.role = "field";
      a.body.position = {base.field.length * (team == "A" ? .4 : .6),
                         base.field.width * (i + 1) / 12, 0};
      if(front && team=="A" && i!=5) {
        int lane=i-(i>5);
        a.body.position[0]+=4.+10.*lane/9.;
        a.body.position[1]=base.field.width/2+(lane-4.5)*1.4;
      }
      a.body.torso.angle = a.body.gaze.angle = a.body.travel.angle =
          team == "A" ? 0 : std::numbers::pi;
      a.body.pose = i == 5 && team == "A" ? Pose::Tucked : Pose::Empty;
      base.roster.push_back(a);
    }
  base.situation.possession = "A";
  base.ball.holder = base.roster[5].id;
  base.ball.position = base.roster[5].body.position;
  base.ball.position[2] += base.roster[5].body.com_height;
  std::ofstream log(std::string(argv[3])+".choices");
  auto start=std::clock();
  int count = 0;
  auto begin = std::chrono::steady_clock::now();
  for (int scene = 0; scene < repeats; scene++) {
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
        if (auto menu=policies[i].tick(v, facts[i])) {
          auto &q=menu->choice;
          log<<scene<<" "<<tick<<" "<<i<<" "<<int(q.family)<<" "<<q.partner<<" "<<int(q.arc)<<" "<<int(q.request.style)<<" "<<q.target[0]<<" "<<q.target[1]<<" "<<q.target[2]<<"\n";
          ++count;
        }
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
  out.row(repeats*2, duration,count,22,count/(44.*repeats),double(start-startup)/CLOCKS_PER_SEC,double(std::clock()-start)/CLOCKS_PER_SEC);
}
