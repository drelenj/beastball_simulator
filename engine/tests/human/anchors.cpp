#include "../air/lab.hpp"
using namespace lab;
int main(int argc, char **argv) {
  auto m = load_match(argv[1]);
  const auto &p = m.standards;
  CSV gates(argv[2], "test,rating,result,low,high,status");
  auto gate = [&](Id name, double r, double x, double lo, double hi) {
    gates.row(name, r, x, lo, hi, x >= lo && x <= hi ? "PASS" : "FAIL");
  };
  Throwing arm{p};
  auto a = prototype(m);
  Flight flight(m);
  for (double r : {.65, .80, 1.}) {
    auto b = a;
    b.body.height = p["avg_height"];
    for (auto tag : {Rating::Speed, Rating::Acceleration, Rating::Agility,
                     Rating::Deceleration, Rating::Jump, Rating::ThrowPower})
      b.ratings.set(tag, r);
    Limits k(b.ratings, p);
    auto runner = b.body;
    int i = 0;
    while (runner.position[0] < 36.576 && i < 10000) {
      move(runner, k, {});
      ++i;
    }
    check(i < 10000, "sprint timeout");
    if (r != .65) {
      double aim = r == 1 ? 4.35 : 4.82;
      gate("sprint", r, i * k.dt, aim - .05, aim + .05);
    }
    auto jumper = b.body;
    double apex = 0;
    for (int j = 0; j < 2000; ++j) {
      Command c;
      c.jump = !j;
      c.drive = 0;
      move(jumper, k, c);
      apex = std::max(apex, jumper.position[2]);
    }
    if (r != .65) {
      double aim = r == 1 ? 1.17 : .83;
      gate("leap", r, apex, aim - .02, aim + .02);
    }
    auto cap = arm.cap(b, Style::Over);
    Request q{Style::Over, cap, 0, 0};
    auto standing = norm(arm.launch(b, q).relative);
    if (r == .8)
      gate("standing", r, standing, 23.5 - 1e-12, 23.5 + 1e-12);
    b.body.velocity = {k.top, 0, 0};
    q.mode = ThrowMode::Planted;
    gate("planted", r, norm(arm.launch(b, q).relative) / standing,
         1.075 - 1e-12, 1.075 + 1e-12);
  }
  // T2 standing full effort, including the clipped speed error.
  a.ratings.set(Rating::ThrowPower, 1);
  a.ratings.set(Rating::Touch, 1);
  Vec from = arm.release_arm(a.body, Style::Over, false).tip;
  Vec target = add(from, {18, 0, 0});
  auto q = aim(flight, p, from, target, arm.cap(a, Style::Over)).value();
  for (double r : {.4, .7, 1.}) {
    a.ratings.set(Rating::ThrowAccuracy, r);
    Cycle rng(1703);
    auto &angle = rng.stream("throw.aim", a.id),
         &speed = rng.stream("throw.touch", a.id);
    int hits = 0;
    for (int trial = 0; trial < 10000; trial++) {
      auto d = arm.launch(a, q, &angle, &speed);
      auto x = flight.plane(d.ball(), target[0]);
      hits += x && norm(sub(x->p, target)) <= .51;
    }
    gate("accuracy", r, hits / 10000.,
         r == 1    ? .95
         : r == .7 ? .4
                   : .15,
         r == 1    ? 1
         : r == .7 ? .5
                   : .25);
  }
}
