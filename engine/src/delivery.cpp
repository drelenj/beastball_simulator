#include "menu.hpp"
#include "throw_motor.hpp"
namespace cx::decision {
// Aiming samples are proposals. A proposal is valued only on Flight's stepped
// path. Opponents are priced at nearest projected passage on EACH leg.
void Search::deliver(Option &o, const Delivery &d, const State &end,
                     double total, double error, Vec target, const TrackView *t,
                     const std::vector<Impact> &hits) {
  auto u = horizontal(sub(end.p, d.point));
  double range = norm(u), elapsed = total - o.flight;
  double deviation =
      quadrature(d.sigma_angle * range, d.sigma_speed * o.flight);
  double survival = 1, keeper = 0, block = 0, near = 0;
  // First-order error transport. Use the nominal stepped path for
  // impact times and velocities. Derivatives keep nominal tangential
  // retention and omit drag variation and spin-axis uncertainty.
  auto arm = unit(d.relative);
  auto side = Vec{-arm[1], arm[0], 0};
  auto pitch = add(scale(axis(arm), -arm[2]), Vec{0, 0, norm(side)});
  auto angular = norm(d.relative) * d.sigma_angle;
  std::array<Vec, 3> innovations{scale(side, angular), scale(pitch, angular),
                                 scale(arm, d.sigma_speed)};
  auto errors = [&](double span) {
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
    auto tangent = speed ? scale(relative, 1 / speed) : Vec{};
    // Principal variances follow from the trace and determinant.
    // Cauchy-Binet avoids constructing a basis for the transverse plane.
    auto displacement = errors(span);
    double det = 0, trace = 0;
    for (size_t i = 0; i < displacement.size(); i++) {
      auto a = displacement[i], b = displacement[(i + 1) % displacement.size()];
      Vec area{a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
               a[0] * b[1] - a[1] * b[0]};
      det += square(dot(tangent, area));
      trace += square(norm(sub(a, scale(tangent, dot(a, tangent)))));
    }
    double spread = std::sqrt(std::max(0., square(trace / 2) - det));
    double hit = 0;
    for (double w : directions) {
      auto variance = trace / 2 + spread * (2 * w - 1);
      hit +=
          variance > 0
              ? 1 - decay(std::min(double(std::numeric_limits<double>::digits),
                                   square(l.c.two_window) / (2 * variance)))
              : 1.;
    }
    hit /= directions.size();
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
    LaneLaw grip{1, set ? secure(1) : 0, set ? 0 : secure(l.c.unset_share)};
    return std::pair(hit, grip.secure({1, double(set)}));
  };
  auto acceleration = [&](Vec v) {
    auto dv = scale(v, -l.flight.material.drag * norm(v));
    dv[2] -= l.flight.gravity;
    return dv;
  };
  std::array<Vec, 2> initial = {acceleration(d.world),
                                hits.empty() ? Vec{}
                                             : acceleration(hits[0].after.v)};
  double secured = 0;
  Vec lost = end.p;
  double weight = 0;
  for (auto &op : people)
    if (!op.own && op.active) {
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
        if (l.exact || l.flight.magnus || i >= initial.size())
          sample = l.flight.free(start, span);
        else {
          auto mid = add(start.v, scale(initial[i], span / 2));
          sample.p = add(start.p, scale(mid, span));
          sample.v = add(start.v, scale(acceleration(mid), span));
        }
        auto point = sample.p;
        double at = elapsed + from + span;
        // A defender cannot respond to the direction of the throw
        // before seeing it. Ball travel and recovery use separate clocks.
        double response = std::max(
            0., from + span - (l.c.sense_ms + l.c.response_ms) * ms / second);
        auto origin = add(op.run.pos, scale(op.run.velocity, at - response));

        double sd = quadrature(op.variance, quadrature(op.run.uncertainty * at,
                                                       grow * at * at / 2));
        double reach = op.reach + travel(op.run, sub(point, origin), response);
        // The height factor is in [0,1]. A smaller horizontal probability
        // cannot increase this defender's maximum across legs.
        double horizontal_chance =
            probability(reach - distance(point, origin), sd);
        if (horizontal_chance > hazard) {
          auto jump = op.jump;
          auto lift =
              std::min(response, std::sqrt(2 * jump / l.flight.gravity));
          double vertical =
              op.build[1] + lift * (std::sqrt(2 * jump * l.flight.gravity) -
                                    l.flight.gravity * lift / 2);
          // Lower as well as upper reach matters for a dipping bounce.
          double low = op.build[1] - 2 * op.reach;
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
          if (chance > hazard) {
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
      double stopped = survival * hazard;
      secured += stopped * grip;
      if (op.keeper)
        keeper += stopped;
      else
        block += stopped;
      if (stopped > weight) {
        lost = position;
        weight = stopped;
      }
      survival *= 1 - hazard;
      auto diff = sub(target, op.run.pos);
      if (near < 1)
        near = std::max(
            near, probability(op.reach + travel(op.run, diff, total + cadence) -
                                  distance(target, op.run.pos),
                              op.projected.sd));
    }
  auto loose = [&](Vec x) {
    return l.at(x, self.attack, count, clock - total, Phase::Live, Side::Loose,
                1 - near);
  };
  if (!t) {
    double radius = l.pitch.goal_radius;
    // A faster release mostly changes crossing time. Only its
    // components across the goal plane change the aperture hit.
    auto aperture = sub(end.p, goal);
    aperture[0] = 0;
    double edge = norm(aperture);
    double radial = 0, vertical = 0;
    for (auto dx : errors(o.flight)) {
      if (end.v[0])
        dx = sub(dx, scale(end.v, dx[0] / end.v[0]));
      radial += square(edge ? dot(dx, aperture) / edge : norm(dx));
      vertical += square(dx[2]);
    }
    double on = probability(radius - edge, std::sqrt(radial)) *
                probability(end.p[2], std::sqrt(vertical));
    double dist = distance(d.point, goal);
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
    auto next = add(target, scale(t->run.velocity, cadence));

    double sd = quadrature(t->variance, grow * total * total / 2);
    auto expected = add(t->run.pos, scale(t->run.velocity, total));
    if (t->projected.known)
      expected = prediction.forecast(v, l, t->id, total).pos;
    else
      sd = quadrature(sd, distance(expected, t->projected.pos));
    auto [contact, grip] = capture(end, o.flight, *t);
    // The receiver can correct to the observed trajectory during
    // flight. Use the same acceleration law as the interception race.
    double response =
        std::max(0., o.flight - (l.c.sense_ms + l.c.response_ms) * ms / second);
    double recovery =
        std::max(0., travel(t->run, sub(target, expected), response));
    double spatial = contact * probability(t->reach + recovery - error -
                                               distance(target, expected),
                                           sd);
    double caught = grip * spatial;
    // A missed reception is still a moving ball. Estimate its first floor
    // contact using the same drag and ground crossing as the flight lab.
    auto floor = l.exact ? l.flight.ground(end) : l.table.ground(end);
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
    o.score.add(Result::Catch, live * caught * (1 - near),
                ep(next, total + cadence));
    o.score.add(Result::Immediate, live * caught * near,
                ep(target, total, 1, Side::Own, Phase::Scrim));
    o.score.add(Result::Drop, std::max(0., live * (1 - caught) - sails),
                loose(end.p));
  }
  menu.actions.push_back(o);
}
void Search::throws(const TrackView *t, Vec aim, int key, bool late) {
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
        double decel = l.c.brake * skill(a.ratings, Rating::Deceleration);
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
  auto launch = [&](const Request &q, Vec dir, Vec az) {
    if (l.exact)
      return model.launch(a, q);
    auto &data = styles[size_t(q.style)];
    auto d = data.sample;
    auto step = motion(q, az);
    auto factor =
        step.factor * (1 - l.c.spin_cost * q.spin_rate / l.c.spin_max);
    auto speed = q.speed * factor;
    double effort = speed / (d.cap * factor);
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
  bool same = !l.exact && cache.present && cache.id == name &&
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
  auto price = [&](const Proposal &plan) {
    auto &[variant, arc, q, span, error, elapsed, end, launch, hit] = plan;
    Option o{};
    o.family = t ? Family::Pass : Family::Shot;
    o.partner = name;
    o.target = aim;
    o.variant = variant;
    found[size_t(arc)]++;
    o.arc = arc;
    o.request = q;
    o.delay = delay;
    o.flight = span;
    o.pose = a.body.pose;
    o.heading = q.azimuth;
    o.planned = t && t->projected.known;
    hits.clear();
    if (arc == Arc::Bounce)
      hits.push_back(hit);
    deliver(o, launch, end, elapsed, error, aim, t, hits);
  };
  auto axis0 = axis(sub(aim, here));
  if (!norm(axis0))
    axis0 = {1, 0, 0};
  auto yaw0 = bearing(axis0);
  auto test = [&](Request q, Arc arc, double span, bool refine) {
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
    Vec correction{};
    q.speed = cap;
    double action = secs(prep.action);
    for (int iter = 0; iter < int(l.c.correction_steps); iter++) {
      q.speed = cap;
      auto step = motion(q, az);
      auto dt = delay + action + secs(prep.load + step.plant + step.brake);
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
        auto upward = std::sqrt(2 * g * (rise + l.c.two_window));
        auto impact = upward / l.flight.material.restitution;
        auto vz =
            std::sqrt(std::max(0., square(impact) - 2 * g * (point[2] - rad)));
        auto ground =
            (vz + std::sqrt(square(vz) + 2 * g * (point[2] - rad))) / g;
        auto leg =
            (upward - std::sqrt(std::max(0., square(upward) - 2 * g * rise))) /
            g;
        span = ground + leg;
        want = scale(delta, 1 / (ground + l.flight.material.horizontal * leg));
        want[2] = vz;
      }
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
      auto d = launch(q, dir, az);
      double ready = delay + secs(d.load + d.action + d.plant + d.brake);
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
        if (arc != Arc::Bounce && !l.flight.magnus &&
            norm(horizontal(d.world)) * span + l.c.two_window <
                distance(d.point, target))
          return;
        sampled[index]++;
        if (!l.exact && arc == Arc::Bounce && !l.flight.magnus) {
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
        Proposal solution{
            variant, arc,        q,
            span,    norm(miss), ready + span,
            landed,  d,          hits.empty() ? Impact{} : hits.front()};
        if (!refine)
          cache.coarse.push_back(solution);
        price(solution);
        return;
      }
      if (q.speed == cap && dot(miss, rel) > 0 && arc != Arc::Bounce)
        return;
      if (arc == Arc::Bounce) {
        // Keep the vertical impact fixed while correcting horizontal slip.
        miss[2] = 0;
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
    // Reprice the incumbent first, then restore canonical order before
    // refinement, tie resolution and rating draws.
    auto &list = cache.coarse;
    auto old = list.end();
    if (pool.best)
      old = std::find_if(list.begin(), list.end(), [&](auto &o) {
        return pool.best->partner == name && pool.best->variant == o.variant;
      });
    if (old != list.end()) {
      price(*old);
      pool.stats->warm++;
    }
    for (auto it = list.begin(); it != list.end(); ++it)
      if (it != old)
        price(*it);
    if (old != list.end())
      std::rotate(menu.actions.begin() + start,
                  menu.actions.begin() + start + 1,
                  menu.actions.begin() + start + (old - list.begin()) + 1);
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
                   (1 + l.flight.material.drag * len);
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
        }
      }
    }
    cache.trials = menu.trials - trials;
    cache.unsearched = menu.unsearched - unsearched;
  }
  for (auto arc : {Arc::Direct, Arc::High, Arc::Bounce})
    if (!found[size_t(arc)])
      fail(name, arc, "no convergence on sampled arc");
  if (start == menu.actions.size())
    return;
  auto winner = [&]() {
    return *std::max_element(
        menu.actions.begin() + start, menu.actions.end(),
        [](auto &x, auto &y) { return x.score.value < y.score.value; });
  };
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
    auto best = winner();
    // Bound refinements by the envelope of all terminal values.
    auto incumbent = best.score.value;
    for (auto &o : menu.actions)
      if (o.family == best.family && o.partner == name)
        incumbent = std::max(incumbent, o.score.value);
    if (incumbent >= upper) {
      menu.bounded++;
      break;
    }
    step /= 2;
    for (int sign : {-1, 1}) {
      variant = key + stride - 1 - 2 * i - int(sign > 0);
      test(best.request, best.arc, best.flight * (1 + sign * step), true);
    }
  }
}
void Search::passes() {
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
    key = 0;
    if (!t.active) {
      fail(t.id, Arc::Direct, "unavailable player §9");
      return;
    }
    exchange(t);
    auto space =
        add(t.projected.pos, scale(forward, travel(t.run, forward, cadence)));
    for (auto target : {t.run.pos, t.projected.pos, space}) {
      target[2] = t.build[0] * l.c.shoulder;
      if (!legal(target, true)) {
        fail(t.id, Arc::Direct, "zone return or boundary §7");
        continue;
      }
      for (bool late : {false, true})
        throws(&t, target, key += stride, late);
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
  auto radius = l.pitch.goal_radius;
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
}
} // namespace cx::decision
