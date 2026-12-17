#include "lab.hpp"
namespace lab {
namespace {
void catch_grid(const Match &m, const std::filesystem::path &out) {
  Handling h{m.standards};
  auto a = prototype(m);
  auto mat = m.ball.material;
  CSV grid(out / "catch.csv",
           "catching,sighted,set,hold,air,balance,v50,measured,p0,p10,p20,p30,"
           "p40,p50,p60,p70,p80,p90,p100");
  for (double c : ratings)
    for (bool sighted : {false, true})
      for (bool set : {false, true})
        for (auto hold : {Hold::Two, Hold::One, Hold::Trap})
          for (bool air : {false, true})
            for (double balance : ratings) {
              a.ratings.set(Rating::Catching, c);
              a.ratings.set(Rating::Balance, balance);
              a.body.jump = air ? Jump::Airborne : Jump::Grounded;
              auto &torso = a.body.parts[size_t(Part::Torso)];
              Vec point = hold == Hold::Trap
                              ? scale(add(torso.from, torso.to), .5)
                              : Vec{.5, 0, torso.to[2]};
              Attempt q{Action::Catch, hold, 0, sighted, false, point};
              auto prob = [&](double speed) {
                auto hit = h.contact(a, q, {point, {-speed, 0, 0}},
                                     set ? 190 * ms : 189 * ms, mat);
                check(bool(hit), "capture");
                return hit->chance;
              };
              double expected = (21.7 + 43.4 * c) * (set && sighted ? 1 : .6) *
                                (hold == Hold::Two   ? 1
                                 : hold == Hold::One ? .6
                                                     : .5) *
                                (air ? .85 + .15 * balance : 1);
              double lo = 0, hi = 100;
              for (int i = 0; i < 50; i++) {
                double mid = (lo + hi) / 2;
                if (prob(mid) > .5)
                  lo = mid;
                else
                  hi = mid;
              }
              check(std::abs(hi / expected - 1) < .02, "measured v50");
              double last = 1;
              for (int i = 0; i <= 100; i++) {
                double v = prob(i);
                check(v < last &&
                          std::abs(v - 1 / (1 + std::exp((i - expected) /
                                                         (.1 * expected)))) <
                              1e-12,
                      "logistic catch");
                last = v;
              }
              grid.row(c, sighted, set,
                       hold == Hold::Two   ? "two"
                       : hold == Hold::One ? "one"
                                           : "trap",
                       air, balance, expected, hi, prob(0), prob(10), prob(20),
                       prob(30), prob(40), prob(50), prob(60), prob(70),
                       prob(80), prob(90), prob(100));
            }
  a = prototype(m);
  Vec pt = {.6, 0, a.body.parts[size_t(Part::Torso)].to[2]};
  for (auto pose : {Pose::Loaded, Pose::Empty, Pose::Braced, Pose::Tucked,
                    Pose::Exposed, Pose::Extended}) {
    a.body.pose = pose;
    for (auto hold : {Hold::One, Hold::Two}) {
      Attempt q{Action::Catch, hold, 0, true, false, pt};
      auto capture = [&](double d) {
        return h.contact(a, q, {add(pt, {d, 0, 0}), {-10, 0, 0}}, 200 * ms,
                         mat);
      };
      double radius = hold == Hold::One ? .12 : .20;
      check(capture(radius - 1e-8) && !capture(radius + 1e-8), "window");
      a.body.right_pinned = true;
      check(!capture(0), "pin");
      a.body.right_pinned = false;
      q.swing = {-10, 0, 0};
      check(std::abs(capture(0)->chance -
                     h.probability(0, h.capacity(a, hold, true, false))) <
                1e-14,
            "relative hand speed");
    }
  }
}
// A common descending lob. Athletes react to the same signal. Integrate
// once for each physical condition, then replay just the contact rolls.
Touch jump(Athlete a, const Match &m, double x, double y,
           Action action = Action::Catch, bool early = false, Tick delay = 0) {
  auto &p = m.standards;
  Handling h{p};
  Flight f(m);
  Limits limits(a.ratings, p);
  a.body.position = {x, y, 0};
  auto when = timing(a.ratings, p).reaction + delay;
  Attempt q{action, Hold::Two, early ? 0 : when, true,
            false,  {0, 0, 8}, {0, 0, 1}};
  if (action == Action::Swat)
    q.swing = {0, 0, 5};
  State s = {{0, 0, 15}, {0, 0, -27}};
  Command cmd;
  cmd.drive = 0;
  for (Tick time = 0; time < second; time += ms) {
    q.target = s.p; // Scenario supplies an ideal tracking reach.
    auto t = h.contact(a, q, s, time, f.material);
    if (t) {
      check(time >= when && a.body.jump == Jump::Airborne,
            "jump before contact");
      return *t;
    }
    cmd.jump = time == when;
    move(a.body, limits, cmd);
    s = f.free(s, f.dt);
  }
  throw std::runtime_error("no hand reach on jump ball");
}
// Supply the takeoff from the scenario. The descending segment begins
// half a second after the cue, so both athletes can launch before it.
struct Meet {
  Touch touch;
  Tick takeoff, commit;
  double apex_error_ms, hand_z;
};
Meet timed_jump(Athlete a, const Match &m, double x) {
  Handling h{m.standards};
  Flight flight(m);
  Limits l(a.ratings, m.standards);
  Tick commit = timing(a.ratings, m.standards).reaction;
  Attempt q{Action::Catch, Hold::Two, commit, true, false, {}, {0, 0, 1}};
  a.body.position = {x, 0, 0};
  constexpr Tick start = second / 2;
  State initial{{0, 0, 15}, {0, 0, -27}};
  auto apex = std::sqrt(2 * l.leap / l.gravity);
  // At what frame does the ball enter this athlete's hand envelope
  // at full elevation? Use the same live hand geometry as the contest.
  auto high = a;
  high.body.position[2] = l.leap;
  high.body.jump = Jump::Airborne;
  State s = initial;
  Tick at = start;
  for (; at < second; at += ms) {
    q.target = s.p;
    if (h.contact(high, q, s, at, flight.material))
      break;
    s = flight.free(s, flight.dt);
  }
  Tick launch = at - ms * std::llround(apex / flight.dt);
  check(at < second && launch >= commit, "timed launch after reaction");
  s = initial;
  Command cmd;
  cmd.drive = 0;
  for (Tick time = 0; time < second; time += ms) {
    if (time >= start) {
      q.target = s.p;
      if (auto t = h.contact(a, q, s, time, flight.material)) {
        double error = double(time - launch) / ms - apex / flight.dt;
        check(std::abs(error) <= .5 && a.body.jump == Jump::Airborne &&
                  time - commit >= std::llround(m.standards["set_s"] * second),
              "set hands, contact on nearest apex tick");
        auto hand = h.arms(a.body, q)[0];
        return {*t, launch, commit, error, (hand.tip[2] + hand.wrist[2]) / 2};
      }
      s = flight.free(s, flight.dt);
    }
    cmd.jump = time == launch;
    move(a.body, l, cmd);
  }
  throw std::runtime_error("unreachable timed jump");
}

void timed_contests(const Match &m, const std::filesystem::path &out) {
  CSV stats(out / "timed.csv",
            "change,actor_jump,rival_jump,actor_takeoff_ms,rival_takeoff_ms,"
            "actor_ms,rival_ms,actor_error_ms,rival_error_ms,actor_set_ms,"
            "rival_set_ms,actor_hand_z,rival_hand_z,actor_p,rival_p,seeds,"
            "actor,rival,live,both,actor_given_secured");
  auto a = prototype(m), b = prototype(m, "B");
  auto y = timed_jump(b, m, .5);
  for (bool raised : {false, true}) {
    if (raised)
      a.ratings.set(Rating::Jump, 1);
    auto x = timed_jump(a, m, -.5);
    std::array<Touch, 2> fixture{x.touch, y.touch};
    int mine = 0, theirs = 0, both = 0;
    for (int seed = 1; seed <= 2000; seed++) {
      Cycle c(seed);
      auto game = resolve(fixture, m.ball.material, m.standards, c);
      mine += game.holder == a.id;
      theirs += game.holder == b.id;
      both += game.secured.size() == 2;
    }
    auto set = [&](const Meet &z) {
      return (z.commit + std::llround(m.standards["set_s"] * second)) / ms;
    };
    stats.row(raised ? "Jump" : "symmetric", skill(a.ratings, Rating::Jump),
              skill(b.ratings, Rating::Jump), x.takeoff / ms, y.takeoff / ms,
              x.touch.at / ms, y.touch.at / ms, x.apex_error_ms,
              y.apex_error_ms, set(x), set(y), x.hand_z, y.hand_z,
              x.touch.chance, y.touch.chance, 2000, mine, theirs,
              2000 - mine - theirs, both, double(mine) / (mine + theirs));
  }
}

void scoring(const Match &m, Touch tip, Touch defender) {
  double y = m.field.width / 2;
  for (int end : {0, 1}) {
    auto point = [&](double d) {
      return Vec{end ? m.field.length - d : d, y, 2};
    };
    for (auto [d, expected] : {std::pair{2.99, 7},
                               {3., 2},
                               {9.99, 2},
                               {10., 3},
                               {19.99, 3},
                               {20., 4}}) {
      Credit shot{"A", "A:passer", point(40), 0};
      defender.ball.p = point(1);
      shot.touch(defender);
      check(shot.score(m, second, end).state.at("points") == 4,
            "deflection preserves band");
      tip.ball.p = point(d);
      shot.touch(tip);
      shot.touch(defender);
      auto w = shot.score(m, second, end);
      check(w.actor == tip.id && w.section == "5" && w.instant == second &&
                w.state.at("points") == expected,
            "tip resets credit");
      check(shot.score(m, second, end, true).state.at("points") == 7, "carry");
    }
  }
}
} // namespace
void contests(const Match &m, const std::filesystem::path &out) {
  catch_grid(m, out);
  timed_contests(m, out);
  auto a = prototype(m), b = prototype(m, "B"), c = a;
  c.id = "A:crowd";
  Touch left = jump(a, m, -.5, 0), right = jump(b, m, .5, 0),
        third = jump(c, m, 0, .5);
  check(left.at == right.at && left.chance == right.chance, "symmetric jump");
  auto swat = jump(a, m, -.5, 0, Action::Swat);
  auto &p = m.standards;
  auto mat = m.ball.material;
  auto play = [&](std::vector<Touch> contacts, int seed) {
    Cycle cycle(seed);
    return resolve(contacts, mat, p, cycle);
  };
  scoring(m, swat, right);
  for (auto gap : {10, 11}) {
    auto later = right;
    later.at = left.at + gap * ms;
    auto game = play({later, left}, 0);
    check(game.rolled.size() == (gap == 10 ? 2 : 1), "simultaneous edge");
  }
  // Same hands can play a live deflection. No artificial second-touch ban.
  auto miss = left;
  miss.chance = 0;
  auto rebound = play({miss}, 19);
  auto relative = sub(rebound.ball.v, miss.velocity);
  check(rebound.holder.empty() &&
            std::abs(norm(relative) -
                     .3 * norm(sub(miss.ball.v, miss.velocity))) < 1e-10 &&
            relative[2] >= norm(relative) * std::cos(30 * deg),
        "live cone");
  auto juggle = left;
  juggle.at += ms;
  juggle.chance = 1;
  juggle.ball = Flight(m).advance(rebound.ball, .001);
  check(play({juggle}, 19).holder == left.id, "juggle");
  CSV stats(out / "contest.csv",
            "change,actor_ms,rival_ms,actor_p,rival_p,actor_grip,rival_grip,"
            "seeds,actor,rival,third,live,both,actor_given_secured,relative_"
            "mps,committed_ms,ready");
  CSV samples(out / "streams.csv",
              "seed,secured,grip_winner,deflect_x,deflect_y,deflect_z,swat_x,"
              "swat_y,swat_z,yaw_x,yaw_y,pitch_z");
  for (int i = 1; i <= 2000; i++) {
    auto o = play({swat}, i);
    auto impulse = scale(sub(o.ball.v, swat.ball.v), mat.mass);
    check(norm(add(impulse, scale(sub(o.recoil, swat.velocity),
                                  p["hand_mass"]))) < 1e-10,
          "swat momentum");
    auto axis = unit(impulse);
    check(std::abs(dot(sub(o.ball.v, o.recoil), axis) +
                   .5 * dot(sub(swat.ball.v, swat.velocity), axis)) < 1e-10,
          "swat restitution");
    auto d = play({miss}, i);
    auto contest = play({left, right}, i);
    check(contest.holder == play({right, left}, i).holder, "input ordering");
    Cycle stream(i);
    auto &aim = stream.stream("throw.aim", a.id);
    auto &speed = stream.stream("throw.touch", a.id);
    auto v =
        Throwing{p}.launch(a, {Style::Over, 30, 0, .1}, &aim, &speed).world;
    samples.row(i, contest.secured.size(), contest.holder, d.ball.v[0],
                d.ball.v[1], d.ball.v[2], o.ball.v[0], o.ball.v[1], o.ball.v[2],
                v[0], v[1], v[2]);
  }
  auto series = [&](std::string label, std::vector<Touch> actors, Tick commit) {
    int mine = 0, his = 0, other = 0, live = 0, both = 0;
    for (int i = 1; i <= 2000; i++) {
      auto game = play(actors, i);
      if (game.holder == a.id)
        mine++;
      else if (game.holder == b.id)
        his++;
      else if (game.holder == c.id)
        other++;
      else
        live++;
      both += game.secured.size() > 1;
      if (label == "swat_first")
        check(game.rolled.empty(), "swat ends contest");
      if (label == "catch_first")
        check(game.rolled.size() == 1, "catch precedes swat");
    }
    auto u = actors[0], v = actors[1];
    stats.row(label, u.at / ms, v.at / ms, u.chance, v.chance, u.grip, v.grip,
              2000, mine, his, other, live, both,
              live < 2000 ? double(mine) / (2000 - live) : 0,
              norm(sub(u.velocity, u.ball.v)), commit / ms,
              u.at - commit >= std::llround(p["set_s"] * second));
  };
  auto when = timing(a.ratings, p).reaction;
  series("symmetric", {left, right}, when);
  for (auto [name, rating] : {std::pair{"Jump", Rating::Jump},
                              {"Catching", Rating::Catching},
                              {"Strength", Rating::Strength},
                              {"Balance", Rating::Balance},
                              {"Reaction", Rating::Reaction}}) {
    auto stronger = a;
    stronger.ratings.set(rating, 1);
    series(name, {jump(stronger, m, -.5, 0), right},
           timing(stronger.ratings, p).reaction);
  }
  auto early = a;
  early.ratings.set(Rating::Jump, 1);
  series("Jump_prepared", {jump(early, m, -.5, 0, Action::Catch, true), right},
         0);
  series("crowd", {left, right, third}, when);
  // Delay one participant's launch to reverse the ordering physically.
  auto lateCatch = jump(b, m, .5, 0, Action::Catch, false, 20 * ms);
  auto lateSwat = jump(a, m, -.5, 0, Action::Swat, false, 20 * ms);
  check(lateCatch.at > swat.at && lateSwat.at > right.at, "distinct touches");
  series("swat_first", {swat, lateCatch}, when);
  series("catch_first", {lateSwat, right}, when + 20 * ms);
}
} // namespace lab
