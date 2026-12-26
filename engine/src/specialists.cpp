#include "cx/approach.hpp"
#include "cx/core.hpp"
#include "menu.hpp"
namespace cx::decision {
// The passer named a place and a time. Until the flight has been watched
// that is better evidence than one glance at the ball, so the first sighting
// is combined with it once, each weighted by its own uncertainty. A flight
// that contradicts the call is taken as seen.
void FlightRead::expect(const prism::AthleteView &v, const League &l,
                        const Id &id) {
  auto word = incoming(v, id);
  if (!word || !latest || latest->captured <= word->arrival ||
      word->arrival <= last_word)
    return;
  const double left = secs(word->meet - latest->updated);
  if (left <= 0)
    return;
  auto &m = *latest;
  const double floor = l.flight.material.diameter / 2;
  State ball{m.position, m.velocity, m.spin};
  ball.p[2] = std::max(ball.p[2], floor);
  // A warning is a single observation. Do not spend it on a ball
  // still held by its sender or recycle it after a reset at the floor.
  for (auto &[id, carrier] : v.memory.tracks)
    if (id == word->sender &&
        norm(sub(m.velocity,carrier.velocity)) * secs(l.c.sense_ms*ms) <=
          std::sqrt(m.variance[0]+m.variance[1]+carrier.variance[0]+carrier.variance[1]) &&
        distance(carrier.position,m.position) < v.self.body.arm_span/2)
      return;
  last_word = word->arrival;
  // An average thrower at full effort. His rating is not public.
  const double angle = deg * (l.c.aim_deg + l.c.accuracy_deg * (1 - l.c.centre)) *
                       (l.c.precision + l.c.speed_cost);
  const double pace = l.c.speed_sd + l.c.touch_sd * (1 - l.c.centre);
  auto fuse = [&](bool bounce) {
    auto advance = [&](State x) {
      if (bounce)
        return l.table.advance(x, left);
      const int n = int(std::ceil(left * second / (l.c.sense_ms * ms)));
      for (int i = 0; i < n; i++)
        x = l.flight.free(x, left / n);
      return x;
    };
    const auto end = advance(ball);
    const auto need = scale(sub(word->point, ball.p), 1 / left);
    const auto along = norm(horizontal(need)) ? axis(need) : Vec{1, 0, 0};
    const std::array<Vec, 3> frame{along, Vec{-along[1], along[0], 0},
                                   Vec{0, 0, 1}};
    // Speed error moves the arrival along the throw, aim error across it.
    const double path = left * std::hypot(norm(horizontal(need)),
                                          need[2] + l.flight.gravity * left / 2);
    const std::array<double, 3> scatter{path * pace, path * angle,
                                        path * std::hypot(angle, pace)};
    auto next = m;
    next.position = ball.p;
    next.variance = next.velocity_variance = {};
    Vec covariance{};
    double nis = 0;
    // A rebound makes height a two-valued function of the launch.
    for (int i = 0; i < 3; i++) {
      double a = 0, b = 0;
      for (int k = 0; k < 3; k++) {
        a += square(frame[i][k]) * m.variance[k];
        b += square(frame[i][k]) * m.velocity_variance[k];
      }
      double ka = 0, kb = 0, h = 0;
      if (!(bounce && i == 2)) {
        const double step = std::sqrt(b);
        if (!(step > 0))
          return false;
        auto nudged = ball;
        nudged.v = add(nudged.v, scale(frame[i], step));
        h = dot(frame[i], sub(advance(nudged).p, end.p)) / step;
        const double z = dot(frame[i], sub(word->point, end.p));
        const double total =
            a + square(h) * b + square(scatter[i]) + square(l.c.two_window);
        nis += square(z) / total;
        ka = a / total;
        kb = h * b / total;
        next.position = add(next.position, scale(frame[i], ka * z));
        next.velocity = add(next.velocity, scale(frame[i], kb * z));
      }
      for (int k = 0; k < 3; k++) {
        const double w = square(frame[i][k]);
        next.variance[k] += w * a * (1 - ka);
        next.velocity_variance[k] += w * b * (1 - h * kb);
        covariance[k] -= w * a * kb;
      }
    }
    if (nis > l.c.innovation)
      return false;
    m = next;
    cross = covariance;
    return true;
  };
  // The rebound model omits the vertical innovation. It cannot
  // explain an incompatible height on a flight that never bounced.
  if (!fuse(false) && l.table.ground(ball).time < left)
    fuse(true);
}
void FlightRead::observe(const prism::AthleteView &v, const League &l,
                         const Id &id) {
  const auto before = latest ? latest->captured : Tick(-1);
  follow(v, l);
  if (latest && latest->captured != before && sightings == 1)
    expect(v, l, id);
}
void FlightRead::follow(const prism::AthleteView &v, const League &l) {
  // A cue can be visible without the ball. Remember its epoch until
  // the next measurement. Never consult the world's touch ledger.
  for (auto &[id, cue] : v.memory.cues)
    if (cue == prism::Cue::Secure || cue == prism::Cue::Drop ||
        cue == prism::Cue::ThrowRelease)
      for (auto &[who, m] : v.memory.tracks)
        if (id == who)
          discontinuity = std::max(discontinuity, m.captured);
  take(v.memory.ball, l);
}
void FlightRead::take(const std::optional<prism::Motion> &sample,
                      const League &l) {
  if (!sample) {
    latest.reset();
    sightings = 0;
    cross = {};
    return;
  }
  if (latest && latest->captured == sample->captured)
    return;
  const auto last = latest;
  auto previous = cross;
  latest = sample;
  cross = {};
  auto count = sightings;
  sightings = 1;
  if (!last || last->captured < discontinuity ||
      sample->updated <= last->updated)
    return;
  double dt = secs(sample->updated - last->updated);
  State start{last->position, last->velocity, last->spin};
  double floor = l.flight.material.diameter / 2;
  start.p[2] = std::max(start.p[2], floor);
  // A ball at rest or rolling: at turf height and not rising or falling,
  // as far as either look can tell. It is a known law on two axes.
  auto turf = [&](const prism::Motion &m) {
    return square(m.position[2] - floor) <= 4 * m.variance[2] &&
           square(m.velocity[2]) <= 4 * m.velocity_variance[2];
  };
  const bool rolling = turf(*last) && turf(*sample);
  auto roll = [&](State &x) {
    x.p[2] = floor;
    x.v[2] = 0;
    x.spin = {-x.v[1] / floor, x.v[0] / floor, 0};
  };
  if (rolling)
    roll(start);
  else if (start.p[2] == floor && start.v[2] <= 0)
    return;
  auto predicted = l.table.advance(start, dt);
  // A floor impulse invalidates the free-flight linearisation.
  if (!rolling &&
      (predicted.p[2] <= floor || predicted.v[2] > start.v[2] ||
       (start.v[2] < 0 && sample->velocity[2] > 0 &&
        sample->position[2] <= floor + std::sqrt(sample->variance[2]))))
    return;
  // Three two-state Kalman updates. Integrate the nonlinear mean by
  // the flight law. Linearise the drag locally on each measured axis.
  // A sighting gives position AND velocity, never a finite difference.
  auto next = *sample;
  Vec covariance{};
  double nis = 0, speed = norm(start.v);
  for (int i = 0; i < (rolling ? 2 : 3); i++) {
    double slope = rolling ? 0
                           : l.flight.material.resistance(speed) *
                   (speed + (speed ? square(start.v[i]) / speed : 0));
    double f = 1 - dt * slope, h = dt * (1 + f) / 2;
    double var = last->velocity_variance[i];
    double pp = last->variance[i] + 2 * h * previous[i] + square(h) * var;
    double pv = f * (previous[i] + h * var), vv = square(f) * var;
    double z = sample->position[i] - predicted.p[i];
    double w = sample->velocity[i] - predicted.v[i];
    double r = sample->variance[i], s = sample->velocity_variance[i];
    double a = pp + r, b = vv + s, det = a * b - pv * pv;
    if (!(det > 0))
      return;
    double x = (b * z - pv * w) / det, y = (a * w - pv * z) / det;
    nis += z * x + w * y;
    next.position[i] -= r * x;
    next.velocity[i] -= s * y;
    next.variance[i] = std::max(0., r * (1 - r * b / det));
    next.velocity_variance[i] = std::max(0., s * (1 - s * a / det));
    covariance[i] = r * s * pv / det;
  }
  if (nis > l.c.innovation)
    return;
  if (rolling) {
    State x{next.position, next.velocity};
    roll(x);
    next.position = x.p;
    next.velocity = x.v;
    next.spin = x.spin;
  }
  latest = next;
  cross = covariance;
  sightings = count + 1;
}
// A catch is not the end of the play. Where the man who takes the ball at
// this place and time has carried it a moment later, until the first
// opponent can close on him. Chances at different times are only
// comparable once each has had the same time to run.
Vec Search::onward(Vec from, Racer runner, double after, double span) const {
  for (auto &r : people) {
    if (r.own || !r.active || !r.run.top)
      continue;
    auto at = add(r.run.pos, scale(horizontal(r.run.velocity), after));
    span = std::min(span, (norm(horizontal(sub(from, at))) - r.reach) /
                              r.run.top);
  }
  if (span <= 0)
    return from;
  runner.pos = from;
  auto to = add(from, scale(forward, travel(runner, forward, span)));
  to[0] = std::clamp(to[0], 0., l.pitch.length);
  return to;
}
double Search::progress(Vec from, Racer runner, double after) const {
  // One valuation clock for an open run and a secure reception.
  double until=std::max(after,std::min(clock,l.p["route_s"]));
  return ep(onward(from,runner,after,until-after),until);
}
void Search::contest() {
  auto m = prediction.flight.latest.value_or(*v.memory.ball);
  ball = m.position;
  // Perception and decision clocks have independent phases. A newly
  // delivered sample can still be at capture time on an event wake-up.
  const double lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
  if (lag) {
    ball[2] = std::max(ball[2], l.flight.material.diameter / 2);
    auto advance = l.table.advance({ball, m.velocity, m.spin}, lag);
    ball = advance.p;
    m.velocity = advance.v;
    m.spin = advance.spin;
    for (size_t j = 0; j < 3; ++j)
      m.variance[j] += square(lag) * m.velocity_variance[j];
  }
  const double two =
      l.c.catch_base + l.c.catch_slope * skill(a.ratings, Rating::Catching);
  const double air_factor =
      p["air_base"] + p["air_balance"] * skill(a.ratings, Rating::Balance);
  const double one = p["one_share"];

  double ground = l.flight.material.diameter / 2;
  ball[2] = std::max(ground, ball[2]); // noisy measurements below turf
  bool low =
      ball[2] <= ground + l.c.two_window &&
      std::abs(m.velocity[2]) <= limits.gravity * secs(timing_self.sense);
  double apex = std::sqrt(2 * limits.leap / limits.gravity);
  bool defend = v.clocks.offence != v.team;
  double base = defend ? against(ball) : ep(ball);
  // A player who lets an announced pass go cannot count possession
  // from an uncontested catch. The same loose continuation applies
  // to leaving, missing and continuing the support job.
  auto warning = incoming(v, a.id);
  double leave = warning
                     ? ep(warning->point, secs(warning->meet - v.clocks.now), 0,
                          Side::Loose)
                     : base;
  // A pass called to a team-mate is his. What letting it go is worth
  // depends on his chance at it, not on the ball being lost.
  const TrackView *mate = nullptr;
  if (!warning && !defend)
    for (auto &t : people)
      if (t.own && t.active && incoming(v, t.id))
        mate = &t;
  const bool named = mate != nullptr;
  double his = 0, his_ep = 0;
  // No positive possession credit just because a different runner
  // is nearer the initial ray. He must be able to get to this flight.
  if (!warning && !defend && !low)
    leave = ep(ball, cadence, 0, Side::Loose);
  // Sample each capture interval and the closest horizontal pass, including
  // the intervening bounce. The flight table is the observer's law.
  auto delta = sub(ball, here);
  auto vel = horizontal(m.velocity);
  double closest = dot(vel, vel) ? -dot(delta, vel) / dot(vel, vel) : 0;
  State state{ball, m.velocity, m.spin};
  // A ball in the air stays catchable until it comes down. A lob that
  // hangs longer than the usual look-ahead must not look out of reach.
  double horizon = window + apex;
  double falls = std::numeric_limits<double>::infinity();
  if (!low) {
    falls = l.table.ground(state).time;
    horizon = std::max(horizon, falls);
    // A pass with no call heard still belongs to someone. It is his when
    // it comes closer to him than to any team-mate it is flying towards.
    if (!warning && !defend && closest > 0) {
      auto miss = [&](Vec x) {
        auto d = horizontal(sub(ball, x));
        double t = dot(vel, vel) ? -dot(d, vel) / dot(vel, vel) : 0;
        return t > 0 ? norm(add(d, scale(vel, std::min(t, falls))))
                     : std::numeric_limits<double>::infinity();
      };
      const double own_miss = miss(here);
      if (std::none_of(people.begin(), people.end(), [&](auto &t) {
            return t.own && t.active && miss(t.run.pos) <= own_miss;
          })) {
        const double when = std::min(closest, falls);
        leave = ep(l.table.advance(state, when).p, when, 0, Side::Loose);
      }
    }
  }
  // The extra choice is a race for possession. If no opponent is
  // on the field, leaving the ball cannot concede it to another side.
  auto &roster=v.public_state.personnel;
  rolling=(low || v.memory.landed) && self.recover &&
      std::any_of(roster.begin(),roster.end(),[&](const auto &status){
        return status.team!=v.team && status.on_field && !status.excluded;
      });
  // Sample the rolling ball again when the existing ground reach
  // (run, then lower the hands by diving) can get there. A one-window
  // horizon sees only guaranteed misses on longer chases.
  double pickup=0;
  if(rolling){
    const auto &b=a.body;
    double fall=std::sqrt(2*std::max(0.,b.com_height-b.parts[size_t(Part::Torso)].radius)/limits.gravity);
    Vec place=ball;
    for(int i=0;i<3;++i){
      pickup=std::min(clock,arrival(own,place)+fall);
      if(pickup<=0)break;
      place=l.table.advance(state,pickup).p;
    }
    // Still up on a bounce when he gets there: wait for it to come down.
    for(int i=0;i<10 && place[2]>a.body.standing_reach && pickup<clock;++i){
      pickup=std::min(clock,pickup+secs(timing_self.sense));
      place=l.table.advance(state,pickup).p;
    }
    // Leaving a free ball to the opponents is not continued possession.
    // Only credit a team-mate already seen closing on the ball.
    double ours=0;
    for(const auto &mate:people) if(mate.active && mate.own){
      auto gap=horizontal(sub(place,mate.run.pos));
      if(dot(mate.run.velocity,gap)<=0)continue;
      auto race=arrival(mate.run,place);
      double clear=1;
      for(const auto &op:people) if(!op.own && op.active){
        auto d=horizontal(sub(place,op.run.pos));
        clear*=probability(norm(d)-op.reach-travel(op.run,d,race),op.projected.sd);
      }
      ours=std::max(ours,clear);
    }
    leave=ep(place,pickup,0,Side::Other)*(1-ours)+ep(place,pickup)*ours;
  }
  int steps = int(std::ceil(horizon / secs(timing_self.sense)));
  const double shoulder = a.body.height * l.c.shoulder;

  // Missing the same ball has the same continuation as leaving it.
  // Value the threat at its projected plane crossing, not once at every
  // point in the zone or only when an opposing receiver is nearby.
  double concede = 0;
  if (defend && dot(forward, m.velocity) < 0) {
    double cross = (home[0] - ball[0]) / m.velocity[0];
    if (cross >= 0 && cross <= horizon) {
      auto at = l.table.advance(state, cross);
      if (at.v[0] * m.velocity[0] > 0) {
        cross += (home[0] - at.p[0]) / at.v[0];
        if (cross >= 0 && cross <= horizon) {
          at = l.table.advance(state, cross);
          const double spread =
              std::sqrt(m.variance[1] + m.variance[2] +
                        square(cross) *
                            (m.velocity_variance[1] + m.velocity_variance[2]));
          Vec edge = sub(at.p, home);
          // Existing midfield-band estimate when the release was unseen.
          concede = l.c.middle_points *
                    probability(l.pitch.goal_radius - norm(edge), spread);
        }
      }
    }
  }
  // Refine the three-dimensional closest pass to a reachable palm,
  // including the change of direction or speed at a bounce.
  double palm = std::clamp(closest, 0., horizon);
  if (!low && closest > 0 && closest <= horizon) {
    for (int j = 0; j < 2; j++) {
      auto q = l.table.advance(state, palm);
      auto centre = add(here, scale(horizontal(own.velocity), palm));
      centre[2] += shoulder;
      Vec dv = sub(q.v, horizontal(own.velocity));
      if (!dot(dv, dv))
        break;
      palm = std::clamp(palm + dot(sub(centre, q.p), dv) / dot(dv, dv), 0.,
                        horizon);
    }
  } else
    palm = 0;
  // A regular frame grid can straddle the descending catch window.
  // Add the actual shoulder crossing and re-evaluate the previous
  // appointment on the newly delivered path at its original clock.
  const bool receiving=!low && !defend && a.role=="field";
  double descending=0, booked=0;
  if (receiving) {
    auto before=l.table.ground(state).before;
    double t=falls;
    for (int j=0;j<3 && before.v[2]<0;++j) {
      t=std::clamp(t+(shoulder-before.p[2])/before.v[2],0.,falls);
      before=l.table.advance(state,t);
    }
    if (before.v[2]<0 && std::abs(before.p[2]-shoulder)<=l.c.two_window)
      descending=t;
    if (pool.best && pool.best->reception && pool.best->rendezvous>v.clocks.now)
      booked=secs(pool.best->rendezvous-v.clocks.now);
  }
  for (int i = 0; i <= steps + (receiving?3:1); ++i) {
    double dt = i ? i * secs(timing_self.sense)
                  : std::clamp(closest, 0., horizon);
    if (i == steps + 1) {
      if(rolling && pickup>horizon)palm=pickup;
      if (!palm || palm == closest)
        continue;
      dt = palm;
      state = {ball, m.velocity, m.spin};
    }
    if (i>steps+1) {
      dt=i==steps+2 ? descending : booked;
      if (!(dt>0 && dt<=horizon)) continue;
      state={ball,m.velocity,m.spin};
    }
    if (i == 1)
      state = {ball, m.velocity, m.spin};
    state =
        l.table.advance(state, i && i <= steps ? secs(timing_self.sense) : dt);
    Vec x = state.p;
    if (!legal(x, false))
      continue;
    double sd = quadrature(
        l.c.two_window,
        std::sqrt(m.variance[0] + m.variance[1] +
                  dt * dt * (m.velocity_variance[0] + m.velocity_variance[1])));
    Forms forms;
    auto best = reach_plan(a, l, limits, own, x, dt, self.leg_pin, &forms);
    if (!forms.count)
      forms.available[forms.count++] = best;
    auto *rival = nearest(x);
    double beaten = 0;
    if (rival) {
      double margin = rival->reach +
                      travel(rival->run, sub(x, rival->run.pos), dt) -
                      distance(rival->run.pos, x);
      beaten = probability(margin, quadrature(sd, rival->projected.sd)) *
               probability(rival->build[1] + rival->jump - x[2], sd);
    }
    // The booked sample runs last. Check the preceding lane as well
    // as the endpoint, including a faster rival beyond the nearest.
    if (booked > dt && dt > 0 && !menu.contested_booking) {
      for (const auto &op : people) {
        if (op.own || !op.active) continue;
        Vec gap = horizontal(sub(x, op.run.pos));
        double margin = op.reach + travel(op.run, gap, dt) - norm(gap);
        double spread = quadrature(sd, quadrature(op.variance, op.run.uncertainty * dt));
        double chance = probability(margin, spread) *
                        probability(op.build[1] + op.jump - x[2], sd);
        if (chance > 1 - chance) {
          menu.contested_booking = true;
          break;
        }
      }
    }
    if (!warning && !defend && !low && dt > 0) {
      for (auto &runner : people) {
        if (!runner.own || !runner.active || (named && mate != &runner))
          continue;
        Vec gap = horizontal(sub(x, runner.run.pos));
        double margin = runner.reach + travel(runner.run, gap, dt) - norm(gap);
        const double spread = quadrature(sd, quadrature(runner.variance,
                                                        runner.run.uncertainty * dt));
        // Without a word, infer an outlet only from observed movement
        // into the flight. A second man's theoretical sprint is no claim.
        if (!named) {
          const auto motion = horizontal(runner.run.velocity);
          if (dot(motion,gap) <= 0) continue;
          margin = runner.reach - norm(sub(gap,scale(motion,dt)));
          if (margin <= best.margin) continue;
        }
        double chance = probability(margin, spread) *
            probability(runner.build[1] + runner.jump - x[2], sd) * (1 - beaten);
        if (chance > his) {
          mate = &runner;
          his = chance;
          his_ep = progress(x, runner.run, dt);
          receive_place = x;
          receive_after = dt;
        }
      }
    }
    // Everyone settles at the last of the chances. The ball ends there.
    double own_ep = defend ? ep(onward(x, own, dt, horizon - dt), horizon)
                           : progress(x, own, dt),
           lost = against(x, dt);

    if(!rolling) leave = std::min(leave, lost * beaten + base * (1 - beaten));
    const auto facing = bearing(sub(x, here));
    const auto effort = fraction(
        distance(here, x) /
        std::max(limits.top * cadence, std::numeric_limits<double>::epsilon()));
    const auto speed = norm(sub(state.v, own.velocity));
    for (auto act : {Action::Catch, Action::Swat}) {
      for (size_t j = 0; j < forms.count; ++j) {
        auto form = forms.available[j];
        // Same ball, contact time and action. An extra reach margin
        // cannot make a costlier launch necessary for this meeting.
        if (best.margin >= 0 && form.recovery > best.recovery)
          continue;
        bool jump = form.skill == Skill::Jump,
             dive_low = form.skill == Skill::Dive;
        double arrive = probability(form.margin, sd);
        auto &o = menu.actions.emplace_back();
        o.family = low ? Family::Loose : Family::Meet;
        o.target = x;
        o.heading = facing;
        o.effort = effort;
        o.contest = act;
        o.reception = !defend && !low && act == Action::Catch;
        if (o.reception) {
          o.rendezvous=v.clocks.now+Tick(std::llround(dt*second));
          // Keep the actual appointment only while the new ball still
          // intersects its hand workspace and this athlete can make it.
          if (i==steps+3 && !menu.contested_booking && form.margin>=0 && pool.best) {
            const double hand=a.body.standing_reach-shoulder+l.c.two_window;
            o.retained=norm(sub(x,pool.best->target))<=hand;
          }
        }
        o.arrival_velocity = sub(state.v, own.velocity);
        o.variant = i * 2 + int(act == Action::Swat);
        o.flight = dt;
        o.height = x[2];
        // Chase a later opportunity without launching at a point
        // outside even full arm and leap reach. Never put the legs into
        // an irreversible dive ahead of the last steering opportunity.
        if (!low && !rolling && form.margin < 0 && dt < cadence)
          o.effort = 0;
        o.jump = jump;
        o.stoop = form.skill == Skill::Stoop;
        o.dive = dive_low;
        o.lunge = form.skill == Skill::Lunge;
        o.takeoff = form.takeoff;
        o.recovery_cost = l.baseline * form.recovery / l.c.drive_s;
        o.score.value -= o.recovery_cost;
        o.hands =
            act == Action::Swat || a.body.left_pinned || a.body.right_pinned
                ? Hold::One
                : Hold::Two;

        double cap = two;
        if (dt + secs(self.set_elapsed) < l.c.set_s)
          cap *= l.c.unset_share;
        if (o.hands == Hold::One)
          cap *= one;
        if (jump || dive_low)
          cap *= air_factor;
        double win = arrive * (1 - beaten / 2);
        double secure =
            act == Action::Catch
                ? win * (1 / (1 + exponential((speed - cap) /
                                              (l.c.catch_width * cap))))
                : 0;
        // A ball coming up off the turf finds shins and thighs before
        // hands. Letting a catchable ball bounce is a worse chance.
        if (dt > falls)
          secure = std::min(win,secure*l.bounce_share);
        double second_leg = (own_ep + lost) / 2;
        double swat = second_leg + skill(a.ratings, Rating::BallHandling) *
                                       (own_ep - second_leg) / 2;
        o.score.add(Result::Catch, secure, own_ep);
        o.score.add(Result::Drop, win - secure,
                    act == Action::Swat ? swat : second_leg);
        o.score.add(Result::Miss, 1 - win, 0);
      }
    }
  }
  if (mate)
    leave = std::max(leave, his * his_ep + (1 - his) * leave);
  // Two men at one ball hinder each other. If he is likely to have it,
  // the rest leave it to him and move for what comes next.
  if (mate && his > 1 - his) {
    receiving_mate = mate;
    receive_chance = his;
    // As for a catch, swatting this teammate's uncontested ball defeats
    // the call. Re-evaluate from scratch each frame. Inferred movement
    // changes the value of leaving, not the existence of an interception.
    if (named)
      std::erase_if(menu.actions, [](const auto &o) {
        return o.family == Family::Meet;
      });
  }
  leave -= concede;
  for (auto &o : menu.actions)
    o.score.value += leave * o.score.mass[size_t(Result::Miss)];
  auto &stay = option(Family::Stay, here);
  stay.score.add(Result::Progress, 1, leave);
  if (a.role == "Keeper" && v.team != v.clocks.offence)
    defend_signals(nullptr);
}
void Search::keeper() {
  auto radius = l.pitch.zone_radius;
  auto *t = carrier();
  auto &threats = pool.threats;
  threats.clear();
  for (auto &d : people)
    if (!d.own && d.active && !d.keeper) {
      auto y = d.run.pos;
      double r = distance(home, y);
      double pass = &d == t ? 1
                            : l.pitch.goal_radius /
                                  (l.pitch.goal_radius + distance(ball, y));
      double danger = pass *
                      (r < l.c.middle_band ? l.c.close_points
                       : r < l.c.deep_band ? l.c.middle_points
                                           : l.c.deep_points) /
                      (1 + r / radius);
      threats.push_back({y, axis(sub(y, home)), r, d.variance, pass, danger});
    }
  auto spot = [&](Vec x, const Id &who, int variant) {
    x[0] = std::clamp(x[0], 0., l.pitch.length);
    x[1] = std::clamp(x[1], 0., l.pitch.width);
    x[2] = 0;
    double shift = distance(here, x), cost = 0, weight = 0;
    for (auto &[y, ray, r, variance, pass, danger] : threats) {
      double depth = dot(sub(x, home), ray);
      double off =
          std::abs((x[0] - home[0]) * ray[1] - (x[1] - home[1]) * ray[0]);
      double available = std::max(0., (r - depth) / l.c.mean_throw_max -
                                          secs(timing_self.reaction));
      double spread =
          l.pitch.goal_radius *
              fraction(1 - depth / std::max(r, l.pitch.goal_radius)) +
          variance;
      double cover = probability(a.body.arm_span / 2 +
                                     travel(own, sub(y, x), available) - off,
                                 spread);
      double over = fraction((depth - r + spread) / (radius + spread));
      cost += danger * (1 - cover * (1 - over));
      weight += pass;
    }
    auto &o = option(Family::Guard, x, who);
    o.variant = variant;
    double exposure =
        distance(home, x) > radius
            ? l.baseline * fraction(distance(home, x) / l.pitch.length)
            : 0;
    double late =
        l.baseline * shift / (limits.top * l.c.drive_s + a.body.height);
    o.score.add(Result::Progress, 1,
                -cost / std::max(1., weight) - exposure - late);
  };
  spot(home, {}, 0);
  spot(here, {}, 1);
  for (auto &d : people)
    if (!d.own && d.active) {
      auto ray = axis(sub(d.run.pos, home));
      int i = 0;
      for (double depth : {l.pitch.goal_radius, radius / 2, radius,
                           radius + l.pitch.goal_radius})
        spot(add(home, scale(ray, depth)), d.id, ++i);
    }
  if (t && v.team != v.clocks.offence)
    defend_signals(t);
}
namespace {
// Shared servo for both the prediction and the actual motor. Finish braking
// before steering across the reverse heading, reserving the full traction
// budget for braking. Turn the hips independently of the braking vector.
Command follow(const Body &b,const Limits &k,Vec wanted,Vec gap,bool close) {
  auto speed=norm(horizontal(b.velocity));
  double goal=std::min(k.top,norm(wanted));
  // A speed one step can create or remove is a standing start. Braking
  // it would undo every first step that is not yet in line.
  bool reverse=speed>(k.brake+k.drive)*k.dt && dot(wanted,b.velocity)<0;
  double heading=goal?bearing(wanted):b.travel.angle;
  auto gaze=bearing(gap);
  double torso=close ? gaze : gaze-std::clamp(rad(gaze-heading),-k.gaze_range,k.gaze_range);
  auto drive=reverse ? -1. : goal<speed ? -fraction((speed-goal)/(k.brake*k.dt))
              : speed<k.top ? fraction((goal-speed)/(k.dt*k.drive*(1-speed/k.top))) : 0.;
  Command c{reverse?b.travel.angle:heading,torso,gaze,Mode::Forward,drive};
  c.pace=reverse ? 0. : goal;
  return c;
}
// Compare reachable answers, not a cushion in metres. The motion projection
// below is for ranking only. Execution goes through follow, Steps and move.
Command cover_feet(const League &l,const Body &b,const Limits &k,const Timing &clock,
                   const Racer &r,int attack,double planted,int count,double left,
                   bool safety,Vec &place,Vec &request) {
  const Vec deep{-double(attack),0,0};
  const auto velocity=horizontal(b.velocity);
  const auto run=horizontal(r.velocity);
  const double react=secs(clock.sense+clock.reaction)+planted;
  double horizon;
  auto edge=cover_lane(r,b,k,clock,attack,&horizon);
  horizon+=planted;
  auto gap=horizontal(sub(r.pos,b.position));
  auto eyes=bearing(gap);
  double future=(travel(r,deep,horizon)-travel(r,deep,horizon-react))/react;
  auto over=add(Vec{deep[0]*future,run[1],0},
                scale(horizontal(sub(edge,b.position)),1/horizon));
  // A second possible catch is underneath, continuing on the heading
  // shown. A backwards break must be chased rather than led upfield.
  auto short_point=add(r.pos,scale(run,react));
  auto under=add(run,scale(gap,1/horizon));
  auto long_point=add(edge,scale(deep,future*react));
  auto swing=[&](Vec p) {
    return std::max(0.,l.at(p,-attack,count,left-react)-
             l.at(p,-attack,count,left-react,Phase::Live,Side::Other));
  };
  double closing=dot(run,deep);
  // Time to redirect the seen velocity into the deep lane relative to
  // our time to respond. A free start still threatens full acceleration.
  double redirect=std::abs(run[1])/std::max(r.side,footwork::Steps::epsilon)+
                  std::max(0.,-closing)/std::max(r.brake,footwork::Steps::epsilon);
  // A lateral observation shortens the threatening run only by the
  // time it takes to turn back. At rest preserve the acceleration phase.
  double threat=fraction(1-redirect/horizon);
  double high=swing(long_point),low=swing(short_point);
  double weight=safety?1:threat*high/std::max(high*threat+low*(1-threat),footwork::Steps::epsilon);
  auto want=add(scale(over,weight),scale(under,1-weight));
  if(safety) {
    // Never close towards the line. Track the midpoint assigned by the
    // deep job while the threat remains in front.
    want[0]=deep[0]*std::max(0.,dot(over,deep));
    want[1]=(place[1]-b.position[1])/horizon;
  } else place=add(b.position,scale(want,horizon));
  double hd=norm(want)?bearing(want):b.travel.angle;
  double diff=rad(eyes-hd);
  // Evaluate every gait at the SAME horizon. Comparing at the
  // instant each gait attains its own speed makes staying still win
  // immediately even against a runner who is about to pass.
  auto locked=scale(velocity,planted);
  auto available=horizon-planted;
  double best=std::numeric_limits<double>::infinity();
  Command chosen{};
  auto try_step=[&](Mode mode,double angle,double cap) {
    double hip=std::abs(rad(angle-b.torso.angle))/k.torso;
    double blind=std::max(0.,std::abs(rad(angle-eyes))-k.gaze_range)/k.torso;
    double yaw=std::abs(rad(angle-hd))/(std::numbers::pi/2);
    double share=yaw<1?1-(1-k.shuffle)*yaw:k.shuffle+(k.back-k.shuffle)*(yaw-1);
    double limit=std::min(cap,k.top*share);
    auto speed=std::min(limit,norm(want));
    auto aim=scale(direction(hd,0),speed);
    // Project speed along the chosen heading. While the hips rotate,
    // the existing hip law limits acceleration, but motion continues.
    auto old=dot(velocity,direction(hd,0));
    double across=norm(sub(velocity,scale(direction(hd,0),old)));
    double turn=across/k.side+std::max(0.,-old)/k.brake;
    double settle=std::min(available,std::max(turn,hip));
    double initial=std::clamp(old,0.,speed);
    double lost=(speed-initial)*settle/2;
    auto progress=add(locked,scale(direction(hd,0),speed*available-lost));
    auto miss=[&](Vec path) {
      Vec err=sub(scale(path,horizon),progress);
      // Missing a change of direction costs another look.
      return square(norm(err))+square(norm(sub(aim,path))*(react+blind));
    };
    auto loss=weight*miss(over)+(1-weight)*miss(under);
    if(safety) loss=miss(want);
    if(loss<best) {
      best=loss;
      request=aim;
      chosen.mode=mode;
      chosen.torso=angle;
    }
  };
  try_step(Mode::Forward,eyes,0);
  try_step(Mode::Back,hd+std::numbers::pi,k.top*k.back);
  try_step(Mode::Shuffle,hd+std::copysign(std::numbers::pi/2,diff),k.top*k.shuffle);
  try_step(Mode::Forward,hd+diff-std::clamp(diff,-k.gaze_range,k.gaze_range),k.top);
  try_step(Mode::Forward,hd,k.top);
  return chosen;
}
} // namespace
void Motor::execute(contact::Player &u, Tick now, const League &league,
                    const Limits &limits) {
  auto &b = u.a.body;
  contact::lower(league.law, u,
                 action.family == Family::Finish &&
                     action.hand == contact::Act::Wrap && action.height > 0 &&
                     action.height <= b.height * league.c.hip && !action.dive);
  if (load_due >= 0 && now >= load_due) {
    if (b.pose != Pose::Empty && !b.left_pinned && !b.right_pinned)
      b.pose = Pose::Loaded;
    load_due = -1;
  }
  brake_capacity = limits.brake;
  command.jump = false;
  command.plant = action.family == Family::Block &&
      contact::set_feet(league.law, u, limits, action.target, oncoming,
                        league.c.avg_height * league.c.trunk_ratio);
  command.holding_set =
      action.contest != Action::Leave &&
      elapsed_set(now) >= std::llround(league.c.set_s * second);
  if (action.family == Family::Guard || action.contest != Action::Leave ||
      (action.family == Family::Run && action.meaning == Meaning::Pass)) {
    // Close the loop on a point command. A held acceleration would
    // drive straight through the target between successive decisions.
    auto dx = horizontal(sub(action.target, b.position));
    if (action.contest == Action::Catch && action.family == Family::Meet &&
        !action.dive) {
      // The foot target is behind the palms, not directly below them.
      auto arm = b.parts[size_t(Part::LArm)].from;
      double r = (b.standing_reach - arm[2]) * (1 - league.c.hand_share / 2);
      double depth = std::sqrt(
          std::max(0., square(r) - square(arm[1]) -
                           square(action.target[2] - b.position[2] - arm[2])));
      auto inbound = horizontal(incoming_path);
      const auto lane=shoulder_lane(b,action.target,incoming_path,league);
      // A warning gives a palm point. Until the first sight, put the
      // shoulders behind it using the observed bearing of the passer.
      if (action.meaning == Meaning::Pass && !sighted && !norm(inbound) &&
          (norm(dx) > depth || norm(horizontal(b.velocity)) > limits.brake * limits.dt))
        inbound = scale(direction(command.gaze, 0), -1);
      if(norm(lane)>0 && !action.stoop) dx=lane;
      else if (norm(inbound) > 0) {
        // Keep lateral alignment without stepping through the hands.
        auto closing = axis(inbound);
        auto behind = dot(dx, closing);
        dx = add(dx, scale(closing, depth / 2));
        if (behind < 0 && behind >= -depth)
          dx = sub(dx, scale(closing, dot(dx, closing)));
      } else if (norm(dx) <= depth)
        dx = {};
    }
    if (action.stoop) {
      // Stop the feet behind the hands. Otherwise the shin is first
      // to reach a ball at rest.
      const double radius=league.flight.material.diameter/2;
      Bend bend(league.p);
      auto offset=bend.shoulder(b,bend.needed(b,aim[2]-b.position[2],0,radius))[0]+radius;
      dx=scale(axis(dx),std::max(0.,norm(dx)-offset));
    }
    double remaining = norm(dx);
    double speed = norm(horizontal(b.velocity));
    command.direction = remaining ? bearing(dx) : b.travel.angle;
    command.torso = command.direction;
    if (action.contest == Action::Catch) {
      if (norm(horizontal(incoming_path)) > 0)
        command.torso = bearing(scale(incoming_path, -1));
      else if (action.meaning == Meaning::Pass)
        command.torso = command.gaze;
    }
    // Run through a reception. The goal is simultaneous arrival, not
    // zero velocity at the hand target. Watch the ball even while the
    // travel heading is away from it (the motor enforces hip limits).
    bool receiving = action.reception || action.meaning == Meaning::Pass;
    auto stop = limits.brake ? square(speed) / (2 * limits.brake) : 0;
    const double buffer = b.height * league.p["foot_length"];
    const double outward = std::max(0., std::abs(b.velocity[0]));
    const double launch_time =
        action.jump ? 2 * std::sqrt(2 * limits.leap / limits.gravity) : 0;
    const double landing = b.position[0] + launch_time * b.velocity[0];
    Vec braking =
        add(b.position, scale(axis(b.velocity), stop + speed * limits.dt));
    bool edge =
        braking[0] <= buffer || braking[0] >= league.pitch.length - buffer ||
        braking[1] <= buffer || braking[1] >= league.pitch.width - buffer;
    if (action.jump && outward &&
        (landing <= buffer || landing >= league.pitch.length - buffer))
      launch = -1;
    // A certified catch on the coasting path already includes the
    // shoulder displacement. Accelerating towards its hand point would
    // take the body off precisely the trajectory the solver used.
    // Be there early. The read of a long ball shifts by a stride or two
    // before it arrives, and a man on schedule has nothing left to give.
    const double early = league.p["early_s"], left = secs(meeting - now);
    if(action.contest==Action::Catch && palm_normal!=Vec{} && now<=meeting &&
       left<=early &&
       b.jump==Jump::Grounded && !b.diving){
      command.direction=b.travel.angle;
      command.drive=0;
      command.pace=-1;
    } else if (receiving && !edge && meeting > now && remaining &&
               !action.dive && b.jump == Jump::Grounded) {
      double dt = std::max(left * league.p["early_share"], left - early);
      // A runner who can already make the rendezvous on his present
      // stride must not sprint through it to bank an early arrival.
      if (action.contest == Action::Catch && dot(dx, b.velocity) > 0 &&
          remaining <= speed * left + buffer)
        dt = left;
      // Hold the pace that covers the ground in that time, reached at once.
      // It falls as the gap closes, so he settles under the ball.
      const auto go = follow(b, limits, scale(dx, 1 / dt), dx, false);
      command.direction = go.direction;
      command.drive = go.drive;
      command.pace = go.pace;
    } else if (!action.effort || !remaining || remaining <= stop + speed * limits.dt ||
        (speed && dot(dx, b.velocity) < 0) || (edge && speed)) {
      command.drive = -1;
      command.pace = -1;
    } else {
      command.drive = action.effort;
      // He means to stop on the point. Take no more pace into the step
      // than it can cover or his brakes can then take out.
      const auto &t = feet.style;
      double span = t.quick + (t.long_step - t.quick) * fraction(speed / limits.top);
      command.pace = std::min({speed + action.effort * (limits.top - speed),
                               remaining / span,
                               std::sqrt(2 * limits.brake * remaining)});
    }
    // Facing the ball turns a man running away from it into a backpedal.
    // Square up only when the meeting can still be made at that pace.
    // Until then keep the hips downfield and look over the shoulder.
    if (action.contest == Action::Catch && !action.dive &&
        b.jump == Jump::Grounded && command.drive >= 0 && meeting > now) {
      auto wrap = [](double x) {
        return std::remainder(x, 2 * std::numbers::pi);
      };
      const double off = std::abs(wrap(command.torso - command.direction));
      const double quarter = std::numbers::pi / 2;
      const double share =
          off < quarter ? 1 - (1 - limits.shuffle) * off / quarter
                        : limits.shuffle + (limits.back - limits.shuffle) *
                                               (off - quarter) / quarter;
      const double need = std::max(
          command.drive ? remaining / std::max(left * league.p["early_share"],
                                               left - early)
                        : 0.,
          speed);
      // Turning round twice costs more ground than it is worth.
      const double pace = share * limits.top * limits.set_run;
      if (need > (left > early ? pace / 2 : pace)) {
        const double look = wrap(command.gaze - command.direction);
        command.torso = command.gaze - std::clamp(look, -limits.gaze_range,
                                                  limits.gaze_range);
      }
    }
  }
  if (action.family == Family::Finish && now >= engage) {
    u.intent.takedown = true;
    u.intent.act = action.hand;
    if (action.drag && distance(b.position, action.target) <= b.arm_span / 2) {
      command.drive = -1;
      command.pace = -1;
    }
  }
  if(tackle_step && planted<0 && b.jump==Jump::Grounded && !b.diving &&
     !b.prone && !u.d.grounded && !u.d.falling && !u.d.leg_pin){
    planted=now;
    launch=-1;
    entry=residual=horizontal(b.velocity);
    step_direction=axis(*tackle_step);
    step_distance=norm(*tackle_step);
    tackle_step.reset();
  }
  // End the strike through the ordinary palm actuator. Restoring
  // straight overhead arms in one tick swept them through nearby heads.
  const bool strike_now = (action.family == Family::Finish && now >= engage) ||
                          action.family == Family::Block ||
                          action.family == Family::Shed;
  arms_set = false;
  if (strike_now && strike_clear && !b.prone && !b.diving) {
    auto target = action.target;
    target[2] =
        action.family == Family::Block ? action.target[2] : action.height;
    auto ahead = direction(b.torso.angle, 0);
    auto across = Vec{-ahead[1], ahead[0], 0};
    auto delta = horizontal(sub(target, b.position));
    auto shoulder = b.parts[size_t(Part::LArm)].from;
    auto arm = b.standing_reach - shoulder[2];
    // Do not reach around a player behind us or lead with extended
    // arms on the entire approach. Begin the set one slew before reach.
    auto closing = std::max(0., dot(axis(delta), b.velocity));
    if (dot(ahead, delta) >= 0 &&
        norm(delta) <= arm + std::abs(shoulder[1]) +
                           b.parts[size_t(Part::Torso)].radius +
                           closing * arm / league.c.palm_speed) {
      auto active = palms;
      Vec offset = add(scale(ahead, strike[0]), scale(across, strike[1]));
      offset[2] = strike[2];
      active.error = {offset, offset};
      if (action.family==Family::Finish &&
          (action.hand==contact::Act::Wrap || action.hand==contact::Act::Drive ||
           action.hand==contact::Act::Contain)) {
        // Opposite lateral faces, using perceived trunk breadth.
        Vec edge=scale(across,wrap_radius);
        active.error={sub(offset,edge),add(offset,edge)};
      }
      Handling{league.p}.place(b, active, target, true, league.law.dt,
                               league.c.palm_speed);
      arms_set = true;
    }
  }
  // At launch the perceived meeting can differ from the decision.
  // Do not discard a cheaper reach after a successful servo update.
  if (launch >= 0 && now >= launch && action.dive && meeting > now) {
    Racer runner{b.position,   b.velocity,  limits.top, limits.drive,
                 limits.brake, limits.side, 0};
    auto plan = reach_plan(u.a, league, limits, runner, action.target,
                           secs(meeting - now), u.d.leg_pin);
    if (plan.margin >= 0 &&
        (plan.skill == Skill::Run || plan.skill == Skill::Lunge)) {
      action.dive = false;
      action.lunge = plan.skill == Skill::Lunge;
      launch = action.lunge ? now + std::llround(plan.takeoff * second) : -1;
    }
  }
  if (launch >= 0 && now >= launch && b.jump == Jump::Grounded && !b.diving &&
      !b.prone) {
    launch = -1;
    if (action.lunge && planted < 0 && !u.d.leg_pin) {
      planted = now;
      entry = residual = horizontal(b.velocity);
      auto need = horizontal(sub(action.target, b.position));
      step_direction = axis(need);
      step_distance = std::min(step_length(u.a, league), norm(need));
    } else if (action.jump && planted < 0)
      command.jump = true;
    else if (action.dive && planted < 0) {
      // Drive the palm, not the COM, to the chosen spot. A compulsory
      // full-speed dive would overshoot low balls already within reach.
      double fall =
          std::sqrt(2 * (b.com_height - b.parts[size_t(Part::Torso)].radius) /
                    limits.gravity);
      double reach = b.standing_reach - b.com_height;
      double required = std::max(0., distance(b.position, aim) - reach) / fall;
      dive(b, limits, bearing(sub(aim, b.position)),
           std::min(required, limits.dive_share *
                                  std::sqrt(2 * limits.gravity * limits.leap)));
    }
  }
}
// Fine control of an already chosen reach. The latest delivered sample
// replaces an obsolete hand point, subject to the same reflex deadline.
// No new action, body translation or hidden ball data in this controller.
// Square up, then hit through. The closing speed is absorbed by the
// bodies. Only a miss across the line of approach beats the tackler, so
// that component has first call on his speed. He comes under control
// before contact because a slower approach leaves time to answer a cut.
Vec approach(const Body &b,const Limits &k,Vec gap,Vec runner,bool beaten,
             double early,double controlled) {
  auto range=norm(gap);
  auto along=axis(gap);
  Vec across{-along[1],along[0],0};
  if(beaten) // Turn and run to the point where a flat chase meets him.
    return scale(axis(add(gap,scale(runner,range/k.top))),k.top);
  auto closing=dot(sub(horizontal(b.velocity),runner),along);
  auto contact=range/std::max(controlled,closing);
  auto lateral=std::clamp(dot(runner,across),-k.top,k.top);
  auto forward=std::min(contact<early ? controlled : k.top,
                        std::sqrt(square(k.top)-square(lateral)));
  return add(scale(along,forward),scale(across,lateral));
}
// One hard step across into his path. It is worth taking when the bodies
// would otherwise pass each other during the time the step takes. Aim at
// the miss at closest approach, not at where he is now.
std::optional<Vec> step_across(const Body &b,Vec gap,Vec runner,double length,
                               double first,double last) {
  auto relative=sub(runner,horizontal(b.velocity));
  auto speed2=dot(relative,relative);
  if(!speed2) return {};
  double when=-dot(gap,relative)/speed2;
  if(when<first || when>last) return {};
  auto miss=add(gap,scale(relative,when));
  double off=norm(miss);
  double arm=b.standing_reach-b.parts[size_t(Part::LArm)].from[2];
  if(off<=b.parts[size_t(Part::Torso)].radius || off>length+arm) return {};
  return scale(axis(miss),std::min(off,length));
}
// The same constrained steering problem at installation and execution.
// Entry is the fastest speed allowed at the beginning of the arc. The
// solver evaluates the actual step including hip rotation and traction.
namespace {
constexpr double tolerance13 = 1. / 2; // CX-H13 corner and arrival disks, m
Command bend_step(const Body &b, const Limits &k, const CutPath &q,
                  bool &turning) {
  auto approach = axis(sub(q.vertex, q.start));
  double along = dot(sub(q.vertex, b.position), approach);
  double u = norm(horizontal(b.velocity));
  turning |= along <= q.advance;
  auto delta = turning ? sub(q.finish, b.position) : approach;
  double angle = bearing(delta);
  Command cmd{angle, angle, angle};
  if (!u && std::abs(rad(angle - b.travel.angle)) > k.torso * k.dt)
    cmd.drive = 0;
  else if (!turning && q.bends) {
    // Commit a speed that still leaves enough track to brake at
    // the next support. Interpolate within the current support.
    footwork::Technique step;
    double span=step.quick+(step.long_step-step.quick)*fraction(u/k.top);
    double remain=std::max(0.,along-q.advance);
    double allowed=footwork::approach(k.top,q.entry,remain,u,k.brake,span);
    if (allowed<u) cmd.drive=std::max(-1.,(allowed-u)/u);
    else if (k.top>u) cmd.drive=fraction((allowed-u)/(k.top-u));
    if (u==0 && !allowed) turning=true;
  }
  return cmd;
}
} // namespace
CutPath solve_cut(Vec start, Vec vertex, Vec finish, double facing,
                  const Limits &k) {
  // Only the movement parameters and route geometry enter this cache.
  std::array key{start[0],  start[1],  vertex[0], vertex[1],
                 finish[0], finish[1], facing,    k.top,
                 k.drive,   k.brake,   k.side,    k.torso,
                 k.balance, k.ground_accel, k.walk, k.back,    k.shuffle, k.dt};
  static thread_local std::map<decltype(key), CutPath> cache;
  if (auto i = cache.find(key); i != cache.end())
    return i->second;
  double length = distance(start, vertex);
  auto in = axis(sub(vertex, start)), out = axis(sub(finish, vertex));
  CutPath best{};
  best.start = start;
  best.vertex = vertex;
  best.finish = finish;
  best.bends =
      norm(sub(in, out)) > std::sqrt(std::numeric_limits<double>::epsilon());
  auto try_arc = [&](double advance, double entry) {
    footwork::Steps steps;
    CutPath q = best;
    q.advance = std::clamp(advance, 0., length);
    q.entry = std::clamp(entry, 0., k.top);
    Body b{};
    b.position = start;
    b.torso.angle = b.travel.angle = b.gaze.angle = facing;
    bool turning = false;
    double nearest = std::numeric_limits<double>::infinity();
    // A loop outside the route corridor cannot improve on a stop and turn.
    double budget =
        (length + distance(vertex, finish)) / k.top +
        2 * (k.top / k.drive + k.top / k.brake + std::numbers::pi / k.torso);
    for (Tick t = ms; best.arrival ? t < best.arrival : secs(t) < budget;
         t += ms) {
      auto cmd = bend_step(b, k, q, turning);
      auto previous=b.velocity, origin=b.position;
      cx::move(b, k, footwork::steer(steps,b,k,cmd));
      // Match contact::locomote's unopposed traction projection.
      auto dv=sub(b.velocity,previous);
      double limit=k.ground_accel*k.dt;
      if (norm(dv)>limit) dv=scale(dv,limit/norm(dv));
      b.velocity=add(previous,dv);
      b.position=add(origin,scale(add(previous,b.velocity),k.dt/2));
      auto gap = distance(b.position, vertex);
      if (gap < nearest) {
        nearest = gap;
        q.stem = t;
      }
      if (turning && nearest > tolerance13 && gap > nearest)
        return;
      if (distance(b.position, finish) <= tolerance13) {
        if (nearest <= tolerance13) {
          q.arrival = t;
          q.exit = norm(b.velocity);
          q.miss = nearest;
          best = q;
        }
        return;
      }
    }
  };
  try_arc(0, k.top);
  if (best.bends) {
    // Sweep speed and turn-in, then subdivide around the quickest feasible
    // trajectory. These are search resolutions, not athletic parameters.
    constexpr int cells = 12; // cut search subdivisions
    auto da = length / cells, du = k.top / cells;
    for (int i = 0; i < cells; i++)
      for (int j = 0; j <= cells; j++)
        try_arc(i * da, j * du);
    for (int pass = 0; pass < 3; pass++) { // cut search subdivisions
      auto a = best.advance, u = best.entry;
      constexpr int subdivision = 4; // cut search subdivisions
      da /= subdivision;
      du /= subdivision;
      for (int i = -subdivision; i <= subdivision; i++)
        for (int j = -subdivision; j <= subdivision; j++)
          try_arc(a + i * da, u + j * du); // cut search subdivisions
    }
  }
  return cache.emplace(key, best).first->second;
}
// Re-evaluate from the clock and route, not the age of the decision.
// This lets the motor start and finish braking between two decisions.
void Motor::run_route(const AthleteView &v, const League &l, const Limits &k,
                      const Id &id) {
  const auto &play = v.own.play;
  auto it = play.jobs.find(id);
  if (it == play.jobs.end() || it->second.windows.empty())
    return;
  const auto &job = it->second;
  auto now = v.clocks.now;
  auto knot = job.route.upper_bound(now);
  if (knot == job.route.end())
    return;
  const auto &w = job.windows.front();
  auto &b = v.self.body;
  double heading{};
  bool cut = false, plant = false, after_plant = false;
  command.pace = -1;
  auto first = job.route.begin();
  if (first->first == v.clocks.snapped && std::next(first) != job.route.end() &&
      std::next(first)->first < w.opens) {
    auto vertex = std::next(first)->second;
    if (cut_epoch != v.clocks.snapped || bend.finish != w.place ||
        bend.vertex != vertex) {
      cut_epoch = v.clocks.snapped;
      turning = through = false;
      bend = solve_cut(first->second, vertex, w.place,
                       attack > 0 ? 0. : std::numbers::pi, k);
    }
    if (bend.arrival) {
      cut = bend.bends;
      auto exit = axis(sub(w.place, vertex));
      if (!through && (distance(w.place, b.position) <= tolerance13 ||
                       (turning && dot(sub(b.position, w.place), exit) >= 0))) {
        through = true;
        departure = b.travel.angle;
      }
      if (!cut && !through) {
        // Use the reserve as running time rather than dead time at
        // the snap. Keep enough pace for the next leg of the schedule.
        command.direction = command.torso = bearing(sub(w.place,b.position));
        double pace = distance(b.position,w.place)/std::max(k.dt,secs(w.opens-now));
        double speed=norm(horizontal(b.velocity));
        command.drive = speed < pace ? fraction((pace-speed)/(k.top-speed))
                        : speed > pace ? -(speed-pace)/speed : 0;
      } else if (through) {
        command.direction = command.torso = departure;
        command.drive = 1;
      } else {
        auto req = bend_step(b, k, bend, turning);
        command.drive = now < w.opens - bend.arrival ? 0 : req.drive;
        command.direction = command.torso = req.direction;
        plant = cut && (req.drive < 0 || turning);
      }
      after_plant = cut && (turning || through);
      heading = command.direction;
    }
  }
  if (cut_epoch != v.clocks.snapped || !bend.arrival) {
    auto d = horizontal(sub(knot->second, b.position));
    double speed = norm(horizontal(b.velocity));
    heading = norm(d) > 0 ? bearing(d) : b.travel.angle;
    command.direction = command.torso = heading;
    double want = std::min(k.top, norm(d) / secs(knot->first - now));
    auto accel = k.drive * (1 - speed / k.top);
    command.drive = want < speed ? -fraction((speed - want) / (k.dt * k.brake))
                    : accel > 0  ? fraction((want - speed) / (k.dt * accel))
                                 : 0;
    command.pace = want;
  }
  auto passer = v.public_state.spot;
  if (v.memory.tracks.contains(play.receiver))
    passer = v.memory.tracks.at(play.receiver).position;
  else if (v.memory.ball)
    passer = v.memory.ball->position;
  auto look = bearing(sub(passer, b.position));
  auto lead = std::max(std::abs(rad(look - b.gaze.angle)) / k.gaze,
                       std::max(0., std::abs(rad(look - b.torso.angle)) -
                                        k.gaze_range) /
                           k.torso) +
              secs(l.c.clocks(v.self.ratings).sense);
  if (look_epoch != v.clocks.snapped) {
    route_gaze = false;
    look_epoch = v.clocks.snapped;
  }
  bool covered = false, level = false;
  if (!cut && !after_plant) {
    double closest = std::numeric_limits<double>::infinity();
    for (auto &[who, m] : v.memory.tracks)
      if (m.team != v.team) {
        auto delta = horizontal(sub(m.position, b.position));
        // A runner can pass an intermediate waypoint before its clock.
        // Test the mark along the run, never back toward that waypoint.
        auto front = direction(heading, 0);
        auto along = dot(delta, front);
        auto offset = norm(sub(delta, scale(front, along)));
        auto &profile = v.others.at(who);
        auto room = profile.traits[size_t(prism::Speed)].mean *
                    std::max(0., secs(w.opens - now));
        if (offset <= room + b.arm_span / 2 &&
            along <= room + norm(sub(w.place, b.position)) &&
            norm(delta) < closest) {
          closest = norm(delta);
          covered = true;
          level = along <= 0;
        }
      }
  }
  route_gaze |= plant || after_plant || level ||
                (!covered && secs(w.opens - now) <= lead) || now >= w.opens;
  command.gaze = route_gaze ? look : heading;
}
// Compare clear metres on the intended exit. Use one support interval to
// show the cue and one to unwind it. Only the opponent's observed body
// and our estimates enter the comparison.
void Motor::offer(const AthleteView &v,const Limits &k) {
  auto now=v.clocks.now;
  if (!allow_sell || now<offer_after || feet.remaining>footwork::Steps::epsilon || command.drive<=0 ||
      (action.family!=Family::Carry && !(action.family==Family::Run &&
         action.route_seconds>0 && !turning && !through))) return;
  auto &b=v.self.body;
  double speed=norm(horizontal(b.velocity));
  double span=feet.style.quick+(feet.style.long_step-feet.style.quick)*fraction(speed/k.top);
  auto tick=Tick(std::ceil(span*second));

  auto forward=direction(command.direction,0);
  auto aim=action.route_seconds && bend.arrival ? bend.finish : action.target;
  auto exit=axis(horizontal(sub(aim,b.position)));
  double execution=skill(v.self.ratings,Rating::Agility);
  double angle=std::min(k.torso*span, std::numbers::pi/2)*execution;
  if (!angle || norm(exit)==0) return;
  double best=0;
  for (auto &[id,m]:v.memory.tracks) {
    if (m.team==v.team || !m.parts || m.low_profile) continue;
    auto gap=horizontal(sub(m.position,b.position));
    if (dot(gap,forward)<=0) continue;
    auto &other=v.others.at(id);
    double side=other.traits[size_t(prism::Side)].mean;
    double range=norm(gap);
    // Earliest time to cover the gap under our own acceleration,
    // bounded by the available route time. A man starting from rest
    // cannot get there in range/top speed.
    auto run_time=2*range/(speed+std::sqrt(speed*speed+2*k.drive*range));
    double horizon=std::min(std::max(run_time,range/k.top),
                            action.route_seconds && bend.arrival ? secs(bend.arrival)
                                                               : secs(tick+tick));
    if (horizon<span || side<=0) continue;
    auto rel=sub(add(gap,scale(m.velocity,horizon)),scale(exit,speed*horizon));
    double base=norm(rel);
    // A cue cannot affect an opponent unable to contest this path.
    double reach=b.arm_span/2+other.build[1]-other.build[0];
    if (base>reach+side*horizon*horizon/2+(k.top-speed)*horizon) continue;
    double trust=footwork::weight(skill(v.self.ratings,Rating::Anticipation),0,0);
    // Compare a partial show and a full one. The shoulders slew
    // into and out of the cue. They do not spend the entire step
    // at full twist. Integrate the speed cost over that triangle.
    for (double yaw:{-angle,-angle/2,angle/2,angle}) {
      double cost=0,plain=speed,sold=speed;
      constexpr int subdivisions=footwork::Steps::cost_slices;
      const double dt=2*span/subdivisions;
      auto next=[&](double u,double top){
        return u>top ? std::max(top,u-k.brake*dt)
                     : u+command.drive*k.drive*(1-u/top)*dt;
      };
      for(int n=0;n<subdivisions;++n) {
        double t=(n+1./2)*dt;
        double off=std::min(std::abs(yaw),k.torso*std::min(t,2*span-t));
        plain=next(plain,k.top);
        sold=next(sold,k.top*(1-(1-k.shuffle)*off/(std::numbers::pi/2)));
        cost+=(plain-sold)*dt;
      }
      auto lure=sub(direction(command.direction+trust*yaw,0),forward);
      auto displacement=scale(lure,sold*std::min(span,horizon-span));
      double bound=side*span*span/2;
      if (norm(displacement)>bound) displacement=scale(axis(displacement),bound);
      auto after=norm(add(rel,displacement));
      auto risk=[&](double d){return std::max(0.,reach-d);};
      double net=after-base-cost-std::max(0.,risk(after-cost)-risk(base));
      if (net>best) {best=net;sell_yaw=yaw;}
    }
  }
  if (best>0) {
    sell_net+=best;
    sales++;
    selling_until=now+tick;
    offer_after=now+tick+tick;
  }
}

void Motor::track(const prism::AthleteView &v, const League &l, Tick now,
                  const FlightRead *read) {
  // Servo a selected target. Positions here are delivered beliefs, never
  // reconstructed from the arena. A changing heading is not a new intent.
  auto &body = v.self.body;
  const auto limits = l.c.clocks(v.self.ratings);
  matching=false;
  tackle_step.reset();
  const bool safety=action.family==Family::Zone && action.play=="deep";
  Id last;
  if (safety) {
    double depth=-std::numeric_limits<double>::infinity();
    for (auto &[id,t]:v.memory.tracks)
      if (t.team!=v.team && -attack*t.position[0]>depth) {
        last=id;
        depth=-attack*t.position[0];
      }
  }
  if (action.family == Family::Zone && action.play == "deep") {
    Limits k(v.self.ratings, l.p);
    auto delta = horizontal(sub(action.target, body.position));
    auto speed = std::min(k.top, sqrt(2 * k.brake * norm(delta)));
    auto look = v.memory.ball ? v.memory.ball->position : v.public_state.spot;
    command = follow(body, k, scale(axis(delta), speed),
                     sub(look, body.position), false);
  }
  if ((action.reception || action.meaning == Meaning::Pass) && v.memory.ball)
    attention = "ball";
  if (attention == "ball" && v.memory.ball) {
    auto &track = read && read->latest ? *read->latest : *v.memory.ball;
    auto lag = secs(std::max<Tick>(0, v.clocks.now - track.updated));
    auto current = add(track.position, scale(track.velocity, lag));
    command.gaze = bearing(sub(current, body.position));
  }
  for (auto &[id, track] : v.memory.tracks) {
    if (id == attention) {
      auto lag = secs(std::max<Tick>(0, v.clocks.now - track.updated));
      auto current = add(track.position, scale(track.velocity, lag));
      command.gaze = bearing(sub(current, body.position));
    }
    if(id==action.partner && (action.family==Family::Chase ||
        action.family==Family::Contain || action.family==Family::Commit ||
        action.family==Family::Finish)) {
      Limits k(v.self.ratings,l.p);
      auto vel=horizontal(track.velocity);
      auto d=horizontal(sub(add(track.position,scale(vel,secs(std::max<Tick>(0,v.clocks.now-track.updated)))),body.position));
      auto arm=body.standing_reach-body.parts[size_t(Part::LArm)].from[2];
      auto leg=body.parts[size_t(Part::LLeg)];
      auto step=norm(sub(leg.to,leg.from))*(l.law.step_base+l.law.step_balance*skill(v.self.ratings,Rating::Balance));
      bool close=norm(d)<=arm+step;
      // Read the cut from successive sightings and answer where he will
      // be going. Without it the tackler mirrors him one reaction late.
      if(reading!=id) { reading=id; turn={}; last_body=-1; }
      if(last_body>=0 && track.captured>last_body)
        turn=add(scale(turn,1-l.p["cut_mix"]),
                 scale(sub(vel,last_velocity),l.p["cut_mix"]/secs(track.captured-last_body)));
      if(track.captured!=last_body) last_velocity=vel;
      vel=add(vel,scale(turn,l.p["cut_read_s"]));
      last_body=track.captured;
      // Beaten: he has reached our side of the line to the goal.
      bool beaten=d[0]*attack<0 && std::abs(d[0])>body.parts[size_t(Part::Torso)].radius;
      auto offset=action.lane;
      // Leave room to deliver the final step through the actual trunk.
      if(norm(offset)>0)
        offset=scale(offset,fraction((norm(d)-arm-step)/norm(offset)));
      auto wanted=approach(body,k,add(d,offset),vel,beaten,l.p["square_s"],l.p["square_mps"]);
      command=follow(body,k,wanted,d,!beaten && close);
      auto known=v.others.find(id);
      wrap_radius=(known!=v.others.end() && known->second.build[0]>0 ? known->second.build[0] : l.c.avg_height)*l.c.trunk_ratio;
      matching=true;
      if(planted<0 && body.jump==Jump::Grounded && !body.diving && !body.prone){
        // Tackling decides how truly the chest arrives, not just the hands.
        // Use the same torso-local strike coordinates as the hands.
        auto ahead = direction(body.torso.angle, 0);
        Vec across{-ahead[1], ahead[0], 0};
        auto error = scale(add(scale(ahead, strike[0]), scale(across, strike[1])),
                           l.p["chest_error"]);
        tackle_step=step_across(body,add(d,error),vel,step,
            l.p["step_first"]*l.law.step_time,l.p["step_last"]*l.law.step_time);
      }
      action.target=add(body.position,d);
      if ((action.hand==contact::Act::Strip || action.hand==contact::Act::Punch) && v.memory.ball)
        action.height=v.memory.ball->position[2];
      continue;
    }
    if ((id == action.partner && action.family == Family::Mark) ||
        (safety && id==last)) {
      Limits k(v.self.ratings, l.p);
      auto man = racer(track, v.others.at(id));
      if (read_chest && track.shoulder && norm(horizontal(man.velocity))) {
        auto a=bearing(man.velocity);
        auto w=footwork::weight(skill(v.self.ratings, Rating::Anticipation),
                               v.others.at(id).distrust, square(track.shoulder_sd));
        man.velocity=scale(direction(a+w*rad(*track.shoulder-a),0),
                           norm(horizontal(man.velocity)));
      }
      matching=true;
      if (track.captured!=cover_seen || feet.count!=cover_step || cover_id!=id ||
          cover_deep!=safety) {
        cover_seen=track.captured;
        cover_step=feet.count;
        cover_id=id;
        cover_deep=safety;
        cover_command=cover_feet(l,body,k,limits,man,attack,std::max(0.,feet.remaining),
            v.public_state.tackles,secs(v.clocks.drive),safety,action.target,cover_request);
      }
      // Keep the gait choice, never the signed one-tick throttle.
      command=follow(body,k,cover_request,sub(man.pos,body.position),false);
      command.mode=cover_command.mode;
      command.torso=cover_command.torso;
      if(safety && v.memory.ball)
        command.gaze=bearing(sub(v.memory.ball->position,body.position));
      last_body = track.captured;
      continue;
    }
    if (id != action.partner || track.captured <= last_body)
      continue;
    last_body = track.captured;
    // During wind-up preserve the solved, signalled palm point.
    // A fresh body-centre extrapolation would erase the route and depth.
    if (action.family == Family::Pass)
      continue;
    bool strike_action = action.family == Family::Finish ||
                         action.family == Family::Block ||
                         action.family == Family::Shed;
    if (strike_action || action.family == Family::Chase ||
        action.family == Family::Mark || action.family == Family::Commit) {
      if (action.family == Family::Finish && now < engage &&
          !limits.may_revise(now, engage))
        continue;
      auto lead = secs(limits.sense);
      Vec aim_at =
          add(track.position,
              scale(track.velocity, lead + secs(v.clocks.now - track.updated)));
      if (action.hand == contact::Act::Strip ||
          action.hand == contact::Act::Punch) {
        if (v.memory.ball)
          action.height = v.memory.ball->position[2];
      }
      aim_at[2] = action.target[2];
      action.target = aim_at;
      oncoming = horizontal(track.velocity);
      command.direction = command.torso =
          bearing(sub(action.target, body.position));
    }
  }
  if (action.route_seconds > 0)
    run_route(v, l, Limits(v.self.ratings, l.p), action.play);
  if (action.route_seconds>0 || action.family==Family::Carry) offer(v, Limits(v.self.ratings,l.p));
  // A catch or swat has the same forearm as a block. Foot steering
  // cannot retract it. Anticipate a standing head inside the sweep
  // through one arm slew, using only a delivered build and track.
  guard_reach = false;
  if (l.avoidance && action.contest != Action::Leave && !body.diving &&
      body.jump == Jump::Grounded) {
    auto arm = body.parts[size_t(Part::LArm)].from;
    auto length = body.standing_reach - arm[2];
    auto horizon = length / l.c.palm_speed;
    auto path = horizontal(sub(aim, body.position));
    path = scale(axis(path), std::min(length, norm(path)));
    for (auto &[id, m] : v.memory.tracks) {
      if (m.low_profile)
        continue;
      auto build = v.others.find(id);
      auto height = build != v.others.end() && build->second.build[0] > 0
                        ? build->second.build[0]
                        : l.c.avg_height;
      auto lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
      auto delta = horizontal(
          add(sub(m.position, body.position), scale(m.velocity, lag)));
      auto relative = horizontal(sub(m.velocity, body.velocity));
      auto head = m.position[2] + height * l.c.shoulder;
      double uncertainty = std::sqrt(m.variance[0] + m.variance[1]);
      double width =
          std::abs(arm[1]) + (height + body.height) * l.c.arm_ratio;
      if (norm(delta) > length + 2 * width + norm(relative) * horizon)
        continue;
      auto closing = sub(path, scale(relative, horizon));
      auto t = dot(closing, closing)
                   ? fraction(dot(delta, closing) / dot(closing, closing))
                   : 0;
      double high = std::max(body.position[2] + arm[2], aim[2]);
      if (high >= head - width && norm(sub(delta, scale(closing, t))) <=
                                      width + std::min(width, uncertainty)) {
        guard_reach = true;
        break;
      }
    }
  }
  // Hold the hands low through a screened approach. This test only
  // consumes delivered tracks, including the opponent's posture.
  strike_clear = true;
  if (action.family == Family::Block || action.family == Family::Shed ||
      action.family == Family::Finish) {
    auto path = horizontal(sub(action.target, body.position));
    for (auto &[id, m] : v.memory.tracks) {
      if (id == action.partner) {
        if (m.low_profile)
          strike_clear = false;
        continue;
      }
      auto offset = horizontal(sub(m.position, body.position));
      auto t =
          dot(path, path) ? fraction(dot(path, offset) / dot(path, path)) : 0.;
      auto inside = norm(sub(offset, scale(path, t)));
      if (inside <= (body.height + l.c.avg_height) *
                        (l.c.trunk_ratio + l.p["shoulder_width"] / 2))
        strike_clear = false;
    }
  }
  // The normal steering loop cannot change the direction of a
  // planted step or dive. Recheck the swept envelope at the last
  // reversible instant. A blocked approach continues on foot.
  if (l.avoidance && (action.lunge || action.dive) && launch >= 0 &&
      launch <= now) {
    auto path = horizontal(sub(aim, body.position));
    auto duration = action.dive
                        ? std::sqrt(2 *
                                    (body.com_height -
                                     body.parts[size_t(Part::Torso)].radius) /
                                    l.law.g)
                        : l.law.step_time;
    auto reach = action.dive ? body.standing_reach - body.com_height : 0.;
    auto length = norm(path);
    auto swept =
        scale(axis(path), action.dive ? std::max(length, reach) : length);
    auto blocked = [&](const prism::Motion &m, double height) {
      auto velocity = horizontal(m.velocity);
      auto origin = add(
          horizontal(sub(m.position, body.position)),
          scale(velocity, secs(std::max<Tick>(0, v.clocks.now - m.updated))));
      auto relative = sub(swept, scale(velocity, duration));
      auto t = dot(relative, relative)
                   ? fraction(dot(origin, relative) / dot(relative, relative))
                   : 0;
      // Sweep through the landing, allowing for track uncertainty
      // and the far end of an outstretched body. Radar has no pose.
      double lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
      double radius = (height + body.height) *
                      (l.p["shoulder_width"] / 2 + l.c.trunk_ratio);
      double var = 0;
      for (int i = 0; i < 2; ++i)
        var +=
            m.variance[i] + square(lag + duration * t) * m.velocity_variance[i];
      radius += std::min(height, std::sqrt(var));
      if (m.low_profile || m.team.empty())
        radius += height * std::max(body.com_height / body.height,
                                    1 - body.com_height / body.height);
      return norm(sub(origin, scale(relative, t))) <= radius;
    };
    for (auto &[id, m] : v.memory.tracks) {
      auto k = v.others.find(id);
      if (blocked(m, k != v.others.end() && k->second.build[0] > 0
                         ? k->second.build[0]
                         : l.c.avg_height))
        launch = -1;
    }
    for (auto &r : v.memory.radar)
      if (blocked(r, l.c.avg_height))
        launch = -1;
  }
  if (action.contest == Action::Leave || !v.memory.ball)
    return;
  auto &m =
      read && read->latest && read->latest->captured == v.memory.ball->captured
          ? *read->latest
          : *v.memory.ball;
  if (action.meaning == Meaning::Pass) {
    if (m.captured <= v.clocks.now - (now - hands_since))
      return;
    // A warning predicts arrival, not release. A newly observed ball
    // still near the sender must not drag the receiver off his route.
    if (!sighted && now < meeting) {
      auto eta = secs(meeting - now);
      // Optical height noise can put the estimated centre under the turf.
      // The warning check must use the same admissible state as interception.
      auto position = m.position;
      position[2] = std::max(position[2], l.flight.material.diameter / 2);
      auto projected = l.table.advance({position, m.velocity, m.spin}, eta);
      if (norm(sub(projected.p, aim)) > norm(sub(m.position, aim)) &&
          dot(sub(aim, m.position), m.velocity) <= 0)
        return;
    }
    // A visible, still carried ball is not a flight. Preserve the
    // announced point while the thrower loads.
    for (auto &[id, t] : v.memory.tracks)
      if (id == action.partner &&
          norm(sub(m.velocity, t.velocity)) * secs(limits.sense) <=
              std::sqrt(m.variance[0] + m.variance[1] + t.variance[0] +
                        t.variance[1]) &&
          distance(t.position, m.position) < body.arm_span / 2)
        return;
    sighted = true;
  }
  if (m.captured == last_sample)
    return;
  last_sample = m.captured;
  auto timing = l.c.clocks(v.self.ratings);
  // Once an interception has passed, its reflex deadline cannot
  // hold the arms until the next policy tick. Track a later contact
  // on the same ball. A fresh command still needs the full lead.
  if (now <= meeting && !timing.may_revise(now, meeting))
    return;
  auto &b = v.self.body;
  double lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
  State s{m.position, m.velocity, m.spin};
  s.p[2] = std::max(s.p[2], l.flight.material.diameter / 2);
  double dt = now > meeting ? secs(timing.cadence) : secs(meeting - now);
  // The same path motor runs on truth in the vacuum lab. At run time
  // only the fused estimate is propagated, including any predicted bounce.
  thread_local std::vector<State> path;
  path.clear();
  State x=l.table.advance(s,lag);
  double until=std::max(dt,secs(timing.cadence))+secs(timing.sense);
  for(int j=0;j*l.law.dt<=until;++j) {
    path.push_back(x);
    x=l.flight.advance(x,l.law.dt);
  }
  auto match=receive_path(b,l,path,action.hands,action.request.left,true);
  // A late frame cannot cancel the stroke already in progress
  // when there is no longer time to replace it.
  if (palm_normal != Vec{} && meeting >= now && !timing.may_revise(now, meeting))
    return;
  palm_normal={};
  if(match && timing.may_revise(now,now+Tick(match->index)*ms)){
    meeting=now+Tick(match->index)*ms;
    aim=match->point;
    incoming_path=match->incoming;
    palm_normal=match->facing;
    if(launch>=now && timing.may_revise(now,launch)) launch=-1;
  }else{
    // Continue toward the announced spot until within arm reach.
    auto at=l.table.advance(s,lag+dt);
    incoming_path=sub(at.v,b.velocity);
    aim=at.p;
  }
  if (launch < 0 || (now <= launch && timing.may_revise(now, launch))) {
    action.target = aim;
    if (action.jump && launch >= now) {
      double rise = std::max(0., aim[2] - b.standing_reach);
      double peak = rated(l.p, Rating::Jump, skill(v.self.ratings, Rating::Jump));
      double air = std::sqrt(2 * peak / l.flight.gravity) -
                   std::sqrt(2 * std::max(0., peak - rise) / l.flight.gravity);
      launch = std::max(now, meeting - Tick(std::llround(air * second)));
    }
  }
}
void Motor::place(Body &b, Tick now, const League &l) {
  bool engaged = action.contest != Action::Leave && now >= hands_since;
  if (arms_set) {
    palms.active = false;
    return;
  }
  // A neutral runner does not run with both arms at full overhead
  // extension. Fold idle hands towards the hip line with the same
  // actuator. An inactive palm grants neither a set nor a touch.
  if (!engaged && action.contest == Action::Leave && b.pose == Pose::Empty &&
      !b.diving && !b.prone && b.jump == Jump::Grounded) {
    auto rest = palms;
    rest.error = {};
    auto hip = b.parts[size_t(Part::LLeg)].from;
    auto ready = add(b.position, scale(direction(b.torso.angle, 0),
                                       b.parts[size_t(Part::Torso)].radius));
    ready[2] += hip[2];
    Handling{l.p}.place(b, rest, ready, true, l.law.dt, l.c.palm_speed);
    palms.active = false;
    return;
  }
  // Aim in shoulder space, allowing for progress during the next slew.
  auto target = aim;
  if (engaged && now < meeting && !b.diving) {
    auto dt = secs(meeting - now);
    // Predict the shoulder under an already ordered brake. Linear
    // extrapolation used to pull the hands back through the torso.
    auto speed = norm(horizontal(b.velocity));
    if (command.drive < 0 && speed > 0) {
      auto brake = brake_capacity;
      if (brake > 0) {
        dt = std::min(dt, speed / brake);
        dt *= 1 - brake * dt / (2 * speed);
      }
    }
    auto shift = scale(horizontal(b.velocity), dt);
    target = sub(target, shift);
  }
  if (engaged && !sighted && action.meaning == Meaning::Pass && !b.diving &&
      !b.prone) {
    // Prepare in the incoming half of the shoulder workspace. The
    // announced point is world fixed, so it can pass behind the chest
    // as the receiver runs. A warning conveys no flight measurement.
    auto front = direction(command.gaze, 0);
    auto arm = b.parts[size_t(Part::LArm)].from;
    auto length = (b.standing_reach - arm[2]) * (1 - l.c.hand_share / 2);
    auto depth =
        std::sqrt(std::max(0., square(length) - square(arm[1]) -
                                   square(target[2] - b.position[2] - arm[2])));
    auto offset = dot(front, sub(target, b.position));
    // Once acquired, the interception solver already selected
    // the incoming leg. Re-clamping its solution to an infinite
    // chest plane would push even overhead catches off the arc.
    auto minimum = std::min(depth, b.parts[size_t(Part::Torso)].radius +
                                       l.flight.material.diameter / 2);
    target = add(target, scale(front, std::max(0., minimum - offset)));
  }
  if (guard_reach && engaged && !b.diving) {
    // Fold toward the midline without resetting the set, changing
    // the chosen action or skipping a segment/capture test.
    target = b.position;
    target[2] += b.parts[size_t(Part::LLeg)].from[2];
  }
  auto incident = norm(incoming_path) ? incoming_path : action.arrival_velocity;
  Vec facing =
      norm(incident) ? scale(unit(incident), -1) : direction(command.gaze, 0);
  if(norm(palm_normal)) facing=palm_normal;
  // Scoop under the incoming side. The wrist trails above the ball;
  // pointing straight forward consumes the hand length horizontally.
  if (b.stoop && engaged && target[2] < b.eye_height) {
    auto down = sub(target, b.position);
    down[2] -= b.parts[size_t(Part::LArm)].from[2];
    auto vertical = Vec{0,0,-1};
    if (down[2] < 0 && facing[2] >= 0) facing=unit(add(facing,vertical));
  }
  // Wrist trails above and downstream of the ball. Turn the palm
  // into the approach relative to the hand, not the centre of mass.
  const bool scoop=engaged && b.stoop && !b.diving &&
      aim[2] <= b.position[2]+l.flight.material.diameter;
  // Sweep in with a ball on the turf. Each look moves the aim a little.
  // Spending the arm's whole speed on that is a flinch that turns the palm.
  double pace=l.c.palm_speed;
  if (scoop && palms.active) {
    Attempt set{Action::Catch,Hold::Two};
    set.placed=true;
    double gap=0;
    for (const auto &arm : Handling{l.p}.arms(b,set))
      gap=std::max(gap,norm(sub(target,scale(add(arm.wrist,arm.tip),1./2))));
    pace=std::min(pace,gap/std::max(l.law.dt,secs(meeting-now)));
  }
  Handling{l.p}.place(b, palms, target, engaged, l.law.dt, pace, facing);
  if(scoop) {
    Attempt set{Action::Catch,Hold::Two};
    set.placed=true;
    auto reach=Handling{l.p}.arms(b,set);
    for (int i=0;i<2;i++) {
      // The motor knows its own hand velocity. Read no world ball.
      auto oppose=sub(sub(reach[i].velocity,b.velocity),incident);
      if (norm(oppose))
        b.parts[size_t(i?Part::RHand:Part::LHand)].palm_normal=unit(oppose);
    }
  }
}
Attempt Motor::attempt(const Body &b) const {
  return {action.contest,
          action.hands,
          hands_since,
          sighted,
          b.right_pinned ||
              (!b.left_pinned &&
               dot(sub(aim, b.position),
                   direction(b.torso.angle + std::numbers::pi / 2, 0)) < 0),
          aim,
          norm(sub(aim, b.position)) ? unit(sub(aim, b.position))
                                     : direction(b.torso.angle, 0),
          {},
          true};
}
} // namespace cx::decision
