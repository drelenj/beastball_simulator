#include "catch_lab.hpp"
#include "cx/solid.hpp"
#include "live.hpp"
#include "observer.hpp"
#include "readback.hpp"
#include "replay.hpp"
#include <cstdlib>
#include <new>
// Observe allocations only between entry to and return from the hot policy.
// The lab owns snapshots, CSVs and queued radio messages outside that span.
static thread_local size_t allocations;
#if defined(__linux__) && !defined(__SANITIZE_ADDRESS__)
void *operator new(size_t n) {
  ++allocations;
  if (auto p = std::malloc(n ? n : 1))
    return p;
  throw std::bad_alloc();
}
void operator delete(void *p) noexcept { std::free(p); }
void operator delete(void *p, size_t) noexcept { std::free(p); }
#endif
namespace labs6 {
void fixation_lab(Match &, const League &, const Path &, bool);
void motor_lab(Match &, const League &, const Path &);
void audit(Match &, const League &, const Path &);
void passing_lab(const Match &, const League &, const Path &);
void keeper_lab(const Match &, const League &, const Path &);
struct Stats {
  DiveLog dives;
  Readback read;
  Live live;
  Recorder observer;
  CSV steering, decisions_log, spells, launches, lunges, arms, errors, scenes,
      events, heads, actions;
  size_t decisions{}, allocated{}, warm{}, reuse{}, races{};
  std::array<std::vector<double>, 8> cost;
  explicit Stats(const Path &path)
      : dives(path), read(path), live(path), observer(path),
        steering(
            path / "steering.csv",
            "seed,release,delivery,ms,id,live_gap,hold_course_gap,steer_gap"),
        decisions_log(path / "commit.csv",
                      "seed,ms,defender,carrier,distance,finish_EP,selected_EP,"
                      "finish,strip"),
        spells(path / "spells.csv", "seed,ms,deep,tackle,strip"),
        launches(path / "dive_options.csv", "seed,ms,id,dt,run,lunge"),
        lunges(path / "lunges.csv", "seed,ms,player,action,step_m"),
        arms(path / "live_arms.csv", Replay::header),
        errors(path / "live_error.csv", Replay::pathHeader),
        scenes(
            path / "plays.csv",
            "seed,line,snap40,mirror,call,ms,end,x,y,decisions,passes,shots,"
            "handoffs,blocks,signals,arrows,hits,inert,veto,contacts,flagrant"),
        events(path / "predictions.csv", "seed,ms,type,p,actual"),
        heads(path / "heads.csv",
              "seed,ms,actor,target,team,possession,source,"
              "destination,impulse_Ns,head_delta_v,verdict"),
        actions(path / "roles.csv", "seed,ms,actor,choice,partner,signal") {}
  void record(int seed, Tick time, const Option &o, Result result) {
    auto event = [&](Id key, Result label) {
      events.row(seed, time / ms, key, o.score.mass[size_t(label)],
                 int(result == label));
    };
    if (o.family == Family::Pass) {
      events.row(seed, time / ms, "catch",
                 o.score.mass[size_t(Result::Catch)] +
                     o.score.mass[size_t(Result::Immediate)],
                 int(result == Result::Catch));
      event("intercept", Result::Intercept);
      event("drop", Result::Drop);
      event("boundary", Result::Boundary);
    } else if (o.family == Family::Shot)
      event("goal", Result::Goal);
    else if (o.family == Family::Exchange)
      event("failure", Result::Failure);
    else {
      event("tackle", Result::Tackle);
      event("strip", Result::Strip);
    }
  }
  void report(const Path &path, const League &l) {
    std::cout << "Tick allocations on " << decisions
              << " decisions: " << allocated << " reused trajectories " << reuse
              << " prior " << warm << " races " << races << "\n";
    CSV times(path / "cost.csv", "group,decisions,median_us,p90_us,target_us");
    int i = 0;
    for (Id key : {"carrier", "near", "far", "keeper", "archer",
                   "carrier_search", "defender_near", "defender_far"}) {
      auto &row = cost[i++];
      std::sort(row.begin(), row.end());
      double mid = row.empty()
                       ? 0
                       : (row[(row.size() - 1) / 2] + row[row.size() / 2]) / 2;
      times.row(key, row.size(), mid,
                row.empty() ? 0 : row[row.size() * 9 / 10],
                l.p[key == "defender_near"    ? "ep_near_us"
                    : key == "defender_far"   ? "ep_far_us"
                    : key == "carrier_search" ? "ep_carrier_us"
                                              : "ep_" + key + "_us"]);
      std::cout << key << ' ' << row.size() << " median " << mid << " us\n";
    }
  }
};
struct Brain : Motor {
  Id movement;
  DiveLog::Price price;
  bool diving{}, interrupted{};
  Facts f;
  size_t learned{};
  Agent main, twin;
  std::optional<Agent> exact;
  Limits k;
  Tick last_call{-second};
  std::optional<Message> queued;
  explicit Brain(const League &l, const Athlete &a, int seed)
      : f{a.id, a.role, a.team == "A" ? 1 : -1}, main(l, f, seed, a.ratings),
        twin(l, f, seed, a.ratings), k(a.ratings, l.p) {
    if (oracle)
      exact.emplace(*oracle, f, seed, a.ratings);
    main.tendencies = twin.tendencies = Weights(a.tendencies);
    command.drive = 0;
    command.torso = command.gaze = a.body.torso.angle;
  }
};
Id name(Judge::End e) {
  return std::array<Id, 6>{"live",     "tackle", "goal",
                           "boundary", "change", "drive_clock"}[e];
}
void play(Match m, const League &l, int seed, bool snap, double line, int side,
          Id call, Stats &s) {
  m.roster.clear();
  m.situation.possession = "A";
  m.situation.personnel.clear();
  double depth = snap ? 10 : 5;
  prism::Plan script{call, "bunch", "A:01", "hold"};
  for (Id team : {"A", "B"})
    for (int i = 0; i < 13; i++) {
      auto a = athlete(m, team);
      a.id = team + ":" + (i < 10 ? "0" : "") + std::to_string(i);
      bool own = team == "A";
      a.role = i == 12 ? "Archer" : i == 11 ? "Keeper" : "field";
      auto &b = a.body;
      b.pose = Pose::Empty;
      // Dec 4 STRONG = 55..63, WEAK = 45..39. Four at the line including S.
      double offset = i < 2 ? 0 : i < 7 ? 5 + 2 * (i - 2) : -5 - 2 * (i - 7);
      double x = own ? line - (i == 1   ? depth
                               : i == 0 ? 0
                                        : 1)
                     : line + (snap ? 21 : 6) + (i == 1 ? 3 : 0);
      // Preserve the old overlapping placement only for paired regression.
      if (!own && i == 1 && x == 99 && !std::getenv("CX_OVERLAP")) offset = 3;
      b.position = {x, 50 + side * offset, 0};
      if (i == 11)
        b.position = {own ? 1. : 99., 50, 0};
      if (i == 12)
        b.position = {own ? -m.field.setback : m.field.length + m.field.setback,
                      50, m.field.platform_height};
      if (i == 11) {
        b.height = b.arm_span = 3.048;
        b.standing_reach = 3.81;
        build_body(b, m.standards);
      }
      b.torso.angle = b.gaze.angle = own ? 0 : std::numbers::pi;
      if (i < 11 && own && i != 1) {
        if (call == "vertical")
          script.jobs[a.id].route[4 * second] = {std::min(99., line + 35),
                                                 b.position[1], 0};
        if (call == "block")
          script.jobs[a.id].responsibility = "B:" + a.id.substr(2);
      }
      m.situation.personnel.push_back(
          {{}, a.id, team, a.role, true, false, false, false});
      m.roster.push_back(a);
    }
  m.situation.restart = snap ? "snap40" : "scrim";
  m.situation.spot = {line, 50, 0};
  m.ball.position = {line, 50, 2};
  m.ball.holder = "A:00";
  for (auto &b : m.situation.budget)
    b = {int(l.r["arrows"]), int(l.r["points_reg"])};
  std::vector<prism::Candidate> candidates;
  for (auto &a : m.roster)
    if (a.team == "B" && a.role == "field")
      candidates.push_back({a.id, true, true, false, false, 0,
                            skill(a.ratings, Rating::Defending), 0});
  prism::Core core(m, seed);
  core.ref.whistle("A", "A:01", prism::designate(candidates, false, {}, 0),
                   true);
  core.ref.coaches["A"].play = script;
  core.ref.revision++;
  for (int i = 0; i < 190; i++)
    core.step(m);
  core.ref.hurry("A:01");
  check(core.ref.release(true, true), "snap");
  // Controlled restart fixture. Feed the mandatory straight snap, then begin
  // live choices on secure control.
  for (int i = 1; i <= int(depth * 25); ++i) {
    m.ball.position[0] = line - i / 25.;
    m.ball.velocity = {-40, 0, 0};
    m.ball.holder.clear();
    core.step(m);
  }
  m.ball.holder = "A:01";
  m.ball.velocity = {};
  m.roster[1].body.pose = Pose::Tucked;
  contact::Arena arena(m, seed);
  const auto guard = arena.players[24];
  Observe watch{s.observer, seed, snap};
  arena.diagnostic = &watch.impulses;
  arena.head_diagnostic = &watch.strikes;
  Cycle streams(seed);
  std::vector<Brain> brains;
  for (auto &a : m.roster)
    brains.emplace_back(l, a, seed);
  std::optional<Windup> motor;
  std::optional<Option> issued, flight, running;
  Live::Offer pending, chosen;
  Reach reach;
  Trace forecast, ordered;
  CheckFlight control;
  // Private observer copies. Neither sees a future position. Hold the
  // pre-warning instruction or drive to the announced point, from the
  // same start, compared to the actual play on the identical flight.
  struct Shadow {
    Body kept, turn;
    Command prior{};
    Vec target{};
    Tick delivery = -1;
  };
  std::vector<Shadow> controls(brains.size());
  std::map<Id, Tick> received;

  std::map<Id, Tick> announced;
  Tick released = 0;
  std::optional<Replay> replay;
  size_t recipient = 0;
  int flight_bounces = 0;
  Id source;
  bool deep = false;
  int passes = 0, throws = 0, gives = 0, blocks = 0, signals = 0, n = 0;
  contact::Solid solid(l.p);
  std::vector<contact::Pocket> pockets(arena.players.size());
  Window hands;
  Handling handling{l.p};
  Throwing throwing{l.p};
  auto &ball = arena.ball;
  std::map<Id, prism::Cue> cues;
  std::vector<Arrow> active;
  int arrows = 0, hits = 0, inert = 0, veto = 0;
  Tick offset = core.ref.state.now + ms;
  std::unique_ptr<CSV> frames, ledger;
  if (auto folder = std::getenv("CX_REPLAY")) {
    auto base = Path(folder) / std::to_string(seed);
    frames = std::make_unique<CSV>(
        base.string() + ".csv",
        "ms,id,team,role,x,y,z,vx,vy,heading,pose,jump,diving,prone,falling,"
        "height,mass,frozen,bx,by,bz,carrier");
    ledger = std::make_unique<CSV>(base.string() + ".events",
                                   "ms,event,player,target");
  }
  auto sample = [&](Tick t) {
    for (auto &p : arena.players) {
      auto &a = p.a;
      auto &b = a.body;
      frames->row(t / ms, a.id, a.team, a.role, b.position[0], b.position[1],
                  b.position[2], b.velocity[0], b.velocity[1], b.torso.angle,
                  int(b.pose), int(b.jump), b.diving, b.prone,
                  bool(p.d.falling), b.height, b.mass, t < b.thaw,
                  ball.position[0], ball.position[1], ball.position[2],
                  ball.holder);
    }
  };
  auto hidden = m;
  for (auto &h : hidden.roster) {
    h.body.position = {999, 999, 0};
    h.ratings.set(Rating::Strength, .01);
    h.ratings.set(Rating::Speed, .01);
  }
  hidden.ball.position = {100, 1, 2};
  std::vector<Id> posture(arena.players.size());
  for (Tick time = 0; time <= 30 * second; time += ms) {
    for (size_t i = 0; i < brains.size(); ++i) {
      auto &p = arena.players[i];
      if (p.d.grounded && p.a.id != ball.holder)
        contact::recover(p, brains[i].k, time);
    }
    if (frames && (time / ms) % 33 == 0)
      sample(time);
    auto prev = ball.position;
    double prev_vz = ball.velocity[2];
    for (auto &p : arena.players)
      if (!std::isfinite(norm(p.a.body.position) + norm(p.a.body.velocity) +
                         p.a.body.gaze.angle)) {
        std::cerr << time << " nonfinite " << p.a.id << " "
                  << p.a.body.position[0] << " " << p.a.body.velocity[0]
                  << "\n";
        throw std::logic_error("bad body");
      }
    m.ball = ball;
    for (size_t i = 0; i < brains.size(); i++)
      m.roster[i].body = arena.players[i].a.body;
    for (size_t j = 0; j < brains.size(); ++j) {
      auto &u = arena.players[j];
      auto &body = u.a.body;
      auto &status = m.situation.personnel[j];
      status.frozen = time < body.thaw;
      status.immune = time < body.immune_until;
      Vec home{u.a.team == "A" ? 0. : l.pitch.length, l.pitch.width / 2, 0};
      u.d.protected_keeper =
          u.a.role == "Keeper" &&
          distance(body.position, home) <= l.pitch.zone_radius;
      auto &timer = brains[j].f.unmarked;
      if (distance(body.position, home) > l.pitch.zone_radius)
        timer = 0;
      else {
        bool marked = false;
        for (auto &op : m.roster)
          if (op.team != u.a.team && op.role != "Archer" &&
              distance(op.body.position, body.position) <= l.r["mark_distance"])
            marked = true;
        timer = marked ? 0 : timer + ms;
      }
    }
    hidden.situation = m.situation;
    core.step(m, cues);
    cues.clear();
    std::vector<prism::Utterance> messages;
    for (size_t i = 0; i < brains.size(); ++i) {
      auto &b = brains[i];
      auto &a = m.roster[i];
      auto &player = arena.players[i];
      auto &f = b.f;
      f.control = a.id == ball.holder;
      f.voice_wait =
          std::max<Tick>(0, b.last_call + Tick(l.c.say_ms) * ms - time);
      f.set_elapsed = b.elapsed_set(time);
      if (!f.voice_wait && b.queued) {
        if (f.control && b.action.family == Family::Pass &&
            b.action.partner == b.queued->key) {
          messages.push_back(*b.queued);
          announced[b.queued->key] = time;
          b.last_call = time;
          f.voice_wait = Tick(l.c.say_ms) * ms;
        }
        b.queued.reset();
      }
      f.leg_pin = player.d.leg_pin;
      f.engaged = player.d.held;
      if (a.team == "B")
        for (size_t j = 0; j < 11; ++j)
          f.engaged |= arena.pair(j, i).block.engaged;
      f.bow = b.bow;
      if (f.bow.drawing) {
        f.bow.ready += offset;
        f.bow.limit += offset;
        f.bow.aimed += offset;
      }
      f.windup_locked = time < a.body.thaw || player.d.grounded ||
                        player.d.falling ||
                        (motor && motor->actor == a.id &&
                         (motor->releasing || motor->blocked));
      bool stop = player.d.remaining || player.d.falling || f.engaged ||
                  player.d.grounded;
      if (stop && !b.interrupted) {
        b.main.interrupt();
        b.twin.interrupt();
        if (b.exact)
          b.exact->interrupt();
      }
      if (b.interrupted && !stop && b.main.paused()) {
        auto restore = [&](Agent &mind, const Match &world) {
          return mind.resume(core.view(world, a), f.control,
                             b.action.perceived);
        };
        auto back = restore(b.main, m), mirror = restore(b.twin, hidden);
        if (b.exact)
          restore(*b.exact, m);
        check(bool(back) == bool(mirror) && (!back || equal(*back, *mirror)),
              "D2 resume");
        if (back) {
          Menu resumed;
          resumed.choice = *back;
          resumed.actions.push_back(*back);
          b.accept(resumed, player, time, l, streams);
        }
      }
      b.interrupted = stop;
      auto view = core.view(m, a);
      for (auto &[id, t] : view.memory.tracks)
        if (!std::isfinite(norm(t.position) + norm(t.velocity)))
          throw std::logic_error("bad track " + a.id + " " + id);
      if (view.memory.ball && !std::isfinite(norm(view.memory.ball->position) +
                                             norm(view.memory.ball->velocity)))
        throw std::logic_error("bad ball " + a.id);
      if (i == 24 && watch.current && view.memory.ball &&
          view.memory.ball->captured > offset + watch.current->at &&
          watch.current->seen < 0)
        watch.current->seen = (time - watch.current->at) / ms;
      for (auto &w : view.board.heard)
        if (w.subject == a.id && w.arrival >= offset && w.team == a.team &&
            w.probability[size_t(prism::Meaning::Pass)] == 1) {
          auto &q = controls[i];
          if (w.arrival - offset > q.delivery)
            q = {a.body, a.body, b.command, w.point, w.arrival - offset};
          received[a.id] = w.arrival - offset;
        }
      auto &q = controls[i];
      if (q.delivery >= 0) {
        move(q.kept, b.k, q.prior);
        auto line = horizontal(sub(q.target, q.turn.position));
        double speed = norm(horizontal(q.turn.velocity));
        Command go = q.prior;
        go.jump = false;
        go.direction = go.torso = bearing(line);
        go.drive =
            (dot(line, q.turn.velocity) < 0 ||
             norm(line) <= speed * speed / (2 * b.k.brake) + speed * b.k.dt)
                ? -1
                : 1;
        move(q.turn, b.k, go);
      }
      allocations = 0;
      auto started = std::chrono::steady_clock::now();
      auto result = b.main.tick(view, f);
      auto end = std::chrono::steady_clock::now();
      if (result) {
        s.decisions++;
        s.allocated += allocations;
      }
      auto alternate = b.twin.tick(core.view(hidden, a), f);
      check(bool(result) == bool(alternate), "wake mismatch");
      if (b.exact) {
        auto ref = b.exact->tick(view, f);
        check(bool(ref) == bool(result), "reference cadence");
        if (ref)
          paired(*result, *ref, seed, time, a.id);
      }
      if (!result)
        continue;
      boundary(*result, *alternate);
      b.price.decide(*result);
      learn_signals(view, core.minds.at(a.id).board, b.learned, l);
      if (f.control && !motor) {
        pending.read(*result);
        forecast.decide(time, view, b.main, l, result->choice);
      }
      if (i == 24 && watch.current &&
          watch.current->action.family == Family::Shot &&
          watch.current->first_contact < 0)
        control.inspect(s.read, seed, time, view, result->choice, ball, l,
                        b.main.predictor.flight);
      if (watch.current && a.id == (watch.current->action.family == Family::Pass
                                        ? watch.current->action.partner
                                        : "B:11"))
        s.live.choice(seed, time, released, a, view, *result);
      n++;
      int group = i % 13 == 12                                        ? 4
                  : i % 13 == 11                                      ? 3
                  : f.control                                         ? 0
                  : distance(a.body.position, prev) <= l.p["ep_near"] ? 1
                                                                      : 2;
      if (a.team == "B" && (group == 1 || group == 2))
        group += 5;
      s.cost[group].push_back(
          std::chrono::duration<double, std::micro>(end - started).count());
      if (group == 0 && !result->actions.empty())
        s.cost[5].push_back(s.cost[group].back());
      b.command.gaze = result->gaze_angle;
      if (result->send && result->send->meaning == prism::Meaning::Pass &&
          f.voice_wait)
        b.queued = result->send;
      if (result->send && time - b.last_call >= Tick(l.p["say_ms"]) * ms) {
        messages.push_back(*result->send);
        if (result->send->meaning == prism::Meaning::Pass)
          announced[result->send->key] = time;
        b.last_call = time;
      }
      if (result->actions.empty())
        continue;
      if (result->choice.family == Family::Block)
        blocks++;
      if (a.team == "B" || a.role == "Keeper" ||
          result->choice.contest != Action::Leave)
        s.actions.row(seed, time / ms, a.id, int(result->choice.family),
                      result->choice.partner,
                      result->send ? int(result->send->meaning) : -1);
      if (i == 24 && watch.current && watch.current->seen >= 0 &&
          watch.current->response < 0 &&
          (!b.action.same_plan(result->choice) ||
           b.action.target != result->choice.target ||
           b.action.heading != result->choice.heading)) {
        watch.current->response = (time - watch.current->at) / ms;
        watch.current->response_action = int(result->choice.family);
      }
      if (result->finish && !ball.holder.empty() &&
          a.team != ball.holder.substr(0, 1)) {
        auto &tech = result->actions[*result->finish];
        auto &pick = result->choice;
        s.decisions_log.row(seed, time / ms, a.id, ball.holder,
                            distance(a.body.position, ball.position),
                            tech.score.value, pick.score.value,
                            pick.family == Family::Finish,
                            pick.hand == contact::Act::Punch ||
                                pick.hand == contact::Act::Strip);
      }
      b.accept(*result, player, time, l, streams);
      auto &o = b.action;

      if (motor && motor->actor == a.id &&
          (!b.pending || !issued->same_plan(o))) {
        motor.reset();
        issued.reset();
      }
      if (f.control && !b.pending && !running) {
        running = o;
        deep = distance(a.body.position, Vec{l.pitch.length, l.pitch.width / 2,
                                             0}) >= l.c.deep_band;
        // Freeze the two whole-spell predictions at the original decision.
        running->score.mass[size_t(Result::Tackle)] = result->spell[0];
        running->score.mass[size_t(Result::Strip)] = result->spell[1];
      }
      if (f.control && !b.pending && !motor && o.pose != Pose::Empty &&
          o.pose != Pose::Loaded)
        a.body.pose = player.a.body.pose = o.pose;
    }
    for (auto &b : brains)
      if (b.action.family == Family::ShootArrow) {
        auto &archer = m.roster[b.f.attack == 1 ? 12 : 25];
        for (auto &target : m.roster)
          if (target.id == b.action.partner) {
            auto shot =
                release_arrow(l, archer, target, core.ref.state, b.f.bow,
                              b.action, m.situation, streams, false);
            if (shot) {
              active.push_back(*shot);
              arrows++;
            } else
              ++veto;
          }
        b.action = {};
      }
    std::erase_if(active, [&](auto &arr) {
      if (core.ref.state.now < arr.arrival)
        return false;
      for (auto &u : arena.players)
        if (u.a.id == arr.target) {
          if (land_arrow(l, arr, core.ref.state, m.situation, u.a, ball.holder,
                         time)) {
            ++hits;
            u.intent = {};
            if (motor && motor->actor == u.a.id) {
              motor.reset();
              issued.reset();
            }
          } else
            ++inert;
        }
      return true;
    });
    if (watch.current && watch.current->action.family == Family::Shot &&
        watch.current->seen >= 0) {
      reach.ready = released + watch.current->seen * ms +
                    timing(m.roster[24].ratings, l.p).reaction;
      if (time == reach.ready)
        reach.start = arena.players[24];
    }
    for (auto &word : messages)
      signals += core.signal(m, word);
    for (size_t i = 0; i < brains.size(); ++i) {
      auto &b = brains[i];
      auto &p = arena.players[i];
      auto &a = p.a;
      b.movement = p.d.remaining ? "cut" : "run";
      if (p.d.remaining)
        contact::advance_move(l.law, p, b.k);
      if (time < a.body.thaw || p.d.grounded)
        continue;
      {
        auto twin = static_cast<const Motor &>(b);
        b.track(core.view(m, m.roster[i]), l, time, &b.main.predictor.flight);
        if (b.command.direction != twin.command.direction || b.aim != twin.aim)
          b.movement = "servo";
        twin.track(core.view(hidden, m.roster[i]), l, time,
                   &b.twin.predictor.flight);
        check(b.aim == twin.aim && b.strike_clear == twin.strike_clear &&
                  b.guard_reach == twin.guard_reach &&
                  b.launch == twin.launch && b.meeting == twin.meeting &&
                  b.incoming_path == twin.incoming_path &&
                  b.command.direction == twin.command.direction &&
                  b.action.target == twin.action.target &&
                  b.command.gaze == twin.command.gaze,
              "D2 servo");
      }
      if (a.role == "Archer")
        continue;
      bool already = a.body.diving;
      if (b.action.dive && b.launch >= 0 && time >= b.launch && !already) {
        auto &x = a.body;
        Racer runner{x.position, x.velocity, b.k.top, b.k.drive,
                     b.k.brake,  b.k.side,   0};
        Forms available;
        auto dt = std::max<Tick>(0, b.meeting - time) / double(second);
        reach_plan(a, l, b.k, runner, b.action.target, dt, p.d.leg_pin,
                   &available);
        bool run = false, step = false;
        for (size_t j = 0; j < available.count; j++) {
          run |= available.available[j].skill == Skill::Run;
          step |= available.available[j].skill == Skill::Lunge;
        }
        s.launches.row(seed, time / ms, a.id, dt, run, step);
      }
      b.execute(p, time, l, b.k);
      if (b.planted == time)
        s.lunges.row(seed, time / ms, a.id, int(b.action.family),
                     b.step_distance);
      if (!already && a.body.diving && b.action.dive) {
        b.diving = true;
        s.dives.start(seed, time, a, b.action, b.price, ball);
      }
      if (!motor || motor->actor != a.id ||
          motor->request.mode != ThrowMode::Planted) {
        auto cmd = b.command;
        if (l.avoidance) {
          cmd = steer(core.view(m, m.roster[i]), l, b.action, cmd);
          if (cmd.direction != b.command.direction ||
              cmd.drive != b.command.drive)
            b.movement = "avoidance";
          auto hidden_cmd =
              steer(core.view(hidden, m.roster[i]), l, b.action, b.command);
          check(cmd.direction == hidden_cmd.direction &&
                    cmd.drive == hidden_cmd.drive,
                "D2 steering");
        }
        if (b.movement == "run" && cmd.direction != a.body.travel.angle &&
            norm(a.body.velocity) > 0)
          b.movement = "cut";
        if (b.planted >= 0)
          b.movement = "lunge";
        if (a.body.diving && !p.d.falling)
          b.movement = "dive";
        b.stride(p, time, l, b.k, cmd);
      }
      b.place(a.body, time, l);
      if (a.id != ball.holder)
        continue;
      ball.position = a.body.position;
      ball.position[2] += a.body.com_height;
      ball.velocity = a.body.velocity;
      if (b.pending && time >= b.due && !motor) {
        b.pending = false;
        if (b.action.family == Family::Exchange) {
          for (size_t j = 0; j < brains.size(); ++j)
            if (brains[j].f.id == b.action.partner) {
              auto &mate = arena.players[j];
              bool ok =
                  !mate.d.grounded && compatible(a, mate.a, brains[j].action);
              s.record(seed, time, b.action,
                       ok ? Result::Transfer : Result::Failure);
              if (ok) {
                ball.holder = mate.a.id;
                mate.a.body.pose = Pose::Tucked;
                a.body.pose = Pose::Empty;
                cues[ball.holder] = prism::Cue::Secure;
                gives++;
                running.reset();
              }
            }
        } else {
          auto &q = b.action.request;
          if (!(q.left ? a.body.left_pinned : a.body.right_pinned) &&
              a.body.pose != Pose::Empty && !a.body.prone && !a.body.diving) {
            motor = Windup::begin(a, q, time, throwing);
            ordered = forecast;
            issued = b.action;
            chosen = pending;
          }
        }
      }
      if (motor && motor->actor == a.id) {
        auto d = motor->finish(a, time, throwing, streams);
        if (d) {
          cues[a.id] = prism::Cue::ThrowRelease;
          ball.position = d->point;
          ball.velocity = d->world;
          ball.spin = d->spin;
          ball.holder.clear();
          source = a.id;
          if (ledger)
            ledger->row(time / ms, "release", source, issued->partner);
          flight = issued;
          if (flight->family == Family::Pass) {
            replay.emplace();
            for (size_t i = 0; i < brains.size(); i++)
              if (brains[i].f.id == flight->partner)
                recipient = i;
          }
          solid.release(source, issued->request.left);
          watch.release(time, *flight, ball, arena.players[24].a,
                        brains[24].action.family, source);
          reach = Reach{};
          control.start(ball, time);
          if (issued->family == Family::Pass)
            for (auto &dest : arena.players)
              if (dest.a.id == issued->partner)
                ordered.release(
                    s.read, seed, time, *issued, dest.a.body,
                    announced.contains(dest.a.id) ? announced[dest.a.id] : -1,
                    received.contains(dest.a.id) ? received[dest.a.id] : -1);
          s.live.launch(seed, time, *issued, chosen,
                        announced.contains(issued->partner)
                            ? announced[issued->partner]
                            : -1);
          flight_bounces = 0;
          released = time;
          if (issued->family == Family::Pass)
            passes++;
          else
            throws++;
          hands = Window{};
          if (running) {
            s.spells.row(seed, time / ms, deep, 0, 0);
            s.record(seed, time, *running, Result::Progress);
            running.reset();
          }
        }
        if (motor->ended) {
          motor.reset();
          issued.reset();
        }
      }
    }
    auto startBall = ball.position;
    auto before = ball.holder;
    auto shot = watch.current && watch.current->action.family == Family::Shot;

    for (size_t i = 0; i < posture.size(); ++i)
      posture[i] = stance(arena.players[i]);
    arena.step(time);
    for (auto &c : arena.contacts) {
      auto mark = [&](size_t i, size_t j, auto site, auto other) {
        if (!brains[i].diving)
          return;
        s.dives.contacts.row(seed, time / ms, arena.players[i].a.id,
                             arena.players[j].a.id, int(site), int(other),
                             i / 13 == j / 13, posture[j]);
        brains[i].diving = false;
      };
      mark(c.first, c.second, c.source, c.destination);
      mark(c.second, c.first, c.destination, c.source);
    }
    for (size_t i = 0; i < brains.size(); i++)
      if (arena.players[i].d.grounded)
        brains[i].diving = false;
    if (watch.current) {
      if (shot && watch.current->first_contact < 0) {
        reach.sample(ball);
        control.frame(seed, time, arena.players[24].a, brains[24],
                      core.view(m, m.roster[24]), ball, l, reach.ready);
      }
      if ((time - released) % (10 * ms) == 0)
        for (size_t k = 0; k < brains.size(); k++)
          if (arena.players[k].a.id ==
              (shot ? "B:11" : watch.current->action.partner))
            s.live.track(seed, time, released, arena.players[k].a, brains[k],
                         ball, handling);
    }
    for (size_t k = watch.cursor; k < arena.events.size(); k++) {
      auto &e = arena.events[k];
      if (e.name == "ground") {
        size_t idx =
            (e.actor[0] == 'A' ? 0 : 13) + std::stoi(e.actor.substr(2));
        auto &u = arena.players[idx];
        auto tackled = std::any_of(arena.events.begin() + watch.cursor,
                                   arena.events.end(), [&](auto &q) {
                                     return q.time == time &&
                                            q.name == "tackle" &&
                                            q.actor == e.actor;
                                   });
        s.read.grounds.row(
            seed, time / ms, e.actor,
            u.d.falling                         ? "fall"
            : u.a.body.prone || u.a.body.diving ? "dive"
                                                : "other",
            e.actor == before, tackled, int(brains[idx].action.family),
            norm(u.a.body.velocity), u.d.held, int(e.source),
            u.a.body.position[2], u.a.body.velocity[2], u.a.body.dive_tilt);
      }
      if (e.name != "head contact")
        continue;
      auto idx = [](const Id &id) {
        return size_t((id[0] == 'A' ? 0 : 13) + std::stoi(id.substr(2)));
      };
      size_t i = idx(e.actor), j = idx(e.target);
      auto v = core.view(m, m.roster[i]);
      auto it = std::find_if(v.memory.tracks.begin(), v.memory.tracks.end(),
                             [&](auto &x) { return x.first == e.target; });
      bool seen = it != v.memory.tracks.end(), radar = false;
      for (auto &r : v.memory.radar)
        if (distance(r.position, m.roster[j].body.position) <
            m.roster[j].body.arm_span / 2)
          radar = true;
      auto &o = brains[i].action;
      s.live.strikes.row(
          seed, time / ms, e.actor, e.target, i / 13 == j / 13, int(e.source),
          posture[j], int(o.family), o.partner, seen,
          seen ? (v.clocks.now - it->second.captured) / ms : -1, radar,
          e.initiated, e.verdict == contact::Finding::Flagrant, e.impulse,
          e.head_delta_v, brains[i].movement, posture[i]);
    }
    watch.frame(arena, time);
    if (!before.empty() && ball.holder.empty()) {
      if (running) {
        s.spells.row(seed, time / ms, deep, 0, 1);
        s.record(seed, time, *running, Result::Strip);
      }
      running.reset();
      source = before;
      solid.source.clear();
      released = time;
      hands = Window{};
      motor.reset();
    }
    bool down = false, changed = false;
    for (auto &p : arena.players)
      if (p.a.id == ball.holder && p.d.grounded)
        down = true;
    if (replay && controls[recipient].delivery >= 0) {
      auto &q = controls[recipient];
      auto &dest = arena.players[recipient].a;
      auto gap = [&](const Body &x) {
        auto centre = x.position;
        centre[2] += x.parts[size_t(Part::LArm)].from[2];
        return norm(sub(centre, ball.position));
      };
      double a = gap(dest.body), b = gap(q.kept), c = gap(q.turn);
      {
        s.steering.row(seed, released / ms, q.delivery / ms, time / ms, dest.id,
                       a, b, c);
      }
    }
    if (replay)
      replay->push(l, arena.players[recipient].a.body, ball.position, time,
                   core.ref.state.now, brains[recipient].main.predictor.flight);
    auto end = Judge::end(m.field, prev, ball.position, 1, down, false,
                          core.ref.state.drive <= 0,
                          !ball.holder.empty() ||
                              ball.position[2] <= ball.material.diameter / 2 ||
                              (prev_vz < 0 && ball.velocity[2] > 0));
    // Forecast and observe the same event. An unclaimed in-bounds
    // landing is loose, even if the subsequent roll goes out. The first
    // bounce of a deliberate bounce pass belongs to its trajectory.
    if (flight && flight->family == Family::Pass && end == Judge::Live &&
        prev_vz < 0 && ball.velocity[2] >= 0 &&
        ++flight_bounces > int(flight->arc == Arc::Bounce)) {
      watch.result(time, "ground", m);
      s.record(seed, time, *flight, Result::Drop);
      flight.reset();
    }
    if (ball.holder.empty() && (end == Judge::Live || l.solid)) {
      std::vector<air::Touch> touches;
      std::fill(pockets.begin(), pockets.end(), contact::Pocket{});
      for (auto &p : arena.players) {
        auto &a = p.a;
        watch.receiver(
            a, brains[size_t(&p - arena.players.data())].attempt(a.body), time,
            ball, handling);
        if (a.role == "Archer" || p.d.grounded ||
            distance(a.body.position, ball.position) > a.body.arm_span)
          continue;
        if (a.id == (l.solid ? solid.source : source) &&
            distance(a.body.position, ball.position) < a.body.arm_span / 2)
          continue;

        if (time < a.body.thaw)
          continue;
        auto catch_it =
            brains[size_t(&p - arena.players.data())].attempt(a.body);
        pockets[size_t(&p - arena.players.data())] =
            contact::Pocket::approach(handling, a, catch_it, ball, time);
        if (auto t = handling.contact(a, catch_it,
                                      {ball.position, ball.velocity, ball.spin},
                                      time, ball.material))
          touches.push_back(*t);
      }
      auto event = hands.sample(time, touches, ball.material, l.p, streams,
                                end != Judge::Live);
      if (event) {
        if (event->first) {
          if (replay)
            replay->first = "hand";
          watch.credit.touch(*event->first);
          watch.first(event->first->id, true, event->first->at);
        }
        if (!l.solid || !event->holder.empty() || !flight ||
            flight->family != Family::Shot)
          watch.result(time,
                       event->holder.empty() ? "deflected" : event->holder, m);
        ball.position = event->ball.p;
        ball.velocity = event->ball.v;
        ball.spin = event->ball.spin;
        ball.holder = event->holder;
        if (ledger && !ball.holder.empty())
          ledger->row(time / ms, "control", ball.holder, "");
        if (flight && !(l.solid && flight->family == Family::Shot &&
                        ball.holder.empty())) {
          s.record(seed, time, *flight,
                   ball.holder.empty()     ? Result::Drop
                   : ball.holder[0] == 'B' ? Result::Intercept
                                           : Result::Catch);
          flight.reset();
        }
        hands = Window{};
        if (!ball.holder.empty()) {
          cues[ball.holder] = prism::Cue::Secure;
          changed = ball.holder[0] == 'B';
          if (changed)
            end = Judge::Turnover;
          for (size_t i = 0; i < arena.players.size(); i++) {
            auto &u = arena.players[i];
            if (u.a.id != ball.holder)
              continue;
            auto &brain = brains[i];
            u.a.body.pose = Pose::Tucked;
            if (changed)
              break;
            auto serve = [&](Agent &policy, const Match &world) {
              return policy.complete(core.view(world, u.a), brain.action);
            };
            auto next = serve(brain.main, m), twin = serve(brain.twin, hidden);
            if (brain.exact)
              serve(*brain.exact, m);
            check(bool(next) == bool(twin) && (!next || equal(*next, *twin)),
                  "D2 catch chain");
            if (!next)
              break;
            Menu fired;
            fired.actions.push_back(*next);
            fired.choice = *next;
            brain.accept(fired, u, time, l, streams);
            if (next->family == Family::Shot) {
              brain.pending = false;
              u.a.body.pose = Pose::Exposed;
              auto start = event->first && event->first->id == ball.holder
                               ? event->first->at
                               : time;
              motor = Windup::begin(u.a, next->request, start, throwing);
              issued = *next;
              chosen = {};
            } else
              running = *next;
          }
        }
      }
      if (l.solid) {
        if (auto block =
                solid.resolve(arena, startBall, hands, bool(event), pockets)) {
          auto &who = arena.players[block->player].a;
          block->credit(watch.credit, arena, time);
          watch.first(who.id, false, time);
          if (flight && flight->family == Family::Pass) {
            if (replay)
              replay->first = std::to_string(int(block->site));
            watch.result(time, "body", m);
            s.record(seed, time, *flight, Result::Drop);
            flight.reset();
          }
        }
        if (!changed)
          end = Judge::end(m.field, prev, ball.position, 1, down, false,
                           core.ref.state.drive <= 0,
                           !ball.holder.empty() ||
                               ball.position[2] <= ball.material.diameter / 2 ||
                               (prev_vz < 0 && ball.velocity[2] > 0));
      }
    }
    if (replay && (!flight || end != Judge::Live)) {
      replay->write(l, arena.players[recipient].a, seed, -1, &s.arms, s.errors);
      replay.reset();
    }
    if (shot && (!watch.current || end != Judge::Live)) {
      reach.solve(s.live.oracle, seed, released, l, guard);
      control.finish(s.read, seed);
    }
    if (end != Judge::Live) {
      if (flight)
        s.record(seed, time, *flight,
                 end == Judge::Goal       ? Result::Goal
                 : end == Judge::Boundary ? Result::Boundary
                                          : Result::Drop);
      // The minimal judge ends on grounding. Only §6.2 credit from
      // the contact ledger makes this a tackle (e.g. seed 37 falls
      // over a teammate). Neither the stop nor credit is discretionary.
      const bool credited =
          down && std::any_of(arena.events.begin(), arena.events.end(),
                              [&](const auto &e) {
                                return e.time == time && e.name == "tackle" &&
                                       e.target == ball.holder;
                              });
      const auto outcome =
          down && !credited && name(end) == "tackle" ? Id("ground") : name(end);
      if (running)
        s.spells.row(seed, time / ms, deep, credited, 0);
      if (running)
        s.record(seed, time, *running,
                 credited ? Result::Tackle : Result::Progress);
      if (ledger) {
        if ((time / ms) % 33)
          sample(time);
        for (auto &e : arena.events)
          ledger->row(e.time / ms, e.name, e.actor, e.target);
        ledger->row(time / ms, outcome, source, ball.holder);
      }
      watch.result(time, outcome, m);
      watch.finish();
      int contacts = 0, flags = 0;
      for (auto &e : arena.events)
        if (e.name == "head contact") {
          ++contacts;
          flags += e.verdict == contact::Finding::Flagrant;
          s.heads.row(seed, e.time / ms, e.actor, e.target, e.team,
                      e.possession, int(e.source), int(e.destination),
                      e.impulse, e.head_delta_v, int(e.verdict));
        }
      for (auto &arr : active)
        ++m.situation.budget[arr.side].arrows;
      s.scenes.row(seed, line, snap, side, call, time / ms, outcome,
                   ball.position[0], ball.position[1], n, passes, throws, gives,
                   blocks, signals, arrows - int(active.size()), hits, inert,
                   veto, contacts, flags);
      for (auto &brain : brains) {
        auto &stats = brain.main.reuse;
        s.warm += stats.warm;
        s.reuse += stats.trajectories;
        s.races += stats.races;
      }
      s.scenes.out.flush();
      return;
    }
  }
  throw std::runtime_error("D10 watchdog");
}
} // namespace labs6
int main(int argc, char **argv) {
  using namespace labs6;
  auto m = load_match(argv[1]);
  League league(m, argv[2]);
  league.solid = !std::getenv("CX_TRANSPARENT");
  league.avoidance = !std::getenv("CX_NO_STEER");
  Path out(argv[3]);
  std::filesystem::create_directories(out);
  std::unique_ptr<League> reference;
  if (std::getenv("CX_REFERENCE"))
    league.exact = true;
  if (!league.exact && !std::getenv("CX_FAST_ONLY")) {
    reference = std::make_unique<League>(league);
    reference->exact = true;
    oracle = reference.get();
    pairs = std::make_unique<CSV>(out / "pairs.csv",
                                  "lab,seed,instant,actor,actions,same,missing,"
                                  "gap,exact,fast,n_ref,n_fast,trials");
  }
  if (argc >= 5 && Id(argv[4]) == "solve") {
    fixation_lab(m, league, out, true);
    return 0;
  }
  if (argc < 5 || Id(argv[4]) == "test")
    fixation_lab(m, league, out, false);
  if (argc >= 5 && Id(argv[4]) == "motor") {
    motor_lab(m, league, out);
    return 0;
  }
  if (argc >= 5 && Id(argv[4]) == "lanes") {
    lab_id = "D1";
    audit(m, league, out);
    return 0;
  }
  if (argc < 5 || Id(argv[4]) == "p1") {
    passing_lab(m, league, out);
    if (argc >= 5)
      return 0;
  }
  if (argc < 5 || Id(argv[4]) == "k1") {
    keeper_lab(m, league, out);
    if (argc >= 5)
      return 0;
  }
  if (argc < 5 || Id(argv[4]) == "test") {
    probes(m, league, out);
    drives(m, league, out);
  }
  if (argc < 5 || Id(argv[4]) != "test") {
    lab_id = "D10";
    Stats stats(out);
    int seed = std::getenv("CX_BATCH") ? 42 * std::stoi(std::getenv("CX_BATCH")) : 0;
    for (int line : {0, 40, 50, 60, 70, 80, 90})
      for (int mirror : {1, -1})
        for (Id call : {"vertical", "block", "free"}) {
          seed++;
          if (argc > 5 && seed != std::stoi(argv[5]))
            continue;
          play(m, league, seed, !line, line ? line : 40, mirror, call, stats);
        }
    stats.observer.forces.finish();
    stats.observer.strikes.finish();
    stats.report(out, league);
  }
  CSV values(out / "values.csv", "menus,actions,signals,sha256");
  values.row(witness.menus, witness.actions, witness.signals,
             sha256(witness.bytes));
  std::cout << "D2 " << checks << " mirrored evaluations\n";
}
