#pragma once
// A route, receiver windows and private reads are nested controls. The
// decoy pair freezes only the passer's choice, never the defenders.
namespace labs6 {
struct Concept {
  const char *name;
  int first;
  double depth[2], opens[2], speed[2];
};
constexpr Concept plays11[] = {
    {"short-cross", 0, {6, 11}, {1.25, 2.00}, {3., 4.}},
    {"deep-right", 1, {9, 12}, {2.25, 1.75}, {4., 4.5}},
    {"level-left", 0, {10, 7}, {1.75, 2.0}, {4., 3.5}},
    {"check-right", 1, {13, 6}, {2.5, 1.5}, {4.5, 3.}}};
// Routes run from a standing start at playing speed, with breaks. Knots are
// seconds, metres downfield and metres toward the middle. The last knot is
// the front of the window; the runner carries on along that last leg.
struct Knot {
  double t, x, y;
};
struct Route {
  Knot stem, front;
};
struct Card {
  const char *name;
  int first;
  Route run[2];
};
constexpr Card live11[] = {
    {"slant-go", 0, {{{1.4, 5.5, 0}, {2.4, 9.5, 4}}, {{1.6, 7, 0}, {2.7, 15, 0}}}},
    {"out-dig", 0, {{{1.4, 5.5, 0}, {2.2, 7, -4}}, {{2.1, 10.5, 0}, {3.1, 12, 5}}}},
    {"curl-post", 1, {{{2.0, 10, 0}, {3.1, 16, 3.5}}, {{1.9, 9.5, 0}, {2.7, 8, 1}}}},
    {"cross-over", 1, {{{2.1, 10.5, 0}, {3.3, 14, 6}}, {{1.2, 4, 2}, {2.2, 6, 8}}}}};
inline bool standing11() {
  static const bool on = std::getenv("CX_CARDS") != nullptr;
  return on;
}
// Extra seconds before each window, to separate a route that is timed too
// tightly from one that is run badly.
inline double slack11() {
  static const double x =
      std::getenv("CX_SLACK") ? std::stod(std::getenv("CX_SLACK")) : 0.;
  return x;
}
inline double opens11(int card, int r) {
  return standing11() ? live11[card].run[r].front.t + slack11() : plays11[card].opens[r];
}
inline int first11(int card) {
  return standing11() ? live11[card].first : plays11[card].first;
}
// Front of the window, metres downfield of the line and toward the middle.
inline std::array<double, 2> front11(int card, int r) {
  if (standing11())
    return {live11[card].run[r].front.x, 10 - live11[card].run[r].front.y};
  auto &c = plays11[card];
  return {c.depth[r] + c.opens[r] * c.speed[r], 6};
}
inline bool alignment12(const char *name) {
  auto x = std::getenv("CX_ALIGN");
  return x && Id(x) == name;
}
// Earliest traversal of the prescribed straight segments. At a discontinuous
// heading the only exact solution has zero speed at the vertex. Brake on the
// last possible step, using the trapezoidal step and its stopping distance.
struct Schedule12 {
  Tick stem{}, open{}, margin{}, turn{};
  double speed{};
};
inline Schedule12 schedule12(Body b, const Limits &k, Vec stem, Vec front,
                             Timing clocks) {
  const auto in = bearing(sub(stem, b.position)),
             out = bearing(sub(front, stem));
  bool corner = std::abs(std::remainder(in - out, 2 * std::numbers::pi)) > 1e-9;
  Schedule12 s;
  auto leg = [&](Vec p, double dir, bool stop) {
    Command cmd{dir, dir, dir};
    double length = distance(p, b.position);
    Vec start = b.position;
    for (Tick t = ms; t <= 30 * second; t += ms) {
      double left = length - distance(start, b.position);
      auto u = norm(b.velocity);
      if (stop) {
        // v^2/(2b) + (u+v)dt/2 <= remaining
        double h = k.brake * k.dt / 2;
        double limit = std::sqrt(std::max(0., h * h + 2 * k.brake * left -
                                                  u * k.dt * k.brake)) -
                       h;
        if (limit <= u)
          cmd.drive = std::max(-1., (limit - u) / (k.brake * k.dt));
        else
          cmd.drive =
              std::min(1., (limit - u) / (k.dt * k.drive * (1 - u / k.top)));
      }
      cx::move(b, k, cmd);
      if (stop ? (left < .001 && norm(b.velocity) < 1e-6)
               : distance(start, b.position) >= length) {
        check(distance(p, b.position) < .02, "motor missed knot");
        return t;
      }
    }
    throw std::runtime_error("unreachable route leg");
  };
  // At rest align feet first. Hips can finish rotating during acceleration.
  auto turn = [&](double dir) {
    Tick t = 0;
    while (std::abs(std::remainder(dir - b.travel.angle,
                                   2 * std::numbers::pi)) > 1e-8 &&
           t < second) {
      cx::move(b, k, {dir, dir, dir, Mode::Forward, 0});
      t += ms;
    }
    return t;
  };
  s.stem = turn(in);
  s.stem += leg(stem, in, corner);
  if (corner)
    s.turn = turn(out);
  s.open = s.stem + s.turn + leg(front, out, false);
  s.speed = norm(b.velocity);
  s.margin = clocks.cadence + clocks.reaction;
  return s;
}
inline void stand11(Athlete &a, int index, int side, const League &l,
                    prism::Plan &plan, int card) {
  auto &b = a.body;
  const Vec spot{l.pitch.length / 5, l.pitch.width / 2, 0};
  b.position = spot;
  b.velocity = {};
  if (a.team == "B") {
    // One man over each runner and one who comes for the passer.
    b.position[0] += index == 3 ? 20 : index == 2 ? 7 : 6;
    b.position[1] += index >= 2 ? 0 : side * (index ? -9 : 9);
    if (auto arm = std::getenv("CX_PLAN"); arm && *arm == 'g')
      b.position[0] = l.pitch.length - index * 2;
    b.travel.angle = b.torso.angle = b.gaze.angle = std::numbers::pi;
    return;
  }
  if (index == 1) {
    if (!alignment12("lead") && !alignment12("level"))
      b.position[0] -= 5;
    return;
  }
  const int r = index / 2;
  const double out = side * (r ? -1. : 1.);
  b.position[1] += out * 10;
  b.travel.angle = b.torso.angle = b.gaze.angle = 0;
  auto &route = live11[card].run[r];
  auto at = [&](const Knot &k) {
    return add(spot, Vec{k.x, out * (10 - k.y), 0});
  };
  auto &job = plan.jobs[a.id];
  job.route.clear();
  Vec stem = at(route.stem), place = at(route.front);
  Vec v = scale(sub(place, stem), 1 / (route.front.t - route.stem.t));
  Tick start = std::llround(opens11(card, r) * second);
  Tick cut = std::llround((route.stem.t + slack11() / 2) * second);
  if (!alignment12("lead")) {
    auto sched = schedule12(b, Limits(a.ratings, l.p), stem, place,
                            l.c.clocks(a.ratings));
    cut = sched.stem + sched.margin;
    start = sched.open + sched.margin + Tick(std::llround(slack11() * second));
    v = scale(sub(place, stem), sched.speed / distance(place, stem));
    job.route[0] = b.position;
  }
  job.route[cut] = stem;
  job.route[start] = place;
  job.route[start + second] = add(place, v);
  job.route[start + 2 * second] = add(place, scale(v, 2));
  job.windows.push_back({place, start, start + second});
}
inline void align11(Athlete &a, int index, int side, const League &l,
                    prism::Plan &plan, int card) {
  if (standing11())
    return stand11(a, index, side, l, plan, card);
  const auto &c = plays11[card];
  auto &b = a.body;
  b.position = {l.pitch.length / 5, l.pitch.width / 2, 0};
  if (a.team == "B") {
    b.position[0] += index ? 10 : 7;
    b.position[1] += side * (index ? -3 : 3);
    return;
  }
  if (index == 1)
    return;
  const int r = index / 2;
  b.position[0] += c.depth[r];
  b.position[1] += side * (r ? -6 : 6);
  b.velocity = {c.speed[r], 0, 0};
  b.travel.angle = b.torso.angle = 0;
  b.gaze.angle =
      bearing(sub({l.pitch.length / 5, l.pitch.width / 2, 0}, b.position));
  auto &job = plan.jobs[a.id];
  job.route.clear();
  // Constant-velocity landmarks. Check feasibility using the individual's
  // actual gait including the open hip needed to see behind him.
  Limits k(a.ratings, l.p);
  auto hip = std::max(0., std::abs(b.gaze.angle) - k.gaze_range);
  check(c.speed[r] <=
            k.top * (1 - (1 - k.shuffle) * hip / (std::numbers::pi / 2)),
        "route pace");
  Tick start = std::llround(c.opens[r] * second);
  Vec place = add(b.position, scale(b.velocity, c.opens[r]));
  job.route[start] = place;
  job.route[start + second] = add(place, b.velocity);
  job.route[start + 2 * second] = add(place, scale(b.velocity, 2));
  job.windows.push_back({place, start, start + second});
}
inline void install11(prism::Plan &p, int card, char arm) {
  p.name = standing11() ? live11[card].name : plays11[card].name;
  const int first = first11(card);
  p.relative = true;
  for (int i : {first, 1 - first}) {
    Id key = i ? "A:02" : "A:00";
    auto &job = p.jobs.at(key);
    const Vec front = job.windows.front().place;
    if (arm == 'a')
      job.windows.clear();
    if (arm == 'c' || arm == 'd' || arm == 'e' || arm == 'g')
      p.reads.push_back({key, 0, front, 2.});
  }
  if (arm == 'e') {
    auto omitted = std::getenv("CX_REMOVE_FIRST") ? p.reads.begin()
                                                  : std::prev(p.reads.end());
    p.jobs.erase(omitted->receiver);
    p.reads.erase(omitted);
  }
  p.exit = prism::Exit::Run;
  p = prism::Plan::decode(p.encode());
}
struct Probe11 {
  struct Visit {
    double closest{1e6}, error{1e6};
    bool open{}, seen{}, changed{}, impeded{};
    bool avoided{};
  } runner[2];
  struct Motion {
    Tick stem{}, opening{}, brake{-1}, drive{-1}, look{-1};
    double vmin{1e6}, peak{}, prior{}, atLook{};
  } motion[2];
  double path[2]{};
  Vec before[2]{};
  void sample(Tick t, const Match &m, const League &l, int card, bool flight,
              bool heard0, bool heard2) {
    for (int i : {0, 1}) {
      const auto place = front11(card, i);
      auto &pos = m.roster[3 + i].body.position;
      if (t)
        path[i] += distance(pos, before[i]);
      before[i] = pos;
      auto &r = runner[i];
      auto &a = m.roster[2 * i];
      auto &z = motion[i];
      double delta = double(t - z.opening) / second;
      auto &b = a.body;
      double speed = norm(horizontal(b.velocity));
      bool cut = standing11() && (card != 0 || !i);
      if (cut && t <= z.opening && z.drive < 0) {
        if (z.brake < 0 && t < z.stem && speed < z.prior - 1e-6)
          z.brake = t;
        if (z.brake >= 0) {
          z.vmin = std::min(z.vmin, speed);
          if (speed > z.prior + 1e-6)
            z.drive = t;
        }
      }
      z.peak = std::max(z.peak, speed);
      z.prior = speed;
      auto head = bearing(sub(m.roster[1].body.position, b.position));
      if (z.look < 0 &&
          std::abs(std::remainder(head - b.gaze.angle, 2 * std::numbers::pi)) <=
              l.p["cone_base"] * std::numbers::pi / 180) {
        z.look = t;
        z.atLook = speed;
      }
      double dx = a.body.position[0] - l.pitch.length / 5 - place[0];
      double dy = std::abs(a.body.position[1] - l.pitch.width / 2) - place[1];
      double gap = std::hypot(dx, dy);
      if (gap < r.closest) {
        r.closest = gap;
        r.error = delta;
      }
      if (delta <= 0 && (flight || (i ? heard2 : heard0)))
        r.changed = true;
      if (delta <= 0)
        for (size_t j = 3; j < m.roster.size(); ++j)
          r.impeded |= distance(a.body.position, m.roster[j].body.position) <
                       (a.body.arm_span + m.roster[j].body.arm_span) / 2;
      if (!delta) {
        r.open = true;
        prism::Camera eye(a, l.p);
        eye.orient(a.body);
        prism::Scene geometry(m);
        r.seen = geometry.visible(eye, a.id, m.roster[1].id) != 0;
      }
    }
  }
};
} // namespace labs6
