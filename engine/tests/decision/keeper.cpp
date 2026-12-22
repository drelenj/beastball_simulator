#include "cx/solid.hpp"
#include "fixture.hpp"
#include "replay.hpp"
namespace labs6 {
namespace {
// Solve the lower, upper and single-floor roots independently. An absent
// bracket is recorded and does not add a miss to the Keeper denominator.
struct Launch {
  double angle;
  State ball;
};
std::array<std::optional<Launch>, 3> aim(const League &l, double x,
                                         double speed, double y, double z) {
  std::array<std::optional<Launch>, 3> result{};
  Vec source{l.pitch.length - x, l.pitch.width / 2, 1.9};
  double yaw = bearing({x, y, 0});
  auto test = [&](double angle) {
    State s{source, scale(direction(yaw, angle * deg), speed)};
    auto ground = l.flight.ground(s);
    bool bounce = ground.before.p[0] < l.pitch.length;
    auto end = l.flight.plane(bounce ? ground.after : s, l.pitch.length);
    return std::tuple{
        bounce, end ? end->p[2] - z : l.flight.material.diameter / 2 - z, s};
  };
  double step = .5;
  auto [prev, last, dummy] = test(-l.c.down_deg);
  for (double angle = -l.c.down_deg + step; angle <= l.c.up_deg;
       angle += step) {
    auto [floor, residual, state] = test(angle);
    if ((residual >= 0) != (last >= 0)) {
      int slot = floor ? 2 : residual >= 0 ? 0 : 1;
      double lo = angle - step, hi = angle;
      for (int j = 0; j < 32; j++) {
        double mid = (lo + hi) / 2;
        auto [bounce, d, s] = test(mid);
        if ((d >= 0) == (last >= 0))
          lo = mid;
        else
          hi = mid;
      }
      auto [actual, miss, trial] = test(hi);
      if (actual)
        slot = 2;
      if (std::abs(miss) < 1e-6 && !result[slot])
        result[slot] = Launch{hi, trial};
    }
    last = residual;
  }
  return result;
}
struct Stop {
  Id contact = "none";
  bool goal{};
  Tick first = -1, end{};
};
Stop trial(Match m, const League &l, State shot, double r, int seed,
           CSV *errors) {
  // Marginal medians of all 58 measured KPR rows in human-men-0.1.
  auto k = athlete(m, "B", 98.4, r);
  k.id = "B:11";
  k.role = "Keeper";
  auto &b = k.body;
  b.pose = Pose::Empty;
  b.height = 1.95;
  b.arm_span = 2.0185;
  b.standing_reach = 2.4675;
  build_body(b, l.p);
  b.torso.angle = b.gaze.angle = std::numbers::pi;
  b.position = {l.pitch.length - 1, l.pitch.width / 2, 0};
  m.roster = {k};
  m.situation.personnel = {{{}, k.id, k.team, k.role, true}};
  m.situation.possession = "A";
  m.ball.holder.clear();
  m.ball.position = shot.p;
  m.ball.velocity = shot.v;
  m.ball.spin = {};
  prism::Core core(m, seed);
  core.ref.whistle("A", "A:01", k.id, true);
  core.ref.hurry("A:01");
  check(core.ref.release(true, true), "K1 release");
  contact::Arena arena(m, seed);
  auto &u = arena.players.at(0);
  auto &ball = arena.ball;
  auto hidden = m;
  hidden.ball.position = {1, 2, 3};
  hidden.ball.velocity = {};
  hidden.roster[0].ratings.set(Rating::Strength, 0);
  Facts facts{k.id, k.role, -1};
  Agent agent(l, facts, seed, k.ratings), twin(l, facts, seed, k.ratings);
  Motor motor;
  motor.command.drive = 0;
  motor.command.gaze = motor.command.torso = b.gaze.angle;
  Limits limits(k.ratings, l.p);
  Cycle rng(seed);
  Handling h{l.p};
  contact::Solid solid(l.p);
  Stop out;
  Replay replay;
  for (Tick t = 0; t < second * l.c.drive_s; t += ms) {
    m.roster[0].body = u.a.body;
    m.ball = ball;
    core.step(m);
    auto view = core.view(m, m.roster[0]),
         shadow = core.view(hidden, m.roster[0]);
    facts.set_elapsed = motor.elapsed_set(t);
    auto next = agent.tick(view, facts), other = twin.tick(shadow, facts);
    check(bool(next) == bool(other), "K1 clock");
    if (next) {
      boundary(*next, *other);
      motor.accept(*next, u, t, l, rng);
    }
    auto copy = motor;
    motor.track(view, l, t, &agent.predictor.flight);
    copy.track(shadow, l, t, &twin.predictor.flight);
    check(copy.aim == motor.aim, "K1 tracking");
    motor.execute(u, t, l, limits);
    motor.stride(u, t, l, limits, motor.command);
    motor.place(u.a.body, t, l);
    auto prev = ball.position;
    arena.step(t);
    if (errors && out.first < 0)
      replay.push(l, u.a.body, ball.position, t, view.clocks.now,
                  agent.predictor.flight);
    // Solo contest, so no rival can enter the tie window.
    auto touch =
        h.contact(u.a, motor.attempt(u.a.body),
                  {ball.position, ball.velocity, ball.spin}, t, ball.material);
    auto pocket =
        contact::Pocket::approach(h, u.a, motor.attempt(u.a.body), ball, t);
    if (touch) {
      auto e =
          resolve(std::span<const Touch>(&*touch, 1), ball.material, l.p, rng);
      if (out.first < 0) {
        out.first = t;
        out.contact = "hand";
      }
      if (!e.holder.empty()) {
        if (errors)
          replay.write(l, k, seed, -1, nullptr, *errors);
        out.end = t;
        return out;
      }
      ball.position = e.ball.p;
      ball.velocity = e.ball.v;
      ball.spin = e.ball.spin;
    } else if (solid.resolve(arena, prev, Window{}, false, {&pocket, 1}) &&
               out.first < 0) {
      out.first = t;
      out.contact = "body";
    }
    if (ball.position[0] >= l.pitch.length || ball.velocity[0] <= 0 ||
        !norm(ball.velocity)) {
      if (errors)
        replay.write(l, k, seed, -1, nullptr, *errors);
      out.goal = Judge::end(m.field, prev, ball.position, 1, false, false,
                            false, false) == Judge::Goal;
      out.end = t;
      return out;
    }
  }
  throw std::logic_error("K1 timeout");
}
} // namespace
void keeper_lab(const Match &m, const League &l, const Path &out) {
  lab_id = "K1";
  CSV errors(out / "K1_error.csv", Replay::pathHeader);
  CSV rows(out / "K1.csv", "distance,speed,y,z,family,angle,rating,seed,touch,"
                           "save,goal,first_ms,end_ms");
  int seed = 0;
  for (int d = 15; d <= 65; d += 10)
    for (int v : {21, 25, 38, 51})
      for (Vec target : std::array<Vec, 5>{
               {{0, -2, 1}, {0, 0, .5}, {0, 0, 1.5}, {0, 0, 2.5}, {0, 2, 1}}}) {
        auto roots = aim(l, d, v, target[1], target[2]);
        for (int i = 0; i < 3; ++i) {
          Id family = std::array<Id, 3>{"hard", "lob", "bounce"}[i];
          auto &root = roots[i];
          ++seed;
          if (!root) {
            rows.row(d, v, target[1], target[2], family, "NA", "NA", seed,
                     "unbracketed", "NA", "NA", -1, -1);
            continue;
          }
          for (double r : lab::ratings) {
            auto s = trial(m, l, root->ball, r, seed, &errors);
            check(s.goal || s.first >= 0, "K1 untouched off frame");
            rows.row(d, v, target[1], target[2], family, root->angle, r, seed,
                     s.contact, !s.goal, s.goal,
                     s.first < 0 ? -1 : s.first / ms, s.end / ms);
          }
        }
      }
}

// Paired on-target shots at fixed release speed, with the standard solo K1
// observer, selector, movement, catch, solid and live deflection pipeline.
// Equal-area polar strata. Exclude points where any part would miss the goal.
void human_keepers(Match m, const Path &seed_file, const Path &out) {
  CSV rows(out / "keeper.csv",
           "radius,distance,rating,attempts,hand_first,body_first,saves,share,speed");
  for (double radius : {3., 2.5, 2.}) {
    m.field.goal_radius = radius;
    m.rules.values.at("goal_radius") = radius;
    League l(m, seed_file.string());
    for(double speed : {20.,rated(l.p, Rating::ThrowPower,.8),27.})
    for (int d : {5, 10, 15, 20}) {
      std::array<int, 3> hands{}, bodies{}, saves{};
      int attempts = 0;
      for (int i = 0; i < 24; ++i)
        for (int j = 0; j < 24; ++j) {
          double rad = std::sqrt((i + .5) / 24) *
                       (radius - m.ball.material.diameter / 2);
          double angle = (j + .5) * std::numbers::pi / 24;
          Vec target{m.field.length,
                     m.field.width / 2 +
                         rad * sine(std::numbers::pi / 2 + angle),
                     rad * sine(angle)};
          if (!goal(m.field, target[1], target[2],
                    m.ball.material.diameter / 2))
            continue;
          Vec from{m.field.length - d, m.field.width / 2, 1.9};
          auto state = l.flight.aim(from, target, speed).value();
          auto plane = l.flight.plane(state, target[0]).value();
          check(norm(sub(plane.p, target)) < 1e-5, "placed shot");
          ++attempts;
          int idx = 0;
          for (double rating : {.4, .7, 1.}) {
            if(speed!=rated(l.p,Rating::ThrowPower,.8) && rating!=.7){ ++idx; continue; }
            auto result = trial(m, l, state, rating, 24 * i + j + 1, nullptr);
            check(result.goal || result.first >= 0, "unopposed crossing");
            hands[idx] += result.contact == "hand";
            bodies[idx] += result.contact == "body";
            saves[idx] += !result.goal;
            idx++;
          }
        }
      int idx = 0;
      for (double rating : {.4, .7, 1.}) {
        if(speed==rated(l.p,Rating::ThrowPower,.8) || rating==.7) rows.row(radius, d, rating, attempts, hands[idx], bodies[idx],
                 saves[idx], double(saves[idx]) / attempts,speed);
        idx++;
      }
      rows.out.flush();
    }
  }
}
} // namespace labs6
