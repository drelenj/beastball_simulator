#include "lab.hpp"
#include <algorithm>
namespace lab {
namespace {
constexpr int trials = 10000;
constexpr int angles = 11;
struct StyleOfSpin {
  const char *name;
  Vec axis;
};
constexpr StyleOfSpin styles[] = {
    {"side", {1, 0, 0}}, {"back", {0, -1, 0}}, {"top", {0, 1, 0}}};
struct Moments {
  double sum{}, squares{};
  void add(double x) {
    sum += x;
    squares += x * x;
  }
  double mean() const { return sum / trials; }
  double rms() const { return std::sqrt(squares / trials); }
  double sd() const {
    return std::sqrt(std::max(0., squares / trials - mean() * mean()));
  }
};
// Avoid platform-dependent atan2 rounding in the raw signatures.
double bearing(double x, double y) {
  if (y == 0)
    return x < 0 ? 180 : 0;
  double l = 0, h = std::numbers::pi;
  for (int i = 0; i < 54; i++) {
    double a = (l + h) / 2;
    if (x * sine(a) < std::abs(y) * sine(a + std::numbers::pi / 2))
      l = a;
    else
      h = a;
  }
  return std::copysign((l + h) / (2 * deg), y);
}
double energy(const Flight &f, const State &b) {
  double r = f.material.diameter / 2;
  return f.material.mass *
         (dot(b.v, b.v) + f.inertia_ratio * r * r * dot(b.spin, b.spin)) / 2;
}
State fixture(const Flight &f, const Delivery &d, int angle) {
  return {{0, 0, f.material.diameter / 2},
          scale(direction(0, -angle * deg), norm(d.world)),
          d.spin};
}
void contracts(const Match &m) {
  Flight f(m);
  auto a = prototype(m);
  Throwing t{m.standards};
  a.ratings.set(Rating::ThrowPower, 1);
  double v = t.cap(a, Style::Over), r = f.material.diameter / 2;
  check(f.magnus == .25, "lift limit");
  auto q = Request{Style::Over, v, 0, 0};
  q.spin_axis = {1, 2, 3};
  q.spin_rate = m.standards["spin_max"];
  auto d = t.launch(a, q);
  // Spin reduces the ceiling and the command together. At fixed
  // effort the angle law is unchanged, but speed SD follows the arm.
  for (auto mode : {ThrowMode::OnRun, ThrowMode::Planted})
    for (double phi : {0., 90., 180.})
      for (double effort : {.4, .7, 1.}) {
        auto runner = a;
        runner.body.velocity = scale(direction(phi * deg, 0), rated(t.p, Rating::Speed));
        Request base{Style::Over, v * effort, 0, 0, false, mode};
        auto plain = t.launch(runner, base);
        base.spin_axis = q.spin_axis;
        base.spin_rate = q.spin_rate;
        auto spun = t.launch(runner, base);
        check(std::abs(spun.sigma_angle - plain.sigma_angle) < 1e-12 &&
                  std::abs(spun.arm_limit / plain.arm_limit - .85) < 1e-12 &&
                  std::abs(spun.sigma_speed / plain.sigma_speed - .85) < 1e-12,
              "spin-reduced capacity");
        // Same actual arm speed without spin, now at a lower effort.
        base.spin_rate = 0;
        base.speed *= .85;
        auto reduced = t.launch(runner, base);
        check(norm(sub(reduced.relative, spun.relative)) < 1e-10 &&
                  std::abs(reduced.sigma_speed - spun.sigma_speed) < 1e-12 &&
                  reduced.sigma_angle < spun.sigma_angle,
              "spin at fixed arm speed");
      }
  auto first = f.ground(d.ball());
  check(first.before.spin == d.spin && norm(sub(first.after.spin, d.spin)) > 0,
        "flight to impact");
  auto plain = d.ball();
  plain.spin = {};
  check(first.before.p != f.ground(plain).before.p, "lift separates trajectories");
  auto spinless = f.rebound({{0, 0, r}, {15, 0, -15}});
  auto axial = f.rebound({{0, 0, r}, {15, 0, -15}, {0, 0, m.standards["spin_max"]}});
  check(axial.v == spinless.v && axial.spin[2] == m.standards["spin_max"], "pole normal to floor");
  auto mirror = fixture(f, d, 25);
  auto expected = f.rebound(mirror);
  mirror.spin[0] *= -1;
  auto opposite = f.rebound(mirror);
  check(expected.v[0] == opposite.v[0] && expected.v[1] == -opposite.v[1],
        "mirrored kick");
  auto slide = State{{0, 0, r}, {9, 0, 0}, {50, -35, 0}};
  auto rolling = f.advance(slide, 1);
  check(norm(rolling.v) > 0 &&
            rolling.spin == Vec{-rolling.v[1] / r, rolling.v[0] / r, 0} &&
            energy(f, rolling) < energy(f, slide),
        "sliding to no-slip");
  auto stop = f.advance(rolling, 10);
  check(stop.spin == Vec{} && stop.v == Vec{}, "roll stops");
  // A live hand deflection has no added spin torque in this model.
  // A secure resets the ball for the next chosen throw.
  Touch touch{};
  touch.id = a.id;
  touch.team = a.team;
  touch.action = Action::Catch;
  touch.hold = Hold::Two;
  touch.normal = {-1, 0, 0};
  touch.ball = d.ball();
  Cycle bank(12);
  for (double p : {0., 1.}) {
    touch.chance = p;
    auto out = resolve(std::span(&touch, 1), f.material, m.standards, bank);
    check(p == 0 ? out.ball.spin == d.spin : out.ball.spin == Vec{},
          "contact spin");
  }
  for (auto mode : {ThrowMode::OnRun, ThrowMode::Planted}) {
    auto runner = a;
    runner.body.velocity = {18, 0, 0};
    q.mode = mode;
    Cycle c(87), ref(87);
    auto w = Windup::begin(runner, q, 0, t);
    auto trial = w.finish(runner, w.release, t, c);
    check(trial.has_value(), "spin release");
    auto b = a;
    b.body.velocity = {18, 0, 0};
    auto golden = t.launch(b, q, &ref.stream("throw.aim", b.id),
                           &ref.stream("throw.touch", b.id),
                           &ref.stream("throw.spin.rate", b.id),
                           &ref.stream("throw.spin.axis", b.id));
    check(trial->world == golden.world && trial->spin == golden.spin &&
              norm(trial->spin) > 0,
          "spin streams");
  }
  for (auto rate : {-1., m.standards["spin_max"]+.01, 100.}) {
    q.spin_rate = rate;
    if (rate == 100.)
      q.spin_axis = {};
    bool rejected = false;
    try {
      t.launch(a, q);
    } catch (const std::invalid_argument &) {
      rejected = true;
    }
    check(rejected, "invalid spin command");
  }
}

// Controlled impact speed and incidence are inputs, rather than launch
// angles. The separate trajectory test above exercises release through roll.
void sweep(const Match &m, const std::filesystem::path &out) {
  Flight f(m);
  Throwing t{m.standards};
  auto a = prototype(m);
  a.ratings.set(Rating::ThrowPower, 1);
  double cap = t.cap(a, Style::Over);
  CSV rows(out / "spin.csv",
           "spin,rate,effort,incidence,arm,in_x,in_z,wx,wy,wz,out_x,out_y,out_"
           "z,after_wx,after_wy,after_wz,kick_deg,out_speed,horizontal_ratio,"
           "energy_before,energy_after");
  CSV precision(out / "spin_precision.csv",
                "spin,rate,effort,arm_mps,ceiling_mps,standing_mps,angle_sd_"
                "deg,speed_sd_mps");
  CSV touch(out / "spin_touch.csv", "spin,rate,touch,n,rate_sd,rate_mean,rate_"
                                    "sample_sd,axis_sd_deg,axis_rms_deg");
  CSV results(
      out / "spin_kick.csv",
      "spin,rate,touch,incidence,n,kick_deg,kick_se,out_speed,speed_se");
  for (auto style : styles)
    for (double rate : {0., m.standards["spin_max"]/4,m.standards["spin_max"]/2,3*m.standards["spin_max"]/4, m.standards["spin_max"]}) {
      if (!rate && style.axis[0] == 0)
        continue;
      auto name = rate ? style.name : "none";
      Request q{Style::Over, cap, 0, 0};
      q.spin_axis = style.axis;
      q.spin_rate = rate;
      a.ratings.set(Rating::Touch, .7);
      for (double effort : {.4, .7, 1.}) {
        q.speed = cap * effort;
        auto d = t.launch(a, q);
        check(std::abs(norm(d.relative) / q.speed - (1 - .15 * rate / m.standards["spin_max"])) <
                  1e-12,
              "rate cost");
        precision.row(name, rate, effort, norm(d.relative), d.arm_limit, cap,
                      d.sigma_angle / deg, d.sigma_speed);
        for (int angle = 10; angle <= 60; angle += 5) {
          auto b = fixture(f, d, angle), c = f.rebound(b);
          check(energy(f, c) <= energy(f, b), "energy");
          rows.row(name, rate, effort, angle, norm(d.relative), b.v[0], b.v[2],
                   b.spin[0], b.spin[1], b.spin[2], c.v[0], c.v[1], c.v[2],
                   c.spin[0], c.spin[1], c.spin[2], bearing(c.v[0], c.v[1]),
                   norm(c.v), norm({c.v[0], c.v[1], 0}) / b.v[0], energy(f, b),
                   energy(f, c));
        }
      }
      if (!rate)
        continue;
      for (auto value : ratings) {
        a.ratings.set(Rating::Touch, value);
        auto expected = t.launch(a, q);
        Cycle bank(1703);
        auto &spin_rate = bank.stream("throw.spin.rate", a.id);
        auto &spin_axis = bank.stream("throw.spin.axis", a.id);
        Moments speeds, errors, kick[angles], after[angles];
        for (int j = 0; j < trials; j++) {
          // Vary the two spin streams only, preserving the incidence fixture.
          auto d = t.launch(a, q, nullptr, nullptr, &spin_rate, &spin_axis);
          speeds.add(norm(d.spin));
          auto projection = dot(style.axis, d.spin);
          errors.add(bearing(projection,
                             norm(sub(d.spin, scale(style.axis, projection)))));
          for (int k = 0; k < angles; k++) {
            auto in = fixture(f, d, 10 + 5 * k), b = f.rebound(in);
            check(energy(f, b) <= energy(f, in), "sampled energy");
            kick[k].add(bearing(b.v[0], b.v[1]));
            after[k].add(norm(b.v));
          }
        }
        touch.row(name, rate, value, trials, expected.sigma_rate, speeds.mean(),
                  speeds.sd(), expected.sigma_axis / deg, errors.rms());
        for (int k = 0; k < angles; k++)
          results.row(name, rate, value, 10 + 5 * k, trials, kick[k].mean(),
                      kick[k].sd() / std::sqrt(trials), after[k].mean(),
                      after[k].sd() / std::sqrt(trials));
      }
    }
}

// Optional coefficient is explored only in a lab copy of Flight.
void curve(const Match &m, const std::filesystem::path &out) {
  Flight f(m);
  auto a = prototype(m);
  a.ratings.set(Rating::ThrowPower, 1);
  Throwing t{m.standards};
  auto q = Request{Style::Over, t.cap(a, Style::Over), 0, 0};
  q.spin_axis = {0, 0, 1};
  q.spin_rate = m.standards["spin_max"];
  CSV data(out / "curve.csv",
           "elevation,speed,spin,coefficient,lateral,zero_lift_y");
  for (int e = 0; e <= 75; e += 5) {
    q.elevation = e * deg;
    auto b = t.launch(a, q).ball();
    auto offset = [&](double coeff) {
      f.magnus = coeff;
      auto h = f.plane(b, b.p[0] + 25);
      check(h && h->spin == b.spin, "curve plane");
      return h->p[1] - b.p[1];
    };
    double l = 0, h = 1 / q.spin_rate;
    for (int i = 0; i < 52; i++) {
      auto mid = (l + h) / 2;
      if (offset(mid) <= .3)
        l = mid;
      else
        h = mid;
    }
    double y = offset(l), baseline = offset(0);
    check(y <= .3 && y > .299999 && baseline == 0, "curve bound");
    data.row(e, norm(b.v), norm(b.spin), l, y, baseline);
  }
}
} // namespace
} // namespace lab
int main(int argc, char **argv) try {
  lab::check(argc == 2 || argc == 3, "usage: cx_spin RULES [OUTPUT_DIR]");
  auto m = cx::load_match(argv[1]);
  lab::contracts(m);
  if (argc == 3) {
    lab::sweep(m, argv[2]);
    lab::curve(m, argv[2]);
  }
} catch (const std::exception &e) {
  std::cerr << "CX-3D SPEC failed: " << e.what() << '\n';
  return 1;
}
