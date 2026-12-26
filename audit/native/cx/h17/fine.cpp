#include "spotfine.hpp"
using namespace labs6;
int main() {
  auto m = load_match("engine/rules/section13.txt");
  League l(m, "engine/rules/epv-v2.txt");
  auto a = athlete(m, "A");
  Throwing arm{l.p};
  a.body.pose = Pose::Loaded;
  auto z = 1.4 - arm.release_arm(a.body, Style::Over, false).tip[2];
  for (int r = 5; r <= 10; r++)
    for (double v : {0., 4.25})
      for (double d : {5., 10., 15., 20., 25., 30., 35., 40.})
        for (double y : {0., 4.}) {
          a.ratings.set(Rating::ThrowPower, r / 10.);
          a.body.velocity = {v, 0, 0};
          auto s = spot::Inverse{l.flight,  arm, a,          {d, 0, z},
                                 {0, y, 0}, 1.,  Style::Over}
                       .solve();
          std::cout << r << ',' << v << ',' << d << ',' << y << ',' << s.reason
                    << ',' << s.need << ',' << s.limit << '\n';
        }
}
