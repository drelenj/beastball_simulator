#include "catch_lab.hpp"
#include "cx/solid.hpp"
#include "floating.hpp"
#include "quote.hpp"
#include "replay.hpp"

namespace labs6 {
namespace {
// An imposed pass, with matched motor draws and a prescribed initial route.
// The receiver may break it for the warning or the sight of the free ball.
void trial(Match m, const League &l, CSV &out, CSV &details, CSV &arms,
           CSV &errors, int seed, int metres, int route, bool away, bool warn,
           double passing, double catching, GridTest *grid = nullptr) {
  auto sender = athlete(m, "A"), receiver = sender;
  if (grid) {
    grid->grid[grid->from].apply(sender.body, l.p);
    grid->grid[grid->to].apply(receiver.body, l.p);
  }
  sender.id = "A:01";
  receiver.id = "A:02";
  sender.role = receiver.role = "field";
  sender.ratings.set(Rating::Passing, passing);
  receiver.ratings.set(Rating::Catching, catching);
  receiver.body.pose = Pose::Empty;
  sender.body.position = {15, 50, 0};
  receiver.body.position = {15. + metres, 50, 0};
  auto face = away ? 0. : std::numbers::pi;
  receiver.body.gaze.angle = receiver.body.torso.angle = face;
  Limits limits(receiver.ratings, l.p);
  receiver.body.velocity = {route ? limits.top / 2 : 0, 0, 0};
  m.roster = {sender, receiver};
  m.situation.personnel.clear();
  for (auto &a : m.roster)
    m.situation.personnel.push_back({{}, a.id, a.team, a.role, true});
  m.situation.possession = "A";
  m.ball.position = sender.body.position;
  m.ball.position[2] = sender.body.height;
  m.ball.velocity = m.ball.spin = {};
  m.ball.holder = sender.id;
  prism::Core core(m, seed);
  core.ref.whistle("A", sender.id, "B:01", true);
  prism::Plan play{"P1", "split", sender.id, "hold"};
  if (route == 2)
    play.jobs[receiver.id].route[4 * second] = {15. + metres + limits.top * 2,
                                                50, 0};
  core.ref.coaches["A"].play = play;
  core.ref.revision++;
  core.ref.hurry(sender.id);
  check(core.ref.release(true, true), "P1 release");
  core.step(m);
  auto &track = core.minds.at(sender.id).memory.tracks[receiver.id];
  track.team = "A";
  track.position = receiver.body.position;
  track.velocity = receiver.body.velocity;
  track.updated = track.captured = core.ref.state.now;
  auto hidden = m;
  hidden.roster[1].body.position = {1, 1, 0};
  hidden.roster[1].ratings.set(Rating::Catching, 0);
  hidden.roster[0].ratings.set(Rating::Passing, 0);
  hidden.roster[0].body.position = {77, 42, 0};
  hidden.ball.position = {1, 2, 3};
  Facts passer{sender.id, sender.role, 1, true};
  Agent policy(l, passer, seed, sender.ratings),
      shadow(l, passer, seed, sender.ratings);
  auto menu = policy.decide(core.view(m, sender), passer);
  boundary(menu, shadow.decide(core.view(hidden, sender), passer));
  const Option *choice = nullptr;
  for (auto &o : menu.actions)
    if (o.family == Family::Pass &&
        (!choice || o.perceived > choice->perceived))
      choice = &o;
  check(choice != nullptr, "P1 no pass");
  auto o = *choice;
  if (grid && std::getenv("CX_PAIR_COMMANDS")) {
    auto &input = grid->quotes;
    std::string line;
    int id = -1, won, arc, style, mode;
    while (std::getline(input, line)) {
      std::replace(line.begin(), line.end(), ',', ' ');
      std::istringstream row(line);
      if (!(row >> id) || id < seed)
        continue;
      auto &q = o.request;
      row >> won >> arc >> style >> mode >> q.speed >> q.elevation >>
          q.azimuth >> q.spin_rate >> q.spin_axis[0] >> q.spin_axis[1] >>
          q.spin_axis[2] >> o.delay >> o.flight >> o.target[0] >> o.target[1] >>
          o.target[2];
      check(row && id == seed && won, "matched receiver throw");
      q.style = Style(style);
      q.mode = ThrowMode(mode);
      o.arc = Arc(arc);
      break;
    }
    check(id == seed, "missing throw");
  }
  if (grid)
    grid->prices(seed, menu, *choice);
  if (grid && grid->pricing_only) {
    if (grid->from == 4 && grid->to == 4 && grid->quotes.is_open())
      quote(l, core.view(m, sender), passer, policy.predictor, seed, o,
            grid->quotes, grid->counterfactual);
    return;
  }
  Throwing arm{l.p};
  auto wind =
      Windup::begin(sender, o.request, std::llround(o.delay * second), arm);
  Tick eta = wind.release + std::llround(o.flight * second);
  if (warn)
    core.signal(m, Message{sender.id,
                           "P1",
                           prism::Meaning::Pass,
                           false,
                           receiver.id,
                           core.ref.state.now + eta,
                           o.target,
                           {}});
  Facts f{receiver.id, receiver.role, 1};
  Agent agent(l, f, seed, receiver.ratings), twin(l, f, seed, receiver.ratings);
  Motor motor;
  motor.command.gaze = face;
  Match physical = m;
  physical.roster = {receiver};
  contact::Arena arena(physical, seed);
  contact::Solid solid(l.p);
  Vec previous{};
  auto &u = arena.players.front();
  Cycle rng(seed);
  Handling h{l.p};
  State flight{};
  bool heard = false, seen = false, meet = false, complete = false,
       released = false;
  Tick start = core.ref.state.now;
  Tick closest = 0, margin = 0;
  double gap = 0, miss = std::numeric_limits<double>::max();
  CatchSample record;
  Replay replay;
  Id first = "none";
  bool back = false;
  bool solid_hand = false;
  int floors = 0;
  for (Tick t = 0; t <= eta + timing(receiver.ratings, l.p).cadence; t += ms) {
    if (!released && t >= wind.start)
      if (auto d = wind.finish(sender, t, arm, rng)) {
        flight = d->ball();
        if (grid) {
          auto notice = std::llround(l.c.say_ms * ms) +
                        timing(receiver.ratings, l.p).reaction;
          grid->floating(l, receiver, flight, o.target, seed, metres, route,
                         std::max<Tick>(0, t - notice), eta - t);
        }
        previous = flight.p;
        released = true;
        m.ball.holder.clear();
      }
    if (released) {
      m.ball.position = flight.p;
      m.ball.velocity = flight.v;
      m.ball.spin = flight.spin;
    }
    m.roster[1] = u.a;
    core.step(m);
    auto v = core.view(m, u.a), w = core.view(hidden, u.a);
    heard |= !v.board.heard.empty();
    seen |= v.memory.ball && v.memory.ball->captured >= start + wind.release;
    f.set_elapsed = motor.elapsed_set(t);
    auto next = agent.tick(v, f), other = twin.tick(w, f);
    check(bool(next) == bool(other), "P1 clock");
    if (next) {
      boundary(*next, *other);
      // In the joint field/air menu the support helper must not rewrite
      // every catch as an announced pass abandoned to the ground.
      if (warn && heard && seen && t < eta) {
        bool contest = false, support = false, priced = false;
        for (auto &o : next->actions) {
          support |= o.family == Family::Run;
          if (o.contest == Action::Catch && o.family == Family::Meet) {
            contest = true;
            priced |= o.score.mass[size_t(Result::Catch)] > 0 ||
                      o.score.mass[size_t(Result::Miss)] > 0;
          }
        }
        check(!contest || !support || priced, "P1 lost catch scores");
      }
      motor.accept(*next, u, t, l, rng);
      meet |= motor.action.family == Family::Meet;
    }
    auto copy = motor;
    motor.track(v, l, t, &agent.predictor.flight);
    copy.track(w, l, t, &twin.predictor.flight);
    check(motor.aim == copy.aim && motor.launch == copy.launch &&
              motor.guard_reach == copy.guard_reach &&
              motor.meeting == copy.meeting &&
              motor.incoming_path == copy.incoming_path,
          "P1 tracking");
    motor.execute(u, t, l, limits);
    auto cmd = motor.command;
    if (motor.action.contest == Action::Leave &&
        motor.action.meaning != prism::Meaning::Pass) {
      cmd = {0, face, cmd.gaze, away ? Mode::Forward : Mode::Back, 0};
    }
    motor.stride(u, t, l, limits, cmd);
    motor.place(u.a.body, t, l);
    if (!released)
      continue;
    auto attempt = motor.attempt(u.a.body);
    double delta = norm(sub(flight.p, o.target));
    auto contact = h.contact(u.a, attempt, flight, t, m.ball.material);
    arena.ball = m.ball;
    arena.step(t);
    auto pocket = contact::Pocket::approach(h, u.a, attempt, arena.ball, t);
    replay.push(l, u.a.body, flight.p, t, v.clocks.now, agent.predictor.flight);
    auto body =
        contact ? std::optional<cx::contact::Deflection>{}
                : solid.resolve(arena, previous, Window{}, false, {&pocket, 1});
    previous = flight.p;
    if (delta < miss || contact || body) {
      record.sample(h, u.a, attempt, flight, t);
      closest = t;
      miss = delta;
      gap = norm(horizontal(sub(u.a.body.position, o.target)));
      margin = t - motor.hands_since - std::llround(l.c.set_s * second);
      if (!attempt.sighted || attempt.action == Action::Leave)
        margin = std::min<Tick>(margin, -std::llround(l.c.set_s * second));
    }
    if (body) {
      first = "body";
      solid_hand = body->hand;
      auto armsNow = h.arms(u.a.body, attempt);
      for (int j = 0; j < 2; j++)
        if (solid_hand &&
            !h.presented(u.a.body, j, sub(flight.v, armsNow[j].velocity)))
          back = true;
      replay.first = std::to_string(int(body->site));
      break;
    }
    if (contact) {
      first = "hand";
      complete = resolve(std::span<const Touch>(&*contact, 1), m.ball.material,
                         l.p, rng)
                     .holder == receiver.id;
      break;
    }
    auto nextBall = l.flight.advance(flight, l.flight.dt);
    if (flight.v[2] < 0 && nextBall.v[2] >= 0 &&
        ++floors > int(o.arc == Arc::Bounce))
      break;
    flight = nextBall;
  }
  check(released, "P1 windup");
  if (first == "hand")
    replay.first = first;
  if (grid)
    grid->body.row(seed, metres, route, grid->from, grid->to,
                   replay.best <= l.c.two_window, first == "body",
                   !solid_hand && replay.first == std::to_string(int(
                                                      contact::Site::Forearm)),
                   solid_hand, back, first == "hand", complete,
                   std::max(record.left, record.right), margin / ms);
  replay.write(l, receiver, seed, warn, &arms, errors);
  record.write(details, seed, warn, wind.release, first,
               complete          ? "secure"
               : first == "hand" ? "deflection"
                                 : "miss");
  out.row(seed, metres, route, away, warn, passing, catching, heard, seen, meet,
          complete, gap, margin / ms, wind.release / ms, eta / ms, closest / ms,
          miss, o.target[0], o.target[1]);
}
} // namespace
void passing_lab(const Match &m, const League &l, const Path &out) {
  CSV csv(out / "P1.csv",
          "seed,m,route,away,warn,passing,catching,heard,seen,meet,complete,"
          "gap,margin_ms,release_ms,eta_ms,sample_ms,ball_gap,tx,ty");
  CSV details(out / "P1_catch.csv", CatchSample::header);
  CSV arms(out / "P1_arms.csv", Replay::header),
      errors(out / "P1_error.csv", Replay::pathHeader);
  if (auto data = std::getenv("CX_GRID")) {
    GridTest grid(out, data);
    if (auto list = std::getenv("CX_PAIR_COMMANDS")) {
      grid.from = grid.to = 4;
      std::ifstream paired(list);
      std::string line;
      std::getline(paired, line);
      size_t count = 0;
      while (std::getline(paired, line)) {
        std::replace(line.begin(), line.end(), ',', ' ');
        std::istringstream row(line);
        int seed, metres, route, from, to, reachable, body, forearm;
        row >> seed >> metres >> route >> from >> to >> reachable >> body >>
            forearm;
        if (!forearm)
          continue;
        trial(m, l, csv, details, arms, errors, seed, metres, route, false,
              true, .7, .7, &grid);
        count++;
      }
      check(count == 108, "paired loss population");
      return;
    }
    if (auto bank = std::getenv("CX_FH_BANK")) {
      grid.replay(l, athlete(m, "A"), bank);
      return;
    }
    for (int i = 0; i < 9; i++)
      for (int j = 0; j < 9; j++) {
        grid.from = (i + 4) % 9;
        grid.to = (j + 4) % 9;
        for (int trialno = 0; trialno < (!i && !j ? 1800 : 24); trialno++)
          trial(m, l, csv, details, arms, errors, 100000 + trialno,
                5 * (1 + trialno % 4), trialno / 4 % 3, false, true, .7, .7,
                &grid);
        grid.body.out.flush();
        grid.fh.out.flush();
      }
    return;
  }
  int seed = 0;
  for (int d = 5; d <= 40; d += 5)
    for (int route : {0, 1, 2})
      for (bool away : {false, true})
        for (int p = 4; p <= 10; p++)
          for (int c = 4; c <= 10; c++) {
            seed++;
            for (bool warn : {false, true})
              trial(m, l, csv, details, arms, errors, seed, d, route, away,
                    warn, p / 10., c / 10.);
          }
}
// Impose relative velocity at the palms. No travel, forecast or target
// selection uncertainty belongs in this conditional test.
void catch_lab(Match m, const League &l, const Path &out) {
  CSV csv(
      out / "ccatch.csv",
      "moving,catching,relative_mps,capacity,n,secure,p,observed,z,margin_ms");
  Handling h{l.p};
  Cycle rng(1);
  constexpr int n = 4096;
  auto a = athlete(m, "A");
  a.body.pose = Pose::Empty;
  a.body.torso.angle = 0;
  m.roster = {a};
  auto set = std::llround(l.c.set_s * second);
  auto frame = timing(a.ratings, l.p).sense;
  for (bool moving : {false, true}) {
    contact::Arena ar(m, 1);
    auto &u = ar.players.front();
    auto &b = u.a.body;
    Limits limits(a.ratings, l.p);
    auto speed = moving ? limits.top / 2 : 0.;
    b.velocity = {speed, 0, 0};
    auto shoulder = b.parts[size_t(Part::LArm)].from[2];
    Tick when = set + 2 * frame;
    auto origin = b.position;
    auto point = add(origin, Vec{speed * double(when) / second +
                                     (b.standing_reach - shoulder) / 2,
                                 0, shoulder});
    Motor motor;
    Menu menu;
    auto &o = menu.choice;
    o.family = Family::Meet;
    o.contest = Action::Catch;
    o.hands = Hold::Two;
    o.target = point;
    o.flight = double(when) / second;
    o.set_delay = frame;
    menu.actions.push_back(o);
    motor.accept(menu, u, 0, l, rng);
    for (Tick t = 0; t <= when; t += ms) {
      b.position = add(origin, scale(b.velocity, double(t) / second));
      motor.execute(u, t, l, limits);
      motor.place(b, t, l);
      check(motor.palms.active == (t >= frame), "autonomous catch clock");
      check(motor.command.holding_set == (t >= frame + set),
            "set while moving");
      for (auto i : {Part::LHand, Part::RHand})
        check(norm(b.parts[size_t(i)].velocity) <= l.c.palm_speed + 1e-8,
              "palm rate");
    }
    auto q = motor.attempt(b);
    // With the same delivered frame the last admissible revision
    // must move the requested point, the following tick cannot.
    auto pilot = m;
    pilot.roster = {u.a};
    prism::Core reader(pilot, 1);
    auto &track = reader.minds.at(u.a.id).memory.ball.emplace();
    track.position = add(point, Vec{1, 0, 0});
    track.captured = track.updated = reader.ref.state.now;
    auto view = reader.view(pilot, u.a);
    auto changed = pilot;
    changed.ball.position = {99, 20, 1};
    auto twin = reader.view(changed, u.a);
    auto deadline = when - timing(u.a.ratings, l.p).latest_lead;
    auto legal = motor, hidden = motor, late = motor;
    legal.track(view, l, deadline);
    hidden.track(twin, l, deadline);
    late.track(view, l, deadline + ms);
    check(legal.aim != motor.aim && legal.aim == hidden.aim &&
              late.aim == motor.aim,
          "D2 controlled catch and reflex deadline");
    auto run = b;
    run.jump = Jump::Grounded;
    run.velocity = {limits.top * limits.set_run, 0, 0};
    run.travel.angle = run.torso.angle = 0;
    Command drive{0, 0, 0, Mode::Forward, 1};
    drive.holding_set = true;
    move(run, limits, drive);
    check(norm(run.velocity) <= limits.top * limits.set_run + 1e-8,
          "running set cap");
    auto hands = h.arms(b, q);
    auto v = scale(add(hands[0].velocity, hands[1].velocity), .5);
    auto approach = m.ball;
    approach.velocity = sub(v, Vec{15, 0, 0});
    approach.position = add(point, Vec{l.c.two_window * 2, 0, 0});
    auto testHands = u.a;
    for (auto side : {Part::LHand, Part::RHand})
      testHands.body.parts[size_t(side)].palm_normal = {-1, 0, 0};
    check(!contact::Pocket::approach(h, testHands, q, approach, when).left,
          "back of hand is solid");
    for (auto side : {Part::LHand, Part::RHand})
      testHands.body.parts[size_t(side)].palm_normal = {0, 1, 0};
    check(!contact::Pocket::approach(h, testHands, q, approach, when).left,
          "edge of hand is solid");
    auto open = contact::Pocket::approach(h, u.a, q, approach, when);
    check(open.left && open.right, "inbound line to both active palms");
    check(!contact::Pocket::approach(h, u.a, q, approach, frame - ms).left,
          "no pocket before commitment");
    approach.position[1] += 2 * l.c.two_window;
    check(!contact::Pocket::approach(h, u.a, q, approach, when).left,
          "miss hits a solid hand");
    for (int r = 4; r <= 10; ++r) {
      u.a.ratings.set(Rating::Catching, r / 10.);
      double cap = h.capacity(u.a, Hold::Two, true, false);
      for (int rel = 15; rel <= 50; rel += 5) {
        State s{point, sub(v, Vec{double(rel), 0, 0}), {}};
        auto first = h.contact(u.a, q, s, when, m.ball.material);
        double expected = h.probability(rel, cap);
        check(first && std::abs(first->chance - expected) < 1e-10,
              "C-catch conditional");
        int secured = 0;
        for (int j = 0; j < n; ++j)
          secured += resolve(std::span<const Touch>(&*first, 1),
                             m.ball.material, l.p, rng)
                         .holder == a.id;
        csv.row(moving, r / 10., rel, cap, n, secured, expected,
                double(secured) / n,
                (secured - n * expected) /
                    std::sqrt(n * expected * (1 - expected)),
                frame / ms);
      }
    }
  }
}
} // namespace labs6
