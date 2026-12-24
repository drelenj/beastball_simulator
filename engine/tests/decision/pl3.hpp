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
inline void align11(Athlete &a, int index, int side, const League &l,
                    prism::Plan &plan, int card) {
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
  auto &c = plays11[card];
  p.name = c.name;
  p.relative = true;
  for (int i : {c.first, 1 - c.first}) {
    Id key = i ? "A:02" : "A:00";
    auto &job = p.jobs.at(key);
    if (arm == 'a')
      job.windows.clear();
    if (arm == 'c' || arm == 'd' || arm == 'e')
      p.reads.push_back({key, 0, job.route.begin()->second, 2.});
  }
  if (arm == 'e') {
    p.jobs.erase(p.reads.back().receiver);
    p.reads.pop_back();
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
  double path[2]{};
  Vec before[2]{};
  void sample(Tick t, const Match &m, const League &l, int card, bool flight,
              bool heard0, bool heard2) {
    auto &c = plays11[card];
    for (int i : {0, 1}) {
      auto &pos = m.roster[3 + i].body.position;
      if (t)
        path[i] += distance(pos, before[i]);
      before[i] = pos;
      auto &r = runner[i];
      auto &a = m.roster[2 * i];
      double delta = double(t) / second - c.opens[i];
      double dx = a.body.position[0] - l.pitch.length / 5 - c.depth[i] -
                  c.opens[i] * c.speed[i];
      double dy = std::abs(a.body.position[1] - l.pitch.width / 2) - 6;
      double gap = std::hypot(dx, dy);
      if (gap < r.closest) {
        r.closest = gap;
        r.error = delta;
      }
      if (delta <= 0 && (flight || (i ? heard2 : heard0)))
        r.changed = true;
      if (delta <= 0)
        for (int j : {3, 4})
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
