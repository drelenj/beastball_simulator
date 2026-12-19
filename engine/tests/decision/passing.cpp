#include "catch_lab.hpp"

namespace labs6 {
namespace {
// An imposed pass, with matched motor draws and a prescribed initial route.
// The receiver may break it for the warning or the sight of the free ball.
void trial(Match m, const League &l, CSV &out, CSV &details, int seed, int metres, int route,
           bool away, bool warn, double passing, double catching) {
  auto sender = athlete(m, "A"), receiver = sender;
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
  auto &o = *choice;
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
  contact::Arena arena(m, seed);
  auto &u = arena.players.at(1);
  Cycle rng(seed);
  Handling h{l.p};
  State flight{};
  bool heard = false, seen = false, meet = false, complete = false,
       released = false;
  Tick start = core.ref.state.now;
  Tick closest = 0, margin = 0;
  double gap = 0, miss = std::numeric_limits<double>::max();
  CatchSample record; Id first="none";
  int floors = 0;
  for (Tick t = 0; t <= eta + timing(receiver.ratings, l.p).cadence; t += ms) {
    if (!released && t >= wind.start)
      if (auto d = wind.finish(sender, t, arm, rng)) {
        flight = d->ball();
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
    f.set_elapsed =
        motor.action.contest == Action::Leave ? 0 : t - motor.hands_since;
    auto next = agent.tick(v, f), other = twin.tick(w, f);
    check(bool(next) == bool(other), "P1 clock");
    if (next) {
      boundary(*next, *other);
      motor.accept(*next, u, t, l, rng);
      meet |= motor.action.family == Family::Meet;
    }
    auto copy = motor;
    motor.track(v, l, t, &agent.predictor.flight);
    copy.track(w, l, t, &twin.predictor.flight);
    check(motor.aim == copy.aim, "P1 tracking");
    motor.execute(u, t, l, limits);
    auto cmd = motor.command;
    if (motor.action.contest == Action::Leave &&
        motor.action.meaning != prism::Meaning::Pass) {
      cmd = {0, face, cmd.gaze, away ? Mode::Forward : Mode::Back, 0};
    }
    contact::locomote(l.law, u, limits, cmd);
    if (!released)
      continue;
    auto attempt = motor.attempt(u.a.body);
    double delta = norm(sub(flight.p, o.target));
    auto contact = h.contact(u.a, attempt, flight, t, m.ball.material);
    if (delta < miss || contact) {
      record.sample(h,u.a,attempt,flight,t);
      closest = t;
      miss = delta;
      gap = norm(horizontal(sub(u.a.body.position, o.target)));
      margin = t - motor.hands_since - std::llround(l.c.set_s * second);
      if (!attempt.sighted || attempt.action == Action::Leave)
        margin = std::min<Tick>(margin, -std::llround(l.c.set_s * second));
    }
    if (contact) {
      first="hand";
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
  record.write(details,seed,warn,wind.release,first,complete?"secure":first=="hand"?"deflection":"miss");
  out.row(seed, metres, route, away, warn, passing, catching, heard, seen, meet,
          complete, gap, margin / ms, wind.release / ms, eta / ms, closest / ms,
          miss, o.target[0], o.target[1]);
}
} // namespace
void passing_lab(const Match &m, const League &l, const Path &out) {
  CSV csv(out / "P1.csv",
          "seed,m,route,away,warn,passing,catching,heard,seen,meet,complete,"
          "gap,margin_ms,release_ms,eta_ms,sample_ms,ball_gap,tx,ty");
  CSV details(out/"P1_catch.csv",CatchSample::header);
  int seed = 0;
  for (int d = 5; d <= 40; d += 5)
    for (int route : {0, 1, 2})
      for (bool away : {false, true})
        for (int p = 4; p <= 10; p++)
          for (int c = 4; c <= 10; c++) {
            seed++;
            for (bool warn : {false, true})
              trial(m, l, csv, details, seed, d, route, away, warn, p / 10., c / 10.);
          }
}
} // namespace labs6
