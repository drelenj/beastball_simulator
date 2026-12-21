#include "../../src/throw_motor.hpp"
#include "lab.hpp"
namespace lab {
constexpr Style styles[] = {Style::Over, Style::Side, Style::Touch,
                            Style::Pitch};
constexpr const char *labels[] = {"over", "side", "extended", "pitch"};
void releases(const Match &m, const std::filesystem::path &out,
              const char *roster) {
  auto &p = m.standards;
  Throwing t{p};
  auto a = prototype(m);
  CSV data(out / "bodies.csv", "id,style,point_x,point_y,point_z,arm_m,cap");
  std::ifstream bodies(roster);
  std::string id;
  int count = 0;
  while (bodies >> id) {
    double tp;
    auto &b = a.body;
    check(bool(bodies >> b.height >> b.mass >> b.arm_span >> b.standing_reach >>
               tp),
          "body row");
    a.ratings.set(Rating::ThrowPower, tp);
    build_body(b, p);
    ++count;
    for (auto s : styles) {
      auto arm = t.release_arm(b, s, false), left = t.release_arm(b, s, true);
      double length = (b.arm_span - p["shoulder_width"] * b.height) / 2;
      check(std::abs(norm(sub(arm.tip, arm.shoulder)) - length) < 1e-12 &&
                arm.tip[1] == -left.tip[1],
            "bilateral arm segments");
      double h = arm.shoulder[2], hip = b.parts[size_t(Part::Torso)].from[2];
      check(s == Style::Over ? (arm.tip[2] > h && arm.tip[0] > 0)
            : s == Style::Side
                ? (arm.tip[2] == h && arm.tip[1] > arm.shoulder[1])
            : s == Style::Pitch ? std::abs(arm.tip[2] - hip) < 1e-12
                                : (arm.tip[2] > hip && arm.tip[2] < h),
            "release landmark");
      data.row(id, labels[int(s)], arm.tip[0], arm.tip[1], arm.tip[2], length,
               t.cap(a, s));
    }
  }
  check(count == 712, "roster size");
  a = prototype(m);
  CSV times(out / "release.csv", "tp,handling,style,pose,max_mps,load_us,"
                                 "action_us,world_x,world_y,world_z");
  constexpr double shares[] = {1, .85, .60, .40};
  constexpr int ms_from_loaded[] = {220, 160, 80, 90};
  constexpr int load_ms[] = {0, 60, 160, 220, 0};
  constexpr Pose poses[] = {Pose::Loaded, Pose::Exposed, Pose::Tucked,
                            Pose::Braced, Pose::Extended};
  const char *names[] = {"loaded", "exposed", "tucked", "braced", "extended"};
  Cycle streams(1);
  for (auto tp : ratings)
    for (auto bh : ratings)
      for (auto s : styles)
        for (int i = 0; i < 5; i++) {
          if (i == 4 && s != Style::Touch)
            continue;
          a.ratings.set(Rating::ThrowPower, tp);
          a.ratings.set(Rating::BallHandling, bh);
          a.body.pose = poses[i];
          a.body.velocity = {rated(p, Rating::Speed), 0, 0};
          double cap = t.cap(a, s);
          check(std::abs(cap / (67.06 * tp * shares[int(s)]) - 1) <= .005,
                "TP scale");
          Request q{s, cap, 0, .5};
          // T1 isolates composition at the prescribed arm velocity.
          auto step = detail::motion(p, a.ratings, a.body.velocity, q);
          step.factor = 1;
          auto d = detail::motor(t, a, q, step);
          auto full = t.launch(a, q);
          check(full.world == add(a.body.velocity, full.relative) &&
                    std::abs(norm(full.relative) / cap - .8) < 1e-12,
                "on-run command");
          check(d.world == add(d.relative, a.body.velocity) &&
                    std::abs(norm(d.relative) - cap) < 1e-10,
                "vector sum");
          check(std::abs(d.load - ms * load_ms[i] * (1 + .4 * (.7 - bh))) <=
                        ms &&
                    d.action == ms * ms_from_loaded[int(s)],
                "windup time");
          auto wind = Windup::begin(a, q, 0, t);
          check(!wind.finish(a, wind.release - 1, t, streams) &&
                    wind.finish(a, wind.release, t, streams).has_value() &&
                    a.body.pose == Pose::Empty,
                "release once");
          times.row(tp, bh, labels[int(s)], names[i], cap, d.load, d.action,
                    d.world[0], d.world[1], d.world[2]);
        }
  a.body.pose = Pose::Loaded;
  auto wind = Windup::begin(
      a, {Style::Over, t.cap(a, Style::Over), 0, -10 * deg}, 0, t);
  a.body.right_pinned = true;
  check(!wind.finish(a, wind.release, t, streams) && wind.ended,
        "pinned mid-action");
  bool denied = false;
  try {
    t.launch(a, wind.request);
  } catch (std::invalid_argument &) {
    denied = true;
  }
  check(denied, "pinned arm");
  t.launch(a, {Style::Over, wind.request.speed, 0, 75 * deg, true});
}
void trajectory(const Match &m, const std::filesystem::path &out) {
  auto &p = m.standards;
  Flight f(m);
  CSV data(out / "flight.csv",
           "k,share,speed,elevation,release_z,range_m,time_s");
  for (auto k : {0., p["air_drag"], m.rules["drag"]})
    for (double share : {.6, .8, 1.})
      for (int angle = -10; angle <= 75; angle += 5) {
        f.material.drag = k;
        double speed = share * rated(p, Rating::ThrowPower);
        auto hit =
            f.ground({{0, 0, 3}, scale(direction(0, angle * deg), speed)});
        data.row(k, share, speed, angle, 3, hit.before.p[0], hit.time);
      }
  f.material = m.ball.material;
  CSV bounce(out / "bounce.csv",
             "mark,speed,angle,release_z,actual_m,time_s,in_x,in_z,out_x,out_z,"
             "crossing_x,crossing_z,points");
  for (double mark : {5., 10., 15., 20., 25., 30.}) {
    double lo = 0, hi = rated(p, Rating::ThrowPower), angle = mark > 25 ? 5. : 0.;
    auto release = [&](double v) {
      return State{{0, m.field.width / 2, 3},
                   scale(direction(0, angle * deg), v)};
    };
    for (int i = 0; i < 50; i++) {
      double v = (lo + hi) / 2;
      if (f.ground(release(v)).before.p[0] < mark)
        lo = v;
      else
        hi = v;
    }
    auto s = release(hi);
    std::vector<Impact> hits;
    auto h = f.ground(s);
    auto state =
        f.advance(s, h.time + std::abs(h.after.v[2]) / f.gravity, &hits);
    check(hits.size() == 1 && std::abs(h.before.p[0] - mark) <= mark * .01,
          "marked bounce");
    double end = state.p[0];
    check(goal(m.field, state.p[1], state.p[2], f.material.diameter / 2),
          "bounced shot");
    Credit credit{"A", "A:1", {m.field.length - end, m.field.width / 2, 3}, 0};
    auto w =
        credit.score(m, Tick(second * (h.time + h.after.v[2] / f.gravity)), 1);
    auto points = w.state.at("points");
    check(points == (end < 10   ? 2
                     : end < 20 ? 3
                                : 4),
          "bounce cannot reset distance");
    bounce.row(mark, hi, angle, 3, h.before.p[0], h.time, h.before.v[0],
               h.before.v[2], h.after.v[0], h.after.v[2], end, state.p[2],
               points);
    auto stopped = f.advance(s, h.time + 2 * norm(s.v) / f.material.roll +
                                    2 * norm(s.v) / f.gravity);
    check(stopped.v == Vec{} && stopped.spin == Vec{}, "settles");
  }
  double z = f.material.diameter / 2;
  auto roll = f.advance({{0, 0, z}, {3, 4, 0}, {-4 / z, 3 / z, 0}}, 3);
  check(roll.v == Vec{} &&
            std::abs(norm(sub(roll.p, {0, 0, z})) - 25. / 6) < 1e-9,
        "rolling stop");
}
void dives(const Match &m, const std::filesystem::path &out) {
  CSV test(
      out / "dive.csv",
      "jump,direction_deg,launch_mps,land_ms,centre_m,fingertips_m,prone_ms");
  for (auto j : ratings)
    for (int angle : {-135, -90, 0, 45, 90, 180}) {
      auto a = prototype(m);
      a.ratings.set(Rating::Jump, j);
      Limits l(a.ratings, m.standards);
      auto &b = a.body;
      const double speed = l.dive_share * std::sqrt(2 * l.gravity * l.leap);
      bool denied = false;
      try {
        dive(b, l, angle * deg, speed * 1.01);
      } catch (std::invalid_argument &) {
        denied = true;
      }
      check(denied, "dive ceiling");
      dive(b, l, angle * deg, speed);
      int land = 0, up = 0;
      while (!b.prone && land < 1000) {
        move(b, l, {});
        land++;
      }
      double predicted = std::sqrt(
          2 * (b.com_height - b.parts[size_t(Part::Torso)].radius) / l.gravity);
      check(b.prone && std::abs(predicted * 1000 - land) < 1 &&
                std::abs(norm(b.position) - predicted * speed) < 1e-10,
            "dive travel");
      auto arms = Handling{m.standards}.arms(b, {});
      auto fingertips = scale(add(arms[0].tip, arms[1].tip), .5);
      double span = dot(fingertips, b.dive_axis);
      check(std::abs(span - (norm(b.position) + b.standing_reach -
                             b.com_height)) < 1e-10,
            "extended span");
      while (b.prone && up < 1000) {
        move(b, l, {});
        up++;
      }
      check(up == 380 && b.jump == Jump::Grounded, "rise");
      test.row(j, angle, speed, land, norm(b.position), span, up);
    }
}
} // namespace lab
int main(int argc, char **argv) try {
  lab::check(argc == 4, "usage: cx_air RULES OUTPUT_DIR ROSTER");
  auto m = cx::load_match(argv[1]);
  std::filesystem::path out(argv[2]);
  lab::releases(m, out, argv[3]);
  lab::trajectory(m, out);
  lab::dives(m, out);
  lab::contests(m, out);
  lab::saves(m, out);
} catch (const std::exception &e) {
  std::cerr << "CX-3 SPEC failed: " << e.what() << '\n';
  return 1;
}
