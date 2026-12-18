#include "labs.hpp"
namespace vision {
void cognition(Match m, const Path &out) {
  auto &p = m.standards;
  auto a = athlete(m, "A:1"), b = athlete(m, "B:2"), c = athlete(m, "A:3");
  Random r("CX4/beliefs");
  Flight law(m);
  CSV retention(out / "memory.csv", "focus,capacity,retention_s,age_s,drift_sd,"
                                    "measured,mean,sd_with_prediction");
  for (double rating : ratings) {
    a.ratings.set(Rating::Focus, rating);
    double life = .631 * (2 + 2 * rating);
    Tick drop = std::llround(life * second);
    Memory mem;
    Frame f;
    Profiles profiles;
    for (int i = 0; i < 31; i++)
      f.seen[std::to_string(i)].track.captured = i * ms;
    mem.receive(f, profiles, a, p);
    check(mem.tracks.size() == size_t(std::lround(20 + 8 * (rating - .7))) &&
              !mem.tracks.contains("0"),
          "capacity");
    size_t cap = mem.tracks.size();
    mem.tracks.clear();
    mem.tracks["1"] = {};
    mem.advance(drop, true, law, a, p, r);
    check(mem.tracks.size() == 1, "retention");
    mem.advance(drop + 1, true, law, a, p, r);
    check(mem.tracks.empty(), "expiry");
    mem.ball.emplace();
    mem.ball->position = {5, 0, 3};
    mem.advance(3 * second, true, law, a, p, r);
    check(bool(mem.ball), "live ball");
    for (double t : {0., .25, .5, 1., 1.5, 2., 2.5, 3.}) {
      Stats drift;
      double predicted = 0;
      for (int j = 0; j < 5000; j++) {
        Memory k;
        k.tracks["t"] = {};
        for (Tick now = 0; now <= Tick(t * second); now += 250 * ms)
          k.advance(now, true, law, a, p, r);
        if (t > life) {
          check(k.tracks.empty(), "age");
          break;
        }
        auto &u = k.tracks.at("t");
        for (double v : u.position)
          drift.add(v);
        predicted = std::sqrt(u.variance[0]);
      }
      double sd = (.3 + 1.2 * (1 - rating)) * 1.37 * std::sqrt(t);
      if (t > life) {
        retention.row(rating, cap, life, t, "expired", "", "", "");
        continue;
      }
      if (t > 0)
        drift.test(sd);
      check(std::abs(predicted * predicted - sd * sd -
                     std::pow(.475 * 44.3 * t * t / 2, 2)) < 1e-9,
            "covariance");
      retention.row(rating, cap, life, t, sd, drift.sd(), drift.mean(),
                    predicted);
    }
  }
  CSV predictions(out / "forecast.csv",
                  "anticipation,seconds,target_sd,reported_sd,cut_lateral_sd,"
                  "cut_lateral_bias,cut_forward_bias,straight_bias");
  Motion runner;
  runner.velocity = {8, 0, 0};
  Knowledge k;
  k.traits[size_t(Speed)] = {17, 1};
  for (double ant : ratings)
    for (int j = 1; j <= 10; j++) {
      double t = j / 10.;
      double expected = (.25 + .75 * (1 - ant)) * 44.3 * t * t / 2;
      auto pred = forecast(runner, j * 100 * ms, k, ant, p);
      Stats cuts;
      // Motors receive the same commands regardless of who watches.
      // Attribute physical turn residuals separately from forecast variance.
      Limits limits(b.ratings, p);
      double straight = 0, forward = 0;
      for (double side : {-1., 0., 1.}) {
        auto body = b.body;
        body.velocity = runner.velocity;
        for (int tick = 0; tick < 100 * j; tick++)
          move(body, limits,
               {side * 90 * deg, body.travel.angle, 0, Mode::Forward, 0});
        if (side == 0)
          straight = body.position[0] - pred.position[0];
        else {
          cuts.add(body.position[1] - pred.position[1]);
          forward += (body.position[0] - pred.position[0]) / 2;
        }
      }
      double sd = std::sqrt(pred.variance[1]);
      check(std::abs(sd / expected - 1) <= .1 &&
                std::abs(cuts.mean()) < 1e-12 && std::abs(straight) < 1e-10 &&
                std::abs(pred.position[0] - 8 * t) < 1e-12,
            "forecast");
      predictions.row(ant, t, expected, sd, cuts.sd(), cuts.mean(), forward,
                      straight);
    }
  Assignment route{{{second, {25, 20, 0}}}};
  auto along = forecast(runner, second, k, 1, p, &route);
  check(along.position[1] > 0 && std::abs(norm(along.position) - 17) < 1e-12,
        "plan prior");
  k.traits[size_t(Speed)].mean = 12;
  check(std::abs(norm(forecast(runner, second, k, 1, p, &route).position) -
                 12) < 1e-12,
        "capacity");
  Assignment bend{{{second / 2, {4, 0, 0}}, {second, {4, 5, 0}}}};
  check(forecast(runner, second, k, 1, p, &bend).position == Vec{4, 5, 0},
        "second route segment");
  runner.velocity = {-5, 0, 0};
  check(forecast(runner, second, k, 1, p, &route).position[0] == -5,
        "route contradiction");
  CSV start(out / "priors.csv",
            "trait,teammate_truth,practice_sd,measured,mean_error,opponent_"
            "mean,opponent_sd,after_build");
  Profiles opponent;
  opponent.start(a, b, p, r);
  opponent.start(a, a, p, r);
  check(opponent.known.size() == 1, "self");
  auto prior = opponent.known.at(b.id);
  opponent.see(b.id, {2.2, 2.8, 180}, a.team, p);
  opponent.see(b.id, {2.4, 3, 220}, a.team, p);
  auto adjusted = opponent.known.at(b.id);
  check(adjusted.build == Vec{2.3, 2.9, 200}, "build averaging");
  Capacities<Stats> sample;
  Capacities<double> actual = {22.352 * .7, 44.3 * .7, 30.9 * .7,
                               33.7 * .7,   3 * .7,    21.7 + 43.4 * .7,
                               67.06 * .7,  .7};
  for (int j = 0; j < 20000; j++) {
    Profiles home;
    home.start(a, c, p, r);
    auto fixed = home.known;
    home.start(a, c, p, r);
    check(home.known == fixed, "practice fixed");
    for (size_t i = 0; i < sample.size(); ++i) {
      auto belief = home.known.at(c.id).traits[i];
      check(belief.sd == prior.traits[i].sd / 4, "practice spread");
      sample[i].add(belief.mean - actual[i]);
    }
  }
  for (size_t i = 0; i < sample.size(); ++i) {
    auto v = prior.traits[i];
    sample[i].test(v.sd / 4);
    check(adjusted.traits[i].sd == v.sd && v.mean != adjusted.traits[i].mean,
          "opponent build");
    start.row(i, actual[i], v.sd / 4, sample[i].sd(), sample[i].mean(), v.mean,
              v.sd, adjusted.traits[i].mean);
  }
  CSV post(out / "posterior.csv",
           "trait,instinct,events,truth,mean,uncertainty");
  for (auto trait : {Speed, Ability::Arm, Ability::Catch}) {
    auto ix = size_t(trait);
    auto base = prior.traits[ix];
    double truth = base.mean + base.sd;
    double prev = base.mean;
    for (double instinct : ratings) {
      Profiles obs;
      obs.known.emplace(b.id, prior);
      // Paired catches/drops at v50 and increasingly demanding submaximal
      // efforts.
      for (int i = 0; i <= 100; i++) {
        auto v = obs.known.at(b.id).traits[ix];
        if (i == 0 || i == 10 || i == 50 || i == 100)
          post.row(ix, instinct, i, truth, v.mean, v.sd);
        if (i == 10) {
          check(v.mean > prev, "instinct");
          prev = v.mean;
        }
        if (i == 100) {
          check(std::abs(v.mean - truth) < base.sd && v.sd < base.sd,
                "learning");
          break;
        }
        double noise = 2.17 * .6 + .05 * truth;
        double attempt = trait == Ability::Catch
                             ? truth
                             : truth - (1 - i / 100.) * base.sd * 4;
        obs.learn(b.id, {trait, attempt, noise, i % 2 == 0}, instinct, p);
      }
    }
  }
  auto record = opponent;
  record.learn(b.id, {Speed, 21, 2}, 1, p);
  auto first = record.known;
  for (int repeat = 0; repeat < 100; repeat++)
    record.learn(b.id, {Speed, 21, 2}, 1, p);
  check(first == record.known, "a repeated bound adds no information");
  // Optical event hooks require a delivered sighting of both ball and player.
  Memory obs;
  Frame f;
  auto &reading = f.seen[b.id];
  reading.track.velocity_variance.fill(1);
  reading.cue = Cue::ThrowRelease;
  f.ball.emplace();
  f.ball->velocity = {60, 0, 0};
  auto before = opponent.known;
  obs.receive(f, opponent, a, p);
  check(opponent.known == before, "hidden throw");
  f.ball_detail = true;
  obs.receive(f, opponent, a, p);
  check(opponent.known.at(b.id).traits[size_t(Ability::Arm)].mean >
            before.at(b.id).traits[size_t(Ability::Arm)].mean,
        "throw evidence");
}
} // namespace vision
