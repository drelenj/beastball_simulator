#pragma once
#include "../../src/air_math.hpp"
#include "fixture.hpp"
namespace labs6 {
// Observer only. Impose the recorded receiver motion and an arrival epoch.
// Use shoulder coordinates so the motor need not chase a moving origin.
struct Replay {
  static constexpr auto header =
      "seed,warn,release_ms,first,arrival_ms,oracle_lower_m,reachable,arm,"
      "sighted,belief_m,placement_m,slew_shortfall_m,gap_m,in_window";
  static constexpr auto pathHeader = "seed,warn,release_ms,to_meet_ms,error_m";
  struct Frame {
    Tick time;
    prism::Motion sight;
  };
  std::vector<Frame> frames;
  Body start{}, meet{};
  Vec point{};
  Tick begin{}, at{}, epoch{};
  Id first = "none";
  double best = 1e9;
  bool active{};
  void push(const League &l, const Body &b, Vec ball, Tick t, Tick clock,
            const FlightRead &read) {
    if (!active) {
      begin = t;
      epoch = clock;
      start = b;
      active = true;
    }
    if (read.latest && read.latest->captured >= epoch &&
        (frames.empty() ||
         frames.back().sight.captured != read.latest->captured))
      frames.push_back({t, *read.latest});
    Attempt q;
    q.placed = true;
    Handling h{l.p};
    auto a = h.arms(b, q), old = h.arms(start, q);
    double budget = l.c.palm_speed * double(t - begin) / second;
    double bound = -1e9;
    for (int i = 0; i < 2; i++) {
      auto delta = sub(ball, a[i].shoulder);
      double length = b.standing_reach -
                      b.parts[size_t(i ? Part::RArm : Part::LArm)].from[2];
      double limit = length * (1 - l.p["hand_fraction"] / 2);
      auto palm =
          sub(scale(add(old[i].wrist, old[i].tip), .5), old[i].shoulder);
      bound = std::max(
          {bound, norm(delta) - limit, norm(sub(delta, palm)) - budget});
    }
    if (bound < best) {
      best = bound;
      point = ball;
      meet = b;
      at = t;
    }
  }
  void write(const League &l, const Athlete &a, int seed, int warn, CSV *arms,
             CSV &path) const {
    if (!active)
      return;
    std::vector<std::pair<Tick, Vec>> targets;
    for (auto &f : frames)
      if (f.time <= at) {
        auto &m = f.sight;
        auto p = m.position;
        p[2] = std::max(p[2], l.flight.material.diameter / 2);
        auto aim = l.flight
                       .advance({p, m.velocity, m.spin},
                                double(std::max<Tick>(0, epoch + at - begin -
                                                             m.updated)) /
                                    second)
                       .p;
        path.row(seed, warn, begin / ms, (at - f.time) / ms,
                 norm(sub(aim, point)));
        if (f.time <= at - l.c.clocks(a.ratings).latest_lead)
          targets.emplace_back(f.time, aim);
      }
    if (!arms)
      return;
    Attempt q;
    q.placed = true;
    Handling h{l.p};
    auto initial = h.arms(start, q);
    Cycle rng(seed);
    auto &r = rng.stream("motor.palms", a.id);
    std::array<Vec, 2> draw{};
    for (auto &x : draw)
      for (auto &z : x)
        z = normal(r);
    for (int i = 0; i < 4; i++) {
      Body b = meet;
      Palms palms;
      palms.active = true;
      double rating = i % 2 ? skill(a.ratings, Rating::Catching) : 1;
      double sigma = l.p["lambda_L"] *
                     (l.p["palm_floor"] + l.p["palm_loss"] * (1 - rating));
      for (int j = 0; j < 2; j++)
        palms.offset[j] = sub(scale(add(initial[j].wrist, initial[j].tip), .5),
                              initial[j].shoulder);
      auto steer = [&](Tick t, Tick end, Vec aim) {
        if (end <= t)
          return;
        // Independent fingers on the same speed-limited production motor.
        for (int j = 0; j < 2; j++) {
          auto trial = palms;
          auto pose = b;
          h.place(pose, trial, add(aim, scale(draw[j], sigma)), true,
                  double(end - t) / second, l.c.palm_speed);
          palms.offset[j] = trial.offset[j];
        }
      };
      if (i < 2)
        steer(begin, at, point);
      else
        for (size_t j = 0; j < targets.size(); j++)
          steer(targets[j].first,
                j + 1 < targets.size() ? targets[j + 1].first : at,
                targets[j].second);
      bool seen = i < 2 || !targets.empty();
      Vec aim = i < 2 || !seen ? point : targets.back().second;
      double gap = 0, placement = 0, late = 0;
      auto final = h.arms(b, q);
      for (int j = 0; j < 2; j++) {
        auto pos = add(final[j].shoulder, palms.offset[j]);
        gap = std::max(gap, norm(sub(point, pos)));
        placement = std::max(placement, norm(sub(aim, pos)));
        auto full = palms;
        h.place(b, full, add(aim, scale(draw[j], sigma)), true, 1,
                l.c.palm_speed);
        late = std::max(late, norm(sub(full.offset[j], palms.offset[j])));
      }
      arms->row(seed, warn, begin / ms, first, at / ms, std::max(0., best),
                best <= l.c.two_window, char('a' + i), seen,
                seen ? norm(sub(aim, point)) : -1., seen ? placement : -1.,
                seen ? late : -1., gap, gap <= l.c.two_window);
    }
  }
};
} // namespace labs6
