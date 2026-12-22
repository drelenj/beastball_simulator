#include "lab.hpp"
int main(int argc, char **argv) try {
  using namespace lab;
  std::cerr << "load_match\n";
  check(argc == 2, "rulebook");
  auto m = load_match(argv[1]);
  auto &p = m.standards;
  std::cerr << "build body\n";
  auto a = prototype(m), b = prototype(m, "B");
  b.role = "keeper";
  Cycle cycle(17);
  Handling h{p};
  Flight flight(m);
  auto mat = flight.material;
  auto y = m.field.width / 2;
  a.body.position = {m.field.length - 2, y, 0};
  b.body.position = a.body.position;
  std::cerr << "set frame\n";
  Vec pt = add(a.body.position, {.38,0,a.body.parts[size_t(Part::LArm)].from[2]});
  Attempt q{Action::Catch, Hold::Two, 0, true, false, pt};
  State ball{pt, {10, 0, 0}};
  Tick now = 350 * ms;
  std::cerr << "A contact\n";
  auto left = h.contact(a, q, ball, now, mat);
  std::cerr << "B contact\n";
  auto right = h.contact(b, q, ball, now, mat);
  if (!left || !right || left->chance != right->chance) {
    std::cerr << std::setprecision(17) << "contact "
              << (left ? left->chance : -1) << " "
              << (right ? right->chance : -1) << " ball " << ball.p[0] << " "
              << ball.p[1] << " " << ball.p[2] << " intent " << q.target[0]
              << " " << q.target[1] << " " << q.target[2] << "\n";
    for (auto *player : {&a, &b}) {
      auto &body = player->body;
      std::cerr << player->id << " H " << body.height << " reach "
                << body.standing_reach << " pinned " << body.left_pinned
                << body.right_pinned << " diving " << body.diving << " prone "
                << body.prone << " angle " << body.torso.angle << " tilt "
                << body.dive_tilt << " window " << p["two_window"] << "\n";
      for (auto hand : h.arms(body, q)) {
        for (auto v : {hand.shoulder, hand.wrist, hand.tip, hand.velocity})
          std::cerr << v[0] << "," << v[1] << "," << v[2] << " ";
        std::cerr << "miss "
                  << norm(sub(scale(add(hand.tip, hand.wrist), .5), ball.p))
                  << "\n";
      }
    }
    throw std::runtime_error("universal ability");
  }
  std::cerr << "resolve\n";
  Window frame;
  auto last=now+Tick(p["simultaneous_ms"])*ms;
  for (auto t = now; t < last; t += ms) {
    left->at = t;
    check(!frame.sample(t, std::span(&*left, 1), mat, p, cycle),
          "reserve first contact");
  }
  right->at = last;
  auto both = frame.sample(right->at, std::span(&*right, 1), mat, p, cycle);
  if (!both) both=frame.sample(last+ms, {}, mat,p,cycle);
  check(both && both->first->at == now && both->rolled.size() == 2,
        "inclusive encounter");
  std::cerr << "swat\n";
  q.action = Action::Swat;
  auto tip = h.contact(a, q, ball, now, mat);
  check(bool(tip), "swat");
  auto live = frame.sample(now, std::span(&*tip, 1), mat, p, cycle);
  check(live && live->holder.empty() && live->rolled.empty() &&
            live->ball.v[0] < 0,
        "swat first");
  std::cerr << "witness\n";
  Credit shot{"A", "A:original", {0, y, 0}, 0};
  shot.touch(*live->first);
  shot.touch(*right);
  check(!shot.crossing(m, second, 1, {m.field.length, y, m.field.goal_radius},
                       cycle),
        "partial ball");
  check(shot.crossing(m, second, 1, {m.field.length, y, 1}, cycle) &&
            cycle.witnesses.size() == 1 &&
            cycle.witnesses[0].state.at("points") == 7 &&
            cycle.witnesses[0].actor == a.id,
        "offensive touch witness");
  // Every actor can leave the ball. A swat can reach beyond a one-hand catch.
  std::cerr << "capture window\n";
  q.action = Action::Leave;
  check(!h.contact(a, q, ball, now, mat), "leave");
  q.hold = Hold::One;
  ball.p[1] += .117;
  q.action = Action::Catch;
  check(!h.contact(a, q, ball, now, mat), "outside one hand");
  q.action = Action::Swat;
  check(bool(h.contact(a, q, ball, now, mat)), "swat window");
  // Unforced roll and stationary rest are valid without a new bounce.
  State rest{{0, 0, mat.diameter / 2}, {}};
  check(flight.advance(rest, 1).p == rest.p, "rest");
} catch (const std::exception &e) {
  std::cerr << "CX-3 SPEC failed: " << e.what() << '\n';
  return 1;
}
