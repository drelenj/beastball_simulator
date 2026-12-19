#include "labs.hpp"
namespace vision {
// Exercise invalidation independently of the stationary P10 fixture. The
// reference discards the whole scene and every ray at each capture.
static void changing_scene(Match m) {
  m.roster = {athlete(m, "A:eye"), athlete(m, "B:blocker"),
              athlete(m, "B:far")};
  auto &eye = m.roster[0], &block = m.roster[1], &far = m.roster[2];
  block.body.position = {5, 0, 0};
  far.body.position = {10, 0, 0};
  m.ball.position = {13, 0, 2};
  Scene live(m, false);
  Rays rays;
  Noise noise(m.standards, 1 - skill(eye.ratings, Rating::Clarity));
  Random a("cx4b/projection"), b("cx4b/projection");
  auto verify = [&]() {
    live.bind(m);
    live.refresh();
    Camera c(eye, m.standards);
    auto i = live.index(eye.id);
    rays.project(live, i, c, m.ball.position, noise);
    for (size_t j = 0; j < live.roster.size(); ++j)
      if (j != i)
        check(rays.targets[j].mask == live.visible(c, i, j),
              "grouped rays disagree with three independent rays");
    Frame actual;
    expose(actual, m, live, i, 0, {}, a, c, noise, rays);
    auto fresh = capture(m, Scene(m), eye, 0, {}, b);
    check(actual.ball == fresh.ball &&
              actual.ball_detail == fresh.ball_detail &&
              actual.anonymous == fresh.anonymous &&
              actual.seen.size() == fresh.seen.size(),
          "ray refresh");
    for (auto &[id, x] : fresh.seen) {
      auto &y = actual.seen.at(id);
      check(x.track == y.track && x.build == y.build, "stale subject");
    }
  };
  verify();
  check(!rays.targets[live.index(far.id)].mask, "blocked");
  auto epoch = live.revision;
  far.body.velocity = {1, 2, 3};
  verify();
  check(epoch == live.revision, "unchanged geometry");
  block.body.position[1] = 4;
  verify();
  check(rays.targets[live.index(far.id)].mask == Full, "opened");
  m.ball.position[1] = 7;
  verify();
  eye.body.gaze.angle = std::numbers::pi;
  verify();
  eye.body.gaze.angle = 0;
  verify();
  block.body.torso.angle = 1;
  verify();
  block.body.diving = true;
  block.body.dive_tilt = .7;
  block.body.dive_axis = {0, 1, 0};
  verify();
  block.body.parts[size_t(Part::Torso)].radius = 5;
  verify();
  std::swap(block, far);
  verify();
  // Move both a blocker and the observer through grazing sight lines.
  Random sample("CX5C/optics");
  block = athlete(m, block.id);
  far = athlete(m, far.id);
  for (int i = 0; i < 1024; ++i) {
    far.body.position = {10, 0, sample.random()};
    eye.body.position[2] = sample.random();
    block.body.position = {sample.random() * 12, 2 * sample.random() - 1,
                           sample.random()};
    block.body.torso.angle = sample.random() * std::numbers::pi;
    verify();
  }
}
void optical(Match m, const Path &out) {
  changing_scene(m);
  auto &p = m.standards;
  m.roster = {athlete(m, "A:eye", 2), athlete(m, "B:near", 1.9),
              athlete(m, "B:far", 3.5)};
  auto &a = m.roster[0];
  auto &b = m.roster[1];
  auto &far = m.roster[2];
  b.body.position = {5, 0, 0};
  far.body.position = {10, 0, 0};
  Random r("CX4/optical");
  auto frame = [&]() {
    return capture(m, Scene(m), a, 0, {{far.id, Cue::FullDraw}}, r);
  };
  // Ray to the lower torso intersects the short head capsule.
  auto tall = frame().seen.at(far.id);
  check(tall.track.parts == (Head | Upper) && !tall.build &&
            tall.cue == Cue::FullDraw,
        "partial");
  far = athlete(m, "B:far", 1.9);
  far.body.position = {15, 0, 0};
  check(!frame().seen.contains(far.id), "occluded");
  m.ball.position = {14, 0, 1.75};
  check(!frame().ball, "blocked ball");
  CSV edges(out / "sight.csv", "rating,half_deg,radar_m,partial_mask");
  for (double rating : ratings) {
    a.ratings.set(Rating::Vision, rating);
    a.ratings.set(Rating::Awareness, rating);
    Camera c(a, p);
    double half = 50 + 40 * rating, radar = 1.37 * (3 + 6 * rating);
    for (double sign : {-1, 1})
      for (double offset : {-.001, .001}) {
        b.body.position = scale(direction(sign * (half + offset) * deg, 0), 40);
        check(frame().seen.contains(b.id) == (offset < 0), "cone");
        b.body.position = {-radar - offset, 0, 0};
        m.ball.position = add(c.eye, {-radar / 3 - offset, 0, 0});
        auto f = frame();
        check(f.anonymous.size() == size_t(offset < 0) &&
                  !f.seen.contains(b.id) && f.ball.has_value() == (offset < 0),
              "radar");
        if (!f.anonymous.empty())
          check(!f.anonymous[0].parts && f.anonymous[0].team == "B",
                "anonymous");
      }
    edges.row(rating, c.half / deg, c.radar, tall.track.parts);
  }
  a.role = "Archer";
  a.body.position[2] = m.field.platform_height;
  b.body.position = {85, 0, 0};
  far.body.position = {5, 0, 0};
  check(frame().seen.contains(b.id), "platform");
  a.body.gaze.angle = std::numbers::pi;
  check(!frame().seen.contains(b.id), "archer behind");
  a = athlete(m, "A:eye");
  CSV bits(out / "optical_bits.csv", "clarity,distance,offset,raw_hash");
  CSV senses(out / "sensing.csv",
             "clarity,distance,offset,metric,n,expected,measured,mean,z");
  for (double clarity : ratings) {
    a.ratings.set(Rating::Clarity, clarity);
    Camera c(a, p);
    for (double distance : {5., 10., 20., 40., 60., 80.})
      for (double off : {0., .5, .9}) {
        double angle = off * c.half,
               edge = (1 + 2 * off * off) *
                      (angle <= p["fix_deg"] * deg ? p["k_fix"] : 1);
        auto aim = add(c.eye, scale(direction(angle, 0), distance));
        Stats bearing, range, gap;
        std::string bytes;
        for (int j = 0; j < 16000; j++) {
          auto x = sample(c, aim, {0, 0, -14}, edge, p, r);
          for (auto &vector :
               {x.position, x.velocity, x.variance, x.velocity_variance})
            bytes.append(reinterpret_cast<const char *>(vector.data()),
                         sizeof(double) * vector.size());
          auto d = sub(x.position, c.eye);
          bearing.add((std::atan2(d[1], d[0]) - angle) / deg);
          range.add(norm(d) - distance);
          gap.add(x.velocity[2] + 14);
        }
        bits.row(clarity, distance, off, sha256(bytes));
        auto test = [&](Id metric, Stats z, double expected) {
          senses.row(clarity, distance, off, metric, z.n, expected * edge,
                     z.sd(), z.mean(), z.z());
          z.test(expected * edge);
        };
        test("bearing_deg", bearing, .5 + 2 * (1 - clarity));
        test("range_m", range, distance * (.02 + .08 * (1 - clarity)));
        test("fall_mps", gap, 2.17 * (.3 + 1 - clarity) + .05 * 14);
      }
  }
  // The build channel is only available from a complete optical sighting.
  CSV body(out / "build.csv",
           "clarity,part,n,expected_fraction,observed_fraction,mean,z");
  b.body.position = {12, 5, 0};
  Scene view(m);
  Random body_rng("CX4/build");
  for (double clarity : ratings) {
    a.ratings.set(Rating::Clarity, clarity);
    Stats samples[3];
    for (int j = 0; j < 10000; j++) {
      auto seen =
          capture(m, view, a, 0, {}, body_rng).seen.at(b.id).build.value();
      samples[0].add(seen[0] / b.body.height - 1);
      samples[1].add(seen[1] / b.body.standing_reach - 1);
      samples[2].add(seen[2] / b.body.mass - 1);
    }
    for (int i = 0; i < 3; i++) {
      double sd = (i == 2 ? .08 : .03) * (2 - clarity);
      auto &v = samples[i];
      body.row(clarity, i, v.n, sd, v.sd(), v.mean(), v.z());
      v.test(sd);
    }
  }
  // Same new sighting after two different histories. Neither stale position can
  // change the velocity.
  Memory memory;
  Profiles profiles;
  for (Tick gap : {63 * ms, 500 * ms}) {
    memory.ball.emplace();
    memory.ball->position = {4, 0, 10};
    Frame f;
    f.at = gap;
    f.ball = sample(Camera(a, p), {10, 0, 2}, {0, 0, -14}, 1, p, r);
    memory.receive(f, profiles, a, p);
    check(memory.ball->velocity == f.ball->velocity, "velocity after gap");
  }
  CSV flight(out / "landing.csv",
             "technique,watcher,m,n,bias_along,bias_across,z_along,z_across,sd_"
             "along,sd_across,reference_sd_along,reference_sd_across,raw_along,"
             "raw_across,delayed_sd_along,delayed_sd_across");
  Flight law(m);
  Throwing motor{p};
  auto shooter = prototype(m);
  a.ratings.set(Rating::Clarity, .7);
  for (auto style : {Style::Over, Style::Side, Style::Touch, Style::Pitch}) {
    auto shot =
        motor.launch(shooter, {style, motor.cap(shooter, style), 0, 20 * deg})
            .ball();
    auto truth = law.ground(shot).before.p;
    for (int defender : {0, 1})
      for (double d : {5., 20., 40.}) {
        a.body.position = add(shot.p, {-d, defender ? d / 2 : 0., -shot.p[2]});
        Camera c(a, p);
        Stats x, y, rx, ry, dx, dy;
        for (int i = 0; i < 2000; i++) {
          auto estimate = sample(
              c, shot.p, shot.v,
              (1 + 2 * std::pow(c.angle(shot.p) / c.half, 2)) *
                  (c.angle(shot.p) <= p["fix_deg"] * deg ? p["k_fix"] : 1),
              p, r);
          auto q = estimate.position;
          q[2] = std::max(q[2], law.material.diameter / 2);
          auto expected = law.ground({q, estimate.velocity}).before.p;
          // Reconstruct a delayed decision from the same noisy frame.
          auto delivered = predict_ball(estimate, .063, law);
          auto raw = law.ground(delivered).before.p;
          dx.add(raw[0] - truth[0]);
          dy.add(raw[1] - truth[1]);
          auto landing = estimate_landing(estimate, law);
          x.add(landing[0] - truth[0]);
          y.add(landing[1] - truth[1]);
          rx.add(expected[0] - truth[0]);
          ry.add(expected[1] - truth[1]);
        }
        flight.row(int(style), defender ? "defender" : "receiver", d, x.n,
                   x.mean(), y.mean(), x.z(), y.z(), x.sd(), y.sd(), rx.sd(),
                   ry.sd(), rx.mean(), ry.mean(), dx.sd(), dy.sd());
        dx.test(rx.sd());
        dy.test(ry.sd());
        x.test(rx.sd());
        y.test(ry.sd());
      }
  }
}
} // namespace vision
