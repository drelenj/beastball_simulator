#include "cx/meeting.hpp"
#include "lanes.hpp"
#include "menu.hpp"
#include "throw_motor.hpp"
namespace cx::decision {
// Use the observer's own dimensionless COM fraction as the anatomy
// prior. No exact torso or joint locations of the opponent are available.
double Search::dive_time(const TrackView &op) const {
  auto fall = op.build[0] *
              std::max(0., a.body.com_height / a.body.height - l.c.trunk_ratio);
  return std::sqrt(2 * fall / l.flight.gravity);
}
// For each defender project once into the frame of the catch zone.
// Neither the target clock nor the approach to it depends on the arc.
void Search::prepare(Vec aim) {
  if (pool.prepared && pool.last_aim == aim)
    return;
  pool.last_aim = aim;
  pool.prepared = true;
  pool.approaches.clear();
  pool.vectorized = false;
#ifdef CX_PACKED_LANES
  pool.vectorized = !l.exact && packed::available();
  if (pool.vectorized && pool.packs.empty()) {
    size_t count = 0;
    for (auto &op : people)
      if (!op.own && op.active) {
        auto j = count++ % Column{}.size();
        if (!j)
          pool.packs.emplace_back();
        auto &b = pool.packs.back();
        auto &r = op.run;
        b.x[j] = r.pos[0];
        b.y[j] = r.pos[1];
        b.z[j] = r.pos[2];
        b.vx[j] = r.velocity[0];
        b.vy[j] = r.velocity[1];
        b.vz[j] = r.velocity[2];
        b.k[j] = r.top ? r.drive / r.top : 0;
        b.top[j] = r.top;
        b.side[j] = r.side;
        b.brake[j] = r.brake;
        b.variance[j] = op.variance;
        b.uncertainty[j] = r.uncertainty;
        b.reach[j] = op.reach;
        b.high[j] = op.build[1];
        b.low[j] = op.build[1] - 2 * op.reach;
        b.fall[j] = dive_time(op);
        b.lift[j] = std::sqrt(2 * op.jump / l.flight.gravity);
        b.leap[j] = std::sqrt(2 * op.jump * l.flight.gravity);
        b.catching[j] = op.catching;
        b.palm_var[j] = l.c.placement_variance(op.catching);
        b.zvar[j] = square(l.c.reach_error * op.build[1]);
      }
  }
#endif
  for (auto &op : people)
    if (!op.own && op.active) {
      auto &r = op.run;
      auto d = horizontal(sub(aim, r.pos));
      auto u = axis(d);
      auto v = horizontal(r.velocity);
      auto start = dot(v, u);
      auto turn = r.side ? norm(sub(v, scale(u, start))) / r.side : 0;
      pool.approaches.push_back(
          {&op, start, turn, norm(d), r.top ? r.drive / r.top : 0});
    }
}
// Adjacent launches are independent columns. Each still sees each
// defender in the original order. This max also prices loose recovery.
void Search::batch(const Proposal *plans, size_t n) {
  auto &columns = pool.passages;
  columns.resize(n);
  auto accel = [&](Vec v, Vec w) { return l.flight.acceleration(v, w); };
  for (size_t i = 0; i < n; i++) {
    auto &c = columns[i];
    auto &plan = plans[i];
    auto &d = plan.launch;
    c.near = c.keeper = c.block = c.secured = c.weight = 0;
    c.survival = 1;
    c.lost = plan.end.p;
    auto arm = unit(d.relative);
    auto side = Vec{-arm[1], arm[0], 0};
    auto pitch = add(scale(axis(arm), -arm[2]), Vec{0, 0, norm(side)});
    auto angular = norm(d.relative) * d.sigma_angle;
    c.innovations = {scale(side, angular), scale(pitch, angular),
                     scale(arm, d.sigma_speed)};
    c.initial[0] = accel(d.world, d.spin);
    if (plan.arc == Arc::Bounce)
      c.initial[1] = accel(plan.hit.after.v, plan.hit.after.spin);
  }
  for (const auto &a : pool.approaches) {
    auto &op = *a.actor;
    for (size_t i = 0; i < n; i++) {
      auto &near = columns[i].near;
      if (near >= 1)
        continue;
      double margin = op.reach + a.at(plans[i].elapsed + cadence) - a.range;
      // A negative margin has a CDF no greater than a half.
      if (margin < 0 && near >= 1. / 2)
        continue;
      near = std::max(near, probability(margin, op.projected.sd));
    }
  }
#ifdef CX_PACKED_LANES
  if (pool.vectorized) {
    size_t first = 0;
    for (auto &pack : pool.packs) {
      // Keep one defender block hot across every launch in this batch.
      for (size_t j = 0; j < n; ++j) {
        auto &c = columns[j];
        if (c.survival == 0)
          continue;
        auto &plan = plans[j];
        auto &hit = plan.hit;
        auto elapsed = plan.elapsed - plan.flight;
        bool bounce = plan.arc == Arc::Bounce;
        packed::ResultBlock result{};
        for (int i = 0; i <= int(bounce); ++i) {
          auto start = i ? hit.after : plan.launch.ball();
          bool first_leg = !i && bounce;
          auto delta =
              horizontal(sub(first_leg ? hit.before.p : plan.end.p, start.p));
          packed::project(l, pack, start, delta, c.initial[i], elapsed,
                          i ? hit.time : 0, first_leg ? hit.time : plan.flight,
                          i != 0, first_leg, grow, c.innovations,
                          i ? &hit : nullptr, result);
        }
        for (size_t k = 0;
             k < Column{}.size() && first + k < pool.approaches.size(); k++) {
          if (result.hazard[k] > 0)
            c.account(*pool.approaches[first + k].actor, result.hazard[k],
                      result.grip[k], {result.x[k], result.y[k], result.z[k]});
        }
      }
      first += Column{}.size();
    }
  }
#endif
}
double through_mouth(const League &l, Vec aperture, double radius,
                     double lateral, double vertical, double cross) {
  auto &directions = l.disk_angles;
  auto tail = [](double r) {
    auto exponent = square(r) / 2;
    return exponent > std::numeric_limits<double>::max_exponent
               ? 0.
               : decay(exponent);
  };
  // The two edges of a semicircle are not independent. A large
  // vertical error cannot both clear the floor and fit below the
  // arch. Cholesky-transform standard polar rays to the crossing
  // plane, clipping each ray to both constraints before integrating.
  auto sy = std::sqrt(lateral);
  auto slope = sy ? cross / sy : 0.;
  auto sz = std::sqrt(std::max(0., vertical - square(slope)));
  double on = 0;
  unsigned rays = 0;
  for (auto node : directions) {
    for (double x : {-std::sqrt(node), std::sqrt(node)})
      for (double y : {-std::sqrt(1 - node), std::sqrt(1 - node)}) {
        ++rays;
        auto dy = sy * x, dz = slope * x + sz * y;
        auto speed2 = square(dy) + square(dz);
        auto c = dot(aperture, aperture) - square(radius);
        if (!speed2) {
          on += c <= 0 && aperture[2] >= 0;
          continue;
        }
        auto b = aperture[1] * dy + aperture[2] * dz;
        double disc = square(b) - speed2 * c;
        if (disc <= 0 || (!dz && aperture[2] < 0))
          continue;
        double lo = std::max(0., (-b - std::sqrt(disc)) / speed2);
        double hi = (-b + std::sqrt(disc)) / speed2;
        if (dz < 0)
          hi = std::min(hi, -aperture[2] / dz);
        if (dz > 0)
          lo = std::max(lo, -aperture[2] / dz);
        if (hi > lo)
          on += tail(lo) - tail(hi);
      }
  }
  return on / rays;
}
void Search::deliver(Passage &c, Option &o, const Delivery &d, const State &end,
                     double total, double error, Vec target, const TrackView *t,
                     const std::vector<Impact> &hits) {
  auto u = horizontal(sub(end.p, d.point));
  double range = norm(u), elapsed = total - o.flight;
  double deviation =
      quadrature(d.sigma_angle * range, d.sigma_speed * o.flight);
  auto &[near, survival, keeper, block, secured, weight, lost, innovations,
         initial] = c;
  // Price target dispersion with paired angular and speed innovations.
  // The two delivered speeds can differ asymmetrically at the ceiling.
  // Propagate through drag, spin and any intervening impact, once per
  // launch. Earlier lane crossings still use the local linearization.
  // Speech is heard where the athletes are when the call finishes.
  // Integrate hearing over delivered evidence, never delivery receipts.
  auto hearing = [&](const TrackView &player) {
    if (self.silent) return 0.;
    auto when=pool.voice_offset(v,self,player.id)+secs(Tick(l.c.say_ms)*ms);
    if (when>=total) return 0.;
    auto separation=sub(player.run.pos,here);
    auto drift=sub(player.run.velocity,own.velocity);
    return l.c.audible(norm(add(horizontal(separation),scale(horizontal(drift),when))));
  };
  auto endpoint=innovations;
  if(t){
    auto speed=norm(d.relative);
    auto sigma=d.sigma_angle;
    for(size_t i=0;i<endpoint.size();i++){
      auto sample=[&](double sign){
        auto yaw=o.request.azimuth+(i==0?sign*sigma:0);
        auto pitch=o.request.elevation+(i==1?sign*sigma:0);
        auto v=i==2?std::clamp(speed+sign*d.sigma_speed,0.,d.arm_limit):speed;
        State perturbed{d.point,add(sub(d.world,d.relative),scale(direction(yaw,pitch),v)),d.spin};
        return l.table.advance(perturbed,o.flight).p;
      };
      endpoint[i]=scale(sub(sample(1),sample(-1)),1./2);
    }
  }
  auto errors = [&](double span) {
    if(t && span==o.flight) return endpoint;
    auto x = innovations;
    for (auto &dv : x) {
      if (hits.empty() || span <= hits[0].time) {
        dv = scale(dv, span);
        continue;
      }
      auto &bounce = hits.front();
      auto in = bounce.before.v, out = bounce.after.v;
      double after = span - bounce.time;
      auto dx = scale(dv, bounce.time);
      double dt = in[2] ? -dx[2] / in[2] : 0;
      // A change of incidence shifts both time and vertical speed
      // at the floor. Compare the two paths at equal absolute time.
      dx = add(dx, scale(sub(in, out), dt));
      auto impulse = scale(horizontal(dv), l.flight.material.horizontal);
      impulse[2] = -l.flight.material.restitution * dv[2] +
                   (1 + l.flight.material.restitution) * l.flight.gravity * dt;
      dv = add(dx, scale(impulse, after));
    }
    return x;
  };
  // Polar quadrature in standard normal coordinates. Uniform angle,
  // exact radial integral. Avoid assigning unit hit probability to a
  // narrow ellipse with one very long axis.
  auto &directions = l.disk_angles;
  auto capture = [&](State sample, double span, const TrackView &player) {
    auto relative = sub(sample.v, player.run.velocity);
    double speed = norm(relative);
    // At the release plane the launch displacement vanishes but the
    // defender's independent palm-placement variance is still present.
    // Integrate the same nodes as the packed solver, including span zero.
    double hit = 0;
    {
      auto tangent = speed ? scale(relative, 1 / speed) : Vec{};
      // Principal variances follow from the trace and determinant.
      // Cauchy-Binet avoids constructing a basis for the transverse plane.
      auto displacement = errors(span);
      double det = 0, trace = 0;
      for (size_t i = 0; i < displacement.size(); i++) {
        auto a = displacement[i],
             b = displacement[(i + 1) % displacement.size()];
        Vec area{a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
                 a[0] * b[1] - a[1] * b[0]};
        det += square(dot(tangent, area));
        trace += square(norm(sub(a, scale(tangent, dot(a, tangent)))));
      }
      double spread = std::sqrt(std::max(0., square(trace / 2) - det));
      // Integrate the expected information of each usable observation
      // in the two transverse directions, in the flight endpoint frame.
      // Receiver can adjust the run until the reaction deadline and
      // the palms until the last motor revision. No hidden ratings.
      auto frame=l.c.sense_ms*ms/double(second);
      double focus=t==&player ? hearing(player) : 1;
      double information=0;
      // A rebound invalidates pre-impact sighting innovations. The
      // first measurement is delivered only after phase + sensor delay.
      double leg_start=hits.empty() || span<=hits.front().time?0:hits.front().time;
      // The target is not self. Integrate at league-average Reflex.
      double lag=l.c.reflex*(1-l.c.centre)*ms/second;
      double slew=0;
      for(double seen=leg_start+frame/2;seen+frame+lag<=span;seen+=frame){
        double lead=span-seen;
        double available=lead-frame;
        double sinceSight=seen-leg_start-frame/2;
        double watched=focus+(1-focus)*fraction((sinceSight-frame)/(l.c.response_ms*ms/second));
        auto precision=1-watched+watched*l.p["k_fix"];
        auto measurement=square(lead*precision)*
             (square(speed*l.c.bearing_sd)+square(l.c.velocity_floor+l.c.velocity_share*norm(sample.v)));
        if(measurement>0)information+=1/measurement;
        slew=std::max(slew,l.c.palm_speed*available);
      }
      const double placement = l.c.placement_variance(player.catching);
      for (double w : directions) {
        auto variance = trace / 2 + spread * (2 * w - 1);
        if (information>0) {
          double residual=std::max(0.,std::sqrt(variance)-slew);
          variance=std::max(square(residual),variance/(1+variance*information));
        }
        variance += placement;
        hit += variance > 0
                   ? 1 - decay(std::min(
                             double(std::numeric_limits<double>::digits),
                             square(l.c.two_window) / (2 * variance)))
                   : 1.;
      }
      hit /= directions.size();
    }
    auto secure = [&](double share) {
      double capacity = std::max(std::numeric_limits<double>::epsilon(),
                                 player.catching * share);
      if (l.exact)
        return Handling{p}.probability(speed, capacity);
      double z = (speed - capacity) / (l.c.catch_width * capacity),
             e = decay(std::abs(z));
      return (z > 0 ? e : 1.) / (1 + e);
    };
    // Given the observed cue and commitment at this instant, readiness
    // is a point prior. Unknown hand alignment remains integrated above.
    bool set = elapsed + span >= l.c.set_s;
    if (t == &player) {
      // For the warned target a flight too short to deliver a frame
      // cannot supply the sighting needed for a fully set catch.
      auto frame = l.c.sense_ms * ms / double(second);
      // A catch before the impact has the entire launch leg in view.
      auto leg = span - (hits.empty() || span <= hits.front().time
                             ? 0 : hits.front().time);
      auto sight = fraction((leg - frame) / frame);
      auto speech = (l.c.say_ms + l.c.response_ms) * ms / double(second) +
                    pool.voice_offset(v,self,player.id);
      auto notified =
          hearing(player);
      auto ready =
          notified * fraction((elapsed + span - speech - l.c.set_s) / frame) +
          (1 - notified) * fraction((span - frame - l.c.set_s -
                                     l.c.response_ms * ms / double(second)) /
                                    frame);
      auto prepared = sight * ready;
      return std::pair(hit, prepared * secure(1) +
                                (1 - prepared) * secure(l.c.unset_share));
    }
    LaneLaw grip{1, set ? secure(1) : 0, set ? 0 : secure(l.c.unset_share)};
    return std::pair(hit, grip.secure({1, double(set)}));
  };
  if (!pool.vectorized) {
    for (auto &race : pool.approaches) {
      if (survival == 0)
        break;
      auto &op = *race.actor;
      double hazard = 0, grip = 0;
      State start = d.ball();
      double from = 0;
      Vec position{};
      for (size_t i = 0; i <= hits.size(); ++i) {
        double until = i == hits.size() ? o.flight : hits[i].time;
        auto delta = horizontal(
            sub(i == hits.size() ? end.p : hits[i].before.p, start.p));
        double f = dot(delta, delta)
                       ? fraction(dot(sub(op.run.pos, start.p), delta) /
                                  dot(delta, delta))
                       : 0;
        auto span = f * (until - from);
        // Flight::free uses the same first derivative for every observer
        // on a leg. Share it across the threat projections.
        auto sample = start;
        if (l.exact || i >= initial.size())
          sample = l.flight.free(start, span);
        else {
          auto mid = add(start.v, scale(initial[i], span / 2));
          sample.p = add(start.p, scale(mid, span));
          auto a = l.flight.acceleration(mid, start.spin);
          sample.v = add(start.v, scale(a, span));
        }
        auto point = sample.p;
        double at = elapsed + from + span;
        // A defender cannot respond to the direction of the throw
        // before seeing it. Ball travel and recovery use separate clocks.
        double response = std::max(
            0., from + span - (l.c.sense_ms + l.c.response_ms) * ms / second);
        auto origin = add(op.run.pos, scale(op.run.velocity, at - response));

        // Uncommanded intent drift accrues before reaction. In the
        // conditional race that follows we integrate the pursuit action,
        // not a second independent random acceleration on top of it.
        double blind = at - response;
        double sd =
            quadrature(op.variance, quadrature(op.run.uncertainty * at,
                                               grow * blind * blind / 2));
        double reach = op.reach + travel(op.run, sub(point, origin), response);
        // The height factor is in [0,1]. A smaller horizontal probability
        // cannot increase this defender's maximum across legs.
        double horizontal_chance =
            probability(reach - distance(point, origin), sd);
        // With chance bounded by p, downstream multiplications are
        // monotone in [0,1]. A defender whose largest possible stopped
        // mass is absorbed in BOTH sums, cannot win the location argmax,
        // and cannot change survival has no effect on this leg.
        auto inert = [&](double p) {
          return absorbed(p, hazard, survival, weight,
                          op.keeper ? keeper : block, secured);
        };
        if (!inert(horizontal_chance)) {
          auto jump = op.jump;
          auto lift =
              std::min(response, std::sqrt(2 * jump / l.flight.gravity));
          double vertical =
              op.build[1] + lift * (std::sqrt(2 * jump * l.flight.gravity) -
                                    l.flight.gravity * lift / 2);
          // Lower as well as upper reach matters for a dipping bounce.
          double low =
              response >= dive_time(op) ? 0 : op.build[1] - 2 * op.reach;
          // At the floor itself height is fixed. Else use transverse
          // uncertainty at the plane through this point, not speed error
          // along the trajectory.
          double z_var = square(l.c.reach_error * op.build[1]);
          if (!(i && f == 0) && !(i < hits.size() && f == 1)) {
            auto normal = axis(sample.v);
            auto along = dot(sample.v, normal);
            for (auto dx : errors(from + span))
              z_var += square(
                  dx[2] - (along ? sample.v[2] * dot(dx, normal) / along : 0));
          }
          double height_sd = std::sqrt(z_var);
          auto chance = horizontal_chance *
                        fraction(probability(vertical - point[2], height_sd) +
                                 probability(point[2] - low, height_sd) - 1);
          if (!inert(chance)) {
            auto [touch, success] = capture(sample, from + span, op);
            chance *= touch;
            if (chance > hazard) {
              grip = success;
              hazard = chance;
              position = point;
            }
          }
        }
        if (i < hits.size()) {
          start = hits[i].after;
          from = until;
        }
      }
      c.account(op, hazard, grip, position);
    }
  }
  // Residual body contact conditional on surviving the active hand windows.
  // Project the nearest horizontal meeting on each ballistic leg. Resolve
  // transverse miss and height separately at the resulting flight time.
  if (l.solid) {
    for (auto &op : people) {
      if (!survival)
        break;
      if (&op == t)
        continue;
      double hazard = 0, from = 0;
      State start = d.ball();
      Vec at{};
      for (size_t leg = 0; leg <= hits.size(); leg++) {
        double length = (leg == hits.size() ? o.flight : hits[leg].time) - from;
        if (length <= 0)
          break;
        auto x = leg == hits.size() ? end.p : hits[leg].before.p;
        auto centre = add(op.run.pos, scale(op.run.velocity, elapsed + from));
        auto delta =
            horizontal(sub(sub(x, start.p), scale(op.run.velocity, length)));
        double f =
            dot(delta, delta)
                ? fraction(dot(sub(centre, start.p), delta) / dot(delta, delta))
                : 0;
        double time = length * f, age = elapsed + from + time;
        auto ball = l.flight.free(start, time);
        auto body = add(centre, scale(op.run.velocity, time));
        double radius =
            op.build[0] * l.c.trunk_ratio + l.flight.material.diameter / 2;
        double sd =
            quadrature(quadrature(op.variance, op.run.uncertainty * age),
                       quadrature(grow * age * age / 2,
                                  deviation * (from + time) / o.flight));
        double z = quadrature(l.c.reach_error * op.build[0],
                              deviation * (from + time) / o.flight);
        double q = silhouette(l, distance(ball.p, body), ball.p[2] - body[2],
                              op.build[0], op.build[1], radius, sd, z);
        // The same arrival that brings hands into the lane can also put
        // the trunk across it. Previously the residual body forecast
        // extrapolated the pre-release velocity even for a planned Meet.
        // As for hand contact, take the best reachable point per opponent,
        // then price the silhouette conditional on reaching that point.
        double span = from + time;
        double response = span - (l.c.sense_ms + l.c.response_ms) * ms / second;
        if (!op.own && op.active && response > 0) {
          auto origin = add(op.run.pos, scale(op.run.velocity, age - response));
          double margin = travel(op.run, sub(ball.p, origin), response) -
                          distance(ball.p, origin);
          double uncertainty =
              quadrature(op.variance, quadrature(op.run.uncertainty * age,
                                                 grow * (age - response) *
                                                     (age - response) / 2));
          double arrive = probability(margin, uncertainty);
          if (arrive > q) {
            // Project launch errors onto the crossing plane. An error
            // along the path changes passage time, not lateral position.
            auto normal = axis(ball.v);
            auto across = Vec{-normal[1], normal[0], 0};
            double along = dot(normal, ball.v);
            double sy2 = 0, sz2 = square(l.c.reach_error * op.build[0]);
            for (auto dx : errors(span)) {
              sy2 += square(dot(dx, across));
              sz2 += square(dx[2] -
                            (along ? ball.v[2] * dot(dx, normal) / along : 0));
            }
            // Body pursuit uses the same late sighting as the palms, but
            // the feet need the reaction interval and only correct across
            // the path. Do not shrink vertical error or the passive branch.
            double lag = (l.c.sense_ms + l.c.sense_ms / 2 + l.c.response_ms) *
                         ms / second;
            if (span >= lag) {
              double observed =
                  square(l.p["k_fix"]) * square(lag) *
                  (square(norm(sub(ball.v, op.run.velocity)) * l.c.bearing_sd) +
                   square(l.c.velocity_floor +
                          l.c.velocity_share * norm(ball.v)));
              sy2 = sy2 * observed / (sy2 + observed);
            }
            double conditional =
                silhouette(l, 0, ball.p[2] - body[2], op.build[0], op.build[1],
                           radius, std::sqrt(sy2), std::sqrt(sz2));
            q = std::max(q, arrive * conditional);
          }
        }
        if (q > hazard) {
          hazard = q;
          at = ball.p;
        }
        if (leg < hits.size()) {
          from = hits[leg].time;
          start = hits[leg].after;
        }
      }
      c.account(op, hazard, 0, at);
    }
  }
  auto loose = [&](Vec x) {
    return l.at(x, self.attack, count, clock - total, Phase::Live,
                t ? Side::Loose : Side::Rebound, 1 - near);
  };
  if (!t) {
    double radius = l.pitch.goal_radius;
    // A faster release mostly changes crossing time. Only its
    // components across the goal plane change the aperture hit.
    auto aperture = sub(end.p, goal);
    aperture[0] = 0;
    double lateral = 0, vertical = 0, cross = 0;
    for (auto dx : errors(o.flight)) {
      if (end.v[0])
        dx = sub(dx, scale(end.v, dx[0] / end.v[0]));
      lateral += square(dx[1]);
      cross += dx[1] * dx[2];
      vertical += square(dx[2]);
    }
    double on = through_mouth(l, aperture, radius, lateral, vertical, cross);
    double dist = distance(d.point, goal);
    // Empirical Keeper response conditional on shot band, on top of
    // intervening field blocks. Keep aperture error and grip conditional.
    if (l.fitted && keeper > 0) {
      auto opportunity = keeper + survival;
      double physical = keeper / opportunity;
      double observed = l.expectations[dist >= l.c.deep_band].save;
      double rate = (physical + observed) / 2;
      double share = secured / (keeper + block);
      keeper = opportunity * rate;
      survival = opportunity - keeper;
      secured = share * (keeper + block);
    }
    auto &r = l.r;
    double pts = dist <= l.c.carry_radius ? l.c.carry_points
                 : dist < l.c.middle_band ? l.c.close_points
                 : dist < l.c.deep_band   ? l.c.middle_points
                                          : l.c.deep_points;
    o.score.add(Result::Goal, survival * on,
                ep(goal, 0, 0, Side::Other, Phase::Snap40), pts);
    o.score.add(Result::Miss, survival * (1 - on),
                ep(end.p, total, 0, Side::Other, Phase::Toss));
    o.score.add(Result::Block, block, loose(lost));
    double held = keeper + block ? secured / (keeper + block) : 0;
    o.score.add(Result::Save, keeper,
                held * ep(lost, total, 0, Side::Other) +
                    (1 - held) * loose(lost));
  } else {
    double before_floor = 0, first_time = 0;
    Vec first_point{};

    // Keep the original contact and grip model. The receiver's
    // movement prior must be evaluated at arrival, not at a fixed cadence.
    auto projected = receiving_point(prediction, v, l, t->id, total);
    auto expected = projected.pos;
    auto [contact, grip] = capture(end, o.flight, *t);
    if (!hits.empty())
      grip = fraction(grip*l.bounce_share);
    // Condition on responding to this pass. The free-motion prior only
    // runs until a runner can react. From then on, he is correcting to
    // the same flight as the thrower, not making independent random cuts
    // for the rest of the flight as well. Keep the full arrival forecast
    // for the nominal route and price the actual correction time below.
    auto bySight = elapsed + l.c.frame_age + l.c.response_ms * ms / second;
    // The signal can arrest route drift before the new trajectory
    // becomes observable. It cannot reveal an execution error.
    double reaction = std::min(total, bySight);
    double warned = std::clamp(pool.voice_offset(v,self,t->id) +
                                      (l.c.say_ms + l.c.response_ms) * ms / second,0.,reaction);
    double heard = hearing(*t);
    auto drift = [&](double dt) {
      return dt == total ? projected.sd :
             receiving_point(prediction, v, l, t->id, dt).sd;
    };
    double sd = drift(reaction);
    if (heard && warned < reaction)
      sd = quadrature(std::sqrt(heard)*drift(warned),std::sqrt(1-heard)*sd);
    // On an unbroken flight a called receiver also moves in the time
    // between hearing the call and seeing the ball. A rebound cancels it.
    double response = hits.empty()
                          ? total - reaction + heard * (reaction - warned)
                          : std::max(0., total - bySight - hits.front().time);
    double recovery = std::max(
        0., travel(t->run, sub(target, expected), response) -
                dot(horizontal(t->run.velocity), axis(sub(target, expected))) *
                    response);
    // A one-sided CDF counted every throw behind the near edge as
    // catchable, even a miss past the far edge. Integrate both edges
    // of the believed hand workspace, including throw dispersion.
    auto radius = t->reach + recovery;
    // A catch can happen anywhere on the incoming path. The intentional
    // upstream offset (and a speed error along that ray) changes its time,
    // not the lateral miss. Work in the receiver's relative frame.
    Vec relative = sub(end.v, t->run.velocity);
    auto flat = axis(horizontal(relative));
    Vec across{-flat[1], flat[0], 0};
    auto offset = std::abs(dot(sub(end.p, expected), across));
    double cross_var = 0;
    for (auto dx : errors(o.flight))
      cross_var += square(dot(dx, across));
    bool competing = std::any_of(people.begin(), people.end(), [&](const auto &other) {
        return other.own && other.active && other.id != t->id;
      });
    // Running off a mark or block changes the other runner's line
    // during windup. Propagate the measured cross-track residual to
    // visual response, without counting the track prior twice.
    const auto &drift_at_release = l.release_drift[competing];
    double lag = reaction - elapsed;
    double release_var = square(drift_at_release.position_sd) +
                         square(lag * drift_at_release.velocity_sd) +
                         2 * lag * drift_at_release.covariance;
    auto scatter = std::sqrt(std::max(square(sd), release_var) + cross_var);
    // A change of height also shifts a descending crossing along the
    // ground. Project the launch innovations
    // onto the vertical axis transverse to the approaching ball.
    Vec vertical = scale(flat, -relative[2]);
    vertical[2] = norm(horizontal(relative));
    if (norm(vertical))
      vertical = scale(vertical, 1 / norm(vertical));
    double vertical_var = 0;
    for (auto dx : errors(o.flight))
      vertical_var += square(dot(dx, vertical));
    auto half = t->build[0] * p["shoulder_width"] / 2;
    auto palm = t->reach * (1 - l.c.hand_share / 2);
    auto envelope =
        std::sqrt(std::max(0., square(palm) - square(half))) + l.c.two_window;
    // Solve the nominal palm path in the predicted runner's moving
    // frame. Infer span from standing reach and height. No roster lookup.
    // The transverse integrals price deviations from this nominal path.
    // The normal to a level pass is vertical (no recovery with feet).
    // For a steep descent it is nearly horizontal. Price each tail with
    // the displacement achievable relative to the coasting receiver.
    auto height_edge = [&](double sign) {
      Vec direction = scale(flat, sign);
      // Speech can prepare the nominal route, but throw error only
      // becomes observable after launch (or the last impact).
      double seen = std::max(0., total - bySight -
                                 (hits.empty() ? 0. : hits.back().time));
      // Once the runner presents his hands on the coasting path the
      // receiving motor stops driving (Motor::execute). Count only
      // displacement he can bank before that interval, without
      // accelerating through the final stroke to recover both tails.
      double steer = std::max(0.,seen - p["early_s"]);
      double room = std::max(0., travel(t->run, direction, steer) -
                                    dot(direction, t->run.velocity) * steer);
      return probability(envelope + room * norm(horizontal(vertical)),
                         std::sqrt(vertical_var));
    };
    auto height_fit = fraction(height_edge(1) + height_edge(-1) - 1);
    double h=t->build[0];
    if(h>=p["min_height"] && h<=p["max_height"] && t->reach>0 && t->build[2]>0) {
      Body runner{};
      runner.height=h;
      runner.standing_reach=t->build[1];
      runner.arm_span=2*t->reach+2*half;
      runner.mass=t->build[2];
      build_body(runner,p);
      auto step=std::min(o.flight,l.c.set_s);
      runner.velocity=t->run.velocity;
      runner.position=sub(expected,scale(runner.velocity,step));
      runner.torso.angle=bearing(scale(flat,-1));
      thread_local std::vector<State> approach;
      approach.clear();
      auto ball=l.table.advance(d.ball(),o.flight-step);
      for(double dt=0;dt<=step;dt+=l.law.dt){
        approach.push_back(ball);
        ball=l.flight.advance(ball,l.law.dt);
      }
      auto intercept=receive_path(runner,l,approach,Hold::Two,false,true,true);
      // A nominal miss may still be recovered by the feet or by throw
      // dispersion. Price that tail instead of removing the action.
      if(!intercept)
        height_fit*=probability(recovery-norm(sub(end.p,target)),scatter);
    }
    // The finite incoming leg still has to overlap his reachable depth.
    auto finish = l.exact ? l.flight.ground(end) : l.table.ground(end);
    auto before = dot(sub(expected, d.point), flat);
    auto beyond = dot(sub(finish.before.p, expected), flat);
    auto depth_fit = fraction(probability(before + radius, sd) +
                              probability(beyond + radius, sd) - 1);
    // A route projection is a desired place. It cannot instantly
    // reverse the runner's delivered velocity. Test the race from
    // the coasting position at the cue on each information branch.
    auto reachable = [&](double cue) {
      Vec from = add(t->run.pos, scale(horizontal(t->run.velocity), cue));
      Vec gap = horizontal(sub(end.p, from));
      double room = travel(t->run, gap, total - cue) + t->reach - norm(gap);
      return probability(room, drift(cue));
    };
    double race = heard * reachable(warned) + (1 - heard) * reachable(reaction);
    // Both bounds describe the same event, not independent trials.
    depth_fit = std::min(depth_fit, race);
    // Braking along the route buys no sideways travel. Bound lateral
    // correction by the receiver's own lateral acceleration and speed
    // after sight of this leg. No advance knowledge of throw error.
    double available = std::max(0., total - bySight -
                                       (hits.empty() ? 0. : hits.back().time));
    double ramp = t->run.side > 0 ? std::min(available, t->run.top / t->run.side) : 0;
    double width = t->reach + t->run.side * ramp * (available - ramp / 2);
    double spatial = depth_fit * height_fit * contact *
                     fraction(probability(width - offset, scatter) -
                              probability(-width - offset, scatter));
    // A planned bounce can be taken before the floor. Evaluate the
    // descending shoulder-height crossing on the launch leg. Estimate
    // reach from the receiver's own forecast, never his recorded path.
    if (!hits.empty()) {
      double when = hits.front().time;
      const double shoulder = h*p["shoulder"];
      auto crossing = hits.front().before;
      for(int k=0;k<3 && crossing.v[2]<0;k++){
        when = std::clamp(when + (shoulder-crossing.p[2])/crossing.v[2],
                          0.,hits.front().time);
        crossing = l.table.advance(d.ball(),when);
      }
      if(when>0 && crossing.v[2]<0 && std::abs(shoulder-crossing.p[2])<=envelope){
        auto at = receiving_point(prediction,v,l,t->id,elapsed+when);
        auto to = horizontal(sub(crossing.p,at.pos));
        double time = std::max(0.,elapsed+when-bySight);
        double extra = std::max(0., travel(t->run,to,time) -
                       dot(horizontal(t->run.velocity),axis(to))*time);
        double variance = square(sd);
        for(auto dx: errors(when))
          variance += square(dot(dx,axis(to)));
        double radius1 = t->reach + extra;
        double spread1 = std::sqrt(variance);
        double reach1 = fraction(probability(radius1-norm(to),spread1) -
                                 probability(-radius1-norm(to),spread1));
        auto [align1,grip1] = capture(crossing,when,*t);
        // A first touch consumes this opportunity even on a drop.
        double touch1=reach1*align1;
        before_floor=touch1*grip1;
        first_point=crossing.p;
        first_time=elapsed+when;
        double caught1=before_floor+(1-touch1)*spatial*grip;
        if (touch1 * grip1 > (1 - touch1) * spatial * grip) {
          o.intercept = crossing.p;
          o.intercept_s = when;
        }
        spatial=touch1+(1-touch1)*spatial;
        if(spatial>0)grip=caught1/spatial;
      }
    }
    if (l.fitted) {
      auto job = v.own.play.jobs.find(t->id);
      bool assigned = job != v.own.play.jobs.end() &&
                      job->second.route.upper_bound(v.clocks.now) != job->second.route.end();
      // Hearing is a probability from the visible geometry, never a receipt.
      const auto &rates = l.movement_prior[competing][assigned];
      double respond = rates[0] + heard * (rates[1] - rates[0]);
      // Public availability survives a gap in the passer's view of
      // the other outlet. No position or ability is inferred from it.
      bool shared = l.presentation && std::any_of(v.public_state.personnel.begin(),
          v.public_state.personnel.end(), [&](const auto &s) {
            return s.on_field && !s.excluded && s.team==v.team &&
                   s.id!=a.id && s.id!=t->id && s.role=="field";
          });
      if (shared) {
        // The old hand calculation is conditional on tracking and
        // presenting at the intended crossing. Forecast whether those
        // hands will actually be there first. Mix the joint events
        // across warning receipt rather than multiplying marginals.
        const auto &[silent,called] = *l.presentation;
        const double receipt = pool.voice_offset(v,self,t->id) +
            (l.c.say_ms + l.c.sense_ms) * ms / double(second);
        const double notified = receipt <= elapsed ? heard : 0.;
        respond = notified*called.attempt + (1-notified)*silent.attempt;
        double joint = notified * called.attempt * called.palm +
                       (1 - notified) * silent.attempt * silent.palm;
        o.receipt = notified;
        o.route_known = assigned;
        // Does the runner expect to take a ball on this path? Relate the
        // meeting to the window and compare delivered motion with the
        // timetable, allowing for position and speed uncertainty.
        if (assigned && !v.own.play.reads.empty() &&
            !job->second.windows.empty()) {
          double at = o.intercept_s > 0 ? elapsed + o.intercept_s : total;
          auto clock = v.clocks.now + std::llround(at * second);
          for (auto &w : job->second.windows) {
            if (w.closes < v.clocks.now)
              continue;
            double width = secs(w.closes - w.opens);
            auto &track = v.memory.tracks.at(t->id);
            auto next = job->second.route.upper_bound(v.clocks.now);
            auto gap = horizontal(sub(next->second, track.position));
            double eta = secs(next->first - v.clocks.now);
            auto velocity = scale(gap, 1 / eta);
            double missed =
                std::max(0., norm(gap) - travel(t->run, gap, eta) - t->reach);
            double late =
                std::max({0., secs(w.opens - clock), secs(clock - w.closes)});
            auto noise =
                track.velocity_variance[0] + track.velocity_variance[1];
            auto diff = horizontal(sub(velocity, track.velocity));
            double fit = (noise + square(t->run.drive * eta)) /
                         (noise + square(t->run.drive * eta) + dot(diff, diff) +
                          square(missed / eta));
            o.scheduled = std::max(o.scheduled, fit * width / (width + late));
          }
          if (l.windows && o.scheduled > 0) {
            auto &[quiet, ready] = *l.windows;
            auto w = o.scheduled + (1 - o.scheduled) * notified;
            respond = (1 - w) * quiet.attempt + w * ready.attempt;
            // Window receivers correct along the whole trajectory.
            // Fit first-hand odds, leaving zero exposure at zero and
            // retaining the original survival and conditional grip.
            auto present = [&](const League::Presentation &cell) {
              double numerator = cell.palm;
              double denominator =
                  spatial * numerator + (1 - spatial) * (1 - numerator);
              return denominator > 0 ? cell.attempt * numerator / denominator
                                     : 0.;
            };
            joint = (1 - w) * present(quiet) + w * present(ready);
          }
        }
        // Can the runner keep to this appointment? A turn still to
        // plant for and a route-speed mismatch are distinct from lateness.
        if (assigned) {
          auto &path = job->second.route;
          auto it = path.upper_bound(v.clocks.now);
          auto need = scale(horizontal(sub(it->second, t->run.pos)),
                            1 / secs(it->first - v.clocks.now));
          auto error = norm(sub(need, horizontal(t->run.velocity)));
          if (t->run.top > 0)
            o.motion_gap = error / (error + t->run.top);
          for (; it != path.end() && std::next(it) != path.end(); ++it) {
            if (it == path.begin())
              continue;
            auto a = axis(sub(it->second, std::prev(it)->second));
            auto b = axis(sub(std::next(it)->second, it->second));
            o.bend = std::max(o.bend, norm(sub(a, b)) / 2);
          }
        }
        // Closest approach of a delivered mark to the receiver's run.
        // This is pressure on the runner, distinct from lane survival.
        for (auto &man : people)
          if (!man.own && man.active) {
            auto gap = horizontal(sub(man.run.pos, t->run.pos));
            auto dv = horizontal(sub(man.run.velocity, t->run.velocity));
            auto along = dot(dv, dv);
            auto closest =
                along > 0 ? std::clamp(-dot(gap, dv) / along, 0., total) : 0.;
            double room = man.reach + t->reach;
            if (room > 0)
              o.mark = std::max(
                  o.mark, room / (room + norm(add(gap, scale(dv, closest)))));
          }
        o.opportunity = spatial * survival;
        if (l.presentation_model) {
          // One pooled response and first-hand model for shared and
          // unscheduled outlets. No card, team, distance or arc labels.
          auto &[try_fit, hand_fit] = *l.presentation_model;
          auto odds = [&](const League::ResponseFit &p) {
            return exponential(-(
                p[League::Intercept] + p[League::Schedule] * o.scheduled +
                p[League::Notice] * notified +
                p[League::Spread] * scatter / (scatter + width) +
                p[League::Offset] * offset / (offset + width) +
                p[League::Bend] * o.bend + p[League::MotionGap] * o.motion_gap +
                p[League::Mark] * o.mark + p[League::RouteKnown] * o.route_known +
                (p[League::Horizon] + p[League::ScheduledHorizon] * o.scheduled) * o.flight));
          };
          respond = 1 / (1 + odds(try_fit));
          // Odds of presenting a hand scale with nonzero physical
          // exposure. Zero reach remains zero. Lane survival, the two
          // mutually exclusive legs and grip are still priced once.
          joint = respond / (spatial + odds(hand_fit));
        }
        const double present = respond > 0 ? joint/respond : 0.;
        spatial *= present;
        before_floor *= present;
        contact = fraction(contact * present);
      }
      o.forecast = {heard, respond, depth_fit, height_fit,
                    fraction(probability(width - offset, scatter) -
                             probability(-width - offset, scatter)),
                    contact, grip, survival, offset, scatter, width,
                    double(!hits.empty()), before_floor, double(competing)};
      spatial *= respond;
      before_floor *= respond;
    }
    double caught = grip * spatial;
    // A missed reception is still a moving ball. Estimate its first floor
    // contact using the same drag and ground crossing as the flight lab.
    auto floor = finish;
    double early = risk(end.p, deviation);
    double late = risk(floor.before.p, deviation * (1 + floor.time / o.flight));
    double live = survival * (1 - early);
    double sails = live * (1 - spatial) * late;
    o.score.add(Result::Drop, std::max(0., keeper + block - secured),
                loose(lost));
    o.score.add(Result::Intercept, secured, ep(lost, total, 0, Side::Other));
    o.score.add(Result::Boundary, survival * early,
                ep(end.p, total, 0, Side::Other, Phase::Toss));
    o.score.add(
        Result::Boundary, sails,
        ep(floor.before.p, total + floor.time, 0, Side::Other, Phase::Toss));
    // The first touch consumes the pass. Settle each mutually exclusive
    // reception at its actual time and position (including a called drop).
    auto settle=[&](Vec point,double at,double mass) {
      if (mass<=0) return;
      const bool continuation=self.outlets && !v.clocks.receiver.empty() &&
                              self.id!=v.clocks.receiver && !t->keeper;
      o.score.add(Result::Catch, live * mass * (1-near),
                  continuation ? run_value(point,t->run,at) : progress(point,t->run,at));
      o.score.add(Result::Immediate, live * mass * near,
                  ep(point,at,1,Side::Own,Phase::Scrim));
    };
    settle(first_point,first_time,before_floor);
    settle(target,total,caught-before_floor);
    o.score.add(Result::Drop, std::max(0., live * (1 - caught) - sails),
                loose(end.p));
  }
  menu.actions.push_back(o);
}
void Search::throws(const TrackView *t, Vec aim, int key, bool late,
                    bool lead, bool check) {
  Throwing model{p};
  auto motion = [&](const Request &q, Vec axis) -> air::detail::Motion {
    auto approach = own.velocity;
    if (l.exact)
      return air::detail::motion(p, a.ratings, approach, q);
    auto ticks = [](double s) { return std::llround(s * second); };
    // Phi is a bearing in the field plane. A lob and a line drive in
    // the same direction use the same approach mechanics.

    double u = norm({approach[0], approach[1], 0});
    double along = dot(approach, axis);
    double cosine = u ? std::clamp(along / u, -1., 1.) : 1;
    double across =
        u ? std::abs(approach[0] * axis[1] - approach[1] * axis[0]) / u : 0;
    double fade = (1 - cosine) / 2;
    double cost = l.c.run_cost + l.c.cross_cost * across + l.c.away_cost * fade;
    double share = u / l.c.top;
    if (q.mode == ThrowMode::Planted) {
      // Brake along the current bearing until its component toward the
      // target fits the plant. No brake is needed across or retreating.
      double projection = std::min(along, l.c.plant_limit);
      double fraction = along > projection ? projection / along : 1;
      Tick brake = 0;
      if (fraction < 1) {
        double decel = rated(l.p,Rating::Deceleration,skill(a.ratings,Rating::Deceleration));
        if (!(decel > 0))
          throw std::invalid_argument("no braking capacity");
        brake = ticks(u * (1 - fraction) / decel);
      }
      Vec entry = {approach[0] * fraction, approach[1] * fraction, approach[2]};
      double gain = std::max(0., projection) / (l.c.plant_divisor * l.c.top);
      double keep = l.c.plant_keep;
      return {scale(entry, keep),
              1 + gain,
              1 + share * fraction * keep * l.c.plant_cost * cost,
              ticks(l.c.plant_s),
              brake,
              entry};
    }
    return {approach, 1 - share * (l.c.run_loss + l.c.away_loss * fade),
            1 + share * cost, 0};
  };
  auto launch = [&](const Request &q, Vec dir,
                    const air::detail::Motion &step) {
    if (l.exact)
      return model.launch(a, q);
    auto &data = styles[size_t(q.style)];
    auto d = data.sample;
    auto factor =
        step.factor * (1 - l.c.spin_cost * q.spin_rate / l.c.spin_max);
    auto speed = q.speed * factor;
    double effort = speed / (d.cap * factor);
    d.arm_limit = d.cap * factor;
    d.relative = scale(dir, speed);
    d.world = add(step.body, d.relative);
    d.spin = q.spin_rate ? scale(unit(q.spin_axis), q.spin_rate) : Vec{};
    d.sigma_angle = precision * (l.c.precision + l.c.speed_cost * effort) *
                    step.movement * data.mult;
    d.sigma_speed = speed * error_rate;
    d.plant = step.plant;
    d.brake = step.brake;
    return d;
  };
  auto g = l.flight.gravity, rad = l.flight.material.diameter / 2;
  double delay = late ? cadence : 0;
  // "Next cadence" is a release slot on this pass plan. Replanning
  // at that boundary must not move the same slot out another cadence.
  if (late && t && pool.warned == t->id)
    delay = std::clamp(cadence + pool.voice_offset(v,self,t->id),0.,cadence);
  auto displacement = [&](double dt) {
    auto dx = scale(own.velocity, dt);
    // A downward component at contact cannot transport the shoulder
    // below the playing surface while a windup completes.
    dx[2] = std::max(-here[2], dx[2] - g * dt * dt / 2);
    return dx;
  };
  auto start = menu.actions.size();
  Id name = t ? t->id : "goal";
  // Cache only the geometry solve. Every delivered trajectory is repriced
  // against the current threat and receiver beliefs, including after a hit.
  auto &cache = pool.sets.at(pool.next++);
  double cap0 = skill(a.ratings, Rating::ThrowPower);
  double yaw = a.body.torso.angle;
  bool same = !t && !l.exact && cache.present && cache.id == name &&
              cache.aim == aim && cache.velocity == own.velocity &&
              cache.position == here && cache.late == delay &&
              cache.cap == cap0 && cache.yaw == yaw &&
              cache.brake == limits.brake && cache.pose == a.body.pose &&
              cache.left == a.body.right_pinned && cache.key == size_t(key) &&
              (!cache.expired ? clock > cache.required : clock == cache.clock);
  if (!same) {
    cache.present = true;
    cache.id = name;
    cache.aim = aim;
    cache.velocity = own.velocity;
    cache.position = here;
    cache.late = delay;
    cache.cap = cap0;
    cache.yaw = yaw;
    cache.brake = limits.brake;
    cache.clock = clock;
    cache.pose = a.body.pose;
    cache.left = a.body.right_pinned;
    cache.key = key;
    cache.required = 0;
    cache.expired = false;
    cache.coarse.clear();
  }
  int variant = key;
  std::array<size_t, 3> sampled{}, found{};
  // Reduce stepping work by bounding the *next* refinement, never by
  // dropping receivers. Rotate the starting technique across the quadrature.
  auto budget = size_t(l.c.arc_samples);
  auto &hits = pool.hits;
  auto price = [&](const Proposal &plan, Passage &column) {
    auto &[variant, arc, q, span, error, elapsed, end, launch, hit, point,
           wait] = plan;
    Option o{};
    o.family = t ? Family::Pass : Family::Shot;
    o.partner = name;
    o.target = point;
    o.variant = variant;

    o.arc = arc;
    o.request = q;
    o.delay = wait;
    o.flight = span;
    o.pose = a.body.pose;
    o.heading = q.azimuth;
    o.planned = t && t->projected.known;
    hits.clear();
    if (arc == Arc::Bounce)
      hits.push_back(hit);
    // Moving endpoints have different closing angles and race times.
    if (t) {
      prepare(point);
      batch(&plan, 1);
      deliver(pool.passages.front(), o, launch, end, elapsed, error, point, t,
              hits);
    } else
      deliver(column, o, launch, end, elapsed, error, point, t, hits);
  };
  std::array<Proposal, 2> refinements;
  size_t added = 0;
  auto axis0 = axis(sub(aim, here));
  if (!norm(axis0))
    axis0 = {1, 0, 0};
  auto yaw0 = bearing(axis0);
  auto test = [&](Request q, Arc arc, double span, bool refine, bool rising=true) {
    Vec az = refine ? direction(q.azimuth, 0) : axis0;

    auto index = size_t(arc);
    if (!refine && found[index] &&
        sampled[index] >= budget + size_t(arc == Arc::Bounce)) {
      menu.unsearched++;
      return;
    }
    menu.trials++;
    if (refine)
      menu.refined++;
    auto &prep = styles[size_t(q.style)].sample;
    auto cap = prep.cap;
    if (cap <= 0 || span <= 0)
      return;
    auto target = aim;
    // Include speech, receiver reaction and hand preparation in the same
    // clock as the windup. The receiver's exact reaction is not public.
    auto wait = [&](double prep) {
      if (!t || self.silent)
        return delay;
      double speech =
          pool.voice_offset(v,self,t->id) +
          (l.c.say_ms + l.c.response_ms + l.c.sense_ms) * ms / second;
      auto needed =
          std::max(delay, speech + std::max(0., l.c.set_s - span) - prep);
      return prep + needed < clock ? needed : delay;
    };
    Vec correction{};
    q.speed = cap;
    double action = secs(prep.action);
    auto step = motion(q, az);
    for (int iter = 0; iter <= int(l.c.correction_steps); iter++) {
      q.speed = cap;
      if (l.exact && iter)
        step = motion(q, az);
      double setup = action + secs(prep.load + step.plant + step.brake);
      auto dt = wait(setup) + setup;
      if (t) {
        auto proj = receiving_point(prediction, v, l, t->id, dt + span);
        Vec path = horizontal(sub(proj.pos, t->run.pos));
        // No unannounced return to a vacated spot. Keep space in front
        // and the actual route (including a called cut back). For each
        // technique solve through its own release and flight.
        auto centre =
            !check && (lead || dot(sub(aim, proj.pos), path) < 0) ? proj.pos : aim;
        centre[2] = aim[2];
        // Aim through the middle of the two-palm working depth, along
        // the incoming bearing. Use the thrower's estimate of the build.
        auto arm =
            std::max(0., t->build[1] - aim[2]) * (1 - l.c.hand_share / 2);
        auto half = t->build[0] * p["shoulder_width"] / 2;
        auto depth = std::sqrt(std::max(0., square(arm) - square(half)));
        auto from =
            axis(horizontal(sub(add(prep.point, displacement(dt)), centre)));
        target =
            add(centre,
                scale(from, std::min(depth / 2, distance(centre, here) / 2)));
        if (!legal(target, true))
          target = centre;
        if (!legal(target, true))
          return;
      }
      auto point = add(prep.point, displacement(dt));
      if (point[2] < rad || !legal(point, false))
        return;
      auto delta = sub(target, point);
      auto want = scale(delta, 1 / span);
      want[2] += g * span / 2;
      if (arc == Arc::Bounce) {
        // Choose the vertical impact for an ascending catch on leg two.
        // The dry impulse gives the seed. Integrate the actual spin and drag
        // below.
        auto rise = std::max(0., target[2] - rad);
        // Also search the descending second leg if no ascending
        // solution was found. Budget drag losses before seeding impact.
        auto upward = std::sqrt(2 * g * (rise + l.c.two_window));
        auto impact = upward / l.flight.material.restitution;
        auto vz =
            std::sqrt(std::max(0., square(impact) - 2 * g * (point[2] - rad)));
        auto ground =
            (vz + std::sqrt(square(vz) + 2 * g * (point[2] - rad))) / g;
        auto leg =
            (upward + (rising?-1:1)*std::sqrt(std::max(0., square(upward) - 2 * g * rise))) /
            g;
        span = ground + leg;
        want = scale(delta, 1 / (ground + l.flight.material.horizontal * leg));
        want[2] = vz;
      }
      // Invert the midpoint drag loss over the nominal launch leg.
      // Corrections below use the full material and impact law.
      auto airspeed = norm(want);
      auto drag = l.flight.material.resistance(airspeed) * airspeed * span;
      // Drag on the downward leg delays the bounce. Do not boost
      // vertical launch by the loss of the entire two-leg horizontal run.
      double vertical=want[2];
      want = add(want, scale(want, drag / 2));
      if(arc==Arc::Bounce) want[2]=vertical;
      auto rel = sub(add(want, correction), step.body);
      double magnitude = norm(rel);
      if (!magnitude)
        return;
      Vec dir = scale(rel, 1 / magnitude);
      if (l.exact) {
        q.azimuth = bearing(rel);
        q.elevation = bearing({norm(horizontal(rel)), rel[2], 0});
        if (q.elevation > l.c.up_deg * deg || q.elevation < -l.c.down_deg * deg)
          return;
      } else {
        if (dir[2] > l.c.up || dir[2] < -l.c.down)
          return;
        az = axis(rel);
        if (!norm(az))
          az = {1, 0, 0};
      }
      auto factor =
          step.factor * (1 - l.c.spin_cost * q.spin_rate / l.c.spin_max);
      if (factor <= 0)
        return;
      q.speed = std::min(cap, magnitude / factor);
      if (q.speed <= 0)
        return;
      if (!l.exact)
        step = motion(q, az);
      auto d = launch(q, dir, step);
      double prep_time = secs(d.load + d.action + d.plant + d.brake);
      double ready = wait(prep_time) + prep_time;
      d.point = add(d.point, displacement(ready));
      if (!refine) {
        cache.expired |= ready >= clock;
        cache.required = std::max(cache.required, ready);
      }
      if (ready >= clock || d.point[2] < rad || !legal(d.point, false))
        return;
      if (iter == 0) {
        // Gravity has no horizontal component. In the absence of Magnus
        // and floor contact, drag can only reduce horizontal range.
        if (arc != Arc::Bounce && !q.spin_rate &&
            norm(horizontal(d.world)) * span + l.c.two_window <
                distance(d.point, target))
          return;
        sampled[index]++;
        if (!l.exact && arc == Arc::Bounce && !q.spin_rate) {
          // For a fixed technique the vertical seed fixes the allowed
          // span even on later horizontal corrections. Bound the arm by
          // the best possible heading, including a fully blocked plant.
          auto u = norm(horizontal(own.velocity));
          bool plant = q.mode == ThrowMode::Planted;
          auto residual = plant ? l.c.plant_keep : 1.;
          auto ceiling = cap *
                         (1 - l.c.spin_cost * q.spin_rate / l.c.spin_max) *
                         (plant ? 1 + std::min(u, l.c.plant_limit) /
                                          (l.c.plant_divisor * l.c.top)
                                : 1.);
          auto before = ceiling + residual * u;
          // Before the one permitted impact drag only removes horizontal
          // momentum. Horizontal impulse is a convex combination of the
          // incident velocity and the rolling velocity of the spin.
          auto stick =
              (1 + l.flight.tangent) / (1 + 1 / l.flight.inertia_ratio);
          auto bound = std::max(before, rad * q.spin_rate);
          if (stick <= 1 && (!plant || u <= l.c.plant_limit) &&
              bound * span + l.c.two_window < distance(d.point, target))
            return;
        }
      }
      hits.clear();
      auto landed = l.exact ? l.flight.advance(d.ball(), span, &hits)
                            : l.table.advance(d.ball(), span, &hits);
      auto miss = sub(target, landed.p);
      if (hits.size() <= 1 && hits.empty() == (arc != Arc::Bounce) &&
          norm(miss) <= l.c.two_window) {
        if (!l.exact) {
          q.azimuth = bearing(rel);
          q.elevation = bearing({norm(horizontal(rel)), rel[2], 0});
        }
        Proposal solution{variant,
                          arc,
                          q,
                          span,
                          norm(miss),
                          ready + span,
                          landed,
                          d,
                          hits.empty() ? Impact{} : hits.front(),
                          target,
                          wait(prep_time)};
        ++found[index];
        if (!refine)
          cache.coarse.push_back(solution);
        else
          refinements[added++] = solution;
        return;
      }
      if (iter == int(l.c.correction_steps)) return;
      if (q.speed == cap && dot(miss, rel) > 0 && arc != Arc::Bounce)
        return;
      if (arc == Arc::Bounce) {
        // On either side of the apex a vertical correction changes
        // impact time, horizontal distance and rebound spin together.
        // Differentiate the actual two-leg map at fixed arrival time.
        auto probe=d.ball();
        double dv=g*l.law.dt;
        probe.v[2]+=dv;
        auto jac=scale(sub(l.table.advance(probe,span).p,landed.p),1/dv);
        if(std::abs(jac[2])>l.law.dt){
          double change=std::clamp(miss[2]/jac[2],-norm(want),norm(want));
          miss=sub(miss,scale(jac,change));
          miss[2]=change*span;
        }
      }
      correction = add(correction, scale(miss, 1 / span));
    }
  };
  auto stride = int(l.c.fan_count) * int(l.c.fan_count);
  if (same) {
    menu.trials += cache.trials;
    menu.unsearched += cache.unsearched;
    pool.stats->trajectories += cache.coarse.size();
    pool.stats->plans++;
    for (auto &plan : cache.coarse)
      ++found[size_t(plan.arc)];
  } else {
    auto trials = menu.trials, unsearched = menu.unsearched;
    auto nstyles = int(Style::Pitch) + 1;
    for (int h = 0; h < nstyles; h++) {
      auto style = Style((h + key / stride) % nstyles);
      if (a.body.pose == Pose::Extended && style != Style::Touch)
        continue;
      for (int k : {0, 1}) {
        auto mode = ThrowMode((k + key / stride / nstyles) % 2);
        if (mode == ThrowMode::Planted &&
            norm(own.velocity) > l.c.plant_limit && !limits.brake)
          continue;
        Request q{style,
                  styles[size_t(style)].sample.cap,
                  yaw0,
                  0,
                  a.body.right_pinned,
                  mode};
        if (!q.speed)
          continue;
        auto point = styles[size_t(style)].sample.point;
        auto delta = sub(aim, point);
        double len = std::max(rad, norm(delta));
        double ideal = std::sqrt(2 * len / g);
        auto step = motion(q, axis0);
        double fast = len / std::max(rad, q.speed * step.factor +
                                              dot(step.body, axis(delta)));
        double upper = 2 * q.speed * step.factor / g;
        variant = key + (h * 2 + k) * int(l.c.fan_count);
        auto direct = std::min(ideal, fast);
        // Fast root including the vertical component, before drag correction.
        double projected = q.speed * step.factor + dot(step.body, axis(delta));
        double b = square(projected) - g * delta[2];
        if (b > g * len)
          direct = std::sqrt(2 * square(len) /
                             (b + std::sqrt(square(b) - square(g * len)))) *
                   (1 + l.flight.material.resistance(projected) * len);
        for (double span : {direct, (direct + ideal) / 2, ideal}) {
          ++variant;
          test(q, Arc::Direct, span, false);
        }
        ++variant;
        if (upper > ideal)
          test(q, Arc::High, (ideal + upper) / 2, false);
        for (int side : {0, -1, 1}) {
          auto along = axis(delta);
          q.spin_axis = {-along[1], along[0], 0};
          q.spin_rate = side ? l.c.spin_max : 0;
          q.spin_axis = scale(q.spin_axis, side);
          if (side && norm(q.spin_axis) == 0)
            continue;
          ++variant;
          test(q, Arc::Bounce, ideal, false);
          if(!found[size_t(Arc::Bounce)] && !side)
            test(q, Arc::Bounce, ideal, false, false);
        }
      }
    }
    cache.trials = menu.trials - trials;
    cache.unsearched = menu.unsearched - unsearched;
  }
  if (!cache.coarse.empty()) {
    if (!t) {
      prepare(aim);
      batch(cache.coarse.data(), cache.coarse.size());
    } else
      pool.passages.resize(1);
    if (!same) {
      for (size_t j = 0; j < cache.coarse.size(); j++)
        price(cache.coarse[j], pool.passages[t ? 0 : j]);
    } else {
      // Reprice the incumbent first, then restore canonical order before
      // refinement, tie resolution and rating draws.
      auto &list = cache.coarse;
      auto old = list.end();
      if (pool.best)
        old = std::find_if(list.begin(), list.end(), [&](auto &o) {
          return pool.best->partner == name && pool.best->variant == o.variant;
        });
      if (old != list.end()) {
        price(*old, pool.passages[old - list.begin()]);
        pool.stats->warm++;
      }
      for (auto it = list.begin(); it != list.end(); ++it)
        if (it != old)
          price(*it, pool.passages[it - list.begin()]);
      if (old != list.end())
        std::rotate(menu.actions.begin() + start,
                    menu.actions.begin() + start + 1,
                    menu.actions.begin() + start + (old - list.begin()) + 1);
    }
  }
  for (auto arc : {Arc::Direct, Arc::High, Arc::Bounce})
    if (!found[size_t(arc)])
      fail(name, arc, "no convergence on sampled arc");
  if (start == menu.actions.size())
    return;
  // Previous targets can only bound the current refinement when
  // they represent this same family and partner. Cache the bound once.
  double prior = pool.partner_best;
  size_t winner = start;
  auto consider = [&](size_t first) {
    for (size_t j = first; j < menu.actions.size(); j++)
      if (menu.actions[j].score.value > menu.actions[winner].score.value)
        winner = j;
  };
  consider(start + 1);
  double upper = t ? l.best : l.c.carry_points;
  if (!t) {
    // Bound all speed refinements at a fixed aperture by a perfect goal
    // from the closest reachable release, with no interception or error.
    double min_range =
        distance(here, goal) - a.body.arm_span -
        norm(own.velocity) *
            (delay + l.c.braced_s + l.c.over_s + l.c.plant_s +
             (limits.brake ? norm(own.velocity) / limits.brake : 0));
    if (min_range > l.c.carry_radius)
      upper = l.c.deep_points;
    upper =
        std::max(l.best, upper + ep(goal, 0, 0, Side::Other, Phase::Snap40));
  }
  double step = 1. / 2;
  for (int i = 0; i < int(l.c.refine_steps); i++) {
    const auto &best = menu.actions[winner];
    // Bound refinements by the envelope of all terminal values.
    auto incumbent = std::max(prior, best.score.value);
    if (incumbent >= upper) {
      menu.bounded++;
      break;
    }
    step /= 2;
    added = 0;
    for (int sign : {-1, 1}) {
      variant = key + stride - 1 - 2 * i - int(sign > 0);
      test(best.request, best.arc, best.flight * (1 + sign * step), true);
    }
    if (added) {
      auto first = menu.actions.size();
      // Both bounce refinements replace their trial span with ground +
      // leg before solving. For positive spans the same request therefore
      // gives identical motor inputs and outcomes. Keep both variants,
      // sample counts and independent noise slots, sharing only the price.
      if (!t && !l.exact && added == 2 && best.arc == Arc::Bounce) {
        batch(refinements.data(), 1);
        price(refinements.front(), pool.passages.front());
        menu.actions.push_back(menu.actions.back());
        menu.actions.back().variant = refinements.back().variant;
      } else {
        if (!t)
          batch(refinements.data(), added);
        for (size_t j = 0; j < added; j++)
          price(refinements[j], pool.passages[t ? 0 : j]);
      }
      consider(first);
    }
  }
  pool.partner_best = std::max(prior, menu.actions[winner].score.value);
}
void Search::passes() {
  pool.packs.clear();
  pool.prepared = false;
  if (a.body.pose == Pose::Empty || a.body.prone || a.body.diving ||
      (a.body.left_pinned && a.body.right_pinned)) {
    fail("", Arc::Direct, "no control or arm §2");
    return;
  }
  Throwing model{p};
  auto ta = skill(a.ratings, Rating::ThrowAccuracy);
  grow = (l.c.predict_min +
          l.c.predict_loss * (1 - skill(a.ratings, Rating::Anticipation))) *
         l.c.drive;
  precision = deg * (l.c.aim_deg + l.c.accuracy_deg * (1 - ta));
  error_rate =
      l.c.speed_sd + l.c.touch_sd * (1 - skill(a.ratings, Rating::Touch));
  constexpr const char *errors[] = {"over_error", "side_error", "extend_error",
                                    "pitch_error"};
  for (size_t i = 0; i < styles.size(); i++) {
    if (a.body.pose == Pose::Extended && Style(i) != Style::Touch)
      continue;
    double cap = model.cap(a, Style(i));
    if (!cap)
      continue;
    Request q{Style(i), cap, 0, 0, a.body.right_pinned, ThrowMode::OnRun};
    styles[i] = {model.launch(a, q), Style(i) == Style::Touch
                                         ? 1 + p[errors[i]] * (1 - ta)
                                         : p[errors[i]]};
  }
  // The geometry memo belongs to one player. Ratings may be revised
  // between probes, and movement or an injury can change an arm endpoint.
  std::array<double, 3> abilities{ta, error_rate,
                                  skill(a.ratings, Rating::BallHandling)};
  bool changed = pool.abilities != abilities;
  pool.abilities = abilities;
  for (size_t i = 0; i < styles.size(); i++) {
    changed |= pool.tips[i] != styles[i].sample.point;
    pool.tips[i] = styles[i].sample.point;
  }
  if (changed)
    for (auto &slot : pool.sets)
      slot.present = false;
  int key = 0;
  auto stride = int(l.c.fan_count) * int(l.c.fan_count);
  auto visit = [&](const TrackView &t) {
    if (!self.isolated_outlet.empty() && self.isolated_outlet!=t.id) return;
    pool.partner_best = -std::numeric_limits<double>::infinity();
    key = 0;
    if (!t.active) {
      fail(t.id, Arc::Direct, "unavailable player §9");
      return;
    }
    exchange(t);
    const auto before = menu.actions.size();
    auto space =
        add(t.projected.pos, scale(forward, travel(t.run, forward, cadence)));
    // The window projection ignores load + release time. Also offer
    // an intercept led through the entire motion, even before a runner
    // has accelerated to his route speed. Retain the three old aims.
    const auto &prep = styles[size_t(Style::Over)].sample;
    Vec led = t.run.pos;
    if (prep.cap > 0)
      for (int step = 0; step < l.c.correction_steps; ++step) {
        double duration =
            secs(prep.action + prep.load) + distance(led, here) / prep.cap;
        led = receiving_point(prediction, v, l, t.id, duration).pos;
      }
    int index = 0;
    for (auto target : {t.run.pos, t.projected.pos, space, led}) {
      if (++index == int(PassAim::Count) &&
          (distance(target, t.run.pos) == 0 ||
           distance(target, t.projected.pos) == 0 ||
           distance(target, space) == 0))
        continue;
      target[2] = t.build[0] * l.c.shoulder;
      if (!legal(target, true)) {
        fail(t.id, Arc::Direct, "zone return or boundary §7");
        continue;
      }
      for (bool late : {false, true})
        throws(&t, target, key += stride, late, index == int(PassAim::Count));
    }
    // The four route leads can all run out of field or arm. Offer the
    // braking point after a visual response, without projecting it back
    // onto the runaway route in the trajectory solver.
    if (menu.actions.size() == before && t.run.brake > 0) {
      Vec velocity = horizontal(t.run.velocity);
      double lag = secs(prep.action + prep.load) + l.c.frame_age +
                   l.c.response_ms * ms / second;
      Vec check = add(t.run.pos, scale(velocity, lag + norm(velocity) / (2 * t.run.brake)));
      check[2] = t.build[0] * l.c.shoulder;
      if (legal(check, true))
        for (bool late : {false, true})
          throws(&t, check, key += stride, late, false, true);
    }
  };
  // Warm the previous receiver's candidates even on a changed view.
  // The per-target upper bound uses only that receiver's own alternatives.
  // Undo the visit permutation before ranking, preserving random draws.
  const TrackView *first = nullptr;
  if (!l.exact && pool.best && pool.best->family == Family::Pass)
    for (auto &t : people)
      if (t.own && t.id == pool.best->partner)
        first = &t;
  size_t begin = menu.actions.size(), fb = menu.failures.size();
  if (first) {
    visit(*first);
    ++pool.stats->warm;
  }
  size_t after = menu.actions.size(), fa = menu.failures.size();
  for (auto &t : people)
    if (t.own) {
      if (&t != first)
        visit(t);
      else {
        std::rotate(menu.actions.begin() + begin, menu.actions.begin() + after,
                    menu.actions.end());
        std::rotate(menu.failures.begin() + fb, menu.failures.begin() + fa,
                    menu.failures.end());
      }
    }
  key = 0;
  if (a.role == "Keeper")
    return;
  pool.partner_best = -std::numeric_limits<double>::infinity();
  auto radius = l.pitch.goal_radius;
  // No delivered track is not evidence of an undefended goal. Integrate
  // an available, publicly named unseen Keeper in shot pricing only.
  // Moment-match a uniform prior over the mouth to the ordinary lane law.
  // Never insert a sighting, mark, cue or gaze target in the athlete view.
  const auto observed = people.size();
  for (const auto &status : v.public_state.personnel) {
    if (status.team == v.team || status.role != "Keeper" || !status.on_field ||
        status.excluded ||
        std::any_of(people.begin(), people.end(),
                    [&](auto &person) { return person.id == status.id; }))
      continue;
    auto it = v.others.find(status.id);
    if (it == v.others.end())
      continue;
    const auto &profile = it->second;
    TrackView prior{};
    prior.id = status.id;
    prior.active = prior.keeper = true;
    prism::Motion anchor{};
    anchor.position = goal;
    prior.run = racer(anchor, profile);
    prior.build = profile.build;
    if (prior.build[0] <= 0)
      prior.build = {l.c.avg_height, l.c.avg_reach, l.c.avg_mass};
    prior.catching = profile.traits[size_t(Ability::Catch)].mean;
    prior.jump = std::max(0., profile.traits[size_t(Ability::Leap)].mean);
    prior.reach = prior.build[1] - l.c.shoulder * prior.build[0];
    prior.variance = prior.projected.sd = radius / std::sqrt(3.);
    prior.projected.pos = goal;
    people.push_back(prior);
    pool.packs.clear();
    pool.prepared = false;
  }
  for (int i = 0; i < int(l.c.aperture_cols); i++) {
    double y = radius * ((2 * i + 1) / l.c.aperture_cols - 1);
    auto h = std::sqrt(square(radius) - square(y));
    for (int j = 0; j < int(l.c.aperture_rows); j++) {
      double z = std::max(l.flight.material.diameter / 2,
                          h * (j + 1. / 2) / l.c.aperture_rows);
      for (bool late : {false, true})
        throws(nullptr, {goal[0], goal[1] + y, z}, key += stride, late);
    }
  }
  if (people.size() != observed) {
    people.resize(observed);
    pool.prepared = false;
    pool.approaches.clear();
    pool.packs.clear();
  }
}
} // namespace cx::decision
