// H18. No Menu, Policy, private opposition view or play call. A test
// prescribes one motor task per athlete before the clock starts.
#include "cx/approach.hpp"
#include "fixture.hpp"
#include <fstream>
#include <iostream>
#include <map>
#include <numbers>
#include <sstream>
using namespace labs6;
namespace ct = cx::contact;
namespace {
constexpr double pi = std::numbers::pi;
double az(Vec v) { return bearing(v); }
double planar(Vec v) { return norm(horizontal(v)); }
struct Start {
  int id{}, pairing{-1}, bearing{}, gap{8}, cue{-1}, side{1};
  double offset{}, closing{4}, first{}, secondMass{};
  std::string task{"straight"}, mark{"-"}, axis{"control"};
  int who{}, tenths{7};
  Rating rating{Rating::Tackling};
  // Rating bank. Where the tackler starts round the runner, in degrees
  // from straight ahead, and how near he is when the runner's move starts.
  int around{-1};
  double trigger{};
  bool block() const { return mark != "-"; }
};
struct End {
  int first{-1}, arrival{-1}, one{-1}, two{-1}, down{-1}, attempt{-1};
  int held{}, releases{}, elapsed{}, longest{}, illegal{}, applied{-1};
  bool loose{}, fallen{}, stopped{}, succeeded{}, started{}, fouled{};
  double gain{}, contactSpeed{}, security{}, minSupport{1}, exit{},
      closest{1e6}, moved{}, cutSpeed{};
  double along{}, height{}, peak{}, margin{1e6};
  bool too_fast{}, wrong_height{}, wrong_face{}, out_of_balance{}, in_range{};
  int holderGround{-1};
  double initialClosing{}, lowSpeed{1e6};
  int stepAt{-1}, firstFoul{-1}, fallAt{-1};
  bool past{}, rusherFoul{};
  int contactMove{};
  double drift{};
  int breach{-1}, blockHit{};
  int violation{-1}, against{-1};
  double exitGap{}, securityAt{}, protectedDistance{};
  std::string miss;
  Vec spot{};
  std::string why{"untouched"};
};
struct Test {
  Match base;
  League l;
  std::vector<Start> cases;
  // One rating at a time from starts all round the runner, so that some are
  // easy, some hopeless and most in between. Nothing here is a target.
  void margins() {
    cases.clear();
    struct Row { Rating r; const char *name; int who; const char *task; };
    const std::vector<Row> rows{
        {Rating::Tackling, "Tackling", 0, "straight"},
        {Rating::Takedown, "Takedown", 0, "straight"},
        {Rating::Strength, "Strength", 0, "straight"},
        {Rating::Balance, "Balance", 0, "straight"},
        {Rating::Speed, "Speed", 0, "straight"},
        {Rating::Acceleration, "Acceleration", 0, "straight"},
        {Rating::Agility, "Agility", 0, "cut"},
        {Rating::Deceleration, "Deceleration", 0, "cut"},
        {Rating::Strength, "Strength", 1, "straight"},
        {Rating::Balance, "Balance", 1, "straight"},
        {Rating::Speed, "Speed", 1, "straight"},
        {Rating::BallHandling, "BallHandling", 1, "straight"},
        {Rating::Agility, "Agility", 1, "cut"},
        {Rating::Juke, "Juke", 1, "cut"},
        {Rating::Evasion, "Evasion", 1, "cut"},
        {Rating::Spin, "Spin", 1, "spin"},
        {Rating::Hurdle, "Hurdle", 1, "hurdle"},
        {Rating::Truck, "Truck", 1, "truck"},
        {Rating::StiffArm, "StiffArm", 1, "stiff"}};
    for (auto &row : rows)
      for (int tenths : {5, 7, 10}) {
        int start = 0;
        for (int around : {10, 40, 55, 70, 90})
          for (int side : {-1, 1})
            for (double gap : {4., 6.})
              for (double near : {1., 1.6, 2.2, 2.8})
                for (int draw = 0; draw < 2; draw++) {
                  Start s;
                  s.id = int(cases.size());
                  s.pairing = start++;
                  s.around = around;
                  s.side = side;
                  // At 90 he already runs beside the man and leans in.
                  s.gap = around == 90 ? 2 : int(gap);
                  s.trigger = near;
                  s.closing = 5;
                  s.first = s.secondMass = l.p["mass50"];
                  s.task = row.task;
                  s.axis = row.name;
                  s.rating = row.r;
                  s.who = row.who;
                  s.tenths = tenths;
                  cases.push_back(s);
                }
      }
  }
  Test(Match m, const std::string &epv) : base(m), l(base, epv) {
    double mid = l.p["mass50"];
    auto addCase = [&](Start s) {
      s.id = int(cases.size());
      if (!s.first)
        s.first = mid;
      if (!s.secondMass)
        s.secondMass = mid;
      if (s.pairing < 0)
        s.pairing = s.id;
      cases.push_back(s);
    };
    // Full factorial of entry geometry for straight and scripted cuts.
    for (int a : {-45, 0, 45})
      for (double speed : {1., 5.})
        for (double y : {-2., 0., 2.})
          for (int when : {-1, 300, 600, 900}) {
            Start s;
            s.bearing = a;
            s.closing = speed;
            s.offset = y;
            s.cue = when;
            s.task = when < 0 ? "straight" : "cut";
            s.side = y > 0 ? -1 : 1;
            addCase(s);
          }
    for (int angle : {0, 45}) {
      Start far;
      far.bearing = angle;
      far.gap = 60;
      addCase(far);
    }
    for (auto ma : {"mass05", "mass50", "mass95"})
      for (auto mb : {"mass05", "mass50", "mass95"})
        for (int angle : {-45, 0, 45}) {
          Start s;
          s.bearing = angle;
          s.first = l.p[ma];
          s.secondMass = l.p[mb];
          addCase(s);
          for (auto goal : {"spot", "lane"})
            for (auto reply : {"around", "push", "shed"}) {
              auto k = s;
              k.mark = goal;
              k.task = reply;
              k.gap = 3;
              addCase(k);
            }
        }
    for (int angle : {0, 45})
      for (int side : {-1, 1}) {
        int pair = int(cases.size());
        for (int t : {0, 200, 400, 600, 800, 1000, 1200})
          for (auto move :
               {"straight", "cut", "spin", "stiff", "hurdle", "truck"}) {
            Start s;
            s.cue = t;
            s.pairing = pair;
            s.task = move;
            s.side = side;
            s.offset = side * .5;
            s.bearing = angle * side;
            addCase(s);
          }
      }
    auto sweep = [&](Start a, Rating key, const char *name, int index) {
      a.axis = name;
      a.rating = key;
      a.who = index;
      for (int t = 5; t <= 10; t++) {
        a.tenths = t;
        addCase(a);
      }
    };
    for (int angle : {0, 45}) {
      Start s;
      s.bearing = angle;
      s.offset = angle ? 1 : 0;
      for (int k = 0; k < 2; k++) {
        sweep(s, Rating::Strength, "Strength", k);
        sweep(s, Rating::Balance, "Balance", k);
        sweep(s, Rating::Speed, "Speed", k);
        auto cut = s;
        cut.task = "cut";
        cut.cue = 400;
        sweep(cut, Rating::Deceleration, "Deceleration", k);
        sweep(cut, Rating::Agility, "Agility", k);
      }
      sweep(s, Rating::Tackling, "Tackling", 0);
      sweep(s, Rating::Takedown, "Takedown", 0);
      // Sample a move at entry as well as an early cue. A truck
      // started at 400 ms has already ended at the collision.
      for (int cue : {400, 800}) {
        s.cue = cue;
        s.task = "cut";
        sweep(s, Rating::Juke, "Juke", 1);
        sweep(s, Rating::Evasion, "Evasion", 1);
        s.task = "spin";
        sweep(s, Rating::Spin, "Spin", 1);
        s.task = "hurdle";
        sweep(s, Rating::Hurdle, "Hurdle", 1);
        s.task = "truck";
        sweep(s, Rating::Truck, "Truck", 1);
        s.task = "stiff";
        sweep(s, Rating::StiffArm, "StiffArm", 1);
      }
      s.gap = 3;
      s.cue = -1;
      for (auto goal : {"spot", "lane"})
        for (auto reply : {"around", "push", "shed"}) {
          s.task = reply;
          s.mark = goal;
          for (int k = 0; k < 2; k++) {
            sweep(s, Rating::Blocking, "Blocking", k);
            sweep(s, Rating::Strength, "Strength", k);
          }
        }
    }
  }
  Match setup(const Start &s) const {
    auto m = ct::tests::match(base, s.first, s.secondMass);
    auto &a = m.roster[0], &b = m.roster[1];
    m.roster[s.who].ratings.set(s.rating, s.tenths / 10.);
    a.body.pose = Pose::Empty;
    b.body.pose = s.block() ? Pose::Empty : Pose::Exposed;
    if (s.block())
      m.ball.holder.clear();
    const Vec origin{20, m.field.width / 2, 0};
    b.body.position = origin;
    a.body.position = add(origin, Vec{double(s.gap), s.offset, 0});
    auto angle = pi + s.bearing * deg;
    if (s.block()) {
      const auto in = direction(s.bearing * deg, 0);
      b.body.position = sub(a.body.position, scale(in, s.gap));
      b.body.torso.angle = b.body.travel.angle = b.body.gaze.angle =
          s.bearing * deg;
    }
    a.body.torso.angle = a.body.gaze.angle = a.body.travel.angle = angle;
    a.body.velocity = scale(direction(angle, 0), s.block() ? 0. : s.closing);
    b.body.velocity = scale(direction(b.body.travel.angle, 0), 4);
    if (s.around >= 0) {
      const auto off = direction(s.side * s.around * deg, 0);
      a.body.position = add(origin, scale(off, s.gap));
      // He is already running at where they would meet.
      double t = 0;
      for (int k = 0; k < 8; k++)
        t = norm(sub(add(origin, scale(b.body.velocity, t)), a.body.position)) /
            s.closing;
      const auto to = sub(add(origin, scale(b.body.velocity, t)), a.body.position);
      a.body.torso.angle = a.body.gaze.angle = a.body.travel.angle = az(to);
      a.body.velocity = scale(unit(to), s.closing);
      if (s.around == 90) {
        a.body.velocity =
            add(b.body.velocity, scale(off, s.block() ? 0. : -2.));
        a.body.torso.angle = a.body.gaze.angle = a.body.travel.angle =
            az(a.body.velocity);
      }
    }
    return m;
  }
  // Explicit delayed task. No price, search, move selection or skill
  // substitution.
  void arm(Motor &m, ct::Player &p, const ct::Player &target, Family family,
           ct::Act act, Cycle &dice) const {
    auto &o = m.action;
    o.family = family;
    o.hand = act;
    o.partner = target.a.id;
    o.height = target.a.body.com_height;
    m.wrap_radius = target.a.body.parts[size_t(Part::Torso)].radius;
    m.engage = timing(p.a.ratings, l.p).reaction;
    p.intent = {act, false, false, false, {}, 1, m.engage};
    if (family == Family::Finish)
      p.intent.act = ct::Act::Passive;
    auto r = family == Family::Finish ? Rating::Tackling : Rating::Blocking;
    m.strike = execution_error(
        dice.stream(family == Family::Finish ? "motor.tackle" : "motor.block",
                    p.a.id),
        placement_sd(p.a.ratings, r, l.p));
  }
  End play(const Start &s, int seed, int policy,
           std::ostream *lost = nullptr) const {
    auto m = setup(s);
    const bool block = s.block();
    ct::Arena ar(m, seed);
    Cycle dice(seed);
    auto &a = ar.players[0], &b = ar.players[1];
    auto &p = a.a.body, &q = b.a.body;
    Limits k(a.a.ratings, l.p), j(b.a.ratings, l.p);
    ct::replan(a);
    ct::replan(b);
    Motor d, c;
    arm(d, a, b, block ? Family::Block : Family::Finish,
        block ? ct::Act::Block : ct::Act::Drive, dice);
    if (block && s.task != "around")
      arm(c, b, a, Family::Shed,
          s.task == "push" ? ct::Act::Push : ct::Act::Rip, dice);
    else {
      c.action.family = Family::Carry;
      b.intent.effort = 1;
    }
    auto &pair = ar.pair(0, 1);
    const auto start = p.position;
    const auto goal = add(start, Vec{3, 0, 0});
    const auto waist = q.parts[size_t(Part::Torso)].from[2];
    const auto shoulders = q.parts[size_t(Part::LArm)].from[2];
    const auto strikeHeight = (waist + shoulders) / 2;
    const double radius = p.parts[size_t(Part::Torso)].radius;
    const double armLength =
        p.standing_reach - p.parts[size_t(Part::LArm)].from[2];
    const int horizon = block ? 3000 : 2500;
    auto clock = timing(a.a.ratings, l.p);
    auto response = timing(b.a.ratings, l.p).reaction;
    End end;
    double at = 0;
    int streak = 0;
    auto move = s.task == "spin"     ? ct::Move::Spin
                : s.task == "cut"    ? ct::Move::Juke
                : s.task == "stiff"  ? ct::Move::StiffArm
                : s.task == "truck"  ? ct::Move::Truck
                : s.task == "hurdle" ? ct::Move::Hurdle
                                     : ct::Move::None;
    Vec intercept = q.position;
    const double r0 = planar(sub(p.position, q.position));
    // Optimistic displacement certificate ignores all turn losses. Both
    // upright bodies get their full standing reach in every direction.
    const double maxClosure = k.top + j.top;
    end.margin = r0 - ((horizon * ms) / double(second)) * maxClosure -
                 p.standing_reach - q.standing_reach - step_length(a.a, l);
    for (int i = 0; i < horizon && ar.live; i++) {
      Tick now = i * ms;
      a.d.spent = b.d.spent = 0;
      // Same recovery as a live play. Falling must not give the
      // grounded man an extra grip while the other one stays up.
      if (a.d.grounded)
        ct::recover(a, k, now);
      if (block && b.d.grounded)
        ct::recover(b, j, now);
      const bool cue = s.trigger > 0
                           ? !end.started && planar(sub(p.position, q.position)) <=
                                                 s.trigger
                           : i == s.cue;
      if (move != ct::Move::None && cue && !b.d.falling && !b.d.grounded) {
        end.started = ct::begin_move(l.law, b, move, s.side);
        if (end.started)
          end.applied = i;
        end.cutSpeed = planar(q.velocity);
      }
      ct::advance_move(l.law, a, k);
      ct::advance_move(l.law, b, j);
      Vec line = horizontal(sub(q.position, p.position));
      double gap = norm(line);
      auto n = gap ? unit(line) : direction(p.torso.angle, 0);
      auto rel = horizontal(sub(p.velocity, q.velocity));
      auto closing = dot(rel, n);
      if (i == 0)
        end.initialClosing = closing;
      auto dist = gap - radius - q.parts[size_t(Part::Torso)].radius;
      double z = q.position[2] + strikeHeight;
      double off = p.position[2] + p.parts[size_t(Part::LArm)].from[2] - z;
      // An under-control arrival requires striking height, forward
      // orientation, a reachable support step and the ability to stop
      // the positive closing component before the grip line passes.
      auto cp = ct::capture(l.law, a);
      bool facing = dot(n, direction(p.torso.angle, 0)) >= 0;
      bool height = std::abs(off) <= armLength;
      bool reach = norm(Vec{std::max(0., dist), off, 0}) <= armLength;
      bool brake =
          closing <= 0 ||
          closing * closing <= 2 * k.brake * (std::max(0., dist) + cp.reach);
      if (gap < end.closest) {
        end.closest = gap;
        end.height = off;
        end.along = closing;
      }
      if (end.first < 0 && dist <= armLength) {
        end.in_range = true;
        end.wrong_height |= !reach;
        end.wrong_face |= !facing;
        end.out_of_balance |= cp.outside;
        end.too_fast |= !brake;
      }
      if (end.first < 0 && end.arrival < 0 && reach && height && facing &&
          !cp.outside && brake && !a.d.falling && !a.d.grounded)
        end.arrival = i;
      if (!block && i % int(clock.sense / ms) == 0) {
        // Positive controls vary only the heading of the approach.
        // Solve the straight extrapolation at the physical motor cadence.
        intercept = q.position;
        if ((policy == 2 || policy == 3) && end.first < 0) {
          for (int h = 1; h < horizon - i; h++) {
            auto target =
                add(q.position, scale(horizontal(q.velocity), h * k.dt));
            if (planar(sub(target, p.position)) <=
                k.top * h * k.dt + armLength) {
              intercept = target;
              break;
            }
          }
        }
      }
      auto aim =
          block ? sub(q.position, p.position) : sub(intercept, p.position);
      double face = az(n), route = az(aim);
      double wanted =
          std::min(k.top, std::max(0., dot(q.velocity, n)) +
                              std::sqrt(2 * k.brake * std::max(0., dist)));
      if (!policy && !block) {
        auto v = approach(p, k, line, horizontal(q.velocity), line[0] > radius,
                          l.p["square_s"], l.p["square_mps"]);
        if (norm(v) > 0)
          route = az(v);
        wanted = norm(v);
      } else if (policy == 36) {
        // Square before the strike. The stopping budget applies to the
        // relative closing component including the oncoming carrier.
        const double budget = std::max(0., dist + cp.reach);
        const auto allowable = std::sqrt(2 * k.brake * budget);
        auto along = std::min(k.top, allowable + dot(q.velocity, n));
        auto lateral =
            sub(horizontal(q.velocity), scale(n, dot(q.velocity, n)));
        auto v = add(scale(n, along), lateral);
        if (norm(v) > 0)
          route = az(v);
        wanted = std::min(k.top, norm(v));
      }
      if (policy == 1 || policy == 2)
        wanted = k.top;
      if (policy == 3)
        route = az(add(line, scale(horizontal(q.velocity), gap / k.top)));
      if (policy >= 18 && policy < 36) {
        route = pi + deg * ((policy - 18) % 9 - 4) * 22.5;
        // Turn at constant entry speed or brake before driving. The
        // complete motor and capsule contact are required of all witnesses.
        wanted = (i * ms < d.engage + Tick((s.closing / k.brake) * second))
                     ? (policy >= 27 ? s.closing : 0.)
                     : k.top;
      } else if (policy >= 4 && policy < 18) {
        // Offline existence witness. Different *fixed* ground heading,
        // then drive through the prescribed wrap. No coordinate edits.
        route = pi + deg * ((policy - 4) % 13 - 6) * 15;
        wanted = policy < 17 ? k.top : 0.;
      }
      if (policy >= 37 && policy <= 49) {
        // Try the maximum legal turn with no simultaneous drive,
        // then accelerate along a constant compass bearing.
        route = pi + deg * ((policy - 37) % 13 - 6) * 15;
        wanted = sine(pi / 2 + p.travel.angle - route) < 1 - 1e-10
                     ? planar(p.velocity)
                     : k.top;
      }
      if (policy >= 50) {
        // One full-speed lateral plant is also permitted as an
        // existence witness. Command early, not after the runner passes.
        // No forward impulse, and the ordinary step time and exit apply.
        const int slot = (policy - 50) % 5;
        int side = (policy - 50) / 5 % 2 ? 1 : -1;
        int release =
            int(d.engage / ms) + slot * int(l.law.step_time * second / ms);
        if (i == release && d.planted < 0)
          d.tackle_step = Vec{0., side * step_length(a.a, l), 0.};
        route = az(add(line, scale(horizontal(q.velocity), gap / k.top)));
        wanted = policy < 60 ? k.top : 0.;
      }
      if (block) {
        // The blocker holds the line between the supplied objective and
        // the opponent. No run through the man or teleport to contact.
        auto interceptAt = goal;
        if (s.mark == "lane")
          interceptAt[1] += std::clamp(q.position[1] - goal[1], -q.arm_span / 2,
                                       q.arm_span / 2);
        auto ray = sub(q.position, interceptAt);
        auto point =
            add(interceptAt, scale(unit(ray), planar(sub(start, goal))));
        if (q.position[0] >= start[0])
          point = start;
        auto shift = horizontal(sub(point, p.position));
        route = norm(shift) ? az(shift) : p.travel.angle;
        wanted = std::min(k.top, std::sqrt(2 * k.brake * norm(shift)));
      }
      auto command = [](double heading, double torso, double v, Body &body,
                        const Limits &x) {
        Command u{heading, torso, torso};
        auto speed = planar(body.velocity);
        u.pace = v;
        u.drive = std::clamp(
            (v - speed) / (x.dt * (v < speed ? x.brake : x.drive)), -1., 1.);
        return u;
      };
      auto bHeading = 0.;
      if (block) {
        auto target = goal;
        if (s.task == "around" && q.position[0] < start[0])
          target = add(start,
                       {0,
                        s.side * (radius + q.parts[size_t(Part::Torso)].radius +
                                  q.arm_span / 2),
                        0});
        bHeading = az(sub(target, q.position));
      } else if (s.task == "cut" && end.started)
        bHeading = s.side * pi / 4;
      d.command = command(route, face, wanted, p, k);
      c.command =
          command(bHeading, block ? az(scale(n, -1)) : bHeading, j.top, q, j);
      if (block)
        d.oncoming = q.velocity;
      if (now < d.engage)
        d.command =
            command(p.travel.angle, p.torso.angle, planar(p.velocity), p, k);
      if (now < response)
        c.command = command(q.travel.angle, q.torso.angle, 4, q, j);
      // With the side-step the free runner must get around the end
      // of both outstretched arms before cutting back onto the lane.
      d.action.target = q.position;
      d.action.target[2] = z;
      d.action.height = z;
      c.action.target = p.position;
      c.action.target[2] += strikeHeight;
      c.action.height = c.action.target[2];
      a.intent.direction = n;
      b.intent.direction = block || b.d.move == ct::Move::StiffArm
                               ? scale(n, -1)
                               : direction(bHeading, 0);
      if (policy < 50 && !block && now >= d.engage && d.planted < 0 &&
          end.first < 0 && p.jump == Jump::Grounded && !p.diving && !p.prone) {
        auto ahead = direction(p.torso.angle, 0);
        Vec across{-ahead[1], ahead[0], 0};
        auto error =
            scale(add(scale(ahead, d.strike[0]), scale(across, d.strike[1])),
                  l.p["chest_error"]);
        d.tackle_step = step_across(p, add(line, error), horizontal(q.velocity),
                                    step_length(a.a, l),
                                    l.p["step_first"] * l.law.step_time,
                                    l.p["step_last"] * l.law.step_time);
      }
      if (!a.d.grounded && now >= d.engage)
        d.execute(a, now, l, k);
      // "Set the block" includes presenting the hands to a closing
      // rusher even when the blocker himself has zero forward velocity.
      // Use the same strike draw and palm slew. Never move twice.
      if (block && now >= d.engage && !d.arms_set && !a.d.falling &&
          !a.d.grounded && facing && closing > 0 &&
          gap <= armLength + radius +
                     std::abs(p.parts[size_t(Part::LArm)].from[1]) +
                     closing * armLength / l.c.palm_speed) {
        auto hands = d.palms;
        auto forward = direction(p.torso.angle, 0);
        Vec side{-forward[1], forward[0], 0};
        auto err = add(scale(forward, d.strike[0]), scale(side, d.strike[1]));
        err[2] = d.strike[2];
        hands.error = {err, err};
        Handling{l.p}.place(p, hands, d.action.target, true, k.dt,
                            l.c.palm_speed);
        d.arms_set = true;
      }
      if (d.planted >= 0 && end.stepAt < 0)
        end.stepAt = i;
      if (block && s.task != "around" && !b.d.grounded && now >= c.engage)
        c.execute(b, now, l, j);
      if (b.d.move == ct::Move::StiffArm) {
        auto target = p.position;
        target[2] += p.com_height;
        // Explicitly extend only the empty hand. Keep the throwing
        // arm in its original pose, including velocity and elbow.
        auto arm = b.d.left_ball ? Part::LArm : Part::RArm;
        auto palm = b.d.left_ball ? Part::LHand : Part::RHand;
        auto keep = q.parts[size_t(arm)], hand = q.parts[size_t(palm)];
        Handling{l.p}.place(q, c.palms, target, true, j.dt, l.c.palm_speed);
        q.parts[size_t(arm)] = keep;
        q.parts[size_t(palm)] = hand;
        c.arms_set = true;
      } else if (!block)
        c.arms_set = false;
      if (!a.d.grounded)
        d.stride(a, now, l, k, d.command);
      if (!b.d.grounded)
        c.stride(b, now, l, j, c.command);
      d.place(p, now, l);
      c.place(q, now, l);
      if (!ar.ball.holder.empty()) {
        ar.ball.position = add(q.position, {0, 0, q.com_height});
        ar.ball.velocity = q.velocity;
      }
      auto &h = pair.hold;
      bool before = h.active;
      ar.step(now);
      end.elapsed = i + 1;
      if (a.d.grounded && end.holderGround < 0)
        end.holderGround = i;
      if (s.cue < 0 || i >= s.cue)
        end.lowSpeed = std::min(end.lowSpeed, planar(q.velocity));
      if ((a.d.falling || b.d.falling) && end.fallAt < 0)
        end.fallAt = i;
      if (end.firstFoul < 0 && !ar.events.empty()) {
        for (auto &e : ar.events)
          if (e.verdict == ct::Finding::Minor ||
              e.verdict == ct::Finding::Major) {
            end.firstFoul = i;
            break;
          }
      }
      end.moved = std::max(end.moved, planar(sub(p.position, start)));
      end.minSupport =
          std::min(end.minSupport, ct::capture(l.law, b).reach -
                                       ct::capture(l.law, b).distance);
      end.fallen |= b.d.falling || b.d.grounded;

      if (pair.touching && end.first < 0) {
        end.contactMove = int(b.d.move);
        end.securityAt = ct::security(l.law, b);
        end.first = i;
        at = q.position[0];
        end.contactSpeed = closing;
      }
      if (pair.attempting && end.attempt < 0)
        end.attempt = i;
      if (h.active) {
        if (!h.two && end.one < 0)
          end.one = i;
        if (h.two && end.two < 0)
          end.two = i;
        end.held++;
        end.peak = std::max(end.peak, h.last_load);
      }
      if (before && !h.active) {
        check(h.released != nullptr, "grip lost without reason");
        ++end.releases;
        end.why = h.released;
        if (lost)
          *lost << s.id << ',' << exact_execution << ',' << seed << ',' << i
                << ',' << h.two << ',' << h.limit << ',' << h.last_load << ','
                << h.overload / ms << ',' << h.released << '\n';
      }
      if (pair.block.engaged) {
        ++streak;
        ++end.blockHit;
      } else
        streak = 0;
      if (policy > 0 && end.first >= 0)
        break;
      end.longest = std::max(end.longest, streak);
      if (block) {
        bool hit = s.mark == "lane"
                       ? q.position[0] >= goal[0] &&
                             std::abs(q.position[1] - goal[1]) <= q.arm_span / 2
                       : planar(sub(q.position, goal)) <= radius;
        if (hit) {
          end.succeeded = true;
          end.breach = i;
          break;
        }
      } else {
        if (ar.ball.holder.empty()) {
          end.loose = true;
          break;
        }
        if (b.d.grounded) {
          end.down = i;
          break;
        }
      }
    }
    end.past = q.position[0] > p.position[0];
    end.drift = planar(sub(p.position, start));
    end.exitGap = planar(sub(q.position, p.position));
    end.protectedDistance = planar(sub(q.position, goal));
    end.gain = end.first < 0 ? 0 : q.position[0] - at;
    end.exit = planar(q.velocity);
    end.security = ct::security(l.law, b);
    end.spot = ar.ball.position;
    for (auto &e : ar.events) {
      if (e.name == "tackle") {
        end.stopped = true;
        end.spot = e.spot;
      }
      if (e.verdict == ct::Finding::Minor || e.verdict == ct::Finding::Major) {
        end.illegal++;
        end.fouled |= e.actor == a.a.id;
        end.rusherFoul |= e.actor == b.a.id;
        if (end.violation < 0) {
          end.violation = int(e.destination);
          end.against = e.actor == a.a.id ? 0 : 1;
        }
      }
    }
    if (block)
      end.why = end.fouled      ? "illegal_block"
                : end.succeeded ? "penetration"
                : end.longest   ? "denied_engaged"
                                : "denied_without_engagement";
    else if (end.loose)
      end.why = "ball_loose";
    else if (end.stopped)
      end.why = "tackle";
    else if (end.down >= 0)
      end.why = "uncredited_down";
    else if (end.first < 0)
      end.why = "no_contact";
    else if (end.held == 0)
      end.why = end.attempt < 0 ? "no_legal_attempt" : "no_wrap";
    else if (pair.hold.active)
      end.why = "standing_hold";
    end.miss = end.stopped          ? "tackle"
               : end.first >= 0     ? end.why
               : !end.in_range      ? "path_wide"
               : end.wrong_face     ? "passed_hips"
               : end.wrong_height   ? "vertical_or_lateral"
               : end.too_fast       ? "closing"
               : end.out_of_balance ? "balance"
                                    : "palm_missed";
    check(end.two < 0 || end.held > 0, "two hands without active grip");
    check(!end.stopped || (end.down >= 0 && end.first >= 0),
          "credited tackle without ground and contact");
    return end;
  }
};
} // namespace
int main(int argc, char **argv) {
  if (argc < 3)
    return 2;
  Test test(load_match(argv[1]),
            (Path(argv[1]).parent_path() / "epv-v2.txt").string());
  Path dir = argv[2];
  std::filesystem::create_directories(dir);
  std::ofstream map(dir / "contact.csv"), loss(dir / "releases.csv"),
      hashes(dir / "contact.txt");
  loss << "case,exact,stream,ms,two,limit_N,load_N,overload_ms,reason\n";
  map << "case,exact,seed,task,goal,entry_angle,gap,initial_mps,offset,side,"
         "cue_ms,def_kg,runner_kg,actor,axis,tenths,initial_close,oracle,"
         "control,arrival_ms,touch_ms,attempt_ms,one_ms,two_ms,held_ms,"
         "releases,down_ms,tackle,post_touch_m,spot_x,spot_y,closest_m,closing_"
         "mps,height_error,contact_mps,peak_load,carrier_fell,support_m,"
         "security_N,loose,move_started,speed_at_move,exit_mps,elapsed_ms,"
         "block_longest_ms,displacement_m,illegal,blocker_foul,breach,result,"
         "arrival_in_range,arrival_fast,arrival_height,arrival_turned,arrival_"
         "balance,miss,contact_security_N,exit_gap_m,engaged_total_ms,breach_"
         "ms,spot_gap_m,foul_site,foul_actor,passed,step_ms,fall_ms,foul_ms,"
         "holder_ground_ms,min_speed_after_cue,move_at_touch,final_"
         "displacement_m,stream,rusher_foul\n";
  if (argc > 4 && std::string(argv[4]) == "margin") {
    test.margins();
    exact_execution = false;
    std::map<std::string, std::array<std::array<int, 3>, 3>> table;
    for (auto &s : test.cases) {
      auto e = test.play(s, 700000 + s.pairing, 0);
      auto &row = table[(s.who ? "runner " : "tackler ") + s.axis];
      auto &n = row[s.tenths == 5 ? 0 : s.tenths == 7 ? 1 : 2];
      n[0]++;
      n[1] += e.first >= 0;
      n[2] += e.stopped;
      map << s.id << ',' << s.axis << ',' << s.who << ',' << s.tenths << ','
          << s.task << ',' << s.around << ',' << s.side << ',' << s.gap << ','
          << s.trigger << ',' << s.pairing << ',' << e.first << ',' << e.two
          << ',' << e.held << ',' << e.stopped << ',' << e.gain << ','
          << e.started << ',' << e.loose << ',' << e.why << '\n';
    }
    for (auto &[name, row] : table) {
      std::cout << name;
      for (auto &n : row)
        std::cout << "  " << n[2] << "/" << n[1] << "/" << n[0];
      std::cout << '\n';
    }
    exact_execution = false;
    return 0;
  }
  std::string ref;
  std::vector<std::string> proof(test.cases.size());
  std::vector<int> witness(test.cases.size());
  for (int sample = 1; sample <= (argc == 4 ? 1 : 9); ++sample) {
    exact_execution = sample <= 5;
    int seed = exact_execution ? sample : sample - 5;
    std::ostringstream digest;
    for (auto &s : test.cases) {
      int stream = 100000 * seed +
                   (s.axis == "control" ? s.pairing : s.id - (s.tenths - 5));
      auto e = test.play(s, stream, 0,
                         (sample == 1 || !exact_execution) ? &loss : nullptr);
      if (sample == 1) {
        auto &why = proof[s.id];
        if (s.block())
          why = "off_ball";
        else if (e.first >= 0)
          why = "witness";
        else if (e.margin > 0)
          why = "beyond_bound";
        else {
          why = "unresolved";
          for (int v = 1; v <= 69; v++)
            if (test.play(s, stream, v).first >= 0) {
              witness[s.id] = v;
              why = "alternate";
              break;
            }
        }
      }
      digest << s.id << ',' << e.why << ',' << e.first << ',' << e.arrival
             << ',' << e.one << ',' << e.two << ',' << e.held << ',' << e.down
             << ',' << e.releases << ',' << e.longest << ',' << e.illegal << ','
             << e.succeeded << e.fouled << e.rusherFoul << ',' << e.spot[0]
             << ',' << e.spot[1] << ',' << e.exit << ',' << e.moved << ','
             << e.peak << ';';
      if (sample > 1 && exact_execution)
        continue;
      map << s.id << ',' << exact_execution << ',' << seed << ',' << s.task
          << ',' << s.mark << ',' << s.bearing << ',' << s.gap << ','
          << s.closing << ',' << s.offset << ',' << s.side << ',' << s.cue
          << ',' << s.first << ',' << s.secondMass << ',' << s.who << ','
          << s.axis << ',' << s.tenths << ',' << e.initialClosing << ','
          << proof[s.id] << ',' << witness[s.id] << ',' << e.arrival << ','
          << e.first << ',' << e.attempt << ',' << e.one << ',' << e.two << ','
          << e.held << ',' << e.releases << ',' << e.down << ',' << e.stopped
          << ',' << e.gain << ',' << e.spot[0] << ',' << e.spot[1] << ','
          << e.closest << ',' << e.along << ',' << e.height << ','
          << e.contactSpeed << ',' << e.peak << ',' << e.fallen << ','
          << e.minSupport << ',' << e.security << ',' << e.loose << ','
          << e.started << ',' << e.cutSpeed << ',' << e.exit << ',' << e.elapsed
          << ',' << e.longest << ',' << e.moved << ',' << e.illegal << ','
          << e.fouled << ',' << e.succeeded << ',' << e.why << ',' << e.in_range
          << ',' << e.too_fast << ',' << e.wrong_height << ',' << e.wrong_face
          << ',' << e.out_of_balance << ',' << e.miss << ',' << e.securityAt
          << ',' << e.exitGap << ',' << e.blockHit << ',' << e.breach << ','
          << e.protectedDistance << ',' << e.violation << ',' << e.against
          << ',' << e.past << ',' << e.stepAt << ',' << e.fallAt << ','
          << e.firstFoul << ',' << e.holderGround << ','
          << (e.lowSpeed == 1e6 ? -1 : e.lowSpeed) << ',' << e.contactMove
          << ',' << e.drift << ',' << stream << ',' << e.rusherFoul << '\n';
    }
    if (exact_execution) {
      auto h = sha256(digest.str());
      if (ref.empty())
        ref = h;
      check(ref == h, "exact contact changed with seed");
      hashes << seed << " " << h << std::endl;
    }
  }
  exact_execution = false;
  check(map && loss && hashes, "H18 output");
}
