// One row per workbook athlete. Evaluate capacities with production maps.
#include "../contact/lab.hpp"
using namespace cx;
using namespace cx::contact;
int main(int argc, char **argv) {
  if (argc != 2)
    return 2;
  auto m = load_match(argv[1]);
  Law law(m);
  Player x{};
  auto &a = x.a;
  auto &b = a.body;
  b.pose = Pose::Tucked;
  std::cout << std::setprecision(17);
  while (std::cin >> b.height >> b.mass >> b.arm_span >> b.standing_reach) {
    for (auto r : {Rating::Speed, Rating::Acceleration, Rating::Deceleration,
                   Rating::Agility, Rating::Jump, Rating::Catching,
                   Rating::ThrowPower, Rating::Strength, Rating::Balance,
                   Rating::BallHandling, Rating::Tackling}) {
      double n;
      if (!(std::cin >> n))
        return 3;
      a.ratings.set(r, n);
    }
    build_body(b, m.standards);
    Limits k(a.ratings, m.standards);
    air::Handling h{m.standards};
    double v = h.capacity(a, air::Hold::Two, true, false);
    auto c = capture(law, x);
    std::cout << k.top << ' ' << k.drive << ' ' << k.brake << ' ' << k.side
              << ' ' << k.leap << ' ' << v << ' '
              << air::Throwing{m.standards}.cap(a, air::Style::Over) << ' '
              << skill(a.ratings, Rating::Strength) << ' ' << c.reach * c.omega
              << ' ' << grip(law, x, 1, true) << ' ' << security(law, x) << ' '
              << drive(law, x);
    for (int s = 0; s <= 40; s++)
      std::cout << ' ' << h.probability(s, v);
    std::cout << '\n';
  }
}
