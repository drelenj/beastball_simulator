#pragma once
#include "fixture.hpp"
namespace labs6 {
struct CatchSample {
  double left{}, right{}, rel{}, base{}, cap{}, chance{}, window{};
  Tick at{}, start{}, margin{};
  bool active{}, ready{}, seen{};
  int action{}, hands{};
  void sample(const Handling &h, const Athlete &a, const Attempt &q,
              const State &s, Tick t) {
    auto reach = h.arms(a.body, q);
    auto gap = [&](int j) {
      return norm(sub(s.p, scale(add(reach[j].wrist, reach[j].tip), .5)));
    };
    left = gap(0);
    right = gap(1);
    auto hold = q.action == Action::Swat ? Hold::One : q.hold;
    action = int(q.action);
    hands = int(hold);
    at = t;
    start = q.committed;
    margin = t - start - std::llround(h.p["set_s"] * second);
    active = q.action != Action::Leave && t >= start;
    seen = q.sighted;
    ready = active && margin >= 0;
    base = h.capacity(a, Hold::Two, true, false);
    cap = h.capacity(a, hold, ready && seen,
                     a.body.jump == Jump::Airborne ||
                         a.body.jump == Jump::Takeoff);
    auto velocity =
        hold == Hold::Trap ? a.body.velocity : reach[!q.left].velocity;
    if (q.placed && hold == Hold::Two)
      velocity = scale(add(reach[0].velocity, reach[1].velocity), .5);
    rel = norm(sub(s.v, velocity));
    chance = h.probability(rel, cap);
    window = h.p[q.action == Action::Swat ? "swat_window"
                 : hold == Hold::One      ? "one_window"
                                          : "two_window"];
  }
  static constexpr auto header =
      "seed,warn,release_ms,sample_ms,left_m,right_m,window_m,action,hold,"
      "start_ms,active,set,margin_ms,sighted,relative_mps,v50,capacity,"
      "conditional_p,first,outcome";
  void write(CSV &log, int seed, int warn, Tick release, const Id &first,
             const Id &outcome) const {
    log.row(seed, warn, release / ms, at / ms, left, right, window, action,
            hands, start / ms, active, ready, margin / ms, seen, rel, base, cap,
            chance, first, outcome);
  }
};
struct DiveLog {
  CSV dives, contacts;
  struct Price {
    double ep{}, raw{}, recovery{}, fall{}, foul{}, collision{}, best{};
    int alternative{-1};
    void decide(const Menu &m) {
      if (!m.choice.dive)
        return;
      auto &o = m.choice;
      recovery = o.recovery_cost;
      fall = o.fall_cost;
      foul = o.foul_cost;
      ep = o.perceived;
      raw = o.score.value;
      collision = o.collision_cost;
      best = -std::numeric_limits<double>::infinity();
      alternative = -1;
      for (auto &alt : m.actions)
        if (!alt.dive && alt.perceived > best) {
          best = alt.perceived;
          alternative = int(alt.family);
        }
    }
  };
  explicit DiveLog(Path p)
      : dives(p / "dives.csv",
              "seed,ms,id,role,family,contest,ball_height,range,seconds,target_"
              "z,priced,perceived,recovery,fall,foul,collision,alternative,"
              "alternative_ep"),
        contacts(p / "landings.csv",
                 "seed,ms,id,other,source,destination,teammate,other_state") {}
  void start(int seed, Tick time, const Athlete &a, const Option &o,
             const Price &p, const Ball &ball) {
    dives.row(seed, time / ms, a.id, a.role, int(o.family), int(o.contest),
              ball.position[2], distance(a.body.position, ball.position),
              o.flight, o.height, p.raw, p.ep, p.recovery, p.fall, p.foul,
              p.collision, p.alternative, p.best);
  }
};
} // namespace labs6
