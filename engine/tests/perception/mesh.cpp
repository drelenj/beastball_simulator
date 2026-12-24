#include "labs.hpp"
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
namespace vision {
void clocks(const Match &m, const Path &out) {
  Referee ref(m);
  auto &state = ref.state;
  auto wait = [&](int n) {
    while (n-- > 0)
      ref.step();
  };
  auto fresh = [&]() { ref.whistle("A", "A:1", "B:1", true); };
  fresh();
  ref.send("A", Message::Play, {"attack"});
  ref.send("B", Message::Play, {"cover"});
  ref.send("A", Message::Adjustment, {"swap", "deep"});
  for (int i = 0; i < 5; i++)
    check(ref.send("A", Message::Preload, {std::to_string(i)}) == (i < 4),
          "preload capacity");
  for (int i = 0; i < 4; i++)
    ref.send("B", Message::Play, {"cover" + std::to_string(i)});
  wait(2999);
  check(ref.coaches.at("A").play.name.empty(), "early play");
  wait(1);
  check(ref.coaches.at("A").play.name == "attack" &&
            ref.coaches.at("B").play.name == "cover",
        "call");
  wait(1499);
  check(ref.coaches.at("A").play.formation.empty(), "early adjustment");
  wait(1);
  check(ref.coaches.at("A").play.formation == "deep", "adjustment");
  for (size_t i = 0; i < 4; i++) {
    wait(1999);
    check(ref.coaches.at("A").alternatives.size() == i, "early preload");
    wait(1);
    check(ref.coaches.at("A").alternatives.size() == i + 1, "preload");
  }
  wait(2499);
  check(state.radio && !ref.release(true, true), "before cutoff");
  wait(1);
  check(!state.radio && state.snap == 10 * second &&
            ref.coaches.at("B").play.name == "cover2",
        "exact cutoff lost");
  wait(2000);
  check(state.game == 598 * second && state.drive == 30 * second,
        "clock window");
  check(!ref.release(false, true) && !ref.release(true, false) &&
            ref.release(true, true),
        "snap rule");
  wait(4000);
  ref.whistle("A", "A:1", "B:1", false);
  wait(1000);
  check(state.drive == 26 * second && state.game == 594 * second,
        "carry through tackle");
  ref.timeout(true);
  wait(2000);
  check(state.radio && state.snap == 24 * second, "pause");
  ref.timeout(false);
  check(state.snap == 25 * second, "reset");
  ref.send("A", Message::Play, {"late"});
  ref.send("B", Message::Play, {"late"});
  wait(3000);
  check(!ref.hurry("B:1") && ref.hurry("A:1"), "hurry authority");
  check(!state.radio && !ref.send("B", Message::Play, {}) &&
            ref.coaches["A"].play.name.empty() &&
            ref.coaches["B"].play.name.empty(),
        "hurry tie");
  check(ref.release(true, true), "early legal snap");
  wait(26000);
  check(state.phase == Phase::Dead && ref.log.back().type == "drive turnover",
        "drive expiry");
  fresh();
  state.game = 122 * second;
  wait(19000);
  check(state.game == 120 * second && state.drive == 30 * second,
        "stop on protected boundary");
  wait(6000);
  check(ref.log.back().type == "delay warning", "warning");
  fresh();
  wait(25000);
  check(ref.log.back().type == "delay minor" && state.game == 120 * second,
        "minor");
  ref.whistle("A", "A:1", "B:1", false, true);
  wait(500);
  check(!state.radio && !state.snap && ref.release(true, true), "toss");
  wait(1000);
  check(state.game == 119 * second, "live");
  CSV events(out / "witness.csv",
             "ms,section,actor,type,game_us,drive_us,snap_us,radio,hurry");
  for (auto &w : ref.log) {
    check(!w.keys.empty(), "rule keys");
    events.row(w.instant / ms, w.section, w.actor, w.type,
               w.state.at("game_us"), w.state.at("drive_us"),
               w.state.at("snap_us"), w.state.at("radio"), w.state.at("hurry"));
  }
  Candidate list[] = {{"S", true, true, false, 1, 1, 0},
                      {"K", false, true, false, 1, .4, 0},
                      {"E", true, true, true, 1, 1, 0},
                      {"B", true, false, false, 1, 1, 0},
                      {"L", true, true, false, 1, .1, second},
                      {"R", true, true, false, .8, .9, 0}};
  check(designate(list, true, "S", second) == "R" &&
            designate(list, false, "", 0) == "S",
        "availability");
}
// Paired snap with precisely one difference. No one has moved and no
// one has spoken. An order change is private even across MESH delivery.
void hidden_order(const Match &m) {
  Plan ordered{"read", "split", "A:1"};
  ordered.relative = true;
  for (Id key : {"A:2", "A:3"}) {
    for (Tick t : {second, 3 * second}) {
      Vec point{24. + double(t) / second, 5, 0};
      auto &job = ordered.jobs[key];
      job.route[t] = point;
      job.windows.push_back({point, t, t + second});
    }
    ordered.reads.push_back(
        {key, 0, ordered.jobs[key].route.begin()->second, 2});
  }
  ordered.exit = Exit::Protect;
  auto copy = Plan::decode(ordered.encode());
  check(ordered == copy && ordered.digest() == copy.digest(), "plan wire");
  std::reverse(copy.reads.begin(), copy.reads.end());
  check(ordered.digest() != copy.digest(), "order hashed");
  auto bad = ordered;
  bad.reads[0].window = 2;
  bool invalid = false;
  try {
    (void)Plan::decode(bad.encode());
  } catch (const std::invalid_argument &) {
    invalid = true;
  }
  check(invalid, "invalid window");
  Core one(m, 40), two(m, 40);
  for (auto *core : {&one, &two}) {
    core->ref.whistle("A", "A:1", "B:1", true);
    core->ref.coaches["A"].play = core == &one ? ordered : copy;
    for (int i = 0; i < 200; ++i)
      core->step(m);
    check(core->ref.hurry("A:1") && core->ref.release(true, true),
          "private snap");
  }
  bool tested = false;
  for (int i = 0; i < 400; ++i) {
    auto a = one.step(m), b = two.step(m);
    for (auto &player : m.roster) {
      auto x = one.view(m, player), y = two.view(m, player);
      if (player.id == "A:1") {
        check(x.own.play.reads != y.own.play.reads, "different progression");
        continue;
      }
      check(x.own == y.own && x.own.play.reads.empty(), "private order");
      if (player.team == "A") {
        auto &job = x.own.play.jobs.at("A:2");
        check(job.windows.front().opens == x.clocks.snapped + second &&
                  job.windows.back().opens == x.clocks.snapped + 3 * second,
              "snap epoch");
      } else {
        tested = true;
        check(
            x.own.play.jobs.empty() && x.memory == y.memory &&
                x.others == y.others && x.board == y.board &&
                x.clocks == y.clocks &&
                a.contains(player.id) == b.contains(player.id) &&
                (!a.contains(player.id) || a.at(player.id) == b.at(player.id)),
            "hidden order before observable divergence");
      }
    }
  }
  check(tested, "defender twin present");
}
void boundary(Match m, Match other, const Path &out) {
  hidden_order(m);
  auto &a = m.roster[0];
  auto &hidden = other.roster.back();
  hidden.ratings.set(Rating::Catching, .01);
  hidden.ratings.set(Rating::Speed, 1);
  hidden.body.position = {-95, -10, 0};
  hidden.body.mass = 123;
  Core one(m, 40), two(other, 40);
  for (auto *core : {&one, &two}) {
    core->ref.whistle("A", a.id, "B:1", true);
    Plan plan{"test", "spread", a.id};
    plan.jobs["A:2"].route[4 * second] = {18, 5, 0};
    core->ref.send("A", Message::Play, plan);
    Plan private_plan{core == &one ? "secret" : "different"};
    private_plan.jobs["B:2"].route[5 * second] = {core == &one ? 30. : 80., 50.,
                                                  0.};
    core->ref.send("B", Message::Play, private_plan);
    core->ref.send("A", Message::Preload, {"alternate"});
  }
  auto id = hidden.id;
  // Hold practice evidence fixed. The teammate's subsequently hidden
  // ability and input iteration order must also be immaterial.
  other.roster[1].ratings.set(Rating::Catching, .05);
  std::reverse(other.roster.begin() + 1, other.roster.end());
  auto phase = one.minds.at(a.id).next;
  CSV boundary(out / "boundary.csv", "tick,decision,n_seen,ball,own_play");
  for (int t = 0; t <= 5000; t++) {
    auto x = one.step(m), y = two.step(other, {{id, Cue::Windup}});
    auto f = one.view(m, a), g = two.view(other, other.roster.front());
    check(f.memory == g.memory && f.others == g.others && f.own == g.own &&
              f.board == g.board && f.clocks == g.clocks && stub(f) == stub(g),
          "hidden truth");
    check(f.memory.tracks.empty() == (t * ms < phase + 63 * ms),
          "staggered delivery");
    if (x.contains(a.id)) {
      check(x.at(a.id) == y.at(a.id), "decision divergence");
      boundary.row(t, x.at(a.id), f.memory.tracks.size(),
                   int(bool(f.memory.ball)), f.own.play.name);
    }
  }
  for (auto &u : m.roster) {
    auto v = one.view(m, u);
    check(v.own.play.name == (u.team == "A" ? "test" : "secret"),
          "own radio only");
  }
  check(!one.signal(m, {"A:2", "GO", Meaning::SwitchPlay, false, "alternate"}),
        "wrong caller");
  check(one.signal(m, {a.id, "GO", Meaning::SwitchPlay, false, "alternate"}),
        "audible");
  for (int i = 0; i < 190; i++)
    one.step(m);
  check(one.minds.at("A:2").board.heard.empty(), "early speech");
  one.step(m);
  auto &receiver = one.minds.at("A:2");
  check(receiver.own.play.name == "alternate" &&
            receiver.board.heard.back().arrival == 5191 * ms,
        "preload switch");
  auto &enemy = one.minds.at("B:1").board;
  check(enemy.heard.size() == 1 && enemy.heard.front().probability[0] < 1 &&
            one.minds.at("B:1").own.play.name == "secret",
        "opponent meaning");
  check(one.signal(m, {a.id, "wave", Meaning::Help, true}), "sign");
  for (int i = 0; i < 64; i++)
    one.step(m);
  check(receiver.board.heard.size() == 2 && enemy.heard.size() == 1,
        "hand cone");
  check(one.signal(m,
                   {"B:1", "shade", Meaning::Cover, false, "B:1", {{}, "A:1"}}),
        "coverage change");
  for (int i = 0; i <= 190; i++)
    one.step(m);
  check(one.minds.at("B:1").own.play.jobs.at("B:1").responsibility == "A:1",
        "assignment change");
  // The observer can learn from his own subsequent observation, never
  // from the private payload. Verify the next signal uses the posterior.
  enemy.infer(0, Meaning::SwitchPlay, .7, m.standards);
  one.signal(m, {a.id, "GO", Meaning::SwitchPlay, false, "alternate"});
  for (int i = 0; i <= 190; i++)
    one.step(m);
  check(enemy.heard.back().probability[0] > enemy.heard.front().probability[0],
        "inferred meaning");
  check(one.ref.hurry(a.id), "hurry signal");
  for (const auto &u : m.roster) {
    auto v = one.view(m, u);
    check(!v.clocks.radio && v.clocks.hurry && v.clocks.receiver == a.id,
          "public declaration");
  }
}
void cost(Match m, const Path &out, bool stages = false) {
  m.roster.clear();
  for (int i = 0; i < 28; i++) {
    auto a = athlete(m, std::string(i % 2 ? "B:" : "A:") + std::to_string(i));
    a.body.position = {double(5 + 15 * (i % 7)), double(5 + 25 * (i / 7)), 0};
    a.body.gaze.angle = (i % 7 > 3 ? std::numbers::pi : 0.);
    m.roster.push_back(a);
  }
  m.ball.position = {51, 48, 2};
  Core core(m, 9);
  core.ref.whistle("A", "A:0", "B:1", true);
  core.ref.hurry("A:0");
  core.ref.release(true, true);
  StageCost perf;
  if (stages)
    core.profile = &perf;
  size_t choices = 0;
  std::string bytes;
  auto start = std::chrono::steady_clock::now();
  for (int i = 0; i < 30000; i++) {
    counting = stages;
    auto &answers = core.step(m);
    counting = false;
    for (auto &[id, chosen] : answers) {
      choices++;
      bytes += id + "=" + chosen + "\n";
    }
  }
  double duration =
      std::chrono::duration<double>(std::chrono::steady_clock::now() - start)
          .count();
  if (stages) {
    std::cout << "P10 new calls in Core::step " << allocations << "\n";
    check(!allocations, "P10 heap traffic");
    auto us = [](auto d) {
      return std::chrono::duration<double, std::micro>(d).count() / 30000;
    };
    std::cout << "stage us/tick capture " << us(perf.capture) << " occlusion "
              << us(perf.occlusion) << " memory "
              << us(perf.memory - perf.beliefs) << " beliefs "
              << us(perf.beliefs) << " mesh " << us(perf.mesh)
              << " view+choice " << us(perf.view) << "\n";
  }
  std::cout << "P10 " << duration << " s " << duration * 1e6 / 30000
            << " us/tick " << choices << " choices\n";
  check(core.ref.state.drive == 0 && choices == 28 * 159, "stress");
  CSV sig(out / "stress.csv", "n,phase,hash");
  for (auto &[id, mind] : core.minds) {
    std::string snapshot;
    for (auto &[key, t] : mind.memory.tracks) {
      snapshot += key;
      for (auto v : {t.position, t.velocity, t.variance})
        for (double d : v)
          snapshot += std::to_string(std::bit_cast<uint64_t>(d)) + " ";
    }
    sig.row(id, mind.next / ms % 63, sha256(snapshot));
  }
  sig.row(choices, "decisions", sha256(bytes));
}
void mesh(Match m, const Path &out) {
  clocks(m, out);
  for (Id id : {"A:1", "A:2", "A:3", "B:1", "B:2"})
    m.roster.push_back(athlete(m, id));
  m.roster[1].body.position = {5, 0, 0};
  m.roster[1].body.gaze.angle = std::numbers::pi;
  m.roster[1].role = "Keeper";
  m.roster[2].body.position = {2, 31, 0};
  m.roster[3].body.position = {5, 5, 0};
  m.roster[4].body.position = {-55, 0, 0};
  m.ball.position = {10, 3, 2};
  boundary(m, m, out);
  m.roster[0].role = "STR";
  auto fixture = m;
  auto spare = athlete(m, "A:spare");
  spare.ratings.set(Rating::Playmaking, 1);
  spare.ratings.set(Rating::Speed, 0);
  spare.body.position = {90, 0, 0};
  fixture.roster.push_back(spare);
  fixture.roster[3].ratings.set(Rating::Defending, 1);
  for (auto &u : fixture.roster)
    fixture.situation.personnel.push_back(
        {{}, u.id, u.team, u.role.empty() ? "field" : u.role, true});
  Core selectors(fixture, 40);
  selectors.scrimmage(fixture, "A", "A:snap", {10, 0, 0}, true);
  check(selectors.ref.state.receiver == "A:1" &&
            selectors.ref.state.defender == "B:1",
        "roster selectors");
  CSV sounds(out / "hearing.csv", "distance,n,expected,observed,z");
  Random r("CX4/hearing");
  for (double d : {5., 10., 12.35, 15., 20., 24.7, 25., 30., 40.}) {
    double chance = audible(d, m.standards);
    double expected = d <= 12.35 ? 1 : d > 24.7 ? 0 : 1.5 - d / 24.7;
    int n = 40000, count = 0;
    for (int i = 0; i < n; i++)
      count += r.random() < chance;
    double sd = std::sqrt(expected * (1 - expected) / n),
           rate = double(count) / n;
    check(std::abs(rate - expected) <= 5 * sd, "audible rate");
    sounds.row(d, n, expected, rate, sd ? (rate - expected) / sd : 0);
  }
  CSV learning(out / "signals.csv", "instinct,exposures,meaning_probability");
  double previous = 0;
  for (double inst : ratings) {
    MessageBoard board;
    Distribution start;
    start.fill(1);
    auto &d = board.meanings[{"B", "word"}];
    d = start;
    for (int j = 1; j <= 40; j++) {
      board.heard.push_back({"B", "B:1", "word", j * second, {}});
      board.infer(j - 1, Meaning::Help, inst, m.standards);
      double probability = d.back() / (d.size() - 1 + d.back());
      if (j == 1 || j == 10 || j == 40)
        learning.row(inst, j, probability);
      if (j == 10) {
        check(probability > previous, "signal learning");
        previous = probability;
      }
    }
  }
  cost(m, out);
}
} // namespace vision
int main(int argc, char **argv) try {
  using namespace vision;
  check(argc == 3 || (argc == 4 &&
                      (Id(argv[3]) == "--stages" || Id(argv[3]) == "--cost")),
        "rules output [--cost]");
  auto m = load_match(argv[1]);
  Path out(argv[2]);
  std::filesystem::create_directories(out);
  if (argc == 4) {
    cost(m, out, Id(argv[3]) == "--stages");
    return 0;
  }
  optical(m, out);
  cognition(m, out);
  mesh(m, out);
} catch (const std::exception &e) {
  std::cerr << e.what() << '\n';
  return 1;
}
