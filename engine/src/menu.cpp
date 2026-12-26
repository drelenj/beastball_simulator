#include "menu.hpp"
namespace cx::decision {
using contact::Act;
using contact::Move;
Weights::Weights(const Tendencies &source) {
  constexpr std::array names{
      "carry",  "pass",   "shot",   "exchange",  "hold",    "protect",
      "reset",  "duel",   "run",    "block",     "release", "chase",
      "mark",   "look",   "signal", "contain",   "help",    "zone",
      "commit", "finish", "shed",   "meet",      "loose",   "stay",
      "guard"};
  static_assert(names.size() == size_t(Family::Count));
  for (size_t i = 0; i < names.size(); i++) {
    auto it = source.weights.find(names[i]);
    if (it != source.weights.end())
      delta[i] = it->second;
  }
}
bool Option::same_plan(const Option &o) const {
  return family == o.family && partner == o.partner && pose == o.pose &&
         move == o.move && hand == o.hand && variant == o.variant &&
         arc == o.arc && kind == o.kind && controlled == o.controlled &&
         request.style == o.request.style && request.mode == o.request.mode;
}
Search::Search(const League &league, const AthleteView &view, const Facts &f,
               const Predictor &prior, Workspace &w)
    : l(league), p(l.p), v(view), self(f), prediction(prior),
      limits(w.resolve(v.self.ratings, p)),
      own{v.self.body.position, v.self.body.velocity, limits.top, limits.drive,
          limits.brake,         limits.side,          0},
      here(own.pos), forward{double(f.attack), 0, 0},
      goal{f.attack > 0 ? l.pitch.length : 0, l.pitch.width / 2, 0},
      home{l.pitch.length - goal[0], goal[1], 0},
      ball(f.control       ? here
           : v.memory.ball ? v.memory.ball->position
                           : v.public_state.spot),
      timing_self(l.c.clocks(v.self.ratings)),
      cadence(secs(timing_self.cadence)), window(cadence * l.c.horizon_steps),
      clock(secs(v.clocks.drive)), count(v.public_state.tackles), pool(w),
      people(w.people), menu(w.menu) {
  people.clear();
  menu.actions.clear();
  menu.contested_booking = false;
  menu.signals.clear();
  menu.failures.clear();
  menu.send.reset();
  menu.hurry = false;
  menu.spell = {};
  menu.choice = {};
  menu.read = {};
  menu.gaze.clear();
  menu.finish.reset();
  menu.trials = menu.refined = menu.bounded = menu.unsearched = menu.selected =
      0;
  a.id = f.id;
  a.team = v.team;
  a.role = f.role;
  a.ratings = v.self.ratings;
  a.body = v.self.body;
  if (f.windup_locked)
    return;
  bool defending = v.team != v.clocks.offence;
  const auto &roster = v.public_state.personnel;
  auto next = roster.begin();
  const bool ordered =
      !f.control && std::is_sorted(next, roster.end(), [](auto &x, auto &y) {
        return x.id < y.id;
      });
  for (auto &[id, m] : v.memory.tracks) {
    auto &k = v.others.at(id);
    bool active = true, keeper = false;
    if (ordered)
      while (next != roster.end() && next->id < id)
        ++next;
    for (auto it = next; it != roster.end(); ++it) {
      auto &s = *it;
      if (id == s.id) {
        active = s.on_field && !s.excluded;
        keeper = s.role == "Keeper";
        break;
      }
      if (ordered)
        break;
    }
    auto b = k.build;
    if (b[0] <= 0)
      b = {l.c.avg_height, l.c.avg_reach, l.c.avg_mass};
    auto grip = k.traits[size_t(Ability::Grip)];
    people.push_back(
        {id,
         k.team == v.team,
         active,
         keeper,
         !defending && called(v, id, Meaning::Request, l),
         racer(m, k),
         b,
         fraction(grip.mean),
         grip.sd,
         k.traits[size_t(Ability::Catch)].mean,
         b[1] - b[0] * l.c.shoulder,
         defending || !f.control
             ? Projection{add(m.position, scale(m.velocity, window)),
                          m.velocity,
                          std::sqrt(
                              (m.variance[0] + m.variance[1]) / 2 +
                              square(k.traits[size_t(Ability::Speed)].sd *
                                     window) +
                              square((l.c.predict_min +
                                      l.c.predict_loss *
                                          (1 - skill(a.ratings,
                                                     Rating::Anticipation))) *
                                     l.c.drive * window * window / 2)),
                          false}
             : prior.forecast(v, l, id, window),
         std::sqrt((m.variance[0] + m.variance[1]) / 2),
         std::max(0., k.traits[size_t(Ability::Leap)].mean),
         {},
         m.low_profile});
  }
}
double Search::ep(Vec x, double t, int extra, Side who, Phase phase) const {
  return l.at(x, self.attack, count + extra, clock - t, phase, who);
}
bool Search::returning(Vec x) const {
  return distance(here, home) > l.pitch.zone_radius &&
         distance(x, home) <= l.pitch.zone_radius;
}
bool Search::legal(Vec x, bool transfer) const {
  return x[0] >= 0 && x[0] <= l.pitch.length && x[1] >= 0 &&
         x[1] <= l.pitch.width && !(transfer && returning(x));
}
Search::Race Search::breakaway(Racer runner, Vec mouth, double left,
                         std::span<const Stopper> stoppers, Vec *cut) const {
  auto side = l.pitch.goal_radius - l.flight.material.diameter / 2;
  // Maximum lateral turn at present speed. Before crossing the line
  // the tangent must reach the mouth, or there must be braking room.
  double center=mouth[1], sign=mouth[0]==0?-1.:1.;
  double dx=sign*(mouth[0]-runner.pos[0]);
  if(dx<0)return {};
  auto velocity=horizontal(runner.velocity);
  double u=norm(velocity),vx=sign*velocity[0];
  if(vx>0 && runner.side>0 && runner.brake>0) {
    double y=runner.pos[1]+dx*velocity[1]/vx;
    if(std::abs(y-center)>side && dx < vx*u/(2*runner.brake)){
      double turn=y>center?-1.:1.;
      double radius=u*u/runner.side;
      double sy=turn*velocity[1]/u+dx/radius;
      if(sy<1){
        double best=runner.pos[1]+turn*radius*(vx/u-std::sqrt(std::max(0.,1-sy*sy)));
        if(turn*(best-center)<-side)return {};
      }
    }
  }
  mouth[1] = std::clamp(runner.pos[1], center - side, center + side);
  mouth[2] = 0;
  runner.pos[2] = 0;
  constexpr int steps = 8; // H3 race samples
  std::array<Vec, steps> at;
  std::array<double, steps> when;
  for (int k = 0; k < steps; ++k) {
    at[k] = add(runner.pos, scale(sub(mouth, runner.pos), (k + 1.) / steps));
    when[k] = arrival(runner, at[k]);
  }
  double open = 1;
  for (auto &s : stoppers) {
    double caught = 0;
    bool reached = false;
    for (int k = 0; k < steps; ++k) {
      auto d = horizontal(sub(at[k], s.run.pos));
      double range = norm(d);
      double margin = travel(s.run, d, s.later + when[k]) + s.reach - range;
      double p = probability(margin, s.sd + l.p["race_share"] * range + l.p["race_floor"]);
      if (p > caught) caught = p;
      if (cut && &s == &stoppers.back() && !reached && margin >= 0) {
        reached = true;
        *cut = at[k];
      }
    }
    open *= 1 - l.p["race_stop"] * caught * s.going;
  }
  return {open * probability(left - when[steps - 1], l.p["race_clock"]),when.back()};
}
double Search::upside(Race race, double base, double elapsed) const {
  if(!race.chance)return base;
  return race.chance * (l.c.carry_points-l.p["score_time_ep"]*(elapsed+race.seconds)) +
         (1-race.chance)*base;
}
double Search::risk(Vec x, double sigma) const {
  double safe = 1;
  for (size_t i = 0; i < 2; i++)
    safe *= fraction(
        probability(x[i], sigma) +
        probability((i ? l.pitch.width : l.pitch.length) - x[i], sigma) - 1);
  return 1 - safe;
}
const TrackView *Search::nearest(Vec x, bool team) const {
  const TrackView *n = nullptr;
  double best = std::numeric_limits<double>::infinity();
  for (auto &t : people)
    if (t.own == team && t.active) {
      double d = square(t.run.pos[0] - x[0]) + square(t.run.pos[1] - x[1]);
      if (d < best) {
        best = d;
        n = &t;
      }
    }
  return n;
}
void Search::fail(const Id &id, Arc arc, const char *why) {
  menu.failures.push_back({id, arc, why, v.clocks.now});
}

void Search::contact_price(Option &o, Vec x, double elapsed, const TrackView *d,
                           double extra,const Vec *end_velocity) {
  auto &law = l.law;
  auto &b = a.body;
  auto own_rating = [&](Rating r) { return skill(a.ratings, r); };
  double security =
      law.security * b.mass * own_rating(Rating::Strength) *
      (law.control + law.handling * own_rating(Rating::BallHandling)) *
      law.poses[size_t(o.pose)];
  auto dx = sub(x, here);
  auto end = ep(x, elapsed + extra);
  if (a.role != "Keeper" && o.effort > 0) {
    thread_local std::vector<Stopper> field;
    field.clear();
    for (auto &t : people)
      if (!t.own && t.active)
        field.push_back({t.run, t.reach, t.variance, elapsed + extra});
    Racer r = own;
    r.pos = x;
    double gained = travel(own, dx, elapsed) - travel(own, dx, elapsed - l.law.dt);
    r.velocity = norm(dx) > 0 ? scale(axis(dx), std::max(0., gained) / l.law.dt) : Vec{};
    if(end_velocity) r.velocity=*end_velocity;
    auto race=breakaway(r,goal,clock-elapsed-extra,field);
    // When a pass and a carry compete, keep the carrier's open running
    // time too. Alone he has nothing to weigh it against, and crediting
    // it there made carriers run into tackles they used to avoid.
    if (std::any_of(people.begin(),people.end(),[](const auto &t) {
          return t.own && t.active;
        }))
      end=progress(x,r,elapsed+extra);
    end=upside(race,end,elapsed+extra);
    o.mouth_run=race.chance>=l.p["race_certain"];
  }
  double border = risk(x, 0);
  if ((x[0] - goal[0]) * self.attack >= 0 && distance(x, here) > 0 &&
      a.role != "Keeper" && dx[0] != 0) {
    auto cross = add(here, scale(dx, (goal[0] - here[0]) / dx[0]));
    if (l.pitch.goal_point(0, cross[1] - goal[1], b.com_height)) {
      end = l.c.carry_points-l.p["score_time_ep"]*(extra+elapsed*(goal[0]-here[0])/dx[0]);
      o.mouth_run=true;
      border = 0;
    }
  }
  if (!d) {
    o.score.add(Result::Boundary, border,
                ep(x, elapsed, 0, Side::Other, Phase::Toss));
    o.score.add(Result::Progress, 1 - border, end);
    return;
  }
  auto &opp = *d;
  Vec toward = sub(x, opp.run.pos);
  const double covered = travel(opp.run, toward, elapsed);
  double margin = covered + opp.reach - distance(x, opp.run.pos);
  double uncertainty = opp.projected.sd;
  double hit = self.engaged ? 1 : probability(margin, uncertainty);
  // Opposed-body terms depend on this decision's two athletes,
  // not on the many carrier poses, moves or drive directions.
  auto &factors = opp.matchup;
  if (!factors.ready) {
    double closing = norm(sub(own.velocity, opp.run.velocity)) * opp.build[2] /
                     (opp.build[2] + b.mass);
    // Knowledge carries grip strength but no Tackling estimate in 3a.
    // Marginalize the linear technique term at the public rating centre.
    double technique = law.base + law.skill * l.c.centre;
    double impact = law.hold * opp.grip * opp.build[2] * technique;
    double drive = b.mass * std::min(law.drive * own_rating(Rating::Strength),
                                     law.run * law.g);
    double escape = l.response(
        "escape",
        drive / std::max(impact, std::numeric_limits<double>::epsilon()),
        opp.grip_sd);
    double topple =
        l.response("fall",
                   closing / std::sqrt(law.g / b.com_height) /
                       (b.parts[size_t(Part::LLeg)].from[2] *
                        (law.step_base + law.step_balance * limits.balance)),
                   opp.grip_sd);
    auto other = horizontal(opp.run.velocity), mine = horizontal(own.velocity);
    double angle =
        bearing({dot(other, mine), other[0] * mine[1] - other[1] * mine[0], 0});

    factors = {true,
               drive,
               impact,
               escape,
               topple,
               distance(here, opp.run.pos) - opp.reach,
               l.given_grip(norm(mine), angle, opp.grip)};
  }
  double escape = factors.escape, drive = factors.drive,
         impact = factors.impact, topple = factors.topple;
  if (o.move == Move::Juke || o.move == Move::Spin || o.move == Move::Hurdle) {
    double avoid = own_rating(o.move == Move::Juke   ? Rating::Juke
                              : o.move == Move::Spin ? Rating::Spin
                                                     : Rating::Hurdle);
    double displacement =
        o.move == Move::Hurdle
            ? limits.leap
            : limits.side * square(std::min(elapsed, law.step_time)) / 2;
    hit *= 1 - avoid * probability(displacement - opp.reach, uncertainty);
  }
  if (o.move == Move::StiffArm || o.move == Move::Truck) {
    auto s =
        own_rating(o.move == Move::Truck ? Rating::Truck : Rating::StiffArm);
    escape += s * (1 - escape) * drive /
              (drive + impact + std::numeric_limits<double>::epsilon());
  }
  double ripRatio = security > 0 ? impact * law.rip / security : 0;
  double loss =
      security > 0
          ? l.response(
                "strip", ripRatio,
                ripRatio *
                    quadrature(
                        opp.grip_sd /
                            std::max(opp.grip,
                                     std::numeric_limits<double>::epsilon()),
                        l.c.mass_error))
          : 1;
  // Tipping from the impact and a subsequent unbroken drive are separate paths.
  // Condition on contact. A known hold is immediate. Otherwise the
  // projected reach crossing supplies the acquisition time. No learned
  // defender policy exists yet, so marginalize uniformly over four actions.
  Tick horizon = std::llround(elapsed * second);
  double gap = factors.gap;
  double path = distance(x, here) + std::max(0., covered);
  auto when =
      self.engaged
          ? 0
          : Tick(horizon *
                 fraction(
                     gap /
                     std::max(path, std::numeric_limits<double>::epsilon())));
  ContactPrior prior{1, 1. / (3 + 1), {1. / 3, 1. / 3, 1. / 3}, when};
  if (l.fitted) {
    auto &league = l.expectations[distance(here, goal) >= l.c.deep_band];
    prior.acquired = self.engaged ? 1 : league.commit;
    prior.rip = league.strip;
  }
  auto &response = factors.grip;
  ContactLaw condition{response, loss, topple, escape};
  auto [stripped, down] = condition.mix(prior, horizon);
  loss = stripped;
  if (o.pose == Pose::Braced)
    down /= law.set;
  if (o.controlled) {
    // The athlete can choose to go down. He cannot confer tackle
    // credit on a defender who never got to him (section 6.2).
    down = 1;
    loss = 0;
  }
  auto z =
      add(here, scale(dx, fraction((distance(here, opp.run.pos) - opp.reach) /
                                   (distance(here, x) + std::max(0., covered) +
                                    std::numeric_limits<double>::epsilon()))));
  o.score.add(Result::Strip, hit * loss,
              l.at(z, self.attack, count, clock - elapsed, Phase::Live,
                   Side::Loose, b.mass / (b.mass + opp.build[2])));
  o.score.add(Result::Tackle, hit * (1 - loss) * down,
              ep(z, elapsed, 1, Side::Own, Phase::Scrim));
  if (o.controlled) {
    // The same grounding spot ends the play with or without credit.
    o.score.add(Result::Progress, 1 - hit,
                ep(x, elapsed, 0, Side::Own, Phase::Scrim));
    return;
  }
  double survive = hit * (1 - loss) * (1 - down);
  o.score.add(Result::Boundary, (survive + 1 - hit) * border,
              ep(x, elapsed, 0, Side::Other, Phase::Toss));
  o.score.add(Result::Break, survive * (1 - border), end);
  o.score.add(Result::Progress, (1 - hit) * (1 - border), end);
}
// The EP lookup already includes continuation after the priced move.
// For a forecast through the end of possession, resolve the portion
// still in play at that spot. This does not change EP or the ranking.
void Search::spell() {
  auto &o = menu.choice;
  auto &mass = o.score.mass;
  auto &out = menu.spell;
  out = {mass[size_t(Result::Tackle)], mass[size_t(Result::Strip)]};
  // Whole-spell forecast includes subsequent releases and unchosen
  // contacts, not only the immediate contest priced in contact_price.
  if (l.fitted && !self.engaged && !o.controlled) {
    auto &prior = l.expectations[distance(here, goal) >= l.c.deep_band];
    out = {prior.tackle_rate, prior.loss_rate};
    return;
  }
  if (o.controlled || self.engaged || o.family == Family::Shot ||
      o.family == Family::Exchange || o.family == Family::Pass)
    return;
  double live = mass[size_t(Result::Progress)] + mass[size_t(Result::Break)];
  if (!live || (goal[0] - o.target[0]) * self.attack <= 0)
    return;
  // Competing continuations: cash out by release or face the first
  // pursuing opponent. Marginalise over fresh quality draws at the
  // best available values for each alternative (a stationary proxy).
  const Option *keep = nullptr, *release = nullptr;
  for (auto &next : menu.actions) {
    auto &best = next.family == Family::Pass || next.family == Family::Shot ||
                         next.family == Family::Exchange
                     ? release
                     : keep;
    if (!best || next.score.value > best->score.value)
      best = &next;
  }
  if (!keep)
    return;
  auto width = [&](const Option &q) {
    return l.c.quality * (1 - skill(a.ratings, q.owner));
  };
  if (release)
    live *= probability(keep->score.value - release->score.value,
                        quadrature(width(*keep), width(*release)));
  if (!live)
    return;
  const TrackView *first = nullptr;
  double t = clock;
  for (auto &d : people) {
    if (d.own || !d.active)
      continue;
    double at = arrival(d.run, o.target);
    if (at < t) {
      t = at;
      first = &d;
    }
  }
  if (!first)
    return;
  // Being first to the spot under full drive does not mean the
  // opponent chooses to pursue. Use the same delivered intent mixture
  // as defensive help pricing. A mark or zone is not a committed rush.
  const auto prior = prediction.beliefs.find(first->id);
  if (prior == prediction.beliefs.end())
    return;
  live *= prior->second.weights[size_t(Tactic::Pursue)];
  // Reuse the contact response, conditioning on acquisition at
  // the projected spot rather than a second sprint from rest.
  TrackView pursuer = *first;
  auto path = horizontal(sub(o.target, first->run.pos));
  auto dt = std::min(t, secs(timing_self.sense));
  if (dt > 0)
    pursuer.run.velocity = scale(
        axis(path),
        (travel(first->run, path, t) - travel(first->run, path, t - dt)) / dt);
  pursuer.run.pos = o.target;
  pursuer.projected.sd = 0;
  pursuer.matchup = {};
  Option response{};
  response.pose = o.pose;
  contact_price(response, o.target, t, &pursuer, 0);
  out[0] += live * response.score.mass[size_t(Result::Tackle)];
  out[1] += live * response.score.mass[size_t(Result::Strip)];
}
void Search::ground() {
  auto pose_time = [&](Pose pose) {
    if (pose == Pose::Braced)
      return l.c.braced_s;
    if (pose == Pose::Tucked)
      return l.c.tucked_s;
    if (pose == Pose::Exposed)
      return l.c.exposed_s;
    return pose == Pose::Extended ? l.c.extend_s : 0.;
  };
  auto add_plan = [&](Option o, double theta, double effort, double dt) {
    o.heading = rad(theta);
    o.effort = effort;
    o.mouth_run=false;
    // A turn cannot rotate existing momentum instantaneously. Project
    // the gait over this option, stopping at the first field crossing.
    auto future=a.body;
    future.position=here;
    if(effort){
      auto k=limits;
      double t=0;
      while(t<dt) {
        k.dt=std::min(secs(timing_self.sense),dt-t);
        move(future,k,{theta,theta,theta,Mode::Forward,effort});
        t+=k.dt;
        if(future.position[0]<=0 || future.position[0]>=l.pitch.length || future.position[1]<=0 || future.position[1]>=l.pitch.width)break;
      }
      dt=t;
    }
    o.target=horizontal(future.position);
    if (returning(o.target))
      return;
    contact_price(o, o.target, dt, nearest(o.target), pose_time(o.pose), &future.velocity);
    menu.actions.push_back(o);
  };
  double angle = bearing(forward),
         spacing = 2 * std::numbers::pi / l.c.fan_count;
  for (Pose pose : {Pose::Loaded, Pose::Tucked, Pose::Braced, Pose::Exposed,
                    Pose::Extended}) {
    Option o{};
    o.pose = pose;
    o.family = pose == Pose::Loaded   ? Family::Reset
               : pose == Pose::Braced ? Family::Protect
                                      : Family::Hold;
    add_plan(o, angle, 0, cadence);
    o.family = Family::Carry;
    // Include the continuous bearing to the nearest legal crossing at
    // carry height, even when it lies between fan samples.
    Vec line=goal;
    double radius=std::sqrt(std::max(0.,square(l.pitch.goal_radius)-square(a.body.com_height)))-l.flight.material.diameter/2;
    line[1]+=std::clamp(here[1]-goal[1],-radius,radius);
    o.variant=-int(menu.actions.size());
    add_plan(o,bearing(sub(line,here)),1.,window);
    for (int i = 0; i < int(l.c.fan_count); ++i)
      for (double e : {1., 1. / 2}) {
        o.variant = 2 * i + int(e == 1);
        add_plan(o, angle + i * spacing, e, window);
      }
  }
  for (int i = 0; i < int(l.c.refine_steps); i++) {
    auto best = *std::max_element(
        menu.actions.begin(), menu.actions.end(),
        [](auto &x, auto &y) { return x.score.value < y.score.value; });
    if (best.family != Family::Carry)
      break;
    spacing /= 2;
    for (int side : {-1, 1}) {
      auto o = best;
      o.score = {};
      o.variant = -int(menu.actions.size());
      add_plan(o, best.heading + side * spacing, best.effort, window);
      menu.refined++;
    }
  }
  if (auto *d = nearest(here)) {
    for (auto move : {Move::None, Move::Juke, Move::Spin, Move::Hurdle,
                      Move::StiffArm, Move::Truck}) {
      for (int side : {-1, 1}) {
        contact::Player player{};
        player.a = a;
        player.d.leg_pin = self.leg_pin;
        if (move != Move::None &&
            !contact::begin_move(l.law, player, move, side))
          continue;
        Option o{};
        o.family = Family::Duel;
        o.move = move;
        o.pose = a.body.pose;
        o.variant = side;
        o.partner = d->id;
        bool cut = move == Move::Spin || move == Move::Juke;
        add_plan(o, angle + (cut ? side * std::numbers::pi / 2 : 0),
                 cut ? l.law.juke_base +
                           l.law.juke * skill(a.ratings, Rating::Juke)
                     : 1,
                 window);
        if (move == Move::None) {
          o.pose = Pose::Braced;
          o.variant = 1;
          add_plan(o, angle, 1, window);
          o.controlled = true;
          o.variant = 0;
          add_plan(o, angle, 0, cadence);
        }
        if (!cut)
          break;
      }
    }
  }
}
double exchange_jitter(const Ratings &r, const Rules &p) {
  return (p["hand_jitter_s"] +
          p["hand_jitter_loss_s"] * (1 - skill(r, Rating::BallHandling)));
}
double hand_reach(const Body &b) {
  auto &arm = b.parts[size_t(Part::LArm)];
  return b.standing_reach - arm.from[2];
}
Tick exchange_time(const Athlete &a, double seconds, const Rules &p,
                   Random &r) {
  auto error = normal(r) * exchange_jitter(a.ratings, p);
  return std::max<Tick>(ms, ms * std::llround((seconds + error) * second / ms));
}
bool exchange_reachable(const Athlete &giver, const Athlete &receiver) {
  if (giver.team != receiver.team || giver.id == receiver.id ||
      giver.body.pose == Pose::Empty ||
      (giver.body.left_pinned && giver.body.right_pinned) ||
      (receiver.body.left_pinned && receiver.body.right_pinned))
    return false;
  auto shoulders = [&](const Body &b) {
    auto x = b.position;
    x[2] += b.parts[size_t(Part::LArm)].from[2];
    return x;
  };
  return norm(sub(shoulders(receiver.body), shoulders(giver.body))) <=
         hand_reach(receiver.body) + hand_reach(giver.body);
}
bool compatible(const Athlete &giver, const Athlete &receiver,
                const Option &run) {
  // Consent comes from the chosen run. Relative motion affects the
  // exchange forecast, never the legality of an in-reach transfer.
  return exchange_reachable(giver, receiver) && run.family == Family::Run;
}
void Search::exchange(const TrackView &t) {
  auto diff = sub(t.run.pos, here), dv = sub(t.run.velocity, own.velocity);
  double dt = l.c.extend_s;
  auto job = v.own.play.jobs.find(t.id);
  bool planned =
      job != v.own.play.jobs.end() && job->second.responsibility == a.id;
  bool signalled = called(v, t.id, Meaning::Handoff, l);
  double when =
      dot(dv, dv) ? std::clamp(-dot(diff, dv) / dot(dv, dv), dt, window) : dt;
  auto meet = add(here, scale(own.velocity, when));
  auto x = planned || signalled ? prediction.forecast(v, l, t.id, when).pos
                                : add(t.run.pos, scale(t.run.velocity, when));
  double radius = t.reach + hand_reach(a.body);
  if (distance(x, meet) > radius) {
    fail(t.id, Arc::Direct, "exchange reach §4.2");
    return;
  }
  if (!legal(x, true)) {
    fail(t.id, Arc::Direct, "exchange return or boundary §7");
    return;
  }
  Option o{};
  o.family = Family::Exchange;
  o.target = x;
  o.delay = when;
  o.partner = t.id;
  o.kind = planned     ? Kind::Planned
           : signalled ? Kind::Coordinated
                       : Kind::Opportunity;
  o.planned = planned;
  o.pose = Pose::Extended;
  double sd = 
              (l.c.hand_jitter +
               l.c.jitter_loss * (1 - skill(a.ratings, Rating::BallHandling)));
  auto projection = prediction.forecast(v, l, t.id, when);
  double success = probability(radius - distance(x, meet),
                               quadrature(sd * norm(dv), projection.sd));
  auto next = add(x, scale(t.run.velocity, cadence));
  auto *d = nearest(next);
  double down =
      d ? probability(
              d->reach + travel(d->run, sub(next, d->run.pos), when + cadence) -
                  distance(next, d->run.pos),
              d->projected.sd)
        : 0;
  o.score.add(Result::Transfer, success * (1 - down),
              legal(next, false) ? ep(next, when + cadence)
                                 : ep(next, when, 0, Side::Other, Phase::Toss));
  o.score.add(Result::Immediate, success * down,
              ep(x, when, 1, Side::Own, Phase::Scrim));
  o.score.add(Result::Failure, 1 - success,
              l.at(x, self.attack, count, clock - when, Phase::Live,
                   Side::Loose, 1 - down));
  menu.actions.push_back(o);
}
Score Search::foul(const TrackView &t, double contact, double benefit,
                   double height, double minor, double cost) {
  auto z = t.build[0];
  double spread =
      quadrature(placement_sd(a.ratings, Rating::Blocking, l.p),
                 t.projected.sd * z / (z + distance(t.run.pos, here)));
  double high = contact * probability(height - z * l.c.shoulder, spread);
  double low = contact * probability(z * l.c.hip - height, spread);
  // Low force below the hip is a minor. Major risk is a punch-like
  // impact instead of a sustained push, estimated from motor variability.
  double spread_force =
      l.law.hand_floor +
      l.law.hand_loss * (1 - skill(a.ratings, Rating::Blocking));
  double major =
      (contact - high - low) * probability(l.law.punch - l.law.step_time,
                                           spread_force * l.law.step_time);

  auto missing = l.baseline * l.c.major_s / (l.c.drive_s * l.c.surface_players);
  Score s;
  s.add(Result::Minor, low, minor);
  s.add(Result::Major, major, cost - missing);
  s.add(Result::Flagrant, high, cost - missing, -l.c.flagrant_award);
  s.add(Result::Progress, 1 - low - high - major, benefit);
  return s;
}
// A completed outlet inherits the same open run and race as keeping it.
double Search::run_value(Vec point, Racer man, double after) const {
  thread_local std::vector<Stopper> field;
  field.clear();
  for(auto &op:people)
    if(!op.own && op.active)
      field.push_back({op.run,op.reach,op.variance,after});
  man.pos=horizontal(point);
  return upside(breakaway(man,goal,clock-after,field),
                progress(point,man,after),after);
}

void Search::support(std::optional<double> leaving) {
  const size_t start = menu.actions.size();
  // Air decisions need track dispersion only. Defer the more expensive
  // route mixture until this athlete actually has a support menu.
  for (auto &d : people)
    d.projected = prediction.forecast(v, l, d.id, window);
  auto *mark = nearest(ball);
  auto base = ep(ball, cadence);
  auto *handler = nearest(ball, true);
  auto progress =
      add(ball,
          scale(forward, handler ? travel(handler->run, forward, window) : 0));
  const auto advanced = ep(progress, window);
  const auto v50 =
      l.c.catch_base + l.c.catch_slope * skill(a.ratings, Rating::Catching);
  auto *carrier_track = self.outlets && !leaving ? carrier() : nullptr;
  bool supporting = carrier_track && carrier_track==handler &&
                    handler->id!=v.clocks.receiver && v.others.contains(handler->id);
  auto run = [&](Vec x, double effort, bool planned, int n) {
    Option o{};
    o.family = Family::Run;
    o.target = x;
    o.effort = effort;
    o.variant = n;
    o.planned = planned;
    o.heading = bearing(sub(x, here));
    if (supporting && n!=-3) {
      // A release after the carrier's next decision. Solve the low arc
      // in world coordinates, including the carrier's inherited motion.
      auto from=add(handler->run.pos,scale(handler->run.velocity,cadence));
      from[2]=l.c.shoulder*handler->build[0];
      Vec to=x;
      to[2]=a.body.parts[size_t(Part::LArm)].from[2];
      const auto &arm=v.others.at(handler->id).traits[size_t(prism::Ability::Arm)];
      double keep=this->progress(progress,handler->run,window);
      double best=keep;
      auto delta=sub(to,from);
      auto velocity=horizontal(handler->run.velocity);
      double speed=arm.mean+dot(axis(delta),velocity);
      if(legal(x,false) && speed>0 && norm(delta)>0) {
        double dt=std::max(norm(delta)/speed,arrival(own,x)-cadence);
        // Probe the quickest pace and a softer ball meeting the run.
        for(double t : {dt,std::max(dt,window-cadence)}) {
          if (!(t>0 && t<clock-cadence)) continue;
          Vec u=scale(delta,1/t);
          u[2]+=l.flight.gravity*t/2;
          for(int i=0;i<3;++i) {
            auto end=l.table.advance({from,u},t);
            u=add(u,scale(sub(to,end.p),1/t));
          }
          auto end=l.table.advance({from,u},t);
          double time=cadence+t;
          auto width=a.body.standing_reach-to[2];
          double clear=probability(width-norm(sub(to,end.p)),handler->variance)*
              probability(arm.mean-norm(sub(u,velocity)),arm.sd);
          for(auto &op:people) if(!op.own && op.active){
            auto d=sub(x,op.run.pos);
            clear*=probability(norm(d)-op.reach-travel(op.run,d,time),op.projected.sd);
          }
          Racer next=own;
          next.velocity=scale(axis(sub(x,here)),distance(x,here)/time);
          auto secure=clear/(1+exponential((norm(sub(end.v,next.velocity))-v50)/(l.c.catch_width*v50)));
          auto pass=secure*run_value(x,next,time)+(1-secure)*ep(x,time,0,Side::Loose);
          best=std::max(best,pass);
        }
      }
      o.score.add(Result::Progress,1,best);
      menu.actions.push_back(o);
      return;
    }
    auto *d = nearest(x);
    double free = d ? probability(distance(x, d->projected.pos) - d->reach,
                                  d->projected.sd)
                    : 1;
    double time = distance(x, ball) / l.c.mean_throw_max;
    double speed = distance(x, ball) / std::max(window, time);
    double available =
        free * (1 / (1 + exponential((speed - v50) / (l.c.catch_width * v50))));
    double open = mark ? fraction((distance(mark->run.pos, x) -
                                   distance(mark->run.pos, here)) /
                                  (l.pitch.width))
                       : 0;
    if (planned)
      time = std::max(0., time - cadence);
    o.score.add(Result::Catch, available,
                legal(x, false) ? ep(x, time + window)
                                : ep(x, window, 0, Side::Other, Phase::Toss));
    o.score.add(Result::Progress, 1 - available,
                base + open * (advanced - base));
    menu.actions.push_back(o);
  };
  auto speed = norm(own.velocity);
  run(add(here, scale(axis(own.velocity),
                      limits.brake ? square(speed) / (2 * limits.brake) : 0)),
      0, false, -1);
  for (int i = 0; i < int(l.c.fan_count); ++i) {
    auto u = direction(i * 2 * std::numbers::pi / l.c.fan_count, 0);
    run(add(here, scale(u, travel(own, u, window))), 1, false, i);
  }
  if(supporting) {
    // Offer a wing and a return lane on either side. Only credit the
    // part of the run this player can actually cover during the horizon.
    Vec across{-forward[1],forward[0],0};
    for(int side:{-1,1}) for(int depth:{-1,1}){
      auto dir=axis(add(scale(across,side),scale(forward,depth)));
      auto aim=add(progress,scale(dir,travel(own,dir,window)));
      auto d=sub(aim,here);
      run(add(here,scale(axis(d),std::min(norm(d),travel(own,d,window)))),
          1,false,int(l.c.fan_count)+(side+1)+(depth+1)/2);
    }
  }
  if (auto j = v.own.play.jobs.find(a.id); j != v.own.play.jobs.end()) {
    auto k = j->second.route.upper_bound(v.clocks.now);
    if (k != j->second.route.end()) {
      run(k->second, 1, true, -2);
      if (!leaving && !j->second.windows.empty() &&
          v.clocks.now <=
              j->second.windows.back().closes + timing_self.cadence) {
        menu.actions.back().route_seconds = secs(k->first - v.clocks.now);
        menu.actions.back().play = a.id;
      }
    }
  }
  auto call = incoming(v, a.id);
  if (call) {
    run(call->point, 1, true, -int(PassAim::Count));
    auto &o = menu.actions.back();
    o.flight = secs(call->meet - v.clocks.now);
    o.partner = call->sender;
    o.meaning = Meaning::Pass;
  }
  // Run, handoff support, release and a block do not set hands. If
  // the warning is for me their common continuation on a missed pass
  // is a loose ball, even when the blocker would win his own contest.
  auto loose =
      call ? ep(call->point, secs(call->meet - v.clocks.now), 0, Side::Loose)
           : 0;
  if (handler) {
    run(handler->projected.pos, 1, false, -3);
    auto &o = menu.actions.back();
    o.partner = handler->id;
    o.meaning = Meaning::Handoff;
  }
  if (self.engaged) {
    Option o{};
    o.family = Family::Release;
    o.target = progress;
    o.effort = 1;
    o.heading = bearing(sub(progress, here));
    o.score.add(Result::Progress, 1, advanced);
    menu.actions.push_back(o);
  }
  // With the ball already airborne, a support run cannot earn a
  // second pass from the player who just released it. Leaving this ball
  // has the same continuation on a heard and an unannounced flight.
  if (leaving) loose = *leaving;
  if (call || leaving)
    for (size_t i = start; i < menu.actions.size(); ++i) {
      auto &path = menu.actions[i];
      path.score = {};
      path.score.add(Result::Drop, 1, loose);
      // Value an outlet after the first catch. A second pass is possible
      // only after control, and running into his hands spoils the play.
      if (receiving_mate && path.family == Family::Run) {
        auto gap = horizontal(sub(path.target,here));
        Vec at = add(here,scale(axis(gap),std::min(norm(gap),travel(own,gap,receive_after))));
        const auto space = norm(horizontal(sub(at,receive_place)));
        const auto reach = receiving_mate->reach + a.body.arm_span / 2;
        const auto clear = probability(space - reach, receiving_mate->variance);
        const auto after = receive_after + space / l.c.mean_throw_max;
        const auto open = nearest(at);
        const double free = open ? probability(distance(at, open->projected.pos) -
                              open->reach, open->projected.sd) : 1;
        const double next = this->progress(receive_place,receiving_mate->run,receive_after);
        const double outlet = free * std::max(0., ep(at, after) - next);
        const double spill = ep(receive_place, receive_after, 0, Side::Loose);
        path.score.value += receive_chance * (clear*outlet + (1-clear)*(spill-next));
      }
    }
  if (self.snap_hold)
    return;
  const auto gain = advanced - ep(ball, window, 1, Side::Own, Phase::Scrim);
  const auto minor = ep(ball, cadence, 1, Side::Own, Phase::Scrim);
  const auto cost = ep(ball, cadence, 0, Side::Other, Phase::Scrim);
  const auto job = v.own.play.jobs.find(self.id);
  const auto strength = skill(a.ratings, Rating::Strength);
  const auto efficiency = l.law.efficiency(a, Rating::Blocking);
  for (auto &t : people)
    if (!t.own && t.active && !t.keeper) {
      auto &race = pool.times.at(&t - people.data());
      if (l.exact || race.t < 0 || race.r != own || race.aim != t.projected.pos)
        race = {own, t.projected.pos, arrival(own, t.projected.pos)};
      else
        ++pool.stats->races;
      auto dt = race.t;

      double timely = probability(
          window - dt,
          t.projected.sd /
              std::max(limits.top, std::numeric_limits<double>::epsilon()));
      double threatened = probability(
          t.reach + travel(t.run, sub(progress, t.run.pos), window) -
              distance(t.run.pos, progress),
          t.projected.sd);
      double hand_bearing = bearing(sub(t.projected.pos, here));
      for (Act action : {Act::Block, Act::Rip, Act::Swim, Act::Refit}) {
        bool shed = action == Act::Rip || action == Act::Swim;
        double applied =
            std::min((shed ? l.law.shed : l.law.push) * strength * efficiency,
                     l.law.g * l.law.run) *
            a.body.mass;
        double win = probability(applied - l.law.shed * t.grip * t.build[2],
                                 l.law.shed * t.grip_sd * t.build[2]);
        Option o{};
        o.partner = t.id;
        o.hand = action;
        o.family = Family::Block;
        o.target = t.projected.pos;
        o.effort = 1;
        o.heading = hand_bearing;
        if (job != v.own.play.jobs.end())
          o.planned = job->second.responsibility == t.id;
        o.target[2] =
            t.build[0] * (action == Act::Swim  ? l.c.shoulder
                          : action == Act::Rip ? l.c.hip
                                               : (l.c.shoulder + l.c.hip) / 2);
        // A coordinated gap has less timing dispersion. Uncalled blocks
        // compete on their own forecast, including the carrier's timing error.
        double continuity = handler && !o.planned
                                ? probability(t.reach, handler->projected.sd)
                                : 1;
        double benefit = base + gain * win * timely * threatened * continuity;
        if (receiving_mate) {
          // Only a timely block that shields the impending receiver
          // has a continuation benefit during the flight.
          auto gap = horizontal(sub(receive_place, t.run.pos));
          const double threat = probability(t.reach + travel(t.run,gap,receive_after) -
                                             norm(gap),t.projected.sd);
          benefit = loose + receive_chance * threat * win * gain *
              probability(receive_after - dt,t.projected.sd / std::max(limits.top,std::numeric_limits<double>::epsilon()));
        } else if (call || leaving) benefit = loose;
        o.score = foul(t, timely, benefit, o.target[2], minor, cost);
        menu.actions.push_back(o);
      }
    }
}
void Search::signals() {
  auto cost = l.c.say_ms * ms / double(second);
  auto best = std::max_element(
      menu.actions.begin(), menu.actions.end(),
      [](auto &x, auto &y) { return x.score.value < y.score.value; });

  double gain = 0, leak = 0;
  for (auto &t : people)
    if (t.active) {
      double chance = l.c.audible(distance(t.run.pos, here));
      double w = chance * fraction(t.projected.sd / (t.reach + t.projected.sd));
      if (t.own)
        gain = std::max(gain, w);
      else
        leak = std::max(leak, w * skill(a.ratings, Rating::Instinct));
    }
  auto offer = [&](Meaning m, Id id, Vec x, double benefit) {
    Option o{};
    o.family = Family::Signal;
    o.meaning = m;
    o.play = id;
    o.target = x;
    o.score.add(Result::Progress, 1,
                (gain - leak) * std::abs(benefit) -
                    l.baseline * cost / l.c.drive_s);
    menu.signals.push_back(o);
  };
  if (best != menu.actions.end()) {
    if (!self.control)
      offer(Meaning::Request, best->partner, best->target,
            best->score.value - ep(ball));
    for (auto &o : menu.actions)
      if (o.family == Family::Exchange || o.meaning == Meaning::Handoff)
        offer(Meaning::Handoff, o.partner, o.target, o.score.value - ep(ball));
  }
  if (v.clocks.receiver == a.id && v.clocks.phase == prism::Phase::Scrimmage) {
    for (auto &[id, play] : v.own.alternatives) {
      double gain = 0;
      for (auto &[key, job] : play.jobs)
        if (!job.route.empty())
          gain = std::max(gain, ep(job.route.begin()->second) - ep(ball));
      offer(Meaning::SwitchPlay, id, ball, gain);
    }
    for (auto &t : people)
      if (t.own && t.active)
        offer(Meaning::ChangeJob, t.id, t.projected.pos,
              ep(t.projected.pos) - ep(ball));
    if (v.clocks.radio) {
      // Hurry spends any remaining radio opportunity to preserve game time.
      double saved = std::min(l.c.cutoff_s, secs(v.clocks.snap));
      double lost =
          v.own.play.name.empty() ? l.c.play_ms * ms / double(second) : 0;
      double pressure = v.public_state.score[v.team == "A" ? 0 : 1] <
                                v.public_state.score[v.team == "A" ? 1 : 0]
                            ? 1
                            : -1;
      offer(Meaning::Total, "hurry", ball, 0);
      auto &h = menu.signals.back();
      h.score.value =
          l.baseline * (pressure * saved - lost - cost) / l.c.drive_s;
    }
  }
}
Policy::Policy(const League &l, Facts f, int64_t seed, const Ratings &r)
    : work(std::make_shared<Workspace>(l)),
      quality(Cycle(seed).stream("decision.quality", f.id)),
      chain_rng(Cycle(seed).stream("decision.chain", f.id)), league(l),
      identity(f), rng(seed) {
  auto n = size_t(l.c.surface_players) * 2 * 2;
  scene.tracks.data.reserve(n);
  noise.slots.resize(
      std::bit_ceil(n * size_t(l.c.fan_count * l.c.fan_count) * 2));
  failures.reserve(3 * n);
  predictor.beliefs.data.reserve(n);
  clock.delivered.data.reserve(n);
  clock.next =
      ms *
      rng.stream("decision.phase", f.id).choice(timing(r, l.p).cadence / ms);
}
bool Policy::switches(double current, double other, double cost, const Rules &p,
                      double rating) {
  return other > current + cost + p["switch_ep"] +
                     p["switch_sigma"] * p["quality_ep"] * (1 - rating);
}
void Policy::remember(Rejection why) {
  for (auto &f : failures)
    if (f.receiver == why.receiver && f.arc == why.arc) {
      f = why;
      return;
    }
  failures.push_back(why);
}
// A private look at an authored picture. Blank space needs a look too:
// the absence of an opponent outside the viewed sector is not a clearance.
void Policy::progress(const AthleteView &v, const Facts &f, Menu &m, Tick dt) {
  const auto &play = v.own.play;
  if (play.reads.empty() || f.id != play.receiver || !f.control)
    return;
  auto now = v.clocks.now;
  if (read_epoch != v.clocks.snapped) {
    read_epoch = v.clocks.snapped;
    read_index = 0;
    inspected = -1;
  }
  auto &r = m.read;
  while (read_index < play.reads.size()) {
    auto &read = play.reads[read_index];
    auto job = play.jobs.find(read.receiver);
    if (job == play.jobs.end() || read.window >= job->second.windows.size() ||
        job->second.windows[read.window].closes <= now) {
      ++read_index;
      inspected = -1;
      continue;
    }
    auto &w = job->second.windows[read.window];
    r.index = read_index;
    r.receiver = read.receiver;
    if (inspected < 0)
      inspected = now;
    auto t = secs(std::max(Tick{}, w.opens - now));
    auto track =
        std::find_if(v.memory.tracks.begin(), v.memory.tracks.end(),
                     [&](auto &p) { return p.first == read.receiver; });
    if (track != v.memory.tracks.end()) {
      auto &k = v.others.at(read.receiver);
      auto runner = racer(track->second, k);
      auto d = horizontal(sub(w.place, runner.pos));
      auto q = predictor.forecast(v, league, read.receiver, t);
      double late = secs(w.closes - now);
      double slack = travel(runner, d, late) +
                     (k.build[1] - k.build[0] * league.c.shoulder) - norm(d);
      r.on_time = probability(slack, q.sd);
    }
    r.clear = 1;
    for (auto &p : work->people)
      if (!p.own && p.active) {
        auto pos = add(p.run.pos, scale(p.run.velocity, t));
        r.clear *= probability(distance(pos, read.clear) - read.radius,
                               p.projected.sd);
      }
    auto head = horizontal(sub(read.clear, v.self.body.position));
    double cone =
        deg * (league.p["cone_base"] +
               league.p["cone_vision"] * skill(v.self.ratings, Rating::Vision));
    auto sight_delay = [&](Vec delta) {
      auto off = std::abs(rad(bearing(delta) - v.self.body.gaze.angle));
      auto &k = work->resolve(v.self.ratings, league.p);
      auto hips = std::abs(rad(bearing(delta) - v.self.body.torso.angle));
      auto scan = std::max(std::max(0., off - cone) / k.gaze,
                           std::max(0., hips - k.gaze_range) / k.torso);
      return scan + secs(league.c.clocks(v.self.ratings).sense);
    };
    bool viewed =
        std::abs(rad(bearing(head) - v.self.body.gaze.angle)) <= cone &&
        secs(now - inspected) >= sight_delay(head);
    if (!viewed)
      r.clear *= 1. / 2;
    // A check-down is still available now. Value keeping the ball to
    // inspect the next outlet against the immediate throw and the cost
    // of another decision under pressure. No ordinal change to pass EP.
    std::optional<size_t> wait;
    double floor = -std::numeric_limits<double>::infinity();
    double standing = floor, current = floor, later = floor;
    const Option *attempt = nullptr;
    Vec next_look = head;
    for (size_t i = 0; i < m.actions.size(); ++i) {
      auto &o = m.actions[i];
      if (o.family == Family::Hold || o.family == Family::Protect ||
          o.family == Family::Reset) {
        if (!wait || o.perceived > standing) {
          wait = i;
          standing = o.perceived;
        }
      }
      if (o.family != Family::Pass)
        continue;
      if (o.partner == read.receiver) {
        if (o.perceived > current) {
          current = o.perceived;
          attempt = &o;
        }
      } else if (std::any_of(
                     play.reads.begin() + read_index + 1, play.reads.end(),
                     [&](const auto &x) { return x.receiver == o.partner; }))
        if (o.perceived > later) {
          later = o.perceived;
          next_look = horizontal(sub(o.target, v.self.body.position));
        }
    }
    r.now = current == floor ? 0 : current;
    r.next = later == floor ? 0 : later;
    bool advance = viewed && (current == floor || later > current ||
                              r.clear * r.on_time < 1 - r.clear * r.on_time);
    if (wait) {
      auto &st = m.actions[*wait];
      double safe = st.score.mass[size_t(Result::Progress)];
      // Price *information*, not priority. Split the forecast into good
      // and bad pictures without changing its unconditional EP. A second
      // look lets us keep possession instead of releasing into the bad
      // picture. Waiting costs clock and risks losing the ball.
      double after = advance ? std::max(standing, later) : standing;
      if (!advance && attempt && now + dt < w.opens && !viewed) {
        double bad = std::min(1 - r.clear * r.on_time,
                              attempt->score.mass[size_t(Result::Drop)]);
        if (bad > 0 && bad < 1) {
          double miss = attempt->score.loose_ep /
                        attempt->score.mass[size_t(Result::Drop)];
          double good = (current - bad * miss) / (1 - bad);
          after = (1 - bad) * std::max(standing, good) +
                  bad * std::max(standing, miss);
        } else
          after = std::max(standing, current);
      }
      double look = std::max(secs(dt), sight_delay(advance ? next_look : head));
      // A longer look exposes the passer to the rush for that long.
      safe = std::pow(fraction(safe), look / secs(dt));
      for (auto &p : work->people)
        if (!p.own && p.active) {
          auto gap = horizontal(sub(v.self.body.position, p.run.pos));
          double spare = norm(gap) - p.reach - travel(p.run, gap, look);
          safe = std::min(safe, probability(spare, p.projected.sd));
        }
      auto cost = league.baseline * look / league.c.drive_s;
      r.wait = standing + safe * (after - standing) - cost;
      if (secs(v.clocks.drive) > look &&
          r.wait > m.actions[m.selected].perceived) {
        m.selected = *wait;
        st.perceived = r.wait;
      }
    }
    if (advance) {
      r.passed = true;
      ++read_index;
      inspected = -1;
    }
    return;
  }
  r.exit = true;
  // A named exit is a continuation when no read is good. The ordinary
  // open menu decides between it and any more valuable live opportunity.
  if (play.exit != prism::Exit::Open) {
    Family exit =
        play.exit == prism::Exit::Run ? Family::Carry : Family::Protect;
    for (size_t i = 0; i < m.actions.size(); ++i)
      if (m.actions[i].family == exit &&
          m.actions[i].perceived >= m.actions[m.selected].perceived)
        m.selected = i;
  }
}
void Policy::rank(const AthleteView &v, const Facts &f, Menu &m,
                  const Limits &limits, Tick dt, const Id *holder) {
  auto &p = league.p;
  auto &b = v.self.body;

  Rating parent = f.role == "Keeper"           ? Rating::Goalkeeping
                  : v.team == v.clocks.offence ? Rating::Playmaking
                                               : Rating::Defending;
  if (!m.actions.empty() && f.role != "Keeper") {
    if (m.actions.front().family == Family::Meet)
      parent = Rating::InAirPursuit;
    if (m.actions.front().family == Family::Loose)
      parent = Rating::LiveBallPursuit;
  }
  // Per-option identity without formatting or heap storage. The partner
  // part is a stable index, including after a track has been forgotten.
  auto error = [&](uint64_t key, Rating owner) {
    return noise.perturb(league, noise.sample(key), v.clocks.now, dt,
                         v.self.ratings.value[size_t(owner)].value_or(1),
                         quality);
  };
  auto symbol = [&](const Id &id) {
    auto &ids = work->symbols;
    auto it = std::find(ids.begin(), ids.end(), id);
    if (it == ids.end()) {
      ids.push_back(id);
      return uint64_t(ids.size());
    }
    return uint64_t(it - ids.begin() + 1);
  };
  // One innovation per tactical target. A player keeps his identity as
  // he moves. A free run/drive uses its fan direction or route slot.
  // Motor variants of the same option do not buy extra draws.
  enum KeySpace { Tactical, Specialist, Communication, Attention, KeyCount };
  auto keyOf = [&](const Option &o, Family family) {
    uint64_t target = o.partner.empty() ? 0 : 2 * symbol(o.partner);
    // A runner who is through has one tactical target, the mouth. Paths
    // to it, with a man near or not, are motor variants of that plan. With
    // separate errors "score now" loses to "score in a moment" for ever.
    if (o.mouth_run && o.move == Move::None &&
        (family == Family::Carry || family == Family::Duel))
      return KeyCount * (1 + size_t(Family::Carry));
    if (o.partner.empty() && (family == Family::Run || family == Family::Carry))
      target =
          1 + 2 * uint64_t(uint32_t(family == Family::Carry && o.variant >= 0
                                        ? o.variant / 2
                                        : o.variant));
    return KeyCount * (1 + target * size_t(Family::Count) + size_t(family));
  };
  std::optional<Option> leaving;
  Families<std::optional<size_t>> lead{};
  std::optional<size_t> current;
  for (size_t i = 0; i < m.actions.size(); i++) {
    auto &o = m.actions[i];
    size_t n = size_t(o.family);
    o.owner = o.family == Family::Shot   ? Rating::Finishing
              : o.family == Family::Pass ? Rating::Passing
              : o.family == Family::Duel &&
                      !(o.mouth_run && o.move == Move::None)
                  ? Rating::Evasion
                  : parent;
    if (o.contest == Action::Leave && o.family != Family::Stay &&
        f.role == "field" &&
        (parent == Rating::InAirPursuit || parent == Rating::LiveBallPursuit))
      o.owner =
          v.team == v.clocks.offence ? Rating::Playmaking : Rating::Defending;
    if (o.family == Family::Zone)
      o.owner = Rating::ZoneCoverage;
    if (o.family == Family::Finish)
      o.owner = Rating::Takedown;
    if (f.role == "Keeper")
      o.owner = Rating::Goalkeeping;
    // The sub-agent compares its own families. Evasion distinguishes
    // running through, bracing, going down and each skill against this
    // opponent. Left/right variants of the same move still share a draw.
    auto key = keyOf(o, o.family);
    if (o.owner != parent) {
      auto kind = o.family != Family::Duel ? 0ull
                  : o.move != Move::None   ? 2 + size_t(o.move)
                  : o.controlled           ? 2ull
                  : o.variant > 0          ? 1ull
                                           : 0ull;
      key = Specialist + key * (3 + size_t(Move::Truck)) + KeyCount * kind;
    }
    o.perceived = o.score.value + tendencies.delta[n] + error(key, o.owner) +
                  o.score.mass[size_t(Result::Catch)] * o.then.error;
    if (plan && keyOf(*plan, plan->family) == keyOf(o, o.family) &&
        (!current || o.perceived > m.actions[*current].perceived))
      current = i;
    auto &top = lead[n];
    if (!top || o.perceived > m.actions[*top].perceived)
      top = i;
  }
  m.finish = lead[size_t(Family::Finish)];
  // Compare the sub-agent's nominee at the parent level. Never add
  // the two innovations. Preserve the specialist ranking for inspection.
  auto compare = [&](const Option &o) {
    if (o.owner == parent)
      return o.perceived;
    auto family = o.family == Family::Finish ? Family::Commit : o.family;
    return o.score.value + tendencies.delta[size_t(family)] +
           error(keyOf(o, family), parent) +
           o.score.mass[size_t(Result::Catch)] * o.then.error;
  };
  double best = -std::numeric_limits<double>::infinity();
  for (auto i : lead)
    if (i) {
      auto &o = m.actions[*i];
      if (current && *i != *current) {
        auto &prev = m.actions[*current];
        double turn = norm(horizontal(b.velocity));
        double yaw = std::abs(rad(o.heading - b.travel.angle));

        double lost =
            limits.side ? turn * std::abs(sine(yaw)) / limits.side : 0;
        if (prev.planned)
          lost += secs(dt) * fraction(distance(prev.target, o.target) /
                                      league.pitch.width);
        o.change = league.baseline * lost / league.c.drive_s;
        if (prev.family == Family::Mark && o.partner != prev.partner)
          o.change += prev.uncovered;
      }
      auto net = compare(o) - o.change;
      if (net > best) {
        best = net;
        m.selected = *i;
      }
    }
  // A retained dive gets no switching premium against a cheaper,
  // no-later meeting winning at least as often on the same ball.
  if (current && m.actions[*current].dive) {
    auto &o = m.actions[*current];
    for (auto &alt : m.actions)
      if (!alt.dive && !alt.jump && alt.contest == o.contest &&
          alt.family == o.family && alt.flight <= o.flight &&
          alt.score.mass[size_t(Result::Miss)] <=
              o.score.mass[size_t(Result::Miss)] &&
          alt.score.value >= o.score.value &&
          alt.recovery_cost < o.recovery_cost) {
        current.reset();
        break;
      }
  }
  if (current &&
      !switches(compare(m.actions[*current]), compare(m.actions[m.selected]),
                m.actions[m.selected].change, p, skill(v.self.ratings, parent)))
    m.selected = *current;
  if (!m.actions.empty()) {
    if (m.actions[m.selected].reception) {
      std::optional<size_t> keep;
      for(size_t i=0;i<m.actions.size();++i)
        if (m.actions[i].retained &&
            (!keep || m.actions[i].perceived>m.actions[*keep].perceived))
          keep=i;
      if (keep) m.selected=*keep;
    }
    progress(v, f, m, dt);
    // Like a called route, hold an assignment until delivered evidence
    // releases it. A live catch or a free ball returns to open play.
    if (!f.control && !f.engaged && v.team != v.clocks.offence &&
        v.own.play.jobs.contains(f.id) && (holder || !v.memory.ball)) {
      const auto &job = v.own.play.jobs.at(f.id).responsibility;
      const auto cue = v.memory.cues.find(v.clocks.receiver);
      bool flight = cue != v.memory.cues.end() &&
                    (cue->second == prism::Cue::ThrowRelease ||
                     cue->second == prism::Cue::Drop);
      if (!flight && (!holder || *holder == v.clocks.receiver)) {
        Id mark = job;
        if (job == "deep") {
          // Only break to a man who has cleared the other defenders.
          double last = 0;
          bool seen = false;
          auto depth = [&](Vec x) {
            return f.attack < 0 ? x[0] : league.pitch.length - x[0];
          };
          for (auto &d : work->people)
            if (d.active && d.own) {
              seen = true;
              last = std::max(last, depth(d.run.pos));
            }
          if (seen)
            for (auto &d : work->people)
              if (d.active && !d.own && depth(d.run.pos) > last) {
                last = depth(d.run.pos);
                mark = d.id;
              }
        }
        std::optional<size_t> assigned;
        for (size_t i = 0; i < m.actions.size(); ++i) {
          auto &o = m.actions[i];
          bool rush = job == "rush" || (holder && mark == *holder);
          bool match =
              rush ? (o.family == Family::Chase || o.family == Family::Commit ||
                      o.family == Family::Finish)
              : mark == "deep" ? o.family == Family::Zone && o.play == "deep"
                               : o.family == Family::Mark && o.partner == mark;
          if (match &&
              (!assigned || compare(o) > compare(m.actions[*assigned])))
            assigned = i;
        }
        if (assigned)
          m.selected = *assigned;
      }
    }
    // A timetable commits a runner to threatening his place even if
    // another receiver is earlier in the progression. An observed
    // obstruction, a new pass word or a tracked flight releases him.
    if (!f.control && !f.engaged && !v.own.play.jobs.empty() &&
        v.team == v.clocks.offence && v.own.play.jobs.contains(f.id) &&
        !v.own.play.jobs.at(f.id).windows.empty() && !incoming(v, f.id)) {
      for (size_t i = 0; i < m.actions.size(); ++i) {
        auto &o = m.actions[i];
        if (o.route_seconds <= 0)
          continue;
        bool blocked = false;
        Vec line = horizontal(sub(o.target, b.position));
        Vec velocity = scale(line, 1 / o.route_seconds);
        for (auto &d : work->people)
          if (d.active && !d.own) {
            auto gap = horizontal(sub(d.run.pos, b.position));
            auto dv = horizontal(sub(velocity, d.run.velocity));
            double at =
                dot(dv, dv) > 0
                    ? std::clamp(
                          dot(gap, dv) / dot(dv, dv), 0.,
                          std::min(o.route_seconds,
                                   secs(dt) +
                                       secs(league.c.clocks(v.self.ratings)
                                                .reaction)))
                    : 0.;
            if (norm(sub(gap, scale(dv, at))) < d.reach + b.arm_span / 2)
              blocked = true;
          }
        if (!blocked)
          m.selected = i;
      }
    }
    m.choice = m.actions[m.selected];
    if (plan && plan->family == Family::Mark &&
        m.choice.family == Family::Mark && plan->partner != m.choice.partner)
      leaving = plan;
    if (plan && !current && !plan->partner.empty())
      remember({plan->partner, plan->arc, "prior plan no longer available",
                v.clocks.now});
    if (m.choice.move != Move::None || f.engaged)
      interrupt();
    plan = m.choice;
  }
  // The prospective teammate is the recipient of the selected pass,
  // not the partner of the raw EP leader (often "goal"). Price the call
  // with the existing hearing and information costs before comparing it.
  if (m.choice.family == Family::Pass && !f.silent) {
    auto &pass = m.choice;
    auto d = Throwing{p}.launch(
        {.id = f.id, .ratings = v.self.ratings, .body = b}, pass.request);
    Option call{};
    call.family = Family::Signal;
    call.meaning = Meaning::Pass;
    call.play = pass.partner;
    // Call the place and time he means it to be taken. A bounce pass is
    // often meant for the drop, with the rebound as the second chance.
    const bool drop = pass.intercept_s > 0;
    call.target = drop ? pass.intercept : pass.target;
    call.flight =
        pass.delay + (drop ? pass.intercept_s : pass.flight) + secs(d.load + d.action + d.plant + d.brake);
    double listen = 0, leak = 0;
    for (auto &t : work->people) {
      double chance = league.c.audible(distance(b.position, t.run.pos));
      double gain =
          chance * fraction(t.projected.sd / (t.reach + t.projected.sd));
      if (t.id == pass.partner)
        listen = gain;
      if (!t.own)
        leak = std::max(leak, gain * skill(v.self.ratings, Rating::Instinct));
    }
    call.score.add(
        Result::Progress, 1,
        (listen - leak) *
                std::abs(pass.score.value - league.at(b.position, f.attack,
                                                      v.public_state.tackles,
                                                      secs(v.clocks.drive))) -
            league.baseline * league.c.say_ms * ms / second / league.c.drive_s);
    m.signals.push_back(call);
  }
  double highest = 0;
  for (auto &o : m.signals) {
    o.owner = parent;
    o.perceived =
        o.score.value +
        error(Communication +
                  KeyCount * (symbol(o.play) * (size_t(Meaning::Total) + 1) +
                              size_t(o.meaning)),
              parent);
    if (o.perceived > highest) {
      highest = o.perceived;
      m.hurry = o.play == "hurry";
      if (m.hurry) {
        m.send.reset();
        continue;
      }
      m.send = Message{f.id,
                       std::to_string(int(o.meaning)),
                       o.meaning,
                       false,
                       o.play,
                       v.clocks.now + (o.meaning == Meaning::Pass
                                           ? std::llround(o.flight * second)
                                           : dt),
                       o.target,
                       o.partner};
    }
  }
  // A planned pass and its warning are one decision. It cannot lose
  // its own signal to an unrelated request (or to the silence option).
  if (m.choice.family == Family::Pass && !f.silent) {
    auto &call = m.signals.back();
    if (work->warned != call.play) {
      work->warned = call.play;
      work->speech_start = v.clocks.now + f.voice_wait;
    }
    m.send = Message{
        f.id,          std::to_string(int(Meaning::Pass)),
        Meaning::Pass, false,
        call.play,     v.clocks.now + std::llround(call.flight * second),
        call.target,   {}};
    m.hurry = false;
  }
  else work->warned.clear();
  if (m.send && m.send->meaning == Meaning::Cover)
    std::swap(m.send->key, m.send->responsibility);
  // A change of marks announces the vacated assignment. If already
  // speaking, use a hand signal. Receipt still depends on perception.
  if (leaving && !f.silent) {
    Id recipient;
    double nearest = std::numeric_limits<double>::infinity();
    for (auto &mate : work->people)
      if (mate.own && mate.active) {
        double gap = distance(mate.run.pos, leaving->target);
        if (gap < nearest) {
          nearest = gap;
          recipient = mate.id;
        }
      }
    m.send = Message{f.id,
                     std::to_string(int(Meaning::Switch)),
                     Meaning::Switch,
                     f.voice_wait > 0,
                     leaving->partner,
                     v.clocks.now + dt,
                     leaving->target,
                     recipient};
    m.hurry = false;
  }
  // One cone can refresh multiple dependencies, including the ball and nearby
  // threats.
  auto &points = work->points;
  points.clear();
  double growth =
      prism::growth(skill(v.self.ratings, Rating::Anticipation), 1, p);
  std::array<const Option *, size_t(Family::Count)> dependencies;
  size_t used = 0;
  for (auto i : lead)
    if (i)
      dependencies[used++] = &m.actions[*i];
  auto add_track = [&](const Id &id, const prism::Motion &t) {
    auto d = distance(t.position, b.position);
    double sd =
        std::sqrt(t.variance[0] + t.variance[1] +
                  square(growth * square(secs(v.clocks.now - t.captured))));
    double sensitivity = league.baseline / (1 + d / b.height);
    for (size_t j = 0; j < used; j++) {
      auto &o = *dependencies[j];
      double value = std::abs(o.score.value) + league.baseline;
      if (id == "ball" || o.partner == id)
        sensitivity += value;
      else
        sensitivity += value / (1 + distance(t.position, o.target) / b.height);
    }
    points.push_back({id, bearing(sub(t.position, b.position)),
                      sensitivity * sd / (sd + b.height)});
  };
  for (auto &[id, t] : v.memory.tracks)
    add_track(id, t);
  if (v.memory.ball && !f.control)
    add_track("ball", *v.memory.ball);

  // A runner needs the passer before he sees the launch. Include
  // the cost of missing the set window, even with an old ball track.
  if (!f.control && v.team == v.clocks.offence) {
    auto call = incoming(v, f.id);
    auto sender = call ? call->sender : v.clocks.receiver;
    auto track = std::find_if(v.memory.tracks.begin(), v.memory.tracks.end(),
                              [&](auto &pair) { return pair.first == sender; });
    bool source = track != v.memory.tracks.end();
    bool route = v.own.play.jobs.contains(f.id) &&
                 !v.own.play.jobs.at(f.id).route.empty();
    double opportunity = 0;
    for (auto &o : m.actions)
      if (o.family == Family::Run)
        opportunity =
            std::max(opportunity, o.score.mass[size_t(Result::Catch)]);
    bool expecting = call || route || opportunity > 0;
    if ((source || !v.public_state.restart.empty()) &&
        (!v.memory.ball || expecting)) {
      Vec origin = source ? track->second.position : v.public_state.spot;
      double worth = league.baseline;
      for (size_t j = 0; j < used; ++j)
        worth += std::abs(dependencies[j]->score.value);
      double value = worth * (call || route ? 1. : opportunity);
      if (!v.memory.ball)
        value = std::max(value, worth);
      // Refresh the approaching ball itself if its motion is known.
      if (v.memory.ball && (!call || v.memory.ball->captured > call->arrival) &&
          m.choice.contest != Action::Leave)
        points.back().worth += value;
      else if (source) {
        for (auto &point : points)
          if (point.key == sender)
            point.worth += value;
      } else if (!v.memory.ball)
        points.push_back({"ball", bearing(sub(origin, b.position)), value});
    }
  }
  double cone =
      deg * (p["cone_base"] +
             p["cone_vision"] * skill(v.self.ratings, Rating::Vision));
  best = -std::numeric_limits<double>::infinity();
  m.gaze_angle = b.gaze.angle;
  m.attack = f.attack;

  // Each gaze key occurs once. Evaluate adjacent independent polar
  // draws together. Keep the scalar path for repeated calls at one instant.
  constexpr size_t lanes = 2 * 2;
  auto now = v.clocks.now;
  double width =
      league.c.quality * (1 - v.self.ratings.value[size_t(parent)].value_or(1));
  Tick previous = -2;
  double rho = 0, innovation = 0;
  for (size_t i = 0; i < points.size();) {
    if (!f.control && !league.exact && i + lanes <= points.size()) {
      std::array<Noise::Error *, lanes> group;
      bool fresh = true;
      for (size_t j = 0; j < lanes; j++) {
        group[j] = &noise.sample(3 + 2 * 2 * symbol(points[i + j].key));
        fresh &= group[j]->at != now;
      }
      if (fresh) {
        auto samples = normals<lanes>(quality);
        for (size_t j = 0; j < lanes; j++) {
          auto &e = *group[j];
          if (previous != e.at) {
            previous = e.at;
            rho = e.at < 0 ? 0
                           : exponential(-double(now - e.at) /
                                         (league.c.persistence * second));
            innovation = std::sqrt(std::max(0., 1 - rho * rho));
          }
          e.z = rho * e.z + innovation * samples[j];
          e.at = now;
          points[i + j].value = e.z * width;
        }
        i += lanes;
        continue;
      }
    }
    auto &x = points[i++];
    x.value = error(3 + 2 * 2 * symbol(x.key), parent);
  }
  for (auto &x : points)
    x.value -= league.baseline * std::abs(rad(x.yaw - b.gaze.angle)) /
               (limits.gaze * league.c.drive_s);
  // Both directions use the same cone separation. Traverse upper triangle
  // so that every row still adds contributions in original track order.
  const auto fix = deg * p["fix_deg"], gain = p["k_fix"];
  for (size_t i = 0; i < points.size(); ++i) {
    auto &x = points[i];
    x.value += x.worth;
    for (size_t j = i + 1; j < points.size(); ++j) {
      auto &y = points[j];
      double delta = std::abs(y.yaw - x.yaw);
      if (delta > std::numbers::pi)
        delta = 2 * std::numbers::pi - delta;
      if (delta <= cone) {
        // Peripheral sight does not earn a fixation's precision.
        double d = 1 + league.c.edge * square(delta / cone);
        if (delta > fix)
          d /= gain;
        x.value += y.worth / d;
        y.value += x.worth / d;
      }
    }
    if (x.value > best) {
      best = x.value;
      m.gaze = x.key;
      m.gaze_angle = x.yaw;
    }
  }
  if (f.control && !m.read.receiver.empty()) {
    auto &read = v.own.play.reads[m.read.index];
    auto it = std::find_if(v.memory.tracks.begin(), v.memory.tracks.end(),
                           [&](auto &p) { return p.first == read.receiver; });
    auto point = read.clear;
    if (it != v.memory.tracks.end())
      point = scale(add(point, it->second.position), 1. / 2);
    m.gaze = read.receiver;
    m.gaze_angle = bearing(sub(point, b.position));
  } else if (m.choice.route_seconds > 0) {
    // The route servo schedules the glance from the plant, mark and
    // time left. Do not lock attention to the passer from the snap.
    m.gaze.clear();
    m.gaze_angle = m.choice.heading;
  }
}
Menu Policy::decide(const AthleteView &v, const Facts &f) {
  return build(v, f);
}
// A play is not an observation. Add a transient prior only during search,
// after learning, event detection and the flight filter have consumed the
// original view. Fresh measurements always replace it (including after cuts).
bool expected_people(const AthleteView &v, const Facts &f, const League &l,
                     prism::Tracks &out) {
  const auto &plan = v.own.play;
  if (plan.jobs.empty() || v.clocks.snapped < 0 || v.team != v.clocks.offence ||
      !std::any_of(
          plan.jobs.begin(), plan.jobs.end(),
          [](auto &j) { return !j.second.windows.empty(); }))
    return false;
  auto now = v.clocks.now;
  bool changed = false;
  auto add_prior = [&](const Id &id, const prism::Assignment *job) {
    auto who = v.others.find(id);
    if (id == f.id || who == v.others.end() || who->second.team != v.team)
      return;
    if (job && job->route.upper_bound(now) == job->route.end())
      return;
    const bool seen = v.memory.tracks.contains(id);
    auto since = seen ? v.memory.tracks.at(id).captured : v.clocks.snapped;
    auto lag = now - since;
    if (seen && lag <= l.c.clocks(v.self.ratings).sense * 2)
      return;
    if (!changed) {
      out = v.memory;
      changed = true;
    }
    auto &m = out.tracks[id];
    auto &k = who->second;
    double elapsed = secs(std::max<Tick>(0, lag));
    double sd = k.traits[size_t(prism::Speed)].sd;
    double anticipation = skill(v.self.ratings, Rating::Anticipation);
    double drift =
        (l.c.predict_min + l.c.predict_loss * (1 - anticipation)) * l.c.drive;
    if (!seen) {
      m.team = v.team;
      m.captured = -1;
      m.position = v.public_state.spot;
      m.velocity_variance.fill(square(sd));
    }
    double extra = square(sd * elapsed);
    if (job) {
      auto &path = job->route;
      auto next = path.upper_bound(now);
      Vec velocity{};
      if (next != path.begin()) {
        auto prev = std::prev(next);
        velocity = scale(sub(next->second, prev->second),
                         1 / secs(next->first - prev->first));
      } else if (std::next(next) != path.end()) {
        auto after = std::next(next);
        velocity = scale(sub(after->second, next->second),
                         1 / secs(after->first - next->first));
      }
      auto place = sub(next->second, scale(velocity, secs(next->first - now)));
      if (!seen) {
        m.position = place;
        m.velocity = velocity;
      } else {
        // Move the last observation toward the schedule only by as much
        // as the estimated acceleration permits. Keep the residual as risk.
        auto delta = horizontal(sub(place, m.position));
        double room =
            k.traits[size_t(prism::Start)].mean * elapsed * elapsed / 2;
        double fit = std::min(norm(delta), room);
        m.position = add(m.position, scale(axis(delta), fit));
        extra += square(norm(delta) - fit);
        auto dv = sub(velocity, m.velocity);
        m.velocity =
            add(m.velocity,
                scale(axis(dv),
                      std::min(norm(dv),
                               elapsed * k.traits[size_t(prism::Start)].mean)));
      }
      // Each unobserved change in direction introduces another timing
      // error (velocity change times one uncertain response interval).
      for (auto it = path.upper_bound(since); it != next; ++it) {
        if (it == path.begin())
          continue;
        auto a = std::prev(it), b = std::next(it);
        auto incoming =
            scale(sub(it->second, a->second), 1 / secs(it->first - a->first));
        auto outgoing =
            scale(sub(b->second, it->second), 1 / secs(b->first - it->first));
        if (dot(axis(incoming), axis(outgoing)) <
            1 - std::sqrt(std::numeric_limits<double>::epsilon()))
          extra += dot(sub(outgoing, incoming), sub(outgoing, incoming)) *
                   square(l.c.frame_age);
      }
    } else {
      // A passer outside sight can leave the pocket. The snap spot or
      // last delivered ball location anchors his initial expectation.
      if (!seen && v.memory.ball && v.memory.ball->captured <= v.clocks.snapped)
        m.position = horizontal(v.memory.ball->position);
      extra += square(drift * elapsed * elapsed / 2);
    }
    m.updated = now;
    for (int j : {0, 1})
      m.variance[j] += extra;
  };
  for (auto &[id, job] : plan.jobs)
    if (!job.windows.empty())
      add_prior(id, &job);
  if (!plan.receiver.empty())
    add_prior(plan.receiver, nullptr);
  return changed;
}
const Menu &Policy::build(const AthleteView &raw, const Facts &f) {
  predictor.flight.observe(raw, league, f.id);
  if (f.id != identity.id)
    throw std::invalid_argument("decision identity");
  ReferenceScope mode(league.exact);
  predictor.observe(raw, league);
  planned_view = expected_people(raw, f, league, scene);
  const auto &beliefs = last_tracks(raw);
  AthleteView v{raw.team, raw.self,  beliefs,          raw.others,
                raw.own,  raw.board, raw.public_state, raw.clocks};
  work->stats = &reuse;
  work->best = plan ? &*plan : nullptr;
  work->next = 0;
  Search s(league, v, f, predictor, *work);
  if (!f.windup_locked) {
    if (!f.control && incoming(v, f.id) &&
             (!s.free_ball() ||
              v.memory.ball->captured <= incoming(v, f.id)->arrival)) {
      s.support();
      // A heard plan can set hands but cannot grant a ball sighting.
      // Compare the timed catch with alternatives on the same horizon.
      auto it = std::find_if(
          s.menu.actions.begin(), s.menu.actions.end(), [](auto &o) {
            return o.family == Family::Run && o.meaning == Meaning::Pass;
          });
      if (it != s.menu.actions.end()) {
        Option meet = *it;
        meet.family = Family::Meet;
        meet.contest = Action::Catch;
        meet.hands = (v.self.body.left_pinned || v.self.body.right_pinned)
                         ? Hold::One
                         : Hold::Two;
        // The support run helper may clamp a route to a reachable
        // stride. A timed catch needs the actual signalled point.
        meet.target = incoming(v, f.id)->point;
        meet.heading = bearing(sub(meet.target, v.self.body.position));
        meet.effort = 1;
        meet.height = meet.target[2];
        meet.variant = 0;
        auto time = meet.flight;
        auto at = meet.target;
        auto missed = s.ep(at, time, 0, Side::Loose);
        // The announced destination and clock replace the unsignalled
        // stationary pass assumption for the intended receiver.
        auto &b = v.self.body;
        double room = b.standing_reach - b.height * league.c.shoulder;
        double remaining =
            distance(at, b.position) - travel(s.own, sub(at, b.position), time);
        double spread = quadrature(
            league.c.two_window,
            prism::growth(skill(v.self.ratings, Rating::Anticipation), time,
                          league.p));
        double ready = probability(room - remaining, spread);
        auto sender = std::find_if(
            v.memory.tracks.begin(), v.memory.tracks.end(),
            [&](auto &pair) { return pair.first == meet.partner; });
        auto source = sender != v.memory.tracks.end() ? sender->second.position
                                                      : v.public_state.spot;
        double speed = distance(source, at) /
                       (time + secs(v.clocks.now - incoming(v, f.id)->arrival));
        auto capacity = Handling{league.p}.capacity(
            s.a, meet.hands, time + secs(f.set_elapsed) >= league.c.set_s,
            false);
        auto catches = ready * Handling{league.p}.probability(speed, capacity);
        meet.score = {};
        meet.score.add(Result::Catch, catches, s.progress(at, s.own, time));
        meet.score.add(Result::Drop, 1 - catches, missed);
        s.menu.actions.insert(s.menu.actions.begin(), meet);
      }
    } else if (!f.control && s.free_ball()) {
      s.contest();
      // Leaving an air contest does not mean leaving the play. Price
      // continuing the field job relative to letting the same flight go.
      if (f.role == "field") {
        auto leave = s.menu.actions.back().score.value;
        auto start = s.menu.actions.size();
        if (v.team == v.clocks.offence) {
          s.support(leave);
        } else {
          s.defence();
          double base = s.against(s.ball, s.cadence);
          for (size_t i = start; i < s.menu.actions.size(); ++i)
            // Marking a future receiver cannot already prevent a pass
            // while neither side has secured the rolling ball.
            s.menu.actions[i].score.value += leave - (s.rolling ?
                std::max(base,s.menu.actions[i].score.value) : base);
        }
      }
    } else if (!f.control && f.role == "Keeper")
      s.keeper();
    else if (!f.control && v.clocks.offence != v.team)
      s.defence();
    else {
      if (f.control) {
        // Isolate a skill only when the fixture prescribes that exercise.
        // Release-now and delayed trajectories still compete in the menu.
        if (f.exercise != Exercise::Passing)
          s.ground();
        if (f.exercise != Exercise::Rushing)
          s.passes();
        if (f.exercise == Exercise::Passing)
          std::erase_if(s.menu.actions, [](auto &o) {return o.family != Family::Pass;});
        if (f.exercise == Exercise::Passing && s.menu.actions.empty())
          s.ground();
      } else
        s.support();
      s.signals();
    }
  }
  for (auto &r : s.menu.failures)
    remember(r);
  if (league.avoidance)
    s.price_paths();
  // Same meeting and hand intent, several feasible motor solutions.
  // Reduce only after all have been priced for contact, fall and foul.
  // Never grant an extra decision draw to another execution of one intent.
  if (s.free_ball() && !f.control) {
    auto &opts = s.menu.actions;
    size_t write = 0;
    for (size_t first = 0; first < opts.size();) {
      auto next = first + 1, best = first;
      if (opts[first].contest != Action::Leave) {
        while (next < opts.size() && opts[next].family == opts[first].family &&
               opts[next].variant == opts[first].variant &&
               opts[next].contest == opts[first].contest) {
          if (opts[next].collision_cost + opts[next].recovery_cost <
              opts[best].collision_cost + opts[best].recovery_cost)
            best = next;
          ++next;
        }
      }
      if (write != best)
        opts[write] = std::move(opts[best]);
      ++write;
      first = next;
    }
    opts.resize(write);
  }
  // One capture interval of scheduling margin. The clock starts with
  // the motor instruction, independently of future decision wakeups.
  auto assign_set = [&](Option &o) {
    if (o.contest == Action::Leave)
      return;
    // The chosen epoch may be a second chance AFTER the first
    // pass through reach. A catch can prepare from commitment.
    // The running cost starts as soon as the hands are ready.
    o.set_delay =
        o.contest == Action::Catch
            ? 0
            : std::max<Tick>(
                  0, std::llround((o.flight - league.c.set_s) * second) -
                         s.timing_self.sense);
  };
  for (auto &o : s.menu.actions)
    assign_set(o);
  chain(v, f, s.menu, s.timing_self.cadence);
  // Finish is the short-range realization of a carrier-directed plan.
  // Preserve off-ball options and the specialist's full technique menu.
  if (v.team != v.clocks.offence) {
    if (auto *t = s.carrier(); t && s.menu.actions.end() != std::find_if(
        s.menu.actions.begin(), s.menu.actions.end(),
        [](auto &o){return o.family==Family::Finish;})) {
      auto reach=s.a.body.standing_reach-s.a.body.height*league.c.shoulder;
      if(distance(s.here,t->run.pos)<=reach+step_length(s.a,league))
        std::erase_if(s.menu.actions,[&](auto &o){
          return o.partner==t->id && o.family!=Family::Finish;
        });
    }
  }
  const auto *carrier_belief =
      v.team != v.clocks.offence && !v.own.play.jobs.empty() ? s.carrier()
                                                             : nullptr;
  rank(v, f, s.menu, s.limits, s.timing_self.cadence,
       carrier_belief ? &carrier_belief->id : nullptr);
  if (f.control && !s.menu.actions.empty())
    s.spell();
  // The announced route or a receiver holding for the pass can prepare
  // the catch without abandoning the chosen lower-body command.
  auto &choice = s.menu.choice;
  if (!s.menu.actions.empty() && !f.control &&
      choice.contest == Action::Leave &&
      (choice.meaning == Meaning::Pass || choice.family == Family::Stay)) {
    if (auto word = incoming(v, f.id)) {
      choice.meaning = Meaning::Pass;
      choice.contest = Action::Catch;
      choice.hands = v.self.body.left_pinned || v.self.body.right_pinned
                         ? Hold::One
                         : Hold::Two;
      choice.flight = secs(word->meet - v.clocks.now);
      choice.target = word->point;
    }
  }
  return s.menu;
}
const Menu *Policy::tick(const AthleteView &v, const Facts &f) {
  predictor.flight.observe(v, league, f.id);
  ReferenceScope mode(league.exact);
  auto timing=league.c.clocks(v.self.ratings);
  auto snap=std::find_if(v.memory.tracks.begin(),v.memory.tracks.end(),[&](auto &x){return x.first==v.clocks.receiver;});
  if(v.team!=v.clocks.offence && (v.memory.ball || snap!=v.memory.tracks.end())) {
    auto &body=v.self.body;
    auto &ball=v.memory.ball ? *v.memory.ball : snap->second;
    auto delta=horizontal(sub(ball.position,body.position));
    auto vel=horizontal(sub(ball.velocity,body.velocity));
    double reach=body.standing_reach-body.height*league.c.shoulder;
    double remaining=secs(std::max<Tick>(0,clock.next-v.clocks.now)+timing.reaction);
    double closing=-dot(vel,axis(delta));
    // Edge trigger. Remaining inside the same contact episode does
    // not entitle the defender to issue a new command every millisecond.
    bool imminent=norm(delta)<=reach+std::max(0.,closing)*remaining;
    if (imminent && !clock.imminent) clock.next=v.clocks.now;
    if(imminent || norm(delta)>reach+std::max(0.,closing)*secs(timing.cadence+timing.reaction))
      clock.imminent=imminent;
  } else clock.imminent=false;
  if (!clock.due(v, f, timing)) {
    // There can be several fresh tracks between two decisions.
    for (auto &[id, t] : v.memory.tracks) {
      auto i = predictor.beliefs.find(id);
      if (i == predictor.beliefs.end() || t.captured > i->second.last) {
        predictor.observe(v, league);
        break;
      }
    }
    return {};
  }
  return &build(v, f);
}

void Motor::accept(const Menu &m, contact::Player &player, Tick now,
                   const League &l, Cycle &streams) {
  command.gaze = m.gaze_angle;
  if (m.actions.empty())
    return;
  // In place with the hands on the line of the ball, he finishes the
  // catch. A better idea now is worth less than the one in his hands.
  if (!m.contested_booking && action.contest == Action::Catch &&
      action.family == Family::Meet && sighted && palm_normal != Vec{} && meeting > now &&
      secs(meeting - now) <= l.p["early_s"] &&
      m.choice.contest == Action::Catch)
    return;
  bool continuing =
      action.contest != Action::Leave && m.choice.contest != Action::Leave;
  attention = m.gaze;
  const auto family = m.choice.family;
  const bool tracking = family == Family::Chase || family == Family::Contain ||
                        family == Family::Commit || family == Family::Finish;
  if (!tracking || reading != m.choice.partner) {
    reading.clear();
    last_body = -1;
    turn = last_velocity = {};
    tackle_step.reset();
  }
  // Hand placement noise is drawn for this stroke, never inherited from
  // a different job (for example a block before a pursuit).
  strike = {};
  auto &athlete = player.a;
  if (!continuing)
    incoming_path = palm_normal = {};
  if (action.partner != m.choice.partner)
    oncoming = {};
  if (m.choice.contest != Action::Leave && !continuing) {
    auto &random = streams.stream("motor.palms", athlete.id);
    for (auto &e : palms.error)
      e = execution_error(random,
                          placement_sd(athlete.ratings, Rating::Catching, l.p));
  }
  bool wrap = m.choice.family == Family::Finish;
  bool same = action.partner==m.choice.partner && action.family==m.choice.family;
  bool continuedStroke = same && action.hand==m.choice.hand &&
      (action.family==Family::Block || action.family==Family::Shed);
  auto previousStroke=player.intent.hand_at;
  if (wrap || m.choice.family == Family::Block ||
      m.choice.family == Family::Shed) {
    auto &random =
        streams.stream(wrap ? "motor.tackle" : "motor.block", athlete.id);
    strike = execution_error(
        random, placement_sd(athlete.ratings,
                             wrap ? Rating::Tackling : Rating::Blocking, l.p));
  }
  // A step taken from a chase needs the same aim as a chosen finish.
  else if (tracking) {
    auto &random = streams.stream("motor.tackle", athlete.id);
    strike = execution_error(
        random, placement_sd(athlete.ratings, Rating::Tackling, l.p));
  }
  auto start = now + m.choice.set_delay;
  hands_since = continuing ? std::min(hands_since, start) : start;
  launch = m.choice.dive || m.choice.jump || m.choice.lunge
               ? now + std::llround(m.choice.takeoff * second)
               : -1;
  // Reissuing the same catch cannot bypass the late-motor cutoff.
  bool fixed = continuing && meeting >= now &&
               !l.c.clocks(player.a.ratings).may_revise(now, meeting);
  action = m.choice;
  route_due = now + std::llround(action.route_seconds * second);
  attack = m.attack;
  if (action.pose == Pose::Loaded &&
      (action.family == Family::Reset || action.family == Family::Carry) &&
      athlete.body.pose != Pose::Empty) {
    // Extended can only deliver a touch pass directly. Retract to the
    // exposed carry before starting its authored loading transition.
    if (athlete.body.pose == Pose::Extended)
      athlete.body.pose = Pose::Exposed;
    if (load_due < 0)
      load_due = now + Throwing{l.p}.load(athlete, Style::Over);
  } else
    load_due = -1;
  if (!fixed)
    aim = action.target;
  if (!fixed)
    meeting = now + std::llround(action.flight * second);
  last_sample = -1;
  sighted = action.contest != Action::Leave &&
            (action.meaning != Meaning::Pass || (continuing && sighted));
  due = now + std::llround(action.delay * second);
  auto &a = player.a;
  if (action.family == Family::Exchange)
    due = now + exchange_time(a, action.delay, l.p,
                              streams.stream("decision.exchange", a.id));
  pending = action.family == Family::Pass || action.family == Family::Shot ||
            action.family == Family::Exchange;
  command.direction = action.heading;
  command.torso = action.effort ? action.heading : athlete.body.torso.angle;
  command.drive = action.effort ? action.effort : -1;
  command.pace = -1;
  player.intent = {action.hand,
                   false,
                   false,
                   action.controlled,
                   direction(action.heading, 0),
                   1,
                   now};
  if (action.family == Family::Commit || action.family == Family::Finish) {
    engage = same && wrap ? std::min(engage,due) : due;
    player.intent.takedown = now>=engage;
    player.intent.act = now<engage ? Act::Passive : action.hand;
    player.intent.hand_at = engage;
    player.intent.controlled = action.controlled;
  }
  if(continuedStroke && previousStroke)
    player.intent.hand_at=std::min(now,*previousStroke);
  if (action.move != Move::None)
    contact::begin_move(l.law, player, action.move, action.variant);
  contact::replan(player);
}
} // namespace cx::decision
