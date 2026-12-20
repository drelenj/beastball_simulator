#include "cx/motion.hpp"
#include <bit>
#include <fstream>
#include <numbers>
using namespace cx;
static void verify(bool b) {
  if (!b)
    throw std::runtime_error("contract");
}
static Evidence sample(const Match &, const Id &, Tick now, Random &rng) {
  Evidence e;
  e.ball.known = true;
  e.ball.position[0] = rng.random();
  e.ball.captured = now;
  return e;
}
static Command policy(Self own, const Evidence &e, const PublicState &,
                      Random &rng) {
  double heading = e.ball.known ? e.ball.position[0] : 0;
  return {heading, heading, rng.random(), Mode::Forward,
          skill(own.ratings, Rating::Speed)};
}
static std::string replay(const char *file, bool reverse, bool hidden,
                          bool only_a = false) {
  auto m = load_match(file);
  for (auto team : {"A", "B"}) {
    Athlete a;
    a.team = team;
    a.id = a.team + ":source";
    for (auto &r : a.ratings.value)
      r = m.standards["centre"];
    if (hidden && a.team == "B") {
      a.ratings.set(Rating::Speed, 0);
      a.body.position[0] = m.field.length;
    }
    m.roster.push_back(a);
  }
  if (reverse)
    std::reverse(m.roster.begin(), m.roster.end());
  Cycle c(17);
  for (auto id : {"ball", "arrow:1", "official:1"})
    c.claim(id);
  bool rejected = false;
  try {
    c.claim("ball");
  } catch (std::invalid_argument &) {
    rejected = true;
  }
  verify(rejected);
  auto &a = m.roster[reverse ? 1 : 0];
  std::string bytes;
  auto append = [&](auto x) {
    static_assert(sizeof(x) == 8);
    bytes.append(reinterpret_cast<const char *>(&x), sizeof(x));
  };
  auto clocks = timing(a.ratings, m.standards);
  verify(clocks.may_revise(0, clocks.latest_lead) &&
         !clocks.may_revise(1, clocks.latest_lead));
  auto duration = second * 3;
  for (Tick t = 0; t < duration; t += ms) {
    c.step(m, sample, policy,
           t == second ? std::vector<Id>{"B:source"} : std::vector<Id>{});
    verify(c.instant() == t + ms);
    verify(a.perceived.ball.known == (t >= clocks.sense));
    verify((a.body.position[0] > 0) == (t >= clocks.reaction));
    for (auto team : {"A", "B"}) {
      const auto &player = m.roster[(std::string(team) == "B") != reverse];
      if ((only_a || hidden) && player.team == "B")
        continue;
      auto &b = player.body;
      for (auto x : b.position)
        append(x);
      for (auto x : b.velocity)
        append(x);
      for (auto h : {b.gaze, b.travel, b.torso}) {
        append(h.angle);
        append(h.rate);
      }
      append(b.thaw);
      append(b.immune_until);
      append(player.perceived.ball.position[0]);
    }
  }
  verify(c.witnesses.size() == 1 &&
         c.witnesses.front().instant == second + ms &&
         c.witnesses.front().section == "9.3");
  verify(c.witnesses.front().keys.at("freeze_s") == m.rules["freeze_s"]);
  verify(c.witnesses.front().state.at("thaw_us") ==
         second + ms + second * m.rules["freeze_s"]);
  verify(m.situation.rule_events.size() == 1);
  verify(a.perceived.ball.delivered ==
         a.perceived.ball.captured + clocks.sense);
  for (auto &e : c.events) {
    bytes += e.actor + e.kind;
    append(e.instant);
  }
  return bytes;
}
// A movement-only scheduler run for each rating verifies actual event
// intervals, independent of division or rounding in the reporting code.
static void sweep(const char *file) {
  auto m = load_match(file);
  for (int i = 4; i <= 10; ++i) {
    Athlete a;
    a.team = "A";
    a.id = a.team + ":" + std::to_string(i);
    for (auto &r : a.ratings.value)
      r = i / 10.;
    m.roster.push_back(a);
  }
  Cycle cycle(3);
  while (cycle.instant() < second)
    cycle.step(m, sample, policy);
  for (auto &a : m.roster) {
    auto c = timing(a.ratings, m.standards);
    std::map<Id, Tick> next{{"capture", 0},
                            {"delivery", c.sense},
                            {"decision", 0},
                            {"motor", c.reaction}};
    for (auto &e : cycle.events)
      if (e.actor == a.id) {
        verify(next.at(e.kind) == e.instant);
        next.at(e.kind) +=
            e.kind == "decision" || e.kind == "motor" ? c.cadence : c.sense;
      }
    for (auto &[name, t] : next)
      verify(t >= second);
    verify(c.may_revise(0, c.latest_lead) && !c.may_revise(1, c.latest_lead));
    // Mixed demand never exceeds the normalized traction ellipse.
    Limits l(a.ratings, m.standards);
    // Request the opposite limit from each shoulder. A shortest-path
    // spin through the rear sector would exceed the anatomical range.
    for (double sign : {-1., 1.}) {
      Body b;
      b.gaze.angle = sign * l.gaze_range;
      for (Tick t = 0; t < second; t += ms) {
        move(b, l, {0, 0, -sign * l.gaze_range, Mode::Forward, 0});
        verify(std::abs(b.gaze.angle) <= l.gaze_range + 1e-12 &&
               std::abs(b.gaze.rate) <= l.gaze + 1e-12);
      }
      verify(std::abs(b.gaze.angle + sign * l.gaze_range) < 1e-12);
    }
    for (double drive : {-1., 1.}) {
      Body b;
      double start = l.top / 2;
      b.velocity[0] = start;
      move(b, l, {std::numbers::pi / 2, 0, 0, Mode::Forward, drive});
      double dv = (std::hypot(b.velocity[0], b.velocity[1]) - start) / l.dt;
      double x = dv / (drive > 0 ? l.drive : l.brake);
      double y = start * b.travel.rate / l.side;
      verify(x * x + y * y <= 1 + 1e-10 && y > 0 && y < 1 && x * drive > 0);
    }
  }
  // Boundary heights, overhead mass closure and no role override.
  for (auto key : {"min_ft", "max_ft"}) {
    Body b;
    b.height = m.standards[key] * m.standards["foot_m"];
    b.mass = 100;
    b.arm_span = b.height;
    b.standing_reach = b.height * 1.25;
    build_body(b, m.standards);
    double sum = 0;
    for (auto &part : b.parts)
      sum += part.mass;
    verify(std::abs(sum - b.mass) < 1e-10);
  }
}
int main(int argc, char **argv) {
  verify(argc == 3);
  sweep(argv[1]);
  auto first = replay(argv[1], false, false);
  // Compare complete trajectories after canonicalizing iteration order.
  verify(first == replay(argv[1], true, false));
  verify(replay(argv[1], false, true) == replay(argv[1], false, false, true));
  std::ofstream out(argv[2]);
  out << sha256(first) << "\n";
}
