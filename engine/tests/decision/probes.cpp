#include "../../src/air_math.hpp"
#include "fixture.hpp"
#include <set>
namespace labs6 {
using contact::Move;
struct Scene {
  const League &l;
  const Match &base;
  Athlete a;
  Facts f;
  prism::Tracks mem;
  prism::Profiles profile;
  prism::Playbook book;
  prism::MessageBoard board;
  PublicState pub;
  prism::Officials ref;
  Random r{621};
  explicit Scene(Match &m, const League &l)
      : l(l), base(m), a(athlete(m, "A", 200, 1)), f{a.id, "field", 1, true} {
    a.body.position = {40, 50, 0};
    a.body.pose = Pose::Loaded;
    ref.offence = pub.possession = "A";
    ref.drive = 30 * second;
    ref.now = second;
    ref.phase = prism::Phase::Live;
    mem.ball = prism::Motion{{40, 50, 2}};
  }
  void track(Id id, Vec pos, Vec velocity = {}, double sd = .1) {
    auto team = id.substr(0, 1);
    auto b = a;
    b.team = team;
    b.id = id;
    profile.start(a, b, l.p, r);
    auto &t = mem.tracks[id];
    t.team = team;
    t.position = pos;
    t.velocity = velocity;
    t.variance = {sd * sd, sd * sd, sd * sd};
    t.captured = t.updated = ref.now;
    pub.personnel.push_back({{}, id, team, "field", true, false, false, false});
  }
  prism::AthleteView read() const {
    return {a.team, {a.body, a.ratings}, mem, profile.known, book, board, pub,
            ref};
  }
  Menu pick(int seed = 42) {
    Agent brain(l, f, seed, a.ratings), twin(l, f, seed, a.ratings);
    auto result = brain.decide(read(), f);
    // Rebuild the view from the delivered evidence in a world with
    // different hidden skills, positions and routes. Do not sense again.
    Match world = base;
    world.roster = {a};
    world.ball.position = {2, 2, 2};
    for (auto &[id, k] : profile.known) {
      auto unseen = a;
      unseen.id = id;
      unseen.team = k.team;
      unseen.body.position = {90, 90, 0};
      unseen.body.velocity = {-9, 1, 0};
      for (auto &r : unseen.ratings.value)
        r = .01;
      world.roster.push_back(unseen);
    }
    world.situation = pub;
    prism::Core shadow(world, seed);
    auto &mind = shadow.minds.at(f.id);
    static_cast<prism::Tracks &>(mind.memory) = mem;
    mind.profiles = profile;
    mind.board = board;
    mind.own = book;
    shadow.ref.state = ref;
    auto other = shadow.view(world, a);
    check(other.memory == mem && other.others == profile.known &&
              other.own == book,
          "D2 evidence");
    boundary(result, twin.decide(other, f));
    return result;
  }
};
size_t number(const Menu &m, Family f) {
  return std::count_if(m.actions.begin(), m.actions.end(),
                       [&](auto &o) { return o.family == f; });
}
// D3 alternate deliveries. Prescribed hand targets at the lane midpoint
// and at the catch point. No Monte Carlo sampling from a decision score.
void replay(const Scene &s, const Option &o, double range, CSV &table,
            int sequence) {
  auto &l = s.l;
  auto receiver = s.a, defender = s.a;
  receiver.id = "A:R";
  receiver.body.position = s.mem.tracks.at(receiver.id).position;
  defender.id = "B:M";
  defender.team = "B";
  defender.body.position = s.mem.tracks.at(defender.id).position;
  receiver.body.pose = defender.body.pose = Pose::Empty;
  receiver.body.torso.angle = defender.body.torso.angle = -std::numbers::pi / 2;
  // Independent motor streams across candidate paths as well as within one
  // path.
  for (int i = 1; i <= 32; i++) {
    int seed = 32 * sequence + i;
    Cycle draws(seed);
    auto sample =
        Throwing{l.p}.launch(s.a, o.request, &draws.stream("throw.aim", s.a.id),
                             &draws.stream("throw.touch", s.a.id),
                             &draws.stream("throw.spin.rate", s.a.id),
                             &draws.stream("throw.spin.axis", s.a.id));
    auto ball = sample.ball();
    auto elapsed = sample.action + sample.load + sample.brake + sample.plant +
                   Tick(o.delay * second);
    Result result = Result::Drop;
    int impacts = 0;
    Window contest;
    for (int step = 0; step < 5000; step++) {
      Tick at = elapsed + step * ms;
      std::vector<air::Touch> touches;
      for (auto *actor : {&defender, &receiver}) {
        if (distance(actor->body.position, ball.p) > actor->body.arm_span)
          continue;
        Vec target = o.target;
        target[1] = actor->body.position[1];
        Attempt request{Action::Catch, Hold::Two, 0, true, false, target};
        if (auto touch = Handling{l.p}.contact(*actor, request, ball, at,
                                               l.flight.material))
          touches.push_back(*touch);
      }
      if (auto actual =
              contest.sample(at, touches, l.flight.material, l.p, draws)) {
        result = actual->holder.empty()          ? Result::Drop
                 : actual->holder == receiver.id ? Result::Catch
                                                 : Result::Intercept;
        break;
      }
      auto start = ball;
      ball = l.flight.advance(ball, l.flight.dt);
      bool floor = start.v[2] < 0 && ball.v[2] >= 0;
      auto end =
          Judge::end(l.pitch, start.p, ball.p, 1, false, false, false, floor);
      if (end == Judge::Boundary) {
        result = Result::Boundary;
        break;
      }
      if (floor && ++impacts > (o.arc == Arc::Bounce))
        break;
    }
    auto &pm = o.score.mass;
    table.row(range, int(o.arc), seed,
              pm[size_t(Result::Catch)] + pm[size_t(Result::Immediate)],
              pm[size_t(Result::Intercept)], pm[size_t(Result::Drop)],
              pm[size_t(Result::Boundary)], result == Result::Catch,
              result == Result::Intercept, result == Result::Drop,
              result == Result::Boundary);
  }
}
void audit(Match &m, const League &l, const Path &out) {
  int sequence = 0;
  CSV cases(out / "replay.csv", "metres,arc,seed,p_catch,p_intercept,p_drop,p_"
                                "boundary,catch,intercept,drop,boundary");
  CSV gates(out / "boundary.csv",
            "metres,pass,shot,direct,high,bounce,styles,apertures,spin,delayed,"
            "top_speed_mps,trials,refined,bounded,unsearched");
  for (double d : {2.99, 3., 3.99, 4., 10., 19.99, 20., 22., 22.01, 30., 30.01,
                   32., 32.01, 34., 34.01, 37., 45.}) {
    Scene s(m, l);
    s.a.body.position = {100 - d, 50, 0};
    s.track("A:R", {100 - d, 50 + d, 0});
    s.track("B:M", {100 - d, 50 + d / 2, 0});
    s.track("B:K", {99, 50, 0});
    s.pub.personnel.back().role = "Keeper";
    s.book.play.name = "quick";
    s.book.play.jobs["A:R"].route[s.ref.now + second] = {100 - d, 50 + d, 0};
    auto actions = s.pick();
    std::array<int, 3> arcs{};
    std::set<Style> styles;
    std::set<Vec> aperture;
    int spins = 0, late = 0;
    double fastest = 0;
    for (auto &o : actions.actions) {
      if (o.family == Family::Shot)
        aperture.insert(o.target);
      if (o.family != Family::Pass)
        continue;
      arcs[size_t(o.arc)]++;
      styles.insert(o.request.style);
      spins += o.request.spin_rate > 0;
      late += o.delay > 0;
      fastest = std::max(fastest, o.request.speed);
      auto motor = Throwing{l.p}.launch(s.a, o.request);
      std::vector<Impact> hits;
      auto state = l.flight.advance(motor.ball(), o.flight, &hits);
      check(norm(sub(state.p, o.target)) <= l.p["two_window"] &&
                hits.size() == int(o.arc == Arc::Bounce),
            "D1 flight replay");
    }
    auto pass = number(actions, Family::Pass),
         shot = number(actions, Family::Shot);
    for (auto arc : {Arc::Direct, Arc::High, Arc::Bounce}) {
      const Option *best = nullptr;
      for (auto &o : actions.actions)
        if (o.family == Family::Pass && o.arc == arc &&
            (!best || o.score.value > best->score.value))
          best = &o;
      if (best)
        replay(s, *best, d, cases, sequence++);
    }
    gates.row(d, pass, shot, arcs[0], arcs[1], arcs[2], styles.size(),
              aperture.size(), spins, late, fastest, actions.trials,
              actions.refined, actions.bounded, actions.unsearched);
    check(pass && shot && late && number(actions, Family::Carry) > 12 &&
              number(actions, Family::Reset),
          "D1 missing reachable action");
  }
  Scene s(m, l);
  s.track("A:near", {39, 50, 0});
  s.track("A:far", {40, 60, 0});
  s.a.body.pose = Pose::Exposed;
  Agent agent(l, s.f, 72, s.a.ratings);
  agent.remember({"A:near", Arc::Direct, "left pinned", s.ref.now});
  auto first = agent.decide(s.read(), s.f);
  auto old =
      std::find_if(first.actions.begin(), first.actions.end(), [](auto &o) {
        return o.family == Family::Pass && o.partner == "A:near";
      });
  check(old != first.actions.end(), "D5 specific failure");
  agent.adopt(*old);
  s.pub.personnel[0].frozen = true;
  s.ref.now += 189 * ms;
  auto after = agent.decide(s.read(), s.f);
  check(after.choice.partner != "A:near" && number(after, Family::Pass) &&
            !number(after, Family::Exchange),
        "D5 frozen");
  check(!Agent::switches(0, .03, 0, l.p) &&
            Agent::switches(0, .03001, 0, l.p) &&
            !Agent::switches(0, .05, .03, l.p),
        "D5 margin");
  auto timer = timing(s.a.ratings, l.p);
  decision::Clock clock;
  clock.next = 2 * second;
  check(!clock.due(s.read(), s.f, timer) &&
            clock.next == s.ref.now + timer.reaction,
        "D5 event wake");
  s.ref.now = clock.next;
  check(clock.due(s.read(), s.f, timer) &&
            clock.next == s.ref.now + timer.cadence,
        "D5 cadence");
  s.a.body.left_pinned = s.a.body.right_pinned = true;
  auto locked = s.pick();
  check(!number(locked, Family::Pass) && !number(locked, Family::Shot) &&
            number(locked, Family::Carry),
        "D1 arm pin");
}
void quality(Match &m, const League &l, const Path &out) {
  CSV stats(out / "quality.csv",
            "rating,n,mean,sd,target,correlation,agreement");
  Scene s(m, l);
  s.a.body.left_pinned = s.a.body.right_pinned = true;
  auto grid = s.pick();
  double peak = -100, runner = -100;
  for (auto &o : grid.actions)
    if (o.score.value > peak) {
      peak = o.score.value;
    }
  // Replay an unchanged pair of physical options, under common normal
  // innovations.
  for (auto &o : grid.actions)
    if (o.score.value < peak && o.score.value > runner)
      runner = o.score.value;
  double previous = 0;
  for (int j = 4; j <= 10; j++) {
    double rating = j / 10.;
    Noise z;
    Cycle bank(11);
    auto &stream = bank.stream("decision.quality", s.a.id);
    double sum = 0, sq = 0, prod = 0, last = 0;
    int same = 0, n = 40000;
    for (int i = 0; i < n; i++) {
      double e = z.draw(l, "carry", i * 189 * ms, 189 * ms, rating, stream);
      double alt = z.draw(l, "hold", i * 189 * ms, 189 * ms, rating, stream);
      sum += e;
      sq += e * e;
      prod += last * e;
      last = e;
      same += peak + e >= runner + alt;
    }
    double mean = sum / n, sd = std::sqrt(sq / n - mean * mean),
           target = .5 * (1 - rating), rho = sq ? prod / sq : 0;
    stats.row(rating, n, mean, sd, target, rho, same / double(n));
    check(std::abs(mean) < .01 && std::abs(sd - target) < .01 &&
              (!sq || std::abs(rho - std::exp(-.5)) < .025) && same >= previous,
          "D4 sigma/persistence/order");
    previous = same;
  }
}
void perception(Match &m, const League &l, const Path &out) {
  CSV stats(
      out / "forecast.csv",
      "instinct,continue_mass,plan_error,free_error,plan_sd,free_sd,signal_sd");
  double weight = 0;
  for (double instinct : {.4, .7, 1.}) {
    Scene s(m, l);
    s.a.ratings.set(Rating::Instinct, instinct);
    s.track("A:R", {50, 50, 0});
    s.track("B:1", {60, 70, 0}, {0, 10, 0});
    Predictor fit;
    for (int i = 0; i < 6; i++) {
      fit.observe(s.read(), l);
      s.ref.now += 63 * ms;
      auto &t = s.mem.tracks["B:1"];
      t.captured = t.updated = s.ref.now;
      t.position[1] += .63;
    }
    double estimate = fit.beliefs.at("B:1").weights[0];
    check(estimate > weight, "D7 instinct");
    weight = estimate;
    auto free = fit.forecast(s.read(), l, "A:R", .5);
    s.board.heard.push_back({"A", "A:R", "request", s.ref.now, {}});
    s.board.heard.back().probability[size_t(prism::Meaning::Request)] = 1;
    auto signal = fit.forecast(s.read(), l, "A:R", .5);
    s.board.heard.clear();
    Vec target{55, 50, 0};
    s.book.play.jobs["A:R"].route[s.ref.now + 500 * ms] = target;
    auto planned = fit.forecast(s.read(), l, "A:R", .5);
    stats.row(instinct, estimate, distance(target, planned.pos),
              distance(target, free.pos), planned.sd, free.sd, signal.sd);
    check(planned.sd < free.sd && signal.sd < free.sd &&
              distance(target, planned.pos) < distance(target, free.pos),
          "D7 prior");
  }
  // Signed error with the same delivered trajectory mirrored across
  // midfield. Exercise both chase and mark hypotheses (distinct bearings).
  CSV bias(out / "direction.csv",
           "mode,sign,continue,pursue,mark,zone,loose,dx,dy");
  for (bool mark : {false, true}) {
    Vec sum{};
    for (int sign : {-1, 1}) {
      Scene s(m, l);
      s.a.body.position = {50., 50., 0};
      s.mem.ball->position = {50., 50. + sign * 15., 2.};
      s.track("B:mark", {50., 50., 0.});
      s.track("A:lead", {50. + sign * 5., 50., 0.});
      // A self on top of the opponent would be the nearest mark.
      s.a.body.position = {50. - sign * 15., 50., 0.};
      Predictor pred;
      auto &t = s.mem.tracks["B:mark"];
      Vec start = t.position;
      auto &k = s.profile.known.at("B:mark");
      double a = k.traits[size_t(prism::Ability::Start)].mean;
      double vmax = k.traits[size_t(prism::Ability::Speed)].mean;
      auto sample = [&](double time) {
        Vec z = start;
        z[mark ? 0 : 1] +=
            sign * (vmax * time -
                    vmax * vmax / a * (1 - exponential(-time * a / vmax)));
        return z;
      };
      for (int i = 0; i < 6; i++) {
        double at = i * .063;
        t.position = sample(at);
        t.velocity[mark ? 0 : 1] =
            sign * vmax * (1 - exponential(-at * a / vmax));
        t.captured = t.updated = s.ref.now;
        pred.observe(s.read(), l);
        if (i < 5)
          s.ref.now += 63 * ms;
      }
      auto y = pred.forecast(s.read(), l, "B:mark", .063);
      auto residual = sub(y.pos, sample(6 * .063));
      sum = add(sum, residual);
      auto w = pred.beliefs.at("B:mark").weights;
      bias.row(mark ? "mark" : "chase", sign, w[0], w[1], w[2], w[3], w[4],
               residual[0], residual[1]);
      check(w[mark ? 2 : 1] > w[3], "D7 action likelihood");
    }
    check(norm(sum) < 1e-9, "D7 signed bias");
  }
  CSV looks(out / "gaze.csv", "attack,side,track,yaw,first_step");
  for (bool attack : {true, false})
    for (int side : {-1, 1}) {
      Scene s(m, l);
      s.f.control = attack;
      s.a.body.left_pinned = s.a.body.right_pinned = true;
      if (!attack) {
        s.ref.offence = "B";
        s.mem.ball->captured = s.ref.now;
        s.mem.ball->position = {55, 50, 2};
      }
      s.track(attack ? "A:1" : "B:1", {attack ? 45. : 32., 50. + side * 10, 0},
              {}, 8);
      s.track(attack ? "A:2" : "B:2", {45., 50. - side * 10, 0}, {}, .01);
      auto result = s.pick();
      auto k = Limits(s.a.ratings, l.p);
      move(s.a.body, k, {0, 0, result.gaze_angle});
      looks.row(attack, side, result.gaze, result.gaze_angle,
                s.a.body.gaze.angle);
      looks.out.flush();
      check(std::abs(s.a.body.gaze.angle) <= k.gaze * k.dt + 1e-12,
            "D6 gaze rate");
      check(result.gaze_angle * side > 0, "D6 refresh direction");
    }
}
void exchanges(Match &m, const League &l, const Path &out) {
  CSV stats(out / "exchanges.csv",
            "kind,scrim,vx,vy,n,give_ep,carry_ep,chosen");
  for (int type = 0; type < 3; type++)
    for (int snap : {0, 1})
      for (Vec velocity : {Vec{}, Vec{-3, 0, 0}, Vec{0, 1, 0}, Vec{4, 0, 0}}) {
        Scene s(m, l);
        s.ref.phase = snap ? prism::Phase::Scrimmage : prism::Phase::Live;
        s.a.ratings.set(Rating::ThrowPower, 0);
        s.track("A:R", {41, 50, 0}, velocity);
        if (type == 2)
          s.book.play.jobs["A:R"].responsibility = s.a.id;
        if (type == 1) {
          s.board.heard.push_back({"A", "A:R", "meet", s.ref.now, {}});
          s.board.heard.back().probability[size_t(prism::Meaning::Handoff)] = 1;
        }
        auto menu = s.pick();
        double keep = -100, give = -100;
        for (auto &o : menu.actions) {
          if (o.family == Family::Carry)
            keep = std::max(keep, o.score.value);
          if (o.family == Family::Exchange) {
            check(int(o.kind) == type, "D8 kind");
            give = o.score.value;
          }
        }
        stats.row(type, snap, velocity[0], velocity[1],
                  number(menu, Family::Exchange), give, keep,
                  menu.choice.family == Family::Exchange);
        check(keep > -100 && give > -100, "D8 give and keep");
      }
  // Isolate the three agreements. The runner is already at the
  // meeting point and the carrier can still choose to decline.
  CSV meet(out / "meet.csv", "kind,snap,x,seed,give,complete,p_failure");
  for (int type = 0; type < 3; type++)
    for (int snap : {0, 1})
      for (double x : {20., 50., 80.}) {
        Scene s(m, l);
        s.a.body.position = {x, 50, 0};
        s.mem.ball->position = {x, 50, 2};
        s.a.ratings.set(Rating::ThrowPower, 0);
        s.a.ratings.set(Rating::Playmaking, .7);
        if (snap)
          s.book.play.formation = "bunch";
        s.track("A:R", {x + .75, 50, 0}, {4, 0, 0});
        if (type == 2)
          s.book.play.jobs["A:R"].responsibility = s.a.id;
        if (type == 1) {
          s.board.heard.push_back({"A", "A:R", "meet", s.ref.now, {}});
          s.board.heard.back().probability[size_t(prism::Meaning::Handoff)] = 1;
        }
        for (int k = 0; k < 20; k++) {
          auto action = s.pick(k).choice;
          bool give = action.family == Family::Exchange;
          auto other = s.a;
          other.id = "A:R";
          other.body.pose = Pose::Empty;
          auto runner = s.mem.tracks.at(other.id);
          Random motor(k);
          double dt =
              double(exchange_time(s.a, action.delay, l.p, motor)) / second;
          other.body.position =
              add(runner.position, scale(runner.velocity, dt));
          Option receive{};
          receive.family = Family::Run;
          receive.meaning = prism::Meaning::Handoff;
          bool ok = give && compatible(s.a, other, receive);
          meet.row(type, snap, x, k, give, ok,
                   action.score.mass[size_t(Result::Failure)]);
        }
      }
  auto game = m;
  game.roster = {athlete(m, "A"), athlete(m, "B")};
  game.roster[1].body.position = {3, 0, 0};
  game.ball.position = {0, 0, 2};
  prism::Core core(game, 19);
  core.ref.whistle("A", "A:lab", "B:lab", true);
  check(core.signal(game, {"A:lab", "mesh", prism::Meaning::Handoff}),
        "D8 signal send");
  for (int i = 0; i < 300; i++)
    core.step(game);
  check(!core.minds.at("B:lab").board.heard.empty(), "D8 opponent heard");
}
void duels(Match &m, const League &l, const Path &out) {
  CSV stats(
      out / "duels.csv",
      "pose,speed,angle,seed,offered,subagent,move,brace,down,chosen_family");
  for (auto pose : {Pose::Braced, Pose::Tucked, Pose::Exposed, Pose::Extended})
    for (int speed : {0, 5, 10, 15})
      for (int angle : {-90, -45, 0, 45, 90})
        for (int seed = 0; seed < 16; seed++) {
          Scene s(m, l);
          s.a.ratings.set(Rating::ThrowPower, 0);
          s.a.ratings.set(Rating::Playmaking, .7);
          s.a.ratings.set(Rating::Evasion, .4 + .2 * (seed % 4));
          s.a.body.pose = pose;
          s.a.body.velocity = {double(speed), 0, 0};
          auto x = direction(angle * deg, 0);
          s.track("B:1", add(s.a.body.position, scale(x, 2)), scale(x, -5));
          s.f.engaged = seed % 2 == 0;
          auto menu = s.pick(seed);
          auto *best = &menu.actions[0];
          double high = -100;
          for (auto &o : menu.actions)
            if (o.family == Family::Duel) {
              check(!((o.move == Move::Juke || o.move == Move::Spin) &&
                      pose != Pose::Extended && pose != Pose::Exposed) &&
                        !(o.move == Move::StiffArm && pose == Pose::Braced),
                    "D9 illegal pose");
              if (o.perceived > high) {
                best = &o;
                high = o.perceived;
              }
            }
          stats.row(int(pose), speed, angle, seed, number(menu, Family::Duel),
                    best->variant, int(best->move), best->pose == Pose::Braced,
                    best->controlled, int(menu.choice.family));
        }
}
// Independent, prescribed postures as in the part 3b high wrap and rip labs.
// These test a carrier's live forecast for the straight-ahead option against
// Arena rather than testing the logistic fit against its training rows.
void collision_replay(const Match &base, const League &l, const Path &out) {
  using namespace contact::tests;
  CSV data(out / "collision.csv", "event,pose,kg,strength,speed,p,actual");
  for (auto pose : {Pose::Exposed, Pose::Tucked, Pose::Braced, Pose::Loaded,
                    Pose::Extended})
    for (double kg : {160., 200., 240.})
      for (double strength : {.4, .7, 1.})
        for (double speed : {0., 5., 10., 15.})
          for (bool rip : {false, true}) {
            auto m = match(base, kg, 180);
            Scene s(m, l);
            auto &d = m.roster.front();
            auto &c = m.roster.back();
            c.body.pose = pose;
            c.body.velocity = d.body.velocity = {speed, 0, 0};
            c.ratings.set(Rating::Strength, strength);
            c.ratings.set(Rating::ThrowPower, 0);
            d.body.position = {rip ? -1. : -.82, 0, 0};
            if (rip) {
              m.ball.position = {-.35, .3, 1.7};
              reach(d.body, m.ball.position);
            } else {
              auto goal = centre(
                  at(contact::anatomy(c.body, l.law), contact::Site::Upper));
              goal[0] = -.12;
              for (bool left : {false, true}) {
                goal[1] = left ? -.06 : .06;
                reach(d.body, goal, left);
              }
              m.ball.position = {.35, .22, 1.45};
            }
            s.a = c;
            s.f.id = c.id;
            s.f.engaged = true;
            s.a.body.position = {40, 50, 0};
            s.ref.offence = s.pub.possession = c.team;
            s.track(d.id, add(s.a.body.position, d.body.position),
                    d.body.velocity);
            auto menu = s.pick();
            auto option = std::find_if(
                menu.actions.begin(), menu.actions.end(), [&](auto &o) {
                  return o.family == Family::Carry && o.pose == pose &&
                         o.effort == 1 && o.heading == 0;
                });
            check(option != menu.actions.end(), "D3 straight continuation");
            contact::Arena ar(m);
            ar.players[0].intent = {
                rip ? contact::Act::Strip : contact::Act::Drive, !rip};
            auto start = m.ball.position;
            Tick horizon = rip ? ms
                               : timing(c.ratings, l.p).cadence *
                                     Tick(l.p["horizon_steps"]);
            for (Tick t = 0; t < horizon && ar.live && !ar.ball.holder.empty();
                 t += ms) {
              for (auto &player : ar.players)
                player.a.body.position =
                    add(player.a.body.position,
                        scale(player.a.body.velocity, l.law.dt));
              ar.ball.position = add(ar.players[1].a.body.position, start);
              ar.step(t);
            }
            bool y = rip ? ar.ball.holder.empty() : has(ar, "tackle");
            data.row(rip ? "strip" : "tackle", int(pose), kg, strength, speed,
                     option->score
                         .mass[size_t(rip ? Result::Strip : Result::Tackle)],
                     y);
          }
}
void probes(Match m, const League &l, const Path &out) {
  audit(m, l, out);
  quality(m, l, out);
  perception(m, l, out);
  exchanges(m, l, out);
  duels(m, l, out);
  collision_replay(m, l, out);
}
} // namespace labs6
