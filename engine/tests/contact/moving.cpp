#include "cx/perception.hpp"
#include "lab.hpp"
#include <bit>

#ifdef CX5_BASELINE
namespace cx::prism {
extern StageCost::Duration old_geometry;
}
#endif
namespace cx::contact::tests {
#ifndef CX5_BASELINE
void frame_test(Match m) {
  m.roster = {athlete(m, "A")};
  auto &a = m.roster.front();
  m.ball.holder = a.id;
  Arena arena(m);
  auto &p = arena.players[0];
  prism::Scene scene(m);
  for (int i = 0; i < 5; i++) {
    auto &b = p.a.body;
    b.position[0] += 1;
    if (i == 2)
      b.torso.angle += .2;
    if (i == 3)
      b.parts[0].velocity[0] += 1;
    if (i == 4) {
      b.diving = true;
      b.dive_axis = {0, 1, 0};
      b.dive_tilt = .3;
    }
    const auto &frame = arena.prepare(i * ms);
    const auto &track = arena.history().paths[0];
    auto n = track.written;
    check(&frame == &arena.prepare(i * ms) && n == track.written,
          "prepare duplicated");
    scene.borrow(frame);
    WorldPose fresh;
    fresh.transform(b);
    const auto &pose = scene.volume(0);
    check(&pose == &frame.poses.front() && pose.eye == fresh.eye &&
              pose.bounds.lo == fresh.bounds.lo &&
              pose.bounds.hi == fresh.bounds.hi,
          "pose not shared");
    for (size_t j = 0; j < pose.parts.size(); j++) {
      auto &x = pose.parts[j];
      auto &y = fresh.parts[j];
      check(x.from == y.from && x.to == y.to && x.velocity == y.velocity,
            "pose cache");
    }
    size_t v = scene.revision;
    scene.refresh();
    check(scene.revision > v && scene.volume(0).eye != pose.eye,
          "borrow expired");
    arena.step(i * ms);
    check(n == track.written, "history written twice");
  }
}
#endif
// Same tick-start poses for C10 and P10. The two streams are isolated
// from feedback: this times consumers, not a closed-loop match.
void moving(Match m, const Path &out, bool crowd, int repeat) {
  const Id label = crowd ? "crowd" : "spread";
  m.roster.clear();
  for (int i = 0; i < 28; i++) {
    auto a = athlete(m, i % 2 ? "B" : "A");
    a.id = a.team + ":" + std::to_string(i);
    a.body.gaze.angle = (crowd ? i % 2 : (i % 7 > 3)) ? std::numbers::pi : 0;
    if (crowd) {
      a.body.torso.angle = i % 2 ? std::numbers::pi : 0;
      reach(a.body, {.78, .02, 2.39});
    }
    if (!crowd && i >= 26)
      a.role = "Archer";
    m.roster.push_back(a);
  }
  m.ball.holder = m.roster[0].id;
  m.ball.position = crowd ? Vec{-1, 0, 1} : Vec{51, 48, 2};
  m.situation.possession = "A";
  Arena arena(m);
  prism::Core core(m, 9);
  core.ref.whistle("A", "A:0", "B:1", true);
  core.ref.hurry("A:0");
  core.ref.release(true, true);
  Stage contact;
  prism::StageCost perceive;
  arena.profile = &contact;
  core.profile = &perceive;
  constexpr int ticks = 30000;
  Stage::Cost total{};
  std::string bytes;
  int choices = 0;
  for (int t = 0; t < ticks; t++) {
    for (int i = 0; i < 28; i++) {
      auto &p = arena.players[i];
      auto &b = p.a.body;
      auto f = direction(t * .004 + i / 2, 0);
      int sign = i % 2 ? 1 : -1;
      Vec centre =
          crowd ? Vec{(i / 14) * 2.4 + sign * .71, (i / 2 % 7) * 1.05, 0}
                : Vec{double(5 + 15 * (i % 7)), double(5 + 25 * (i / 7)), 0};
      if (!crowd && i >= 26)
        centre = {i == 26 ? -5. : 105., 50., 5.};
      b.position = add(centre, {sign * .24 * f[1], .1 * f[0], 0});
      b.velocity = {sign * .96 * f[0], -.4 * f[1], 0};
      p.d.base = p.d.step_target = b.position;
      if (crowd)
        p.intent.act = i % 2 ? Act::Swim : Act::Block;
      m.roster[i].body = b;
    }
    auto start = Stage::Clock::now();
#ifdef CX5_BASELINE
    auto &answers = core.step(m);
#else
    auto &answers = core.step(m, {}, prism::stub, &arena.prepare(t * ms));
#endif
    arena.step(t * ms);
    total += Stage::Clock::now() - start;
    for (auto &[id, choice] : answers) {
      ++choices;
      bytes += id + "=" + choice + "\n";
    }
  }
  check(choices == 28 * 159, "decision cadence");
  check(!crowd || (contact.rays && contact.contacts), "empty crowd");
  CSV sig(out / (label + ".csv"), "id,sha256");
  for (auto &[id, mind] : core.minds) {
    std::string data;
    for (auto &[key, x] : mind.memory.tracks) {
      data += key;
      for (auto v : {x.position, x.velocity, x.variance})
        for (double d : v)
          data += std::to_string(std::bit_cast<uint64_t>(d)) + " ";
    }
    sig.row(id, sha256(data));
  }
  sig.row("decisions", sha256(bytes));
  sig.row("contacts", contact.contacts);
  sig.row("checks", contact.rays);
  CSV times(out / (label + std::to_string(repeat) + ".csv"),
            "stage,us_per_tick");
  auto record = [&](Id stage, Stage::Cost dt) {
    double us = std::chrono::duration<double, std::micro>(dt).count() / ticks;
    times.row(stage, us);
    if (stage == "total")
      std::cout << label << " " << repeat << " " << us << " us/tick\n";
  };
#ifdef CX5_BASELINE
  record("geometry", contact.pose + prism::old_geometry);
  perceive.occlusion -= prism::old_geometry;
  prism::old_geometry = {};
#else
  record("geometry", contact.pose);
#endif
  record("history", contact.history);
  record("broad", contact.detection);
  record("resolution", contact.resolution - contact.verdict);
  record("head", contact.verdict);
  record("balance", contact.balance);
  record("occlusion", perceive.occlusion);
  record("capture", perceive.capture);
  record("memory", perceive.memory - perceive.beliefs);
  record("beliefs", perceive.beliefs);
  record("mesh", perceive.mesh);
  record("view", perceive.view);
  record("total", total);
}
} // namespace cx::contact::tests
int main(int argc, char **argv) try {
  using namespace cx::contact::tests;
  check(argc == 4, "cx_shared RULES OUTPUT TRIALS");
  Path dest(argv[2]);
  std::filesystem::create_directories(dest);
#ifndef CX5_BASELINE
  frame_test(cx::load_match(argv[1]));
#endif
  for (int k = 1; k <= std::stoi(argv[3]); k++)
    for (bool crowd : {false, true})
      moving(cx::load_match(argv[1]), dest, crowd, k);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
