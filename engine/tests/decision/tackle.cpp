#include "../contact/lab.hpp"
using namespace cx;
using namespace cx::contact;
using namespace cx::contact::tests;
int main(int argc, char **argv) {
  if (argc != 3)
    return 2;
  auto base = load_match(argv[1]);
  CSV table(argv[2], "technique,angle,holder_kg,carrier_kg,strength,carrier_"
                     "strength,speed,grip_ms,ground_ms,tackle");
  // Same torso acquisition as C9, with the holder's velocity oblique to
  // the runner. No preferred direction in the grid.
  for (auto action : {Act::Drive, Act::Contain, Act::Wrap})
    for (int angle : {-45, 0, 45})
      for (double mass : {base.standards["mass05"], base.standards["mass50"], base.standards["mass95"]})
        for (double target : {base.standards["mass25"],base.standards["mass75"]})
          for (double strength : {.4, .7, 1.})
            for (double opponent : {.5, .9})
              for (double speed : {0.,1.,2.,3.,4.,5.,6.,7.}) {
                auto m = match(base, mass, target);
                auto &a = m.roster[0], &b = m.roster[1];
                a.body.position = {-.60, 0, 0};
                auto goal = centre(at(anatomy(b.body, Law(m)), Site::Upper));
                goal[0] = -.09;
                for (bool side : {false, true}) {
                  goal[1] = side ? -.06 : .06;
                  reach(a.body, goal, side);
                }
                a.body.velocity =
                    air::scale(air::direction(angle * air::deg, 0), speed);
                b.body.velocity = {speed, 0, 0};
                a.ratings.set(Rating::Strength, strength);
                a.ratings.set(Rating::Tackling, strength);
                b.ratings.set(Rating::Strength, opponent);
                m.ball.position = {.26, .16, 1.06};
                Arena arena(m);
                arena.players[0].intent = {action, true};
                Tick grip = -1, ground = -1;
                for (Tick t = 0; t < second && arena.live; t += ms) {
                  if (action == Act::Contain && t >= 100 * ms)
                    arena.players[0].intent.act = Act::Drive;
                  for (auto &p : arena.players)
                    p.a.body.position =
                        air::add(p.a.body.position,
                                 air::scale(p.a.body.velocity, arena.law.dt));
                  arena.ball.position = air::add(
                      arena.players[1].a.body.position, m.ball.position);
                  arena.step(t);
                  if (grip < 0 && arena.pair(0, 1).hold.active)
                    grip = t / ms;
                  if (arena.players[1].d.grounded && ground < 0)
                    ground = t / ms;
                }
                table.row(action == Act::Drive     ? "drive"
                          : action == Act::Contain ? "contain_drive"
                                                   : "wrap",
                          angle, mass, target, strength, opponent, speed, grip,
                          ground, has(arena, "tackle"));
              }
}
