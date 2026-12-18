#include "cx/perception.hpp"
#include "lab.hpp"
#include <bit>
#include <cstdlib>
#include <new>
// Instrument the single-threaded lab executable only. Exclude harness I/O.
namespace {
bool counting{};
size_t allocations{};
} // namespace
void *operator new(std::size_t n) {
  if (counting)
    ++allocations;
  if (auto p = std::malloc(n ? n : 1))
    return p;
  throw std::bad_alloc();
}
void operator delete(void *p) noexcept { std::free(p); }
void operator delete(void *p, std::size_t) noexcept { std::free(p); }
void *operator new[](std::size_t n) { return ::operator new(n); }
void operator delete[](void *p) noexcept { ::operator delete(p); }
void operator delete[](void *p, std::size_t) noexcept { ::operator delete(p); }

#ifdef CX5_BASELINE
namespace cx::prism {
extern StageCost::Duration old_geometry;
}
#endif
namespace cx::contact::tests {
#if !defined(CX5_BASELINE) && !defined(CX5B_REFERENCE)
void frame_test(Match m) {
  m.roster = {athlete(m, "A")};
  auto &a = m.roster.front();
  m.ball.holder = a.id;
  Arena arena(m);
  auto &p = arena.players[0];
  prism::Scene scene(m);
  for (int i = 0; i < 9; i++) {
    auto &b = p.a.body;
    b.position[0] += 1;
    b.velocity[0] += 1;
    if (i == 6)
      b.position[2] += 1;
    if (i == 7)
      b.velocity[2] += 1;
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
              pose.radius == fresh.radius &&
              pose.bounds.lo == fresh.bounds.lo &&
              pose.bounds.hi == fresh.bounds.hi,
          "pose not shared");
    for (size_t j = 0; j < pose.parts.size(); j++) {
      auto &x = pose.parts[j];
      auto &y = fresh.parts[j];
      check(x.from == y.from && x.to == y.to && x.velocity == y.velocity,
            "pose cache");
    }
    auto all = anatomy(b, arena.law);
    for (size_t j = 0; j < count; j++) {
      auto &v = all[j];
      auto point = track.restore(i * ms, j);
      auto &c = p.rig[j];
      check(v.a == c.a && v.b == c.b && v.velocity == c.velocity &&
                v.radius == c.radius && v.mass == c.mass && v.site == c.site &&
                v.part == c.part,
            "level subdivision");
      check(point.a == c.a && point.b == c.b && point.velocity == c.velocity &&
                point.radius == c.radius,
            "journal reconstruction");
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
  bool proof = std::getenv("CX_WITNESS") != nullptr;
  std::string chain, pairs;
  std::string bytes;
  const std::map<Id, prism::Cue> cues;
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
#if !defined(CX5B_REFERENCE) && !defined(CX5_BASELINE)
    counting = true;
#endif
#ifdef CX5_BASELINE
    auto &answers = core.step(m);
#else
    auto &answers = core.step(m, cues, prism::stub, &arena.prepare(t * ms));
#endif
    auto pre_contact = allocations;
    arena.step(t * ms);
    counting = false;
    total += Stage::Clock::now() - start;
    if (allocations)
      throw std::runtime_error(
          "heap traffic on moving tick " + std::to_string(t) +
          " perception=" + std::to_string(pre_contact) +
          " contact=" + std::to_string(allocations - pre_contact));
    if (proof) {
      auto word = [&](uint64_t v) {
        for (unsigned i = 0; i < sizeof(v); i++)
          pairs += char(v >> (8 * i));
      };
      word(t);
      word(arena.contacts.size());
      for (auto &c : arena.contacts) {
        word(c.first);
        word(c.second);
        word(size_t(c.source));
        word(size_t(c.destination));
        for (auto v : {c.point, c.normal})
          for (double d : v)
            word(std::bit_cast<uint64_t>(d));
      }
      if (pairs.size() > 1024 * 1024) {
        chain = sha256(chain + pairs);
        pairs.clear();
      }
    }
    for (auto &[id, choice] : answers) {
      ++choices;
      bytes += id + "=" + choice + "\n";
    }
  }
  if (proof) {
    CSV evidence(out / (label + "_evidence.csv"), "kind,sha256");
    evidence.row("contacts", sha256(chain + pairs));
    size_t n = 0;
    for (auto &e : arena.events)
      if (e.name == "head contact") {
        std::string detail =
            e.actor + " " + e.target + " " + e.team + " " + e.possession;
        auto field = [&](auto x) { detail += " " + std::to_string(x); };
        field(e.time);
        field(int(e.source));
        field(int(e.destination));
        field(int(e.verdict));
        field(std::bit_cast<uint64_t>(e.force));
        for (double x : e.spot)
          field(std::bit_cast<uint64_t>(x));
        evidence.row(++n, sha256(detail));
      }
    check(n == contact.rays, "head event coverage");
  }
#if !defined(CX5B_REFERENCE) && !defined(CX5_BASELINE)
  size_t indexed = 0;
  for (auto &path : arena.history().paths)
    indexed += path.indexed;
  std::cout << label << " indexed " << indexed << " of " << ticks * 28 << "\n";
  check(crowd ? indexed == ticks * 28 : indexed < ticks * 28,
        "history selection");
#endif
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
#if !defined(CX5_BASELINE) && !defined(CX5B_REFERENCE)
  frame_test(cx::load_match(argv[1]));
#endif
  for (int k = 1; k <= std::stoi(argv[3]); k++)
    for (bool crowd : {false, true})
      moving(cx::load_match(argv[1]), dest, crowd, k);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
