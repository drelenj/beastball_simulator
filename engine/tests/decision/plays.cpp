#include "catch_lab.hpp"
#include "cx/solid.hpp"
#include "floating.hpp"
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
namespace cx::decision {
}
namespace labs6 {
void human_menus(Match &,const League &);
void arc_lab(Match &,const League &,Path);
void fixation_lab(Match &, const League &, const Path &, bool);
void motor_lab(Match &, const League &, const Path &);
void audit(Match &, const League &, const Path &);
void passing_lab(const Match &, const League &, const Path &);
void human_keepers(Match,const Path &,const Path &);
void keeper_lab(const Match &, const League &, const Path &);
struct Stats {
  DiveLog dives;
  Readback read;
  Live live;
  Recorder observer;
  Path folder;
  CSV sighting, lost_grips, pursuit, paired, closest, thrown, strokes, price, exercise, loose, change,  delayed_grip, grip, pressure, steering, decisions_log, spells,
      launches, lunges, arms, errors, scenes, events, heads, actions;
  size_t decisions{}, allocated{}, warm{}, reuse{}, races{};
  std::array<std::vector<double>, 7> cost;
  explicit Stats(const Path &path)
      : dives(path), read(path), live(path), observer(path), folder(path),
        sighting(path/"sighting.csv","seed,arrival_ms,impact_ms,first_ms,usable_ms,frames,forecast_leg_s,nominal_gap"),
        lost_grips(path/"lost_grips.csv","seed,defender,ms,two,last_load_N,capacity_N,overload_ms,hand,holder,reason,family,stroke,falling,grounded,engage_ms"),
        pursuit(path/"pursuit.csv","seed,n,w,dx,dy,y2,end,x,y,ms,min_m,relative_mps,range_ms,released_ms,wrap_ms,held,two,exit_gap,shadow_ms,observer_ms,brakes,sum_brake,turns,sum_turn"),
        paired(path/"paired.csv","seed,x,y,z,vx,vy,vz,spin_x,spin_y,spin_z,first_ms,bounce_ms,flight_s,nominal_gap"),
        closest(path/"closest.csv","seed,ms,gap,closing,speed,active"),
        thrown(path / "thrown.csv", "seed,ms,distance,arc,belief"),
        strokes(path / "shed_attempts.csv", "seed,ms,actor,target,action"),
        price(path / "prices_air.csv", price_columns),
        exercise(path / "drill.csv", "seed,committed,defenders,duplicate,"
                                     "contact,held,lost,evaded,tackle,cause"),
        loose(path / "loose.csv", "seed,ms,origin,x,y,own,other,prior_own,"
                                  "prior_other,recovery,points,next"),
        change(path / "persistence.csv",
               "seed,ms,id,role,prior,old,choice,target,trigger,signal"),
        delayed_grip(path / "delayed.csv",
                     "seed,ms,id,carrier,wrap,contact,acquired,active,two,load_"
                     "limit,overload_us"),
        grip(path / "grips.csv", "seed,ms,id,carrier,wrap,contact,acquired,"
                                 "active,two,load_limit,overload_us"),
        pressure(
            path / "pressure.csv",
            "seed,line,depth,ms,shot_ep,shot_delay,other_ep,loss_ep,denial"),
        steering(
            path / "steering.csv",
            "seed,release,delivery,ms,id,live_gap,hold_course_gap,steer_gap"),
        decisions_log(path / "commit.csv",
                      "seed,ms,defender,carrier,distance,finish_EP,selected_EP,"
                      "finish,strip"),
        spells(path / "spells.csv", "seed,ms,deep,tackle,strip"),
        launches(path / "dive_options.csv",
                 "seed,ms,id,dt,run,lunge,alternative_run,alternative_lunge"),
        lunges(path / "lunges.csv", "seed,ms,player,action,step_m"),
        arms(path / "live_arms.csv", Replay::header),
        errors(path / "live_error.csv", Replay::pathHeader),
        scenes(
            path / "plays.csv",
            "seed,line,snap40,mirror,call,ms,end,x,y,decisions,passes,shots,"
            "handoffs,blocks,signals,contacts,flagrant"),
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
    for (Id key : {"carrier", "near", "far", "keeper",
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
#include "intent.hpp"
} // namespace labs6
#include "ladder.hpp"
#include "pair_trace.hpp"
#include "path_audit.hpp"
#include "pl3.hpp"
#include "cv1.hpp"
#include "reversals.hpp"
namespace labs6 {
struct Brain : Motor {
  std::optional<Option> previous;
  IntentTrace trace;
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
} // namespace labs6
#include "arrival16.hpp"
namespace labs6 {
Id name(Judge::End e) {
  return std::array<Id, 6>{"live",     "tackle", "goal",
                           "boundary", "change", "drive_clock"}[e];
}
void play(Match m, const League &l, int seed, bool snap, double line, int side,
          Id call, Stats &s, const Drill *drill = nullptr) {
  const size_t split = drill ? drill->offence : 12,
               handler = split == 1 ? 0 : 1;
  const size_t keeper = drill ? handler : 23;
  auto same_team = [&](size_t i, size_t j) {
    return (i < split) == (j < split);
  };
  bool scripted=drill && drill->scripted(),twoHands=false,anyHold=false;
  PathAudit audit;
  const bool pl3 = drill && drill->rung == "PL3";
  const char arm11 =
      pl3 && std::getenv("CX_PLAN") ? *std::getenv("CX_PLAN") : 'c';
  const bool decoy = pl3 && (arm11 == 'd' || arm11 == 'e' || arm11 == 'g');
  Probe11 probe;
  const bool full = pl3 || (drill && drill->pass() && std::getenv("CX_LIVE"));
  const bool diagnose = drill && drill->pass() && std::getenv("CX_H8_TRACE");
  PairTrace trace,episode;
  CSV *arms=nullptr;
  if (drill && drill->rung=="TL1") {
    static CSV holds(s.folder/"arms.csv",
        "seed,start_ms,held_ms,spare_arm,reach_gap_m,hand_gap_m,front_m");
    arms=&holds;
  }
  const bool pairedRun=drill && split==1 && drill->defence>=1 && drill->defence<=2;
  int cutting=0;
  int inRange=0,releasedTicks=0,wrapping=0,shadow=0,observed=0,brakes=0,turns=0;
  double relative=0,exitGap=0,totalBrake=0,totalTurn=0;
  double minGap=1e10, closingSpeed=0, defenderSpeed=0;
  int active=-1; Tick closestAt=0;
  bool attempted = false, resolved = false;
  Id resolution;
  std::set<Id> committed;
  bool wrap = false, touched = false, gripped = false, lost = false,
       dodge = false, duplicate = false;
  m.roster.clear();
  m.situation.possession = "A";
  m.situation.personnel.clear();
  double depth = snap ? 10 : 5;
  prism::Plan script{call, "bunch", "A:01"};
  for (Id team : {"A", "B"})
    for (int i = 0; i < 12; i++) {
      if (drill && (team == "B" ? i >= drill->defence
                                : (split == 1 ? i != 1 : size_t(i) >= split)))
        continue;
      auto a = athlete(m, team);
      a.id = team + ":" + (i < 10 ? "0" : "") + std::to_string(i);
      bool own = team == "A";
      a.role = i == 11 ? "Keeper" : "field";
      auto &b = a.body;
      b.pose = Pose::Empty;
      // Dec 4 STRONG = 55..63, WEAK = 45..39. Four at the line including S.
      double offset = i < 2 ? 0 : i < 7 ? 5 + 2 * (i - 2) : -5 - 2 * (i - 7);
      double x = own ? line - (i == 1   ? depth
                               : i == 0 ? 0
                                        : 1)
                     : line + (snap ? 21 : 6) + (i == 1 ? 3 : 0);
      // Preserve the old overlapping placement only for paired regression.
      if (!own && i == 1 && x == 99 && !std::getenv("CX_OVERLAP"))
        offset = 3;
      b.position = {x, l.pitch.width/2 + side * offset, 0};
      if (i == 11)
        b.position = {own ? 1. : 99., l.pitch.width/2, 0};
      if (i == 11) {
        b.height = 1.95; b.arm_span = 2.0185;
        b.standing_reach = 2.4675;
        build_body(b, m.standards);
      }
      b.travel.angle = b.torso.angle = b.gaze.angle =
          own ? 0 : std::numbers::pi;
      if (i < 11 && own && i != 1) {
        if (call == "vertical")
          script.jobs[a.id].route[4 * second] = {std::min(99., line + 35),
                                                 b.position[1], 0};
        if (call == "block")
          script.jobs[a.id].responsibility = "B:" + a.id.substr(2);
      }
      if (drill)
        drill->line_up(a, i, l, script, side);
      if (pl3)
        align11(a, i, side, l, script, drill->route);
      if(pl3 && !own && i==1 && std::getenv("CX_PARK")) b.position[0]=l.pitch.length-1;
      if (drill && drill->pass() && own && i == 1)
        if (auto power = std::getenv("CX_ARM"))
          a.ratings.set(Rating::ThrowPower, std::stod(power));
      m.situation.personnel.push_back(
          {{}, a.id, team, a.role, true, false});
      m.roster.push_back(a);
    }
  m.situation.restart = snap ? "snap40" : "scrim";
  m.situation.spot = {line, l.pitch.width/2, 0};
  m.ball.position = {line, l.pitch.width/2, 2};
  m.ball.holder = drill ? "A:01" : "A:00";
  if (drill)
    m.ball.position = add(m.roster[handler].body.position,
                          {0, 0, m.roster[handler].body.com_height});
  std::vector<prism::Candidate> candidates;
  for (auto &a : m.roster)
    if (a.team == "B" && a.role == "field")
      candidates.push_back({a.id, true, true, false, 0,
                            skill(a.ratings, Rating::Defending), 0});
  prism::Core core(m, seed);
  core.ref.whistle(
      "A", "A:01",
      candidates.empty() ? Id{} : prism::designate(candidates, false, {}, 0),
      true);
  if (pl3)
    for (int i : {0, 1}) {
      auto &a = m.roster[2 * i];
      auto &job = script.jobs.at(a.id);
      auto &z = probe.motion[i];
      z.opening = job.windows.front().opens;
      z.stem = job.route.upper_bound(0)->first;
      if (standing11() && !alignment12("lead")) {
        static CSV speed(s.folder / "over_shoulder.csv",
                         "seed,travel_gaze_deg,top,final,torso");
        if (!i)
          for (int yaw : {0, 150, 165, 180}) {
            auto test = a;
            Limits lim(a.ratings, l.p);
            test.body.velocity = {lim.top, 0, 0};
            contact::Player runner{};
            runner.a = test;
            contact::replan(runner);
            Motor motor;
            for (Tick at = 0; at < second; at += ms) {
              runner.d.spent = 0;
              motor.stride(runner, at, l, lim,
                           Command{0, 0, yaw * std::numbers::pi / 180});
            }
            speed.row(seed, yaw, lim.top, norm(runner.a.body.velocity),
                      runner.a.body.torso.angle);
          }
        static CSV timetable(
            s.folder / "timetable.csv",
            "seed,card,man,stem,turn,earliest,margin,opening,exit_speed");
        auto q =
            schedule12(a.body, Limits(a.ratings, l.p), job.route.at(z.stem),
                       job.route.at(z.opening), l.c.clocks(a.ratings));
        timetable.row(seed, drill->route, i, q.stem / ms, q.turn / ms,
                      q.open / ms, q.margin / ms, z.opening / ms, q.speed);
      }
    }
  int first13 = 0;
  if (pl3) {
    first13 = standing11()
                  ? int(probe.motion[1].opening < probe.motion[0].opening)
                  : first11(drill->route);
    static CSV order(s.folder / "progression.csv",
                     "seed,card,concept_man,first,opens0,opens1");
    order.row(seed, drill->route, first11(drill->route), first13,
              probe.motion[0].opening / ms, probe.motion[1].opening / ms);
    install11(script, drill->route, arm11);
  }
  if (full && !pl3 && std::getenv("CX_BROKEN"))
    script = {};
  core.ref.coaches["A"].play = script;
  const bool coverage = pl3 && std::getenv("CX_COVER");
  if (coverage) {
    prism::Plan call;
    call.name = "Man deep";
    call.jobs["B:00"].responsibility = "A:00";
    call.jobs["B:01"].responsibility = "A:02";
    call.jobs["B:02"].responsibility = "rush";
    call.jobs["B:03"].responsibility = "deep";
    core.ref.coaches["B"].play = prism::Plan::decode(call.encode());
  }
  core.ref.revision++;
  std::vector<Brain> brains;
  for (auto &a : m.roster)
    brains.emplace_back(l, a, seed);
  // Install trial restrictions before even the first perception frame.
  for (size_t i=0;i<brains.size();++i) {
    auto &b=brains[i];
    if (std::getenv("CX_STEPS_A") && i>=split)
      b.stepping=b.read_chest=false;
    if (std::getenv("CX_STEPS_B") && i<split)
      b.stepping=b.allow_sell=false;
    if (std::getenv("CX_CONTINUOUS")) b.stepping=b.allow_sell=false;
    if (std::getenv("CX_NO_SELL")) b.allow_sell=false;
  }
  for (int i = 0; i < 190; ++i) {
    core.step(m);
  }
  core.ref.hurry("A:01");
  check(core.ref.release(true, true), "snap");
  // Controlled restart fixture. Feed the mandatory straight snap, then begin
  // live choices on secure control.
  for (int i = 1; !drill && i <= int(depth * 25); ++i) {
    m.ball.position[0] = line - i / 25.;
    m.ball.velocity = {-40, 0, 0};
    m.ball.holder.clear();
    core.step(m);
  }
  m.ball.holder = "A:01";
  m.ball.velocity = {};
  m.roster[handler].body.pose = Pose::Tucked;
  contact::Arena arena(m, seed);
  // In the pass ladder the received starting velocity is the commanded
  // gait, not an impulse. A receiver can be between policy ticks at t=0.
  if (drill && drill->pass())
    for (auto &runner : arena.players)
      if (norm(horizontal(runner.a.body.velocity))) {
        contact::replan(runner);
        check(!contact::capture(arena.law, runner).outside, "balanced running start");
      }
  const auto guard = arena.players[keeper];
  Observe watch{s.observer, seed, snap, split};
  arena.diagnostic = &watch.impulses;
  arena.head_diagnostic = &watch.strikes;
  Cycle streams(seed);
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
  const auto arm = std::getenv("CX_PAIR");
  const char intervention = arm && drill && drill->pass() ? *arm : 'a';
  Tick firstView=-1, bounceAt=-1;
  State initial{};
  double eta=0, nominalGap=1e9;
  Vec nominal{}, pathSpeed{};
  std::optional<Replay> replay;
  size_t recipient = 0;
  std::array<int,32> avoid_ms{};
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
  // Observer copy only. Replace body trajectories each tick, so geometry
  // stays paired even if the grip would otherwise move the runner.
  std::unique_ptr<contact::Arena> delayed;
  std::vector<Tick> entered(brains.size(), -1);
  if (std::getenv("CX_LOG"))
    delayed = std::make_unique<contact::Arena>(m, seed);
  std::map<Id, prism::Cue> cues;
  Tick offset = core.ref.state.now + ms;
  std::unique_ptr<CSV> frames, ledger, log, steps;
  auto replay_dir = std::getenv("CX_REPLAY");
  auto clip = Path(replay_dir ? replay_dir : "");
  if (replay_dir && drill && drill->rung=="dodge") {
    clip/=std::to_string(drill->defence)+"-"+std::to_string(drill->weight);
    std::filesystem::create_directories(clip);
  }
  if (auto limit=std::getenv("CX_CLIP_LIMIT"); limit && seed>std::atoi(limit))
    replay_dir=nullptr;
  if (auto dir = std::getenv("CX_LOG") ? std::getenv("CX_LOG")
                                       : replay_dir) {
    auto root = std::getenv("CX_LOG") ? Path(dir) : clip;
    log = std::make_unique<CSV>(
        root / (std::to_string(seed) + ".log"),
        "seed,ms,id,plan,intent,next,paused,alternatives,release,arrival,drive,"
        "dir,vx,vy,path,torso,gaze,ball_dir,ball_seen,carrier_seen,mode,turn_"
        "ms");
    log->out << std::setprecision(5);
    steps = std::make_unique<CSV>(
        root / (std::to_string(seed) + ".step"),
        "seed,ms,id,mode,turn_ms,torso,gaze,ball_dir,ball_seen,carrier_seen,"
        "drive,heading,cmd_vx,cmd_vy,vx,vy,path,avoid,held");
    steps->out << std::setprecision(5);
  }
  if (replay_dir) {
    auto base = clip / std::to_string(seed);
    frames = std::make_unique<CSV>(
        base.string() + ".csv",
        "ms,id,team,role,x,y,z,vx,vy,heading,pose,jump,diving,prone,falling,"
        "height,mass,bx,by,bz,carrier,gaze,top,intent,plan,next,paused,"
        "mode");
    ledger = std::make_unique<CSV>(base.string() + ".events",
                                   "ms,event,player,target");
  }
  auto sample = [&](Tick t) {
    for (auto &p : arena.players) {
      auto &a = p.a;
      auto &b = a.body;
      auto &brain = brains[&p - arena.players.data()];
      frames->row(
          t / ms, a.id, a.team, a.role, b.position[0], b.position[1],
          b.position[2], b.velocity[0], b.velocity[1], b.torso.angle,
          int(b.pose), int(b.jump), b.diving, b.prone, bool(p.d.falling),
          b.height, b.mass, ball.position[0], ball.position[1],
          ball.position[2], ball.holder, b.gaze.angle, brain.k.top,
          brain.trace.serial ? brain.trace.pack(brain.action) : "",
          brain.trace.serial, int(brain.action.then.family),
          brain.main.paused() ? brain.trace.pack(*brain.main.interruption())
                              : "",
          brain.trace.mode);
    }
  };
  struct Loose {
    Tick time;
    Id origin;
    Vec x;
    double home, away, v, w;
    Id recovery;
    Tick recovered{-1};
  };
  std::vector<Loose> loose;
  auto hidden = m;
  for (auto &h : hidden.roster) {
    h.body.pose = h.body.pose == Pose::Empty ? Pose::Loaded : Pose::Empty;
    h.body.position = {999, 999, 0};
    h.ratings.set(Rating::Strength, .01);
    h.ratings.set(Rating::Speed, .01);
  }
  hidden.ball.holder = m.roster.back().id;
  hidden.ball.position = {100, 1, m.ball.material.diameter / 2};
  hidden.ball.velocity = {0,0,1};
  std::vector<Id> posture(arena.players.size());
  // Everyone's place, speed and job at the throw and at the catch.
  auto spots = [&](Tick time, const char *event) {
    static CSV log(s.folder / "spots.csv",
                   "seed,ms,event,id,x,y,vx,vy,gaze,choice,partner");
    for (size_t i = 0; i < arena.players.size(); ++i) {
      auto &u = arena.players[i];
      auto &z = u.a.body;
      log.row(seed, time / ms, event, u.a.id, z.position[0], z.position[1],
              z.velocity[0], z.velocity[1], z.gaze.angle,
              int(brains[i].action.family), brains[i].action.partner);
    }
  };
  const bool on16=pl3 && std::getenv("CX_PLAY_ON");
  const Id ablation=std::getenv("CX_PROBE16")?std::getenv("CX_PROBE16"):"";
  std::vector<Arrival16> arrivals16(brains.size());
  const Id isolated=std::getenv("CX_ISOLATE")?std::getenv("CX_ISOLATE"):"";
  const bool live16=on16 && isolated.empty() && ablation.empty();
  DirectControl possession;
  const auto direct=Tick(l.r["direct_ms"])*ms;
  Tick caught16=-1;
  Id owner16;
  bool spell16=false;
  for (Tick time = 0; time <= 30 * second; time += ms) {
    if (spell16 && owner16!=ball.holder)spell16=false;
    if (spell16) {
      size_t h=0;
      while (arena.players.at(h).a.id!=owner16)++h;
      for(size_t j=split;j<brains.size();++j)
        arrivals16[j].see(time,brains[j],arena.players[j],arena.players[h],arena.pair(j,h),l);
    }
    if (pl3 && time % (50 * ms) == 0 && !ball.holder.empty() &&
        ball.holder[0] == 'A' && ball.holder != "A:01") {
      static CSV run(s.folder / "after.csv",
                     "seed,ms,holder,x,y,vx,vy,near,near_id,near_dx,near_v,family,goal_side,engaged");
      size_t h = 0;
      for (size_t i = 0; i < arena.players.size(); ++i)
        if (arena.players[i].a.id == ball.holder) h = i;
      auto &c = arena.players[h].a.body;
      double best = 1e9; size_t k = 0; int side_count = 0;
      for (size_t i = 0; i < arena.players.size(); ++i)
        if (arena.players[i].a.team == "B") {
          auto &d = arena.players[i].a.body;
          side_count += d.position[0] >= c.position[0];
          double g = norm(horizontal(sub(d.position, c.position)));
          if (g < best) { best = g; k = i; }
        }
      auto &d = arena.players[k].a.body;
      run.row(seed, time / ms, ball.holder, c.position[0], c.position[1], c.velocity[0],
              c.velocity[1], best, arena.players[k].a.id, d.position[0] - c.position[0],
              norm(horizontal(d.velocity)), int(brains[k].action.family), side_count,
              int(arena.players[h].d.grounded));
    }
    if (time > 1500 * ms && std::getenv("CX_PREFIX"))
      return;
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
          if (op.team != u.a.team && 
              distance(op.body.position, body.position) <= l.r["mark_distance"])
            marked = true;
        timer = marked ? 0 : timer + ms;
      }
    }
    if (pl3 && standing11() && !(time % (20 * ms))) {
      static CSV steps(s.folder / "feet.csv",
                       "seed,ms,runner,x,y,speed,angle,gaze,to_passer,torso");
      for (int i : {0, 1}) {
        auto &b = m.roster[2 * i].body;
        steps.row(seed, time / ms, i, b.position[0], b.position[1],
                  norm(horizontal(b.velocity)), b.travel.angle, b.gaze.angle,
                  bearing(sub(m.roster[1].body.position, b.position)), b.torso.angle);
      }
    }
    if (pl3)
      probe.sample(time, m, l, drill->route, flight.has_value(),
                   received.contains("A:00"), received.contains("A:02"));
    hidden.situation = m.situation;
    core.step(m, cues);
    if (replay) {
      // Counterfactual measurement only in this test driver. No change to
      // the world, throw or delivery cadence of the other three arms.
      auto &mind=core.minds.at(brains[recipient].f.id);
      auto &seen=mind.memory.ball;
      if(seen && seen->captured>offset+released && firstView<0)
        firstView=time-released;
      if(intervention=='b' && (
         (time-released-ms)%timing(m.roster[recipient].ratings,l.p).sense==0)) {
        prism::Motion exact{};
        exact.position=ball.position; exact.velocity=ball.velocity;
        exact.spin=ball.spin; exact.updated=exact.captured=core.ref.state.now;
        seen=exact;
      }
    }
    cues.clear();
    std::vector<prism::Utterance> messages;
    for (size_t i = 0; i < brains.size(); ++i) {
      auto &b = brains[i];
      auto &a = m.roster[i];
      auto &player = arena.players[i];
      auto &f = b.f;
      if (!isolated.empty() || !ablation.empty()) {
        // Start the isolated treatment on the first catch, as a restart
        // from the common prefix. Production never reads these switches.
        f.recover=false;
        f.angles=isolated=="part1" && caught16>=0;
        f.outlets=isolated=="part2" && caught16>=0;
      }
      f.control = a.id == ball.holder;
      if(scripted && i==handler){
        if(drill->rung=="T2") {
          auto &body=player.a.body;
          auto near=arena.players[split].a.body.position;
          if(drill->route==2 && !cutting && norm(horizontal(sub(near,body.position)))<=3)
            cutting=seed%4<2?1:-1;
          double h=drill->route==1 ? .4*std::sin(std::numbers::pi*time/second/2)
                                   : cutting*std::numbers::pi/4;
          double pace=norm(horizontal(body.velocity));
          double push=(drill->speed-pace)/b.k.dt;
          b.command={h,h,h,Mode::Forward,push<0 ? -std::min(1.,-push/b.k.brake)
                     : std::min(1.,push/(b.k.drive*(1-std::min(.99,pace/b.k.top))))};
          b.action.family=Family::Carry;
          continue;
        }
        if(time%(100*ms)==0){
          auto scriptHeading=[&](const prism::AthleteView &v){
            auto &body=v.self.body;
            Vec goal{l.pitch.length,l.pitch.width/2,0};
            auto velocity=horizontal(body.velocity);
            auto pull=scale(axis(horizontal(sub(goal,body.position))),b.k.top);
            // One runner has one amount of caution, shared among the men he
            // sees by nearness. Summing it made him a harder dodger whenever
            // a defender was added. CX_SUMMED restores that historical drill.
            static const bool fair=!std::getenv("CX_SUMMED");
            double nearest=1e9,total=0;
            for(auto &[id,t]:v.memory.tracks) if(id.starts_with("B:")){
              double d=norm(horizontal(sub(t.position,body.position)));
              if(d){nearest=std::min(nearest,d);total+=1/d;}
            }
            for(auto &[id,t]:v.memory.tracks) if(id.starts_with("B:")){
              auto delta=horizontal(sub(t.position,body.position));
              auto d=norm(delta);
              if(!d)continue;
              auto vel=horizontal(t.velocity);
              double horizon=std::min(2.,.5*d/std::max(.5,norm(vel)));
              auto flee=sub(scale(axis(add(delta,scale(vel,horizon))),-b.k.top),velocity);
              pull=add(pull,scale(flee,4*drill->weight/d*(fair && total ? 1/(nearest*total) : 1)));
            }
            auto turn=std::remainder(bearing(pull)-body.travel.angle,2*std::numbers::pi);
            return body.travel.angle+std::clamp(turn,-std::numbers::pi/4,std::numbers::pi/4);
          };
          double h=scriptHeading(core.view(m,a));
          check(h==scriptHeading(core.view(hidden,a)),"D2 scripted runner");
          b.command={h,h,h,Mode::Forward,1};
          if(log) {
            Option script_run;
            auto &body=player.a.body;
            script_run.family=Family::Carry;
            script_run.heading=h;
            script_run.target=add(body.position,scale(direction(h,0),b.k.top));
            log->row(seed,time/ms,a.id,++b.trace.serial,b.trace.pack(script_run),
                     int(script_run.then.family),"","",-1,-1,1,h,body.velocity[0],body.velocity[1],
                     b.trace.path,body.torso.angle,body.gaze.angle,0,1,1,"script",0);
          }
          b.action.family=Family::Carry;
        }
        continue;
      }
      if (drill && !full && f.control)
        f.exercise = drill->pass() ? Exercise::Passing : Exercise::Rushing;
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
        for (size_t j = 0; j < (drill ? split : 11); ++j)
          f.engaged |= arena.pair(j, i).block.engaged;
      if(pl3 && a.id=="A:01" && std::getenv("CX_SINGLE")) f.isolated_outlet="A:00";
      if(pl3 && a.id=="A:02" && std::getenv("CX_NO_WINDOW")) core.minds.at(a.id).own.play.jobs.at(a.id).windows.clear();
      f.windup_locked = (decoy && f.control) || player.d.grounded ||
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
      if (i == keeper && watch.current && view.memory.ball &&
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
      // Permute the offence's private progression alone. The other team's
      // delivered history must give the same menu on every live tick.
      if (pl3 && a.team == "B") {
        auto &private_reads = core.minds.at("A:01").own.play.reads;
        std::reverse(private_reads.begin(), private_reads.end());
      }
      // Withhold the call from all defensive minds in the offence twin.
      std::array<prism::Plan, 4> saved;
      auto swap_call = [&] {
        if (pl3) {
          size_t index = 0;
          for (auto &[id, mind] : core.minds)
            if (id[0] != a.team[0])
              std::swap(saved.at(index++), mind.own.play);
        }
      };
      swap_call();
      auto shadow = core.view(hidden, a);
      check(shadow.memory == core.view(m,a).memory, "D2 held, landed and visible carrying");
      swap_call();
      if (coverage && a.team == "A")
        check(shadow.own.play == view.own.play &&
                  shadow.own.play.name != "Man deep",
              "private defence");
      if (coverage && a.team == "B")
        check(view.own.play.jobs.contains(a.id), "missing defence");
      if (pl3 && a.team == "B") {
        check(shadow.own.play.reads.empty() &&
                  std::none_of(
                      shadow.own.play.jobs.begin(), shadow.own.play.jobs.end(),
                      [](auto &j) { return !j.second.windows.empty(); }),
              "private plan");
      }
      auto alternate = b.twin.tick(shadow, f);
      if (pl3 && a.team == "B") {
        auto &private_reads = core.minds.at("A:01").own.play.reads;
        std::reverse(private_reads.begin(), private_reads.end());
      }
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
      if(on16 && spell16 && f.control && !motor) {
        static CSV choices(s.folder/"second.csv",
            "seed,ms,owner,choice,ep,keep,cut,ahead,behind");
        auto category=[&](const Option &o) {
          if(o.family==Family::Pass)return o.target[0]>=a.body.position[0]?2:3;
          if(o.family==Family::Duel || (o.family==Family::Carry &&
              std::abs(std::remainder(o.heading-a.body.travel.angle,2*std::numbers::pi)) >
              std::numbers::pi/l.c.fan_count))return 1;
          return 0;
        };
        double best[4]={-100,-100,-100,-100};
        for(auto &o:result->actions)
          best[category(o)]=std::max(best[category(o)],o.score.value);
        choices.row(seed,time/ms,a.id,category(result->choice),result->choice.score.value,
                    best[0],best[1],best[2],best[3]);
      }
      check(b.main.clock.trigger == b.twin.clock.trigger, "D2 clock");
      if (pl3 && f.control && !motor && !result->actions.empty()) {
        static CSV looks(
            s.folder / "progress.csv",
            "seed,ms,card,first,index,look,on_time,clear,current,wait,later,"
            "advance,exit,choice,target,ep,first_ep,second_ep");
        auto &q = result->read;
        auto &o = result->choice;
        double ep[2] = {-1e6, -1e6};
        for (auto &pass : result->actions)
          if (pass.family == Family::Pass) {
            int idx = (pass.partner == "A:02") != first13;
            ep[idx] = std::max(ep[idx], pass.score.value);
          }
        looks.row(seed, time / ms, drill->route, first13, q.index, q.receiver,
                  q.on_time, q.clear, q.now, q.wait, q.next, q.passed, q.exit,
                  int(o.family), o.partner, o.perceived, ep[0], ep[1]);
      }
      if (diagnose && f.control) {
        static CSV log(s.folder / "search.csv", "seed,ms,options,passes,family,failures,call");
        log.row(seed,time/ms,result->actions.size(),
                std::count_if(result->actions.begin(),result->actions.end(),[](auto &o){return o.family==Family::Pass;}),
                int(result->choice.family),result->failures.size(),bool(result->send));
      }
      if (!result->actions.empty()) {
        auto &c = result->choice;
        if (c.hand == contact::Act::Rip || c.hand == contact::Act::Swim)
          s.strokes.row(seed, time / ms, a.id, c.partner, int(c.hand));
        if (drill && drill->rung == "PL1" && c.family == Family::Pass)
          audit_price(s.price, seed, time, *result, c);
        s.change.row(seed, time / ms, a.id, a.role,
                     b.previous ? int(b.previous->family) : -1,
                     b.previous ? b.previous->partner : "", int(c.family),
                     c.partner, b.main.clock.trigger,
                     result->send ? int(result->send->meaning) : -1);
        b.previous = c;
      }
      if (log) {
        auto &t = b.trace;
        t.changed = time;
        auto &pick = result->actions.empty() ? b.action : result->choice;
        if (!t.serial || !pick.same_plan(t.last)) {
          ++t.serial;
          t.last = pick;
        }
        auto &body = a.body;
        auto &k = b.k;
        double arrival_s = -1, release = -1;
        if (view.memory.ball) {
          Racer runner{body.position, body.velocity, k.top, k.drive,
                       k.brake,       k.side,        0};
          arrival_s = arrival(runner, view.memory.ball->position);
          release = l.p["over_s"];
        }
        auto fresh = [&](auto &r) {
          return view.clocks.now - r.captured <=
                 2 * timing(a.ratings, l.p).sense;
        };
        auto it =
            std::find_if(view.memory.tracks.begin(), view.memory.tracks.end(),
                         [&](auto &x) { return x.first == ball.holder; });
        log->row(
            seed, time / ms, a.id, t.serial,
            result->actions.empty() ? "" : t.pack(pick), int(pick.then.family),
            b.main.paused() ? t.pack(*b.main.interruption()) : "",
            t.alternatives(*result), release, arrival_s,
            result->actions.empty() ? b.command.drive : pick.effort,
            pick.heading, body.velocity[0], body.velocity[1], t.path,
            body.torso.angle, body.gaze.angle,
            bearing(sub(ball.position, body.position)),
            view.memory.ball && fresh(*view.memory.ball),
            it != view.memory.tracks.end() && fresh(it->second), t.mode, t.turn);
      }
      b.price.decide(*result);
      learn_signals(view, core.minds.at(a.id).board, b.learned, l);
      if (f.control && !motor) {
        if (a.id == "A:01" && !running) {
          const Option *shot = nullptr;
          const Option *other = nullptr;
          for (auto &o : result->actions) {
            auto &top = o.family == Family::Shot ? shot : other;
            if (o.family == Family::Shot && o.delay > 0)
              continue;
            if (!top || o.score.value > top->score.value)
              top = &o;
          }
          if (shot && other) {
            auto loss = -l.at(a.body.position, -1, 0,
                              double(view.clocks.drive) / second);
            auto advantage = shot->score.value - other->score.value;
            s.pressure.row(seed, line, depth, time / ms, shot->score.value,
                           shot->delay, other->score.value, loss,
                           advantage <= 0 ? 0
                           : shot->score.value > loss
                               ? advantage / (shot->score.value - loss)
                               : -1.);
          }
        }
        pending.read(*result);
        forecast.decide(time, view, b.main, l, result->choice);
      }
      if (i == keeper && watch.current &&
          watch.current->action.family == Family::Shot &&
          watch.current->first_contact < 0)
        control.inspect(s.read, seed, time, view, result->choice, ball, l,
                        b.main.predictor.flight);
      if (watch.current && a.id == (watch.current->action.family == Family::Pass
                                        ? watch.current->action.partner
                                        : "B:11"))
        s.live.choice(seed, time, released, a, view, *result);
      n++;
      int group = i % 12 == 11                                      ? 3
                  : f.control                                         ? 0
                  : distance(a.body.position, prev) <= l.p["ep_near"] ? 1
                                                                      : 2;
      if (a.team == "B" && (group == 1 || group == 2))
        group += 4;
      s.cost[group].push_back(
          std::chrono::duration<double, std::micro>(end - started).count());
      if (group == 0 && !result->actions.empty())
        s.cost[4].push_back(s.cost[group].back());
      b.command.gaze = result->gaze_angle;
      if (result->send && result->send->meaning == prism::Meaning::Pass &&
          f.voice_wait)
        b.queued = result->send;
      if (result->send && (result->send->hand ||
                           time - b.last_call >= Tick(l.p["say_ms"]) * ms)) {
        messages.push_back(*result->send);
        if (result->send->meaning == prism::Meaning::Pass)
          announced[result->send->key] = time;
        if (!result->send->hand)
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
      if (i == keeper && watch.current && watch.current->seen >= 0 &&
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
      if (drill && !drill->pass()) {
        auto &o = result->choice;
        if (a.team == "B" && o.family == Family::Finish) {
          if(pairedRun && trace.commit[i-split]<0) trace.commit[i-split]=time;
          attempted = true;
          committed.insert(a.id);
          wrap |= o.hand == contact::Act::Wrap;
        }
        if (f.control && attempted)
          dodge |= o.move != contact::Move::None;
      }
      if (diagnose && i < split && !f.control) {
        static CSV response(s.folder/"receivers.csv",
           "seed,ms,id,ball_age,call,other,choice,attempt,meet_count,meet_ep,choice_ep,target_x,target_y,speed");
        int mine=0, other=0, n=0;
        double best=-1e9;
        for (auto &w:view.board.heard)
          if (w.team==a.team && w.meet>view.clocks.now &&
              w.probability[size_t(prism::Meaning::Pass)]==1)
            (w.subject==a.id?mine:other)++;
        for(auto &x:result->actions)
          if(x.family==Family::Meet && x.contest==Action::Catch) {
            ++n; best=std::max(best,x.score.value);
          }
        auto &c=result->choice;
        response.row(seed,time/ms,a.id,view.memory.ball?
            (view.clocks.now-view.memory.ball->captured)/ms:-1,mine,other,
            int(c.family),int(c.contest),n,best,c.score.value,c.target[0],c.target[1],norm(a.body.velocity));
      }
      if (diagnose && i < split) {
        static CSV events(s.folder/"appointments.csv",
          "seed,ms,id,control,family,chosen_s,x,y,z,call_s,sample,falls,prior_ms,prior_z,shoulder_s,shoulder_z,choice_ep,shorter_m,shorter_ep,shorter_p,aim_m,cap,effort,arc,known");
        const auto &c=result->choice;
        double shoulder=-1, height=-1, alt=-1, value=-1e9, rate=-1;
        auto gap=distance(a.body.position,c.target);
        auto cap=throwing.cap(a,c.request.style);
        for(auto &o:result->actions){
          if(o.family==Family::Pass && o.partner==c.partner &&
             distance(a.body.position,o.target)<gap-l.c.two_window &&
             o.score.value>value) {
            alt=distance(a.body.position,o.target); value=o.score.value;
            rate=o.score.mass[size_t(Result::Catch)]+o.score.mass[size_t(Result::Immediate)];
          }
          if(o.family==Family::Meet && o.contest==Action::Catch &&
             std::abs(o.height-a.body.height*l.c.shoulder)<l.c.two_window &&
             (shoulder<0 || o.flight<shoulder)) {
            shoulder=o.flight; height=o.height;
          }
        }
        if(f.control && c.family==Family::Pass){
          static CSV terms(s.folder/"terms.csv",
            "seed,ms,id,plan,arc,ep,belief,hear,response,depth,height,lateral,palm,grip,survival,gap,sd,width,bounce,first,competition,shorter_m,shorter_ep,shorter_p,partner,shorter_arc");
          auto &z=c.forecast;
          const Option *shorter=nullptr;
          for(auto &opt:result->actions)
            if(opt.family==Family::Pass && distance(a.body.position,opt.target)<gap &&
               (!shorter || opt.score.value>shorter->score.value)) shorter=&opt;
          terms.row(seed,time/ms,c.partner,gap,int(c.arc),c.score.value,
            c.score.mass[size_t(Result::Catch)]+c.score.mass[size_t(Result::Immediate)],
            z.hear,z.response,z.depth,z.height,z.lateral,z.palm,z.grip,z.survival,
            z.route_gap,z.spread,z.window,z.drop,z.first,z.competition,
            shorter?distance(a.body.position,shorter->target):-1,shorter?shorter->score.value:0,
            shorter?shorter->score.mass[size_t(Result::Catch)]+shorter->score.mass[size_t(Result::Immediate)]:0,
            shorter?shorter->partner:"",shorter?int(shorter->arc):-1);
        }
        auto &m=b.main.predictor.flight.latest;
        double falls=-1;
        if(m && m->position[2]>l.flight.material.diameter/2)
          falls=l.table.ground({m->position,m->velocity,m->spin}).time-double(view.clocks.now-m->updated)/second;
        events.row(seed,time/ms,a.id,f.control,int(c.family),c.flight,c.target[0],
            c.target[1],c.target[2],c.intercept_s,m?(m->captured-offset)/ms:-1,
            falls,b.meeting/ms,b.aim[2],shoulder,height,c.score.value,alt,value,rate,gap,
            cap,cap?c.request.speed/cap:0,int(c.arc),c.planned);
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
        // Fix the two whole-spell predictions at the original decision.
        running->score.mass[size_t(Result::Tackle)] = result->spell[0];
        running->score.mass[size_t(Result::Strip)] = result->spell[1];
      }
      if (f.control && !b.pending && !motor && o.pose != Pose::Empty &&
          o.pose != Pose::Loaded)
        a.body.pose = player.a.body.pose = o.pose;
    }
    if (watch.current && watch.current->action.family == Family::Shot &&
        watch.current->seen >= 0) {
      reach.ready = released + watch.current->seen * ms +
                    timing(m.roster[keeper].ratings, l.p).reaction;
      if (time == reach.ready)
        reach.start = arena.players[keeper];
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
      if (p.d.grounded)
        continue;
      {
        auto twin = static_cast<const Motor &>(b);
        b.track(core.view(m, m.roster[i]), l, time, &b.main.predictor.flight);
        if (b.command.direction != twin.command.direction || b.aim != twin.aim)
          b.movement = "servo";
        twin.track(core.view(hidden, m.roster[i]), l, time,
                   &b.twin.predictor.flight);
        auto request = b.attempt(a.body);
        auto other = twin.attempt(a.body);
        check(request.action == other.action && request.hold == other.hold &&
                  request.committed == other.committed &&
                  request.sighted == other.sighted &&
                  request.placed == other.placed && request.left == other.left &&
                  request.target == other.target && request.normal == other.normal &&
                  request.swing == other.swing,
              "D2 catch request");
        check(b.turn == twin.turn && b.tackle_step == twin.tackle_step &&
                  b.command.drive == twin.command.drive &&
                  b.aim == twin.aim && b.strike_clear == twin.strike_clear &&
                  b.guard_reach == twin.guard_reach &&
                  b.launch == twin.launch && b.meeting == twin.meeting &&
                  b.incoming_path == twin.incoming_path &&
                  b.command.direction == twin.command.direction &&
                  b.action.target == twin.action.target &&
                  b.command.gaze == twin.command.gaze,
              "D2 servo");
      }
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
        bool other_run = false, other_step = false;
        if (auto m = b.main.predictor.flight.latest) {
          // Match the contest solver. Optical noise can put the ball centre
          // below turf.
          m->position[2] =
              std::max(m->position[2], l.flight.material.diameter / 2);
          for (double horizon = double(timing(a.ratings, l.p).sense) / second;
               horizon <= dt + double(timing(a.ratings, l.p).cadence) / second;
               horizon += double(timing(a.ratings, l.p).sense) / second) {
            auto x = l.table.advance(
                {m->position, m->velocity, m->spin},
                horizon +
                    double(std::max<Tick>(0, core.ref.state.now - m->updated)) /
                        second);
            auto r = reach_plan(a, l, b.k, runner, x.p, horizon, p.d.leg_pin);
            other_run |= r.margin >= 0 && r.skill == Skill::Run;
            other_step |= r.margin >= 0 && r.skill == Skill::Lunge;
          }
        }
        s.launches.row(seed, time / ms, a.id, dt, run, step, other_run,
                       other_step);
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
        // Execute the drill route until the runner receives his warning
        // or starts contesting a tracked flight. Avoidance still applies.
        auto preferred = b.command;
        if (drill && !full && drill->pass() && i < split && i != handler &&
            !received.contains(a.id) && b.action.family != Family::Meet) {
          preferred.drive = 0;
          preferred.direction = 0;
          // He runs downfield and looks back. Hips turned to the passer
          // would make every route a backpedal at half speed.
          preferred.torso = a.body.velocity[0] ? 0 : std::numbers::pi;
        }
        auto cmd = preferred;
        if(spell16 && i>=split && ablation=="brake" && b.matching &&
           b.action.partner==owner16){
          auto &tracks=core.view(m,m.roster[i]).memory.tracks;
          if(tracks.contains(owner16)){
            auto &t=tracks.at(owner16);
            auto gap=horizontal(sub(t.position,a.body.position));
            double own=norm(horizontal(a.body.velocity));
            double closing=dot(sub(a.body.velocity,t.velocity),axis(gap));
            if(closing>0 && closing*closing>2*b.k.brake*norm(gap) && own>0){
              cmd.drive=-1; cmd.pace=0; preferred=cmd;
            }
          }
        }
        if (l.avoidance && !(scripted && i==handler) &&
            !(spell16 && i>=split && ablation=="avoid")) {
          cmd = steer(core.view(m, m.roster[i]), l, b.action, cmd);
          if (cmd.direction != preferred.direction ||
              cmd.drive != preferred.drive)
            b.movement = "avoidance";
          if (pl3 && i < split && i != handler && !probe.runner[i / 2].open &&
              (cmd.direction != preferred.direction ||
               cmd.drive != preferred.drive))
            probe.runner[i / 2].avoided = true;
          auto hidden_cmd =
              steer(core.view(hidden, m.roster[i]), l, b.action, preferred);
          check(cmd.direction == hidden_cmd.direction &&
                    cmd.drive == hidden_cmd.drive,
                "D2 steering");
        }
        if (diagnose && i<split && i!=handler) {
          auto evidence=core.view(m, m.roster[i]);
          bool altered=false;
          if (preferred.direction!=cmd.direction || preferred.drive!=cmd.drive) {
            auto local=evidence.memory;
            std::erase_if(local.tracks.data,[&](auto &pair){return pair.second.team!=evidence.team;});
            auto solo=steer({evidence.team,evidence.self,local,evidence.others,
                evidence.own,evidence.board,evidence.public_state,evidence.clocks},
                l,b.action,preferred);
            altered=cmd.direction!=solo.direction || cmd.drive!=solo.drive;
          }
          auto &count=avoid_ms[i];
          if (altered) ++count;
          if(time%(20*ms)==0 || (time==released && replay)) {
            static CSV rows(s.folder/"routes.csv",
              "seed,id,ms,x,y,vx,vy,choice,drive,dir,aim_x,aim_y,aim_z,meet,palm,sighted,avoid_ms,active,set_start");
            rows.row(seed,a.id,time/ms,a.body.position[0],a.body.position[1],
                a.body.velocity[0],a.body.velocity[1],int(b.action.family),
                cmd.drive,cmd.direction,b.aim[0],b.aim[1],b.aim[2],b.meeting/ms,
                b.palm_normal!=Vec{},b.sighted,count,b.action.contest!=Action::Leave,
                b.hands_since/ms);
          }
        }
        if (b.movement == "run" && cmd.direction != a.body.travel.angle &&
            norm(a.body.velocity) > 0)
          b.movement = "cut";
        if (b.planted >= 0)
          b.movement = "lunge";
        if (a.body.diving && !p.d.falling)
          b.movement = "dive";
        auto before = a.body.position;
        double preSpeed=norm(horizontal(a.body.velocity));
        bool turn=std::abs(cmd.direction-a.body.travel.angle)>1e-9;
        auto previous_step=b.feet.count;
        if (pl3 && i<split && std::getenv("CX_FREE_MEET"))
          b.stepping=b.action.family!=Family::Meet;
        auto pre=a.body.travel.angle, torso=a.body.torso.angle;
        b.stride(p, time, l, b.k, cmd);
        if (pl3 && std::getenv("CX_PLANTS") && b.feet.count!=previous_step) {
          static CSV plants(s.folder/"plants.csv",
              "seed,id,ms,index,period,speed,heading,shoulder,look");
          auto delta=sub(m.ball.position,before);
          auto gaze=m.roster[i].body.gaze.angle;
          bool looking=std::abs(std::remainder(bearing(delta)-gaze,2*std::numbers::pi)) <
                       std::abs(std::remainder(pre-gaze,2*std::numbers::pi));
          plants.row(seed,a.id,time/ms,b.feet.count,std::llround((b.feet.remaining+b.k.dt)*second/ms),
                     preSpeed,pre,torso,looking);
        }
        if(i==split && cmd.drive==-1 && preSpeed>b.k.brake*b.k.dt && !p.air()){
          auto decel=(preSpeed-norm(horizontal(a.body.velocity)))/b.k.dt;
          if(turn){turns++;totalTurn+=decel;}else{brakes++;totalBrake+=decel;}
        }
        if(replay && i==recipient){
          if(drill) audit.observe(a.body,time);
          auto expected=add(nominal,scale(pathSpeed,double(time-released)/second-eta));
          if(intervention=='c'){
            for(int axis=0;axis<2;axis++){
              a.body.position[axis]=expected[axis];
              a.body.velocity[axis]=pathSpeed[axis];
            }
          }
          if(time-released<=eta*second) nominalGap=distance(a.body.position,expected);
        }
        b.trace.mode = b.movement_mode;
        b.trace.path += distance(before, a.body.position);
        if (time < 600 * ms && a.body.torso.rate != 0)
          b.trace.turn++;
        if (steps && time <= 1500 * ms &&
            (b.trace.changed == time || time % (50 * ms) == 0)) {
          auto view = core.view(m, m.roster[i]);
          auto fresh = [&](auto &r) {
            return view.clocks.now - r.captured <=
                   2 * timing(a.ratings, l.p).sense;
          };
          bool tracked = false;
          for (auto &[id, motion] : view.memory.tracks)
            if (id == ball.holder)
              tracked = fresh(motion);
          auto vel = scale(direction(cmd.direction, 0),
                           b.k.top * std::max(0., cmd.drive));
          steps->row(seed, time / ms, a.id, b.trace.mode, b.trace.turn,
                     a.body.torso.angle, a.body.gaze.angle,
                     bearing(sub(prev, a.body.position)),
                     view.memory.ball && fresh(*view.memory.ball), tracked,
                     cmd.drive, cmd.direction, vel[0], vel[1],
                     a.body.velocity[0], a.body.velocity[1], b.trace.path,
                     b.movement == "avoidance", !ball.holder.empty());
        }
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
          if(intervention=='d') {
            auto clean=a;
            clean.body.pose=Pose::Loaded;
            if(motor->blocked) clean.body.velocity=motor->approach;
            auto planned=throwing.launch(clean,motor->request);
            d->world=planned.world;
            d->spin=planned.spin;
          }
          cues[a.id] = prism::Cue::ThrowRelease;
          ball.position = d->point;
          ball.velocity = d->world;
          // A carried ball descending before release has not bounced.
          // Compare velocities across this actual flight step only.
          prev_vz = ball.velocity[2];
          ball.spin = d->spin;
          ball.holder.clear();
          source = a.id;
          if (ledger)
            ledger->row(time / ms, "release", source, issued->partner);
          flight = issued;
          if (flight->family == Family::Pass) {
            if (full) {
              static CSV fit(
                  s.folder / "training.csv",
                  "seed,ms,scheduled,receipt,opportunity,grip,partner,spread,"
                  "offset,width,survival,flight,drop,bend,motion_gap,mark,"
                  "route_known");
              fit.row(seed, time / ms, flight->scheduled, flight->receipt,
                      flight->opportunity, flight->forecast.grip,
                      flight->partner, flight->forecast.spread,
                      flight->forecast.route_gap, flight->forecast.window,
                      flight->forecast.survival, flight->flight,
                      flight->forecast.drop, flight->bend, flight->motion_gap,
                      flight->mark, flight->route_known);
            }
            if (pl3) spots(time, "throw");
            s.thrown.row(seed,time/ms,distance(d->point,flight->target),int(flight->arc),
              flight->score.mass[size_t(Result::Catch)]+flight->score.mass[size_t(Result::Immediate)]);
            firstView=bounceAt=-1;
            replay.emplace();
            initial=d->ball();
            nominal=ordered.projection.pos;
            pathSpeed=ordered.target.velocity;
            eta=flight->flight;
            for (size_t i = 0; i < brains.size(); i++)
              if (brains[i].f.id == flight->partner)
                recipient = i;
            if(drill){
              auto caster=a;
              if(motor->blocked) caster.body.velocity=motor->approach;
              audit.start(l,caster,arena.players[recipient].a,*flight,initial,nominal,time);
            }
          }
          solid.release(source, issued->request.left);
          watch.release(time, *flight, ball, arena.players[keeper].a,
                        brains[keeper].action.family, source);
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
    if (drill && (drill->rung=="TL1" || scripted)) for(size_t j=split;j<brains.size();j++){
      auto &u=arena.players[j].a.body;
      auto &c=arena.players[handler].a.body;
      auto dx=horizontal(sub(c.position,u.position));
      auto &motor=brains[j];
      exitGap=norm(dx);
      observed++;
      shadow+=exitGap>=3 && exitGap<=7 && dot(dx,sub(u.velocity,c.velocity))<=0;
      if(exitGap<=1.2){
        inRange++;
        if(motor.action.family==Family::Finish && time>=motor.engage){
          releasedTicks++;
          auto act=motor.action.hand;
          wrapping+=act==contact::Act::Wrap || act==contact::Act::Drive || act==contact::Act::Contain;
        }
      }
      if(norm(dx)<minGap){
        relative=norm(horizontal(sub(u.velocity,c.velocity)));
        minGap=norm(dx); closestAt=time;
        closingSpeed=dot(axis(dx),sub(u.velocity,c.velocity));
        defenderSpeed=norm(horizontal(u.velocity));
        active=int(brains[split].action.family);
      }
    }
    auto before = ball.holder;
    auto shot = watch.current && watch.current->action.family == Family::Shot;

    for (size_t i = 0; i < posture.size(); ++i)
      posture[i] = stance(arena.players[i]);
    // Even in flight the shadow needs consecutive motion samples.
    if (delayed) {
      auto &arm = *delayed;
      arm.players = arena.players;
      arm.ball = ball;
      if (!time || arm.possession != arena.possession)
        arm.possession = arena.possession;
      for (size_t i = 0; i < arm.players.size(); ++i) {
        auto &u = arm.players[i];
        using contact::Act;
        if (!before.empty() &&
            (u.intent.act == Act::Wrap || u.intent.act == Act::Contain ||
             u.intent.act == Act::Drive)) {
          if (entered[i] < 0)
            entered[i] = time;
          if (time - entered[i] < timing(u.a.ratings, l.p).reaction)
            u.intent = {};
        } else
          entered[i] = -1;
      }
      arm.step(time);
      for (size_t j = 0; j < arm.players.size(); ++j)
        if (arm.players[j].a.id == before)
          for (size_t i = 0; i < arm.players.size(); ++i) {
            auto &u = arm.players[i];
            if (u.a.team == arm.players[j].a.team)
              continue;
            auto &pair = arm.pair(i, j);
            auto &h = pair.hold;
            if (h.active || pair.touching || pair.grabbing)
              s.delayed_grip.row(seed, time / ms, u.a.id, before,
                                 int(u.intent.act), pair.touching,
                                 pair.grabbing, h.active, h.two, h.limit,
                                 h.overload);
          }
    }
    std::array<bool,12> holding{};
    if(drill && !drill->pass()) for(size_t j=split;j<brains.size();++j)
      holding[j-split]=arena.pair(j,handler).hold.active;
    arena.step(time);
    if(pairedRun) trace.observe(arena,watch.impulses,time);
    if (arms) {
      if (arena.pair(1,0).hold.active)
        episode.observe(arena,watch.impulses,time);
      else episode.end_grip(*arms,seed,time);
    }
    if (drill && !drill->pass()) for(size_t j=split;j<brains.size();j++){
      auto &h=arena.pair(j,handler).hold;
      if(holding[j-split] && !h.active) {
        check(h.released != nullptr, "unattributed release");
        s.lost_grips.row(seed,j,time/ms,h.two,h.last_load,h.limit,h.overload/ms,
                         int(arena.players[j].intent.act),ball.holder,h.released,
                         int(brains[j].action.family),int(brains[j].action.hand),
                         arena.players[j].d.falling,arena.players[j].d.grounded,brains[j].engage/ms);
      }
      anyHold|=h.active;
      twoHands|=h.active && h.two;
    }
    if (drill && !drill->pass() && attempted) {
      bool held = false;
      int pursuing = 0;
      for (size_t j = split; j < brains.size(); ++j) {
        auto &pair = arena.pair(j, handler);
        touched |= pair.touching || pair.grabbing;
        held |= pair.hold.active;
        pursuing += brains[j].action.family == Family::Finish;
      }
      duplicate |= pursuing > 1;
      lost |= gripped && !held;
      gripped |= held;
    }
    if (!before.empty())
      for (size_t j = 0; j < brains.size(); ++j)
        if (arena.players[j].a.id == before) {
          for (size_t i = 0; i < brains.size(); ++i)
            if (arena.players[i].a.team != arena.players[j].a.team) {
              auto &pair = arena.pair(i, j);
              auto &h = pair.hold;
              auto &u = arena.players[i];
              if (h.active || pair.touching || pair.grabbing)
                s.grip.row(seed, time / ms, u.a.id, before, int(u.intent.act),
                           pair.touching, pair.grabbing, h.active, h.two,
                           h.limit, h.overload);
            }
        }
    for (auto &c : arena.contacts) {
      if(diagnose && !same_team(c.first,c.second)){
        static CSV bumps(s.folder/"bumps.csv","seed,ms,id,opponent");
        bumps.row(seed,time/ms,arena.players[std::min(c.first,c.second)].a.id,
                  arena.players[std::max(c.first,c.second)].a.id);
      }
      auto mark = [&](size_t i, size_t j, auto site, auto other) {
        if (!brains[i].diving)
          return;
        s.dives.contacts.row(seed, time / ms, arena.players[i].a.id,
                             arena.players[j].a.id, int(site), int(other),
                             same_team(i, j), posture[j]);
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
        control.frame(seed, time, arena.players[keeper].a, brains[keeper],
                      core.view(m, m.roster[keeper]), ball, l, reach.ready);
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
        size_t idx = watch.index(e.actor);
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
      size_t i = watch.index(e.actor), j = watch.index(e.target);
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
          seed, time / ms, e.actor, e.target, same_team(i, j), int(e.source),
          posture[j], int(o.family), o.partner, seen,
          seen ? (v.clocks.now - it->second.captured) / ms : -1, radar,
          e.initiated, e.verdict == contact::Finding::Flagrant, e.impulse,
          e.head_delta_v, brains[i].movement, posture[i]);
    }
    watch.frame(arena, time);
    auto spill = [&](Id from) {
      if (!loose.empty() && loose.back().recovery.empty())
        return;
      double home = 1e9, away = home;
      for (auto &u : arena.players)
        {
          auto &d = u.a.team == "A" ? home : away;
          d = std::min(d, distance(u.a.body.position, ball.position));
        }
      auto clock = double(core.ref.state.drive) / second;
      loose.push_back(
          {time,
           from,
           ball.position,
           home,
           away,
           l.at(ball.position, 1, 0, clock),
           l.at(ball.position, 1, 0, clock, Phase::Live, Side::Other),
           {}});
    };
    if (!before.empty() && ball.holder.empty()) {
      // A strip can cross the mouth before any throw. Preserve the
      // last offensive touch for the loose observer even in that case.
      watch.credit = {"A", before, ball.position, time};
      spill("strip");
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
    if(replay && prev_vz<0 && ball.velocity[2]>=0 && bounceAt<0) bounceAt=time-released;
    if (flight && flight->family == Family::Pass && end == Judge::Live &&
        prev_vz < 0 && ball.velocity[2] >= 0 &&
        ++flight_bounces > int(flight->arc == Arc::Bounce)) {
      spill("pass_ground");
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
        if (p.d.grounded ||
            distance(a.body.position, ball.position) > a.body.arm_span)
          continue;
        if (a.id == (l.solid ? solid.source : source) &&
            distance(a.body.position, ball.position) < a.body.arm_span / 2)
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
        if (ball.holder.empty() && flight)
          spill(flight->family == Family::Shot ? "shot_hand" : "pass_hand");
        if (!loose.empty() && loose.back().recovery.empty())
          {
            loose.back().recovery = ball.holder;
            if (!ball.holder.empty()) loose.back().recovered=time;
          }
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
          if (changed && !live16)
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
          if (flight)
            spill(flight->family == Family::Shot ? "shot_body" : "pass_body");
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
    if(live16 && end==Judge::Live){
      bool contested=false;
      for(size_t j=split;j<arena.players.size();++j)
        if(arena.players[j].a.id==ball.holder){
          contested=arena.players[j].d.held;
          for(size_t k=0;k<split;++k)
            contested|=arena.pair(k,j).touching || arena.pair(j,k).touching;
        }
      if(possession.changed(ball.holder,contested,time,direct))
        end=Judge::Turnover;
    }
    if (drill && drill->pass() && replay && (!flight || end != Judge::Live)) {
      resolved = true;
      resolution = ball.holder.empty()
                       ? (end == Judge::Boundary ? "out" : "loose")
                   : changed                               ? "intercept"
                   : ball.holder == brains[recipient].f.id ? "target"
                                                           : "other";
      if(live16)resolved=false;
      // A run is followed to the whistle, so follow a catch there too.
      // Otherwise the drill pays for yards after a scramble and never for
      // yards after a reception.
      static const bool on = std::getenv("CX_PLAY_ON") != nullptr;
      if (on && pl3 && end == Judge::Live &&
          (resolution == "target" || resolution == "other")) {
        static CSV caught(s.folder / "caught.csv",
                          "seed,ms,card,outcome,holder,x,y");
        caught.row(seed, time / ms, drill->route, resolution, ball.holder,
                   ball.position[0], ball.position[1]);
        spots(time, "catch");
        if(caught16<0){
          caught16=time;
          owner16=ball.holder;
          spell16=true;
          if(ablation=="free")
            for(size_t j=split;j<brains.size();++j)brains[j].stepping=false;
        }
        resolved = false;
      }
    }
    if (replay && (!flight || end != Judge::Live)) {
      // Arrival is closest approach to the hand workspace on the actual
      // path. Landing that ends an unclaimed pass is not an earlier impact.
      Tick impact=bounceAt>=0 && released+bounceAt<replay->at ? bounceAt : 0;
      Tick first=-1;
      int frames=0;
      for(auto &frame:replay->frames)
        if(frame.sight.captured>offset+released+impact && frame.time<=replay->at) {
          if(first<0)first=frame.time-released;
          ++frames;
        }
      s.sighting.row(seed,(replay->at-released)/ms,impact/ms,first<0?-1:first/ms,
                   first<0?-1:(replay->at-released-first)/ms,frames,
                   eta-double(impact)/second,nominalGap);
      s.paired.row(seed,initial.p[0],initial.p[1],initial.p[2],initial.v[0],initial.v[1],initial.v[2],
        initial.spin[0],initial.spin[1],initial.spin[2],firstView<0?-1:firstView/ms,bounceAt<0?-1:bounceAt/ms,eta,nominalGap);
      if(drill) audit.write(s.folder,seed,drill->metres,drill->route,*replay,time);
      replay->write(l, arena.players[recipient].a, seed, -1, &s.arms, s.errors);
      replay.reset();
    }
    if (shot && (!watch.current || end != Judge::Live)) {
      reach.solve(s.live.oracle, seed, released, l, guard);
      control.finish(s.read, seed);
    }
    if (pl3 && (time == (standing11() ? 5 : 3) * second ||
                (decoy && (end != Judge::Live || resolved)))) {
      static CSV def(s.folder / "shadows.csv",
                     "seed,ms,card,path0,path1,x0,y0,x1,y1");
      def.row(seed, time / ms, drill->route, probe.path[0], probe.path[1],
              probe.before[0][0], probe.before[0][1], probe.before[1][0],
              probe.before[1][1]);
      if (decoy)
        end = Judge::ClockExpired;
    }
    if(scripted && time>=25*second && end==Judge::Live)end=Judge::ClockExpired;
    if (end != Judge::Live || resolved || (drill && !live16 && !loose.empty())) {
      if (drill) {
        static CSV offers(s.folder / "offers.csv", "seed,id,sales,bid");
        for (size_t actor=0;actor<brains.size();++actor)
          offers.row(seed,arena.players[actor].a.id,brains[actor].sales,brains[actor].sell_net);
      }
      if (pl3) {
        static CSV windows(s.folder / "windows.csv",
                           "seed,card,side,receiver,rank,open,changed,impeded,"
                           "avoided,seen,nearest,delta,span,on_clock");
        for (int i : {0, 1}) {
          auto &r = probe.runner[i];
          auto &z = probe.motion[i];
          static CSV motion(s.folder / "route.csv",
                            "seed,card,receiver,stem,opens,brake,drive,min_"
                            "speed,look,vlook,max_speed,end,held");
          auto stamp = [](Tick t) { return t < 0 ? -1 : t / ms; };
          motion.row(seed, drill->route, i, z.stem / ms, z.opening / ms,
                     stamp(z.brake), stamp(z.drive),
                     z.vmin == 1e6 ? -1. : z.vmin, stamp(z.look), z.atLook,
                     z.peak, time / ms, ball.holder == m.roster[2 * i].id);
          windows.row(seed, drill->route, side, i, 1 + int(i != first13),
                      r.open, r.changed, r.impeded, r.avoided, r.seen,
                      r.closest, r.error, m.roster[2 * i].body.arm_span,
                      r.on_clock);
        }
      }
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
      const auto outcome = resolved                  ? resolution
                           : drill && !live16 && !loose.empty() ? Id("strip")
                           : down && !credited && name(end) == "tackle"
                               ? Id("ground")
                               : name(end);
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
      for (auto &z : loose) {
        auto points =
            end == Judge::Goal
                ? (ball.holder.empty()
                       ? watch.credit.score(m, time, 1).state.at("points")
                       : l.r["carry_points"])
                : 0.;
        auto next =
            end == Judge::Goal ? l.at(ball.position, 1, 0, l.c.drive_s,
                                      Phase::Snap40, Side::Other)
            : down ? l.at(ball.position, 1, credited, l.c.drive_s, Phase::Scrim)
                   : l.at(ball.position, 1, 0, l.c.drive_s, Phase::Scrim,
                          Side::Other);
        s.loose.row(seed, z.time / ms, z.origin, z.x[0], z.x[1], z.home, z.away,
                    z.v, z.w, z.recovery, points, next);
      }
      if (pl3) {
        static CSV value(s.folder / "value.csv",
                         "seed,card,side,ending,ep,run,sack,turnover");
        auto clock = double(core.ref.state.drive) / second;
        bool run = m.roster[handler].body.position[0] > line;
        bool turnover = end==Judge::Turnover || outcome == "intercept" || end == Judge::Boundary ||
                        end == Judge::ClockExpired;
        double ep =
            outcome == "goal"
                ? (live16 && ball.holder.empty() ?
                     watch.credit.score(m,time,1).state.at("points") :
                     l.r["carry_points"]) + l.at(ball.position, 1, 0, l.c.drive_s,
                                             Phase::Snap40, Side::Other)
            : turnover
                ? l.at(ball.position, 1, 0, l.c.drive_s,
                       (end==Judge::Turnover || outcome == "intercept") ? Phase::Live : Phase::Scrim,
                       Side::Other)
            : outcome == "target" || outcome == "other"
                ? l.at(ball.position, 1, 0, clock)
            : outcome == "loose" || outcome == "strip"
                ? l.at(ball.position, 1, 0, clock, Phase::Live, Side::Loose, .5)
                : l.at(ball.position, 1, credited, l.c.drive_s, Phase::Scrim);
        if(live16){
          static CSV seq(s.folder/"live16.csv",
            "seed,ms,origin,pickup,recovery_ms,end_ms,end,holder,direct_ms,split,ep");
          for(auto &z:loose)
            seq.row(seed,z.time/ms,z.origin,z.recovery,z.recovered<0?-1:z.recovered/ms,
                    time/ms,outcome,ball.holder,end==Judge::Turnover?(time-possession.since)/ms:-1,
                    (z.v+z.w)/2,ep);
        }
        // A stop after a reception is not a sack, even when the
        // handler finishes behind the original line of scrimmage.
        value.row(seed, drill->route, side, outcome, ep, !passes && run,
                  !passes && credited && !run, turnover);
      }
      if(on16 && caught16>=0){
        static CSV arr(s.folder/"arrival.csv","seed,catch_ms,carrier,id,closest_ms,gap,closing,relative,angle_rad,side,reach,in_step,can_touch,touch,hold,feet_s,avoid,aimed,family,end");
        for(size_t j=split;j<brains.size();++j){
          auto &z=arrivals16[j];
          arr.row(seed,caught16/ms,owner16,brains[j].f.id,z.at/ms,z.gap,z.closing,z.relative,
                   z.angle,z.side,z.reach,z.engaged,z.gap<=z.reach,z.touch,z.grip,z.support,z.avoids,z.aimed,z.action,outcome);
        }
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
      s.scenes.row(seed, line, snap, side, call, time / ms, outcome,
                   ball.position[0], ball.position[1], n, passes, throws, gives,
                   blocks, signals, contacts, flags);
      for (auto &brain : brains) {
        auto &stats = brain.main.reuse;
        s.warm += stats.warm;
        s.reuse += stats.trajectories;
        s.races += stats.races;
      }
      if (arms) episode.end_grip(*arms,seed,time+ms);
      if(pairedRun){
        static CSV records(s.folder/"pair.csv",PairTrace::columns);
        trace.write(records,*drill,seed,outcome,time,arena,line);
      }
      if (drill) {
        auto cause = !attempted ? "no_commit"
                     : credited ? "tackle"
                     : !touched ? "approach"
                     : lost     ? "grip_lost"
                     : gripped  ? "drive"
                     : dodge    ? "evasion"
                     : wrap     ? "wrap"
                                : "collision";
        if(observed) s.pursuit.row(seed,drill->defence,drill->weight,drill->dx,drill->dy,drill->second_y,
          outcome,ball.position[0],ball.position[1],time/ms,minGap,relative,inRange,releasedTicks,wrapping,
          anyHold,twoHands,exitGap,shadow,observed,brakes,totalBrake,turns,totalTurn);
        if(active>=0) s.closest.row(seed,closestAt/ms,minGap,closingSpeed,defenderSpeed,active);
        s.exercise.row(seed, attempted, committed.size(), duplicate, touched,
                       gripped, lost, dodge, credited, cause);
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
  if(argc==5 && Id(argv[4])=="human-keeper"){std::filesystem::create_directories(argv[3]);human_keepers(m,argv[2],argv[3]);return 0;}
  League league(m, argv[2]);
  {
    DirectControl control;
    auto limit=Tick(league.r["direct_ms"])*ms;
    check(!control.changed("B:00",false,0,limit) &&
          !control.changed("B:00",true,limit,limit) &&
          !control.changed("B:00",false,limit+ms,limit) &&
          !control.changed("B:01",false,2*limit,limit) &&
          !control.changed("B:01",false,3*limit-ms,limit) &&
          control.changed("B:01",false,3*limit,limit),"continuous direct control");
  }
  league.solid = !std::getenv("CX_TRANSPARENT");
  league.avoidance = !std::getenv("CX_NO_STEER");
  Path out(argv[3]);
  std::filesystem::create_directories(out);
  if (argc >= 5 && Id(argv[4]) == "CV1") {
    coverage_lab(m, league, out);
    if (!std::getenv("CX_RL1")) reversals(m,league,out);
    return 0;
  }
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
  if (argc >= 5 && Id(argv[4]) == "drives") {
    drives(m, league, out);
    return 0;
  }
  if(argc>=5 && Id(argv[4])=="arcs"){arc_lab(m,league,out);return 0;}
  if(argc>=5 && Id(argv[4])=="human"){human_menus(m,league);return 0;}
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
    if (argc >= 6 && Id(argv[4]) == "ladder") {
      lab_id = argv[5];
      ladder(m, league, stats, out, lab_id, argc > 6 ? std::stoi(argv[6]) : 0);
      std::cout << "D2 " << checks << " mirrored evaluations\n";
      return 0;
    }
    int seed =
        std::getenv("CX_BATCH") ? 42 * std::stoi(std::getenv("CX_BATCH")) : 0;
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
