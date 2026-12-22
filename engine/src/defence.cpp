#include "menu.hpp"
namespace cx::decision {
using contact::Act;
Option &Search::option(Family kind, Vec x, const Id &who) {
  auto &o = menu.actions.emplace_back();
  o.family = kind;
  o.partner = who;
  o.target = x;
  o.heading = bearing(sub(x, here));
  o.effort = fraction(
      distance(here, x) /
      std::max(limits.top * cadence, std::numeric_limits<double>::epsilon()));
  return o;
}
double Search::against(Vec x, double dt, int more) const {
  return -l.at(x, -self.attack, count + more, clock - dt);
}
const TrackView *Search::carrier() const {
  if (!v.memory.ball) {
    // An occluded snap leaves the public receiver as a prior until a
    // release or loss is observed. No access to the match holder.
    if (v.team!=v.clocks.offence && !v.clocks.receiver.empty()) {
      auto cue=v.memory.cues.find(v.clocks.receiver);
      if(cue==v.memory.cues.end() ||
         (cue->second!=prism::Cue::ThrowRelease && cue->second!=prism::Cue::Drop))
        for(auto &op:people)
          if(op.active && !op.own && op.id==v.clocks.receiver) return &op;
    }
    return nullptr;
  }
  auto *t = nearest(ball, v.team == v.clocks.offence);
  if (!t)
    return nullptr;
  auto &m = *v.memory.ball;
  double sd = quadrature(t->variance, std::sqrt(m.variance[0] + m.variance[1]));
  // Compatibility of the two delivered tracks over a capture interval.
  double separating =
      norm(sub(m.velocity, t->run.velocity)) * secs(ms * Tick(l.c.sense_ms));
  if (ball[2] > t->build[1] + sd ||
      distance(ball, t->run.pos) > t->reach + sd || separating > t->reach + sd)
    return nullptr;
  return t;
}
bool Search::free_ball() const { return v.memory.ball && !carrier(); }
void Search::defend_signals(const TrackView *t) {
  if (self.silent)
    return;
  double friends = 0, leak = 0;
  const TrackView *other = nullptr;
  for (auto &d : people)
    if (d.active) {
      double heard = l.c.audible(distance(here, d.run.pos));
      if (d.own) {
        friends += heard;
        if (!other ||
            distance(here, d.run.pos) < distance(here, other->run.pos))
          other = &d;
      } else
        leak += heard;
    }
  if (!other)
    return;
  auto send = [&](Meaning m, const TrackView &target, double need) {
    auto &o = menu.signals.emplace_back();
    o.family = Family::Signal;
    o.meaning = m;
    o.partner = other->id;
    o.play = target.id;
    o.target = target.run.pos;
    double gain = need * std::abs(against(o.target)) * friends / (1 + friends);
    double loss = l.baseline * (secs(Tick(l.c.say_ms) * ms) / l.c.drive_s +
                                leak / square(l.c.surface_players));
    o.score.add(Result::Progress, 1, gain - loss);
  };
  if (t) {
    double lead =
        distance(t->run.pos, other->run.pos) - distance(t->run.pos, here);
    double first = probability(lead, t->projected.sd + other->variance);
    send(Meaning::Claim, *t, first);
    send(Meaning::Help, *t, 1 - first);
  }
  for (auto &d : people)
    if (!d.own && d.active && &d != t) {
      double advantage = distance(d.projected.pos, here) -
                         distance(d.projected.pos, other->run.pos);
      send(Meaning::Switch, d, probability(advantage, d.projected.sd));
      if (v.clocks.defender == self.id)
        send(Meaning::Cover, d,
             fraction(distance(other->run.pos, d.run.pos) /
                      l.pitch.zone_radius));
    }
}
void Search::defence() {
  const auto *t = carrier();
  auto &law = l.law;
  double mark = l.r["mark_distance"], radius = l.pitch.zone_radius;
  auto depth = [&](Vec x) { return distance(home, x); };
  double left = l.r["zone_s"] - secs(self.unmarked);
  auto clamp = [&](Vec x) {
    return Vec{std::clamp(x[0], 0., l.pitch.length),
               std::clamp(x[1], 0., l.pitch.width), 0};
  };
  Vec point = t ? t->run.pos : ball;
  Vec future = t ? clamp(add(point, scale(t->run.velocity, cadence))) : point;
  Vec inward = axis(sub(home, future));
  double base = against(future, cadence), stop = against(point, cadence, 1);
  double swing =
      std::max(0., stop - base) + l.baseline * fraction(cadence / l.c.drive_s);
  double uncovered = 1, help = 0;
  for (auto &d : people)
    if (d.own && d.active) {
      auto it = prediction.beliefs.find(d.id);
      double pursue = it == prediction.beliefs.end()
                          ? 0
                          : it->second.weights[size_t(Tactic::Pursue)];
      if (t && !self.silent && called(v, d.id, Meaning::Claim, l)) {
        for (auto &w : v.board.heard)
          if (w.sender == d.id && w.subject == t->id &&
              w.probability[size_t(Meaning::Claim)] == 1 &&
              v.clocks.now - w.arrival <=
                  timing_self.cadence + Tick(l.c.say_ms) * ms)
            pursue = 1;
      }
      if (!self.silent && called(v, d.id, Meaning::Help, l))
        help = 1;
      double lead =
          distance(here, future) + d.reach - distance(d.run.pos, future);
      uncovered *= 1 - pursue * probability(lead, d.projected.sd);
    }
  // His run at our goal, with me where this option would put me.
  thread_local std::vector<Stopper> mates;
  mates.clear();
  Racer runner{};
  if (t) {
    runner = t->run;
    runner.pos = clamp(add(point, scale(t->run.velocity, window)));
    for (auto &d : people)
      if (d.own && d.active)
        mates.push_back({d.run, d.reach, d.variance, window});
  }
  auto reach_me = a.body.standing_reach - a.body.height * l.c.shoulder;
  double horizon=window;
  auto placed = [&](Vec x, Vec *cut = nullptr) {
    Racer me = own;
    auto d = horizontal(sub(x, here));
    double go = std::min(norm(d), travel(own, d, horizon));
    me.pos = add(here, scale(axis(d), go));
    auto speed = (travel(own,d,horizon)-travel(own,d,horizon-l.law.dt))/l.law.dt;
    me.velocity = go < norm(d) ? scale(axis(d),speed) : horizontal(t->run.velocity);
    mates.push_back({me, reach_me, t->variance, 0});
    auto p = breakaway(runner, home, clock - horizon, mates, cut);
    mates.pop_back();
    return -upside(p, -against(runner.pos, horizon), horizon);
  };
  Vec block = future;
  if (t) {
    // Intercept from the present track, before committing this option.
    mates.push_back({own,reach_me,t->variance,0});
    breakaway(t->run,home,clock,mates,&block);
    mates.pop_back();
  }
  const double loose_base = base;
  if (t) base = placed(future);
  auto position = [&](Family family, Vec x, const TrackView *op, double worth) {
    x = clamp(x);
    if (t) base = placed(x);
    auto &o = option(family, x, op ? op->id : Id{});
    double lost = distance(here, x) / (limits.top * window + a.body.height);
    bool marked = false;
    if (depth(x) < radius)
      for (auto &d : people)
        if (!d.own && d.active && distance(x, d.run.pos) <= mark) {
          marked = true;
          break;
        }
    double late =
        depth(x) < radius && !marked
            ? fraction(
                  (arrival(own, add(home, scale(axis(sub(x, home)), radius))) +
                   cadence - left) /
                  cadence)
            : 0;
    o.score.add(Result::Minor, late, base - l.baseline);
    // Closing or marking does not itself stop a carrier. Only the
    // portion still open after this cadence can benefit from a future
    // adjustment. At contact use the conditional Finish outcomes.
    double defer = 1;
    if (t) {
      auto gap = distance(here, t->run.pos);
      auto range = a.body.standing_reach - a.body.height * l.c.shoulder;
      defer =
          probability(gap - range - travel(own, sub(t->run.pos, here), cadence),
                      t->projected.sd);
    }
    o.score.add(Result::Progress, 1 - late, base + (op == t ? 0. : defer * worth / (1 + lost)));
    if (family == Family::Mark) {
      // Loss of cover only to the extent another defender cannot
      // already cover the same lane by the next decision.
      double alone = 1;
      for (auto &mate : people)
        if (mate.own && mate.active) {
          auto gap = distance(mate.run.pos, x) - mate.reach -
                     travel(mate.run, sub(x, mate.run.pos), cadence);
          alone *= probability(gap, mate.projected.sd);
        }
      o.uncovered = alone * (1 - late) * defer * worth / (1 + lost);
    }
  };
  // Local two-man race. No roster ordering, shared assignment or need for
  // a call. Predict contact on the runner's route to our goal. Compare in
  // motor ticks, giving the deeper defender cover on a tie.
  const TrackView *lead=nullptr;
  if (!t || t->id!=pool.released_runner) pool.released_by.clear();
  if (t && !mates.empty() && !self.engaged) {
    struct Bid {
      const TrackView *mate;
      double at, depth;
      const Id &id;
    };
    auto run=axis(horizontal(sub(home,point)));
    auto lateral_velocity=sub(horizontal(t->run.velocity),
                              scale(run,dot(t->run.velocity,run)));
    auto line=[&](double time) {
      // Keep the current cut through the look-ahead. Project acceleration
      // along the goal line of travel, without deleting transverse motion.
      auto along=std::max(dot(t->run.velocity,run)*time,travel(t->run,run,time));
      return add(add(point,scale(run,std::min(depth(point),along))),
                 scale(lateral_velocity,std::min(time,window)));
    };
    auto intercept=[&](const Racer &who,double arm) {
      // A pursuit from behind is a different encounter. Reach is NOT
      // monotone over the entire run. Bracket the first approach only,
      // before the runner passes this defender's depth.
      if (self.attack*(point[0]-who.pos[0])<0)
        return std::numeric_limits<double>::infinity();
      if (distance(who.pos,point)<=arm) return 0.;
      auto gap=[&](double at) {
        auto d=horizontal(sub(line(at),who.pos));
        return norm(d)-arm-travel(who,d,at);
      };
      double lo=0, hi=0;
      while (hi<clock) {
        hi=std::min(clock,lo+cadence);
        if (gap(hi)<=0 || self.attack*(line(hi)[0]-who.pos[0])<=0)
          break;
        lo=hi;
      }
      while (hi-lo>law.dt) {
        double at=(hi+lo)/2;
        if (gap(at)<=0 || self.attack*(line(at)[0]-who.pos[0])<=0)
          hi=at;
        else lo=at;
      }
      // When the lane is already lost laterally, a cover defender
      // who can get there first should take over.
      auto miss=std::max(0.,gap(hi));
      return std::ceil((hi+miss/std::max(who.top,t->run.top))/law.dt)*law.dt;
    };
    Bid me{nullptr,intercept(own,reach_me),depth(here),self.id};
    auto beats=[](const Bid &a,const Bid &b) {
      if (a.at!=b.at) return a.at<b.at;
      if (a.depth!=b.depth) return a.depth>b.depth;
      return a.id<b.id;
    };
    double first=me.at;
    int ahead=0;
    for (auto &d:people) if (d.own && d.active && !d.low && !d.keeper) {
      if (d.id==pool.released_by) {
        if (dot(sub(d.run.pos,point),sub(d.run.velocity,t->run.velocity))>=0)
          continue;
        pool.released_by.clear();
      }
      Bid bid{&d,intercept(d.run,d.reach),depth(d.run.pos),d.id};
      if (std::isfinite(bid.at) && beats(bid,me)) {
        ++ahead;
        lead=bid.mate;
        first=bid.at;
      }
    }
    if (ahead!=1 || !std::isfinite(me.at)) lead=nullptr;
    if (lead) {
      // Escape at the far edge of the first man's reach. Allow for the
      // runner's lateral acceleration while I observe and respond. Compare
      // reachable cover angles in the same breakaway race as a chase.
      auto meet=line(first);
      auto forward_gap=dot(sub(lead->run.pos,point),run);
      auto overshoot=dot(sub(meet,point),run)-std::max(0.,forward_gap);
      if (overshoot>0) meet=sub(meet,scale(run,overshoot));
      Vec side{-run[1],run[0],0};
      auto approach=add(lead->run.pos,scale(lead->run.velocity,std::min(cadence,first)));
      auto lateral=dot(sub(approach,meet),side);
      if (lateral>0 || (lateral==0 && dot(sub(here,meet),side)<0)) side=scale(side,-1);
      double response=secs(timing_self.sense+timing_self.reaction);
      double width=lead->reach+std::max(0.,dot(t->run.velocity,side))*response+
                   t->run.side*response*response/2;
      Vec escape=clamp(add(meet,scale(side,width)));
      auto chase=runner;
      runner=t->run;
      runner.pos=escape;
      // Arrival at the threatened cut, then the race to the mouth.
      // Include the lead as a stopper even if the runner gets to his flank.
      horizon=std::max(first,response);
      for (auto &m:mates) m.later=horizon;
      for (double dt:{response, response+cadence}) {
        Vec x=clamp(add(escape,scale(run,std::min(depth(escape),
                             std::max(norm(horizontal(t->run.velocity))*dt,travel(t->run,run,dt))+reach_me))));
        position(Family::Help,x,t,0);
        menu.actions.back().covering=lead->id;
      }
      for (auto &m:mates) m.later=window;
      runner=chase;
      horizon=window;
    }
  }
  if (!lead) {
    position(Family::Chase, future, t, swing * uncovered);
    position(Family::Contain, t ? block : add(future, scale(inward, mark)), t,
             swing * (1 - uncovered / 2));
    position(Family::Help,
             add(future, scale(Vec{-inward[1], inward[0], 0},
                               (here[1] > future[1] ? 1 : -1) * mark)),
             t, swing * (1 - uncovered + help) / 2);
  }
  for (auto &d : people)
    if (!d.own && d.active) {
      auto x = add(d.run.pos, scale(d.run.velocity, cadence));
      auto lane = add(x, scale(axis(sub(home, x)), std::min(mark, d.reach)));
      double danger = std::max(0., loose_base - against(x, cadence)) +
                      swing * (&d == t ? uncovered : 1);
      double asked = 0;
      if (!self.silent)
        for (auto &w : v.board.heard)
          if (w.team == v.team && w.subject == d.id && w.recipient == self.id &&
              v.clocks.now - w.arrival <= timing_self.cadence)
            asked = std::max(asked, w.probability[size_t(Meaning::Switch)] +
                                        w.probability[size_t(Meaning::Cover)]);
      auto job = v.own.play.jobs.find(self.id);
      if (job != v.own.play.jobs.end() && job->second.responsibility == d.id)
        asked = 1;
      if (&d!=t) position(Family::Mark, lane, &d, danger * (1 + asked));
      auto area = add(lane, scale(sub(future, lane), 1. / 2));
      if (!lead || &d!=t) position(Family::Zone, area, &d,
               (danger + swing) / (1 + distance(area, lane) / mark));
    }
  if (t) base = placed(future);
  if (self.engaged) {
    for (auto h : {Act::Rip, Act::Swim, Act::Refit}) {
      auto *blocker = nearest(here);
      auto &o = option(Family::Shed, blocker ? blocker->run.pos : future,
                       blocker ? blocker->id : Id{});
      o.height = (blocker ? blocker->build[0] : a.body.height) *
                 (l.c.hip + l.c.shoulder) / 2;
      o.hand = h;
      double power = law.shed * law.efficiency(a, Rating::Blocking) *
                     skill(a.ratings, Rating::Strength);
      double pressure = power / (power + limits.gravity);
      o.score.add(
          Result::Progress, 1,
          base +
              swing * pressure *
                  (1 +
                   fraction(norm(own.velocity) /
                            std::max(limits.top,
                                     std::numeric_limits<double>::epsilon())) *
                       (h == Act::Swim ? 1 : -1)));
    }
  }
  defend_signals(t);
  if (lead || !t || (t->keeper && distance(goal, point) <= radius))
    return;
  // Conditional on contact. Timing and approach set arrival and grip
  // probability. Only a committed defender executes a takedown.
  double size = t->build[0], gap = distance(here, point);
  double reach = a.body.standing_reach - a.body.height * l.c.shoulder;
  double speed = norm(t->run.velocity);
  double grip = law.hold * skill(a.ratings, Rating::Strength) * a.body.mass *
                law.efficiency(a, Rating::Tackling);
  double load = t->build[2] * std::min(law.drive * t->grip, law.run * law.g);
  double high_sd =
      quadrature(placement_sd(a.ratings, Rating::Tackling, l.p), t->variance);
  double cost = l.baseline * l.c.major_s / (l.c.drive_s * l.c.surface_players);
  double turnover = ep(point, cadence);
  // A failed hit or strip removes this defender from the race. Price
  // the continuation against just the remaining perceived cover.
  auto escape = -upside(breakaway(runner,home,clock-window,mates),
                         -against(runner.pos,window),window);
  int index = 0;
  for (int side : {-1, 0, 1}) {
    auto offset = scale(Vec{-inward[1], inward[0], 0}, side * reach);
    auto x = clamp(add(future, offset));
    base = placed(x);
    auto dir = axis(sub(x, here));
    auto angle = rad(bearing(t->run.velocity) - bearing(dir));
    auto table = l.given_grip(speed, angle, t->grip);
    // He arrives under control, never at a sprint.
    const double pace = std::min(limits.top, l.p["square_mps"]);
    double impact = norm(sub(t->run.velocity, scale(dir, pace))) *
                    a.body.mass / (a.body.mass + t->build[2]);
    double fall =
        l.response("fall",
                   impact / std::sqrt(limits.gravity / (size * l.c.hip)) /
                       (size * l.c.hip),
                   t->grip_sd);
    for (double delay : {0., cadence}) {
      double dt = cadence + delay;
      double meet = self.engaged
                        ? 1
                        : probability(reach + travel(own, sub(x, here), dt) -
                                          distance(here, x),
                                      t->projected.sd);
      // Hands reach further than trunks. Only a trunk meeting knocks
      // him over, whether or not the arms also close around him.
      double square_on = self.engaged ? 1 :
          probability((size + a.body.height) * l.c.trunk_ratio +
                          travel(own, sub(x, here), dt) - distance(here, x),
                      t->projected.sd) /
              std::max(meet, std::numeric_limits<double>::epsilon());
      double knock = fall * fraction(square_on);
      double gone =
          probability(dt -
                          gap / std::max(std::numeric_limits<double>::epsilon(),
                                         t->run.top + limits.top),
                      dt) *
          fraction(dt / l.c.drive_s);
      for (auto act : {Act::Wrap, Act::Hit, Act::Contain, Act::Drive,
                       Act::Punch, Act::Strip}) {
        // A drag is a wrap followed by braking against the carrier.
        for (int location = 0; location < (act == Act::Wrap ? 3 : 1);
             ++location) {
          bool ankle = location == 1;
          auto &o = option(Family::Finish, x, t->id);
          o.variant = ++index;
          o.delay = delay;
          o.hand = act;
          if (act == Act::Wrap && !self.engaged && !self.leg_pin &&
              gap > reach && gap <= reach + step_length(a, l)) {
            o.lunge = true;
            o.takeoff = delay;
          }
          o.controlled = act == Act::Contain;
          o.drive = act == Act::Drive;
          o.drag = location == 2;
          o.height = size * (ankle             ? law.knee * l.c.hip
                             : act == Act::Hit ? l.c.shoulder - l.c.head_ratio
                                               : (l.c.shoulder + l.c.hip) / 2);
          double high =
              meet * probability(o.height - size * l.c.shoulder, high_sd);
          bool strip = act == Act::Punch || act == Act::Strip;
          double minor = (meet - high) * gone * (strip ? 0 : 1);
          double major = (meet - high - minor) * (strip ? gone : 0);
          double live = meet - high - minor - major;
          double force = act == Act::Punch
                             ? law.hand *
                                   norm(sub(own.velocity, t->run.velocity)) /
                                   law.punch
                             : grip * law.rip;
          double security = law.security * t->grip * t->build[2] *
                            (law.control + law.handling * l.c.centre);
          double loose =
              strip ? l.response(
                          "strip",
                          force /
                              std::max(security,
                                       std::numeric_limits<double>::epsilon()),
                          t->grip_sd)
                    : 0;
          double held =
              1 - l.response(
                      "escape",
                      load / std::max(grip * (ankle ? law.leg : law.wrap),
                                      std::numeric_limits<double>::epsilon()),
                      t->grip_sd);
          double tackle = strip ? 0
                          : act == Act::Hit
                              ? knock
                              : 1 - (1 - (ankle ? 0 : knock)) *
                                        (1 - held *
                                  table[act == Act::Contain || o.drag ? 1
                                      : act == Act::Drive           ? 2
                                                                    : 0]);
          o.score.add(Result::Flagrant, high,
                      -l.at(point, -self.attack, 0, l.c.drive_s, Phase::Scrim) -
                          cost,
                      -l.c.flagrant_award);
          o.score.add(Result::Minor, minor, base - l.baseline);
          o.score.add(Result::Major, major, base - cost);
          o.score.add(Result::Strip, live * loose, (turnover + base) / 2);
          o.score.add(Result::Tackle, live * tackle, stop);
          o.score.add(Result::Break, 1 - meet + live * (1 - loose - tackle),
                      (strip || act==Act::Hit) ? escape : base);
        }
      }
    }
  }
}
// Meanings are inferred once, from the first *delivered* post-signal
// track. No true symbol, assignment, or future event enters the update.
void learn_signals(const prism::AthleteView &v, prism::MessageBoard &board,
                   size_t &next, const League &l) {
  for (; next < board.heard.size(); ++next) {
    auto &w = board.heard[next];
    if (w.team == v.team)
      continue;
    auto it = std::find_if(v.memory.tracks.begin(), v.memory.tracks.end(),
                           [&](auto &t) { return t.first == w.sender; });
    if (it == v.memory.tracks.end() || it->second.captured <= w.arrival ||
        !v.memory.ball) {
      if (v.clocks.now - w.arrival <= l.c.clocks(v.self.ratings).cadence)
        break;
      continue;
    }
    auto &track = it->second;
    auto ray = axis(sub(v.memory.ball->position, track.position));
    double along = dot(ray, track.velocity);
    auto observed = along > 0 ? Meaning::Claim : Meaning::Help;
    if (std::abs(along) <
        std::abs(ray[0] * track.velocity[1] - ray[1] * track.velocity[0]))
      observed =
          w.sender == v.clocks.defender ? Meaning::Cover : Meaning::Switch;
    if (w.team != v.clocks.offence && norm(track.velocity) > 0)
      board.infer(next, observed, skill(v.self.ratings, Rating::Instinct), l.p);
  }
}
} // namespace cx::decision
