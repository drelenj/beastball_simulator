#include "menu.hpp"
namespace cx::decision {
namespace {
bool intentional(const Option &o, const Id &id, Vec position, double radius) {
  using contact::Move;
  if (o.family == Family::Meet || o.family == Family::Loose)
    return distance(o.target, position) <= radius;
  return o.partner == id &&
         (o.family == Family::Block || o.family == Family::Finish ||
          o.family == Family::Shed || o.move == Move::StiffArm ||
          o.move == Move::Truck);
}
double closest_time(Vec separation, Vec gain, double horizon) {
  auto speed = dot(gain, gain);
  return speed ? std::clamp(dot(separation, gain) / speed, 0., horizon) : 0;
}
} // namespace
double body_chance(double lateral, double height, double extent, double radius,
                   double sx, double sz) {
  auto mass = [](double x, double lo, double hi, double sd) {
    return sd > 0 ? fraction(probability(hi - x, sd) - probability(lo - x, sd))
                  : double(x >= lo && x <= hi);
  };
  return mass(lateral, -radius, radius, sx) *
         mass(height, -radius, extent + radius, sz);
}
// Integrate the union of transverse intervals. At shoulder and hip
// transitions the end caps are circular. Use a front-facing upright
// silhouette where the observer lacks a delivered joint pose.
double silhouette(const League &l, double lateral, double z, double height,
                  double reach, double r, double sx, double sz) {
  struct Interval {
    double a, b;
  };
  auto arm = height * l.p["shoulder_width"] / 2;
  auto leg = height * l.p["hip_width"] / 2;
  auto hip = height * l.c.hip;
  auto section = [&](double zz) {
    std::array<Interval, 1 + 2 + 2> slices{};
    size_t count = 0;
    auto put = [&](double y, double bottom, double top) {
      auto dz = zz - std::clamp(zz, bottom, std::max(bottom, top));
      if (std::abs(dz) > r)
        return;
      auto w = std::sqrt(std::max(0., r * r - dz * dz));
      slices[count++] = {y - w, y + w};
    };
    put(0, hip, height);
    for (auto sign : {-1, 1}) {
      put(sign * leg, 0, hip);
      put(sign * arm, height * l.c.shoulder, reach);
    }
    if (!count)
      return 0.;
    for (size_t i = 1; i < count; i++)
      for (size_t j = i; j && slices[j].a < slices[j - 1].a; --j)
        std::swap(slices[j], slices[j - 1]);
    double sum = 0;
    auto cur = slices[0];
    for (size_t i = 1; i <= count; i++) {
      if (i < count && slices[i].a <= cur.b)
        cur.b = std::max(cur.b, slices[i].b);
      else {
        sum += body_chance(lateral - (cur.a + cur.b) / 2, 0, 0,
                           (cur.b - cur.a) / 2, sx, 0);
        if (i < count)
          cur = slices[i];
      }
    }
    return fraction(sum);
  };
  if (!sz)
    return section(z);
  // Symmetric two-point quadrature preserves vertical mean and variance.
  return (section(z - sz) + section(z + sz)) / 2;
}
void Search::price_paths() {
  auto &b = a.body;
  auto &law = l.law;
  double h = p["avoid_s"], breadth = p["shoulder_width"] / 2 + l.c.limb_radius;
  double omega = std::sqrt(law.g / b.com_height);
  double reach =
      norm(sub(b.parts[size_t(Part::LLeg)].to,
               b.parts[size_t(Part::LLeg)].from)) *
      (law.step_base + law.step_balance * skill(a.ratings, Rating::Balance));
  auto &moving = pool.moving;
  moving.clear();
  auto &same = pool.equivalent;
  same.clear();
  // A catch and swat at the same meeting, for example, share a path.
  // Block, rip, swim and refit may differ in strike height. Only the
  // horizontal run and the intended opponent enter this path price.
  // Their individual strike-height foul scores are already in the menu.
  auto duplicate = [h](const Option &x, const Option &y) {
    return x.heading == y.heading && x.effort == y.effort &&
           x.family == y.family && x.move == y.move &&
           (x.target == y.target || (x.family == Family::Block && !x.dive)) &&
           x.partner == y.partner && x.dive == y.dive && x.lunge == y.lunge &&
           x.jump == y.jump &&
           (!(x.dive || x.jump || x.lunge) || x.takeoff == y.takeoff ||
            (x.takeoff >= h && y.takeoff >= h));
  };
  for (auto &o : menu.actions)
    if (o.effort > 0 || o.dive) {
      // Catch and swat visit all forms at a given epoch in two
      // consecutive runs. Reuse the path even across intervening forms.
      const Option *source = nullptr;
      auto limit =
          o.contest == Action::Leave ? size_t(1) : size_t(Skill::Dive) + 1;
      for (size_t i = 0; i < std::min(limit, moving.size()); ++i) {
        auto *previous = moving[moving.size() - i - 1].action;
        if (duplicate(*previous, o)) {
          source = previous;
          break;
        }
      }
      if (source) {
        same.emplace_back(&o, source);
        continue;
      }
      auto dir = direction(o.heading, 0);
      auto way = travel(own, dir, h, o.effort);
      if ((o.lunge || o.jump) && o.takeoff < h) {
        double before = travel(own, dir, o.takeoff, o.effort);
        double speed = o.takeoff > 0 ? before / o.takeoff
                                     : std::max(0., dot(own.velocity, dir));
        double elapsed = h - o.takeoff;
        way = before + speed * elapsed;
        if (o.lunge) {
          double t = fraction(elapsed / law.step_time);
          way =
              before +
              speed * (law.step_time * t * (1 - (1 - l.c.exit_share) * t / 2) +
                       l.c.exit_share * std::max(0., elapsed - law.step_time)) +
              reach * t * t * (1 + 2 * (1 - t));
        }
      }
      if (o.dive && o.takeoff < h) {
        // The dive replaces propulsion. Use the same launch and
        // coast as the motor, including dives already within reach.
        double before = travel(own, dir, o.takeoff, o.effort);
        double fall =
            std::sqrt(2 * (b.com_height - b.parts[size_t(Part::Torso)].radius) /
                      limits.gravity);
        double maximum =
            limits.dive_share * std::sqrt(2 * limits.gravity * limits.leap);
        double needed = std::max(0., distance(here, o.target) - before -
                                         (b.standing_reach - b.com_height));
        way = before + (h - o.takeoff) * std::min(needed / fall, maximum);
      }
      moving.push_back({&o, scale(dir, way / h)});
    }
  if (moving.empty())
    return;
  // The normal interval mass is zero at double precision once
  // its nearer edge already contains the whole CDF.
  auto growth =
      (l.c.predict_min +
       l.c.predict_loss * (1 - skill(a.ratings, Rating::Anticipation))) *
      l.c.drive * h * h / 2;
  auto extend = h / secs(Tick(l.c.sense_ms) * ms);
  auto self_span = h * std::max(limits.top, norm(own.velocity));
  for (auto &[ptr, planned] : moving)
    self_span = std::max(self_span, h * norm(planned));
  for (auto &d : people) {
    auto dx = horizontal(sub(d.run.pos, here));
    double width = breadth * (b.height + d.build[0]);
    // A tipped trunk spreads the occupied space along the ground.
    // No orientation estimate is delivered, so use the larger of
    // head/foot excursions about the COM for this optical cue.
    double extension = d.low
                           ? d.build[0] * std::max(b.com_height / b.height,
                                                   1 - b.com_height / b.height)
                           : 0;
    width += extension;
    // Project from the delivered track using the five already computed
    // one-frame intent velocities. Keep their dispersion and the part 3a
    // drift. Route and voice priors still use the planned point at h.
    Projection forecast{};
    if (d.low) {
      forecast.pos = add(d.run.pos, scale(horizontal(d.run.velocity), h));
      forecast.sd = quadrature(d.variance, h * d.run.uncertainty);
    } else if (d.own && (v.own.play.jobs.contains(d.id) ||
                         called(v, d.id, Meaning::Handoff, l) || d.marked ||
                         called(v, d.id, Meaning::Request, l) ||
                         called(v, d.id, Meaning::Pass, l))) {
      forecast = prediction.forecast(v, l, d.id, h);
    } else {
      auto &mix = prediction.beliefs.at(d.id);
      Vec mean{};
      for (size_t j = 0; j < mix.weights.size(); ++j)
        mean = add(mean, scale(mix.expected[j], mix.weights[j]));
      double var = 0;
      for (size_t j = 0; j < mix.weights.size(); ++j)
        var += mix.weights[j] * square(distance(mean, mix.expected[j]));
      forecast.pos = add(d.run.pos, scale(sub(mean, mix.observed), extend));
      forecast.sd =
          std::sqrt(square(d.variance) + square(growth) +
                    square(d.run.uncertainty * h) + var * square(extend));
    }
    double span = width + self_span + distance(d.run.pos, forecast.pos);
    if (norm(dx) > span && probability(norm(dx) - span, forecast.sd) == 1)
      continue;
    auto velocity = scale(horizontal(sub(forecast.pos, d.run.pos)), 1 / h);
    bool frozen = false;
    if (!d.own)
      for (auto &s : v.public_state.personnel)
        if (s.id == d.id) {
          frozen = s.frozen;
          break;
        }
    double neck_band = (b.height + d.build[0]) * l.c.limb_radius + extension;
    double loss_scale =
        (1 + law.restitution) * d.build[2] / (d.build[2] + b.mass);
    for (auto &[ptr, planned] : moving) {
      auto &o = *ptr;
      if (!o.dive && !d.low && intentional(o, d.id, forecast.pos, width))
        continue;
      Vec relative = sub(planned, velocity);
      double t = closest_time(dx, relative, h);
      if (!t && (!o.dive || norm(dx) > width))
        continue;
      double sd = std::max(d.variance, forecast.sd * t / h);
      double sep = norm(sub(dx, scale(relative, t)));
      double hit =
          fraction(probability(sep + width, sd) - probability(sep - width, sd));
      if (!hit)
        continue;
      // Normal speed at first contact from closest pass of the two paths.
      double incidence =
          std::sqrt(fraction(1 - square(std::min(sep, width) / width)));
      double lost = norm(relative) * incidence * loss_scale;
      double fall = probability(lost / omega - reach, sd);
      double time =
          law.step_time +
          lost / std::max(limits.drive, std::numeric_limits<double>::epsilon());
      o.fall_cost += hit * l.baseline * fall;
      double cost = l.baseline * (time / l.c.drive_s + fall);
      if (!d.own) {
        // Head/neck is narrower than the shoulder envelope. Its joint
        // probability is nested in the collision probability. Rewind
        // and the actual contact verdict belong only to the official.
        if (dot(planned, dx) > 0) {
          double high = fraction(probability(sep + neck_band, sd) -
                                 probability(sep - neck_band, sd));
          if (!d.low)
            high *= probability(b.height - l.c.shoulder * d.build[0],
                                sd + b.height * l.c.limb_radius);
          double foul = high * (l.c.flagrant_award + l.baseline +
                                l.baseline * l.c.major_s /
                                    (l.c.drive_s * l.c.surface_players));
          o.foul_cost += foul;
          o.collision_cost += foul;
        }
        if (frozen)
          cost += l.baseline;
      }
      o.collision_cost += hit * cost;
    }
  }
  // Radar has neither identity nor posture. Charge a collision once
  // for unmatched returns, without assuming that an anonymous body
  // has committed an offence or is an opponent.
  for (auto &r : v.memory.radar) {
    double radius = breadth * (b.height + l.c.avg_height);
    if (std::any_of(people.begin(), people.end(), [&](auto &d) {
          return distance(d.run.pos, r.position) <= radius;
        }))
      continue;
    auto dx = horizontal(sub(r.position, here));
    auto sd = std::sqrt(r.variance[0] + r.variance[1]);
    if (norm(dx) > radius + self_span + h * norm(r.velocity) &&
        probability(norm(dx) - radius - self_span - h * norm(r.velocity), sd) ==
            1)
      continue;
    for (auto &[ptr, planned] : moving) {
      auto dv = horizontal(sub(planned, r.velocity));
      double t = closest_time(dx, dv, h);
      if (!t)
        continue;
      double sep = norm(sub(dx, scale(dv, t)));
      double chance =
          probability(sep + radius, sd) - probability(sep - radius, sd);
      double lost = (1 + law.restitution) * norm(dv) * l.c.avg_mass /
                    (b.mass + l.c.avg_mass);
      ptr->fall_cost +=
          chance * l.baseline * probability(lost / omega - reach, sd);
      ptr->collision_cost +=
          chance * l.baseline *
          ((law.step_time +
            lost / std::max(limits.drive,
                            std::numeric_limits<double>::epsilon())) /
               l.c.drive_s +
           probability(lost / omega - reach, sd));
    }
  }
  for (auto &[o, source] : same) {
    o->foul_cost = source->foul_cost;
    o->fall_cost = source->fall_cost;
    o->collision_cost = source->collision_cost;
  }
  for (auto &o : menu.actions)
    if (o.effort > 0 || o.dive)
      o.score.value -= o.collision_cost;
}
Command steer(const AthleteView &v, const League &l, const Option &o,
              Command c) {
  auto &b = v.self.body;
  if (b.prone || b.jump != Jump::Grounded)
    return c;
  double h = l.p["avoid_s"],
         width = std::max(l.p["shoulder_width"] / 2,
                          std::sqrt(square(l.p["foot_length"]) +
                                    square(l.p["hip_width"] / 2))) +
                 l.c.limb_radius;
  Vec u = horizontal(b.velocity);
  auto own_limits = Limits(v.self.ratings, l.p);
  // Commanded closing speed over the lookahead, also from rest.
  double speed = norm(u);
  auto desired = direction(c.direction, 0);
  auto step =
      std::max(
          0.,
          own_limits.drive *
              (1 - speed / std::max(own_limits.top,
                                    std::numeric_limits<double>::epsilon()))) *
      h * std::max(0., c.drive) / 2;
  Vec course = add(u, scale(desired, step));
  double soon = h + 1;
  Vec correction{};
  bool step_around = false;
  auto consider = [&](const Id &id, const prism::Motion &m) {
    auto lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
    auto other = horizontal(m.velocity);
    auto now = add(m.position, scale(other, lag));
    auto dx = horizontal(sub(now, b.position)), gain = sub(course, other);
    double a = dot(gain, gain), approach = dot(gain, dx);
    if (approach <= 0 || !a)
      return;
    auto k = v.others.find(id);
    double height = k == v.others.end() ? 0 : k->second.build[0];
    double radius = width * (b.height + (height > 0 ? height : l.c.avg_height));
    if (m.low_profile)
      radius += (height > 0 ? height : l.c.avg_height) *
                std::max(b.com_height / b.height, 1 - b.com_height / b.height);
    // The projected swept volume includes the uncertainty across
    // the lane. Propagate only the interval absent from the track.
    auto t = std::min(h, approach / a);
    Vec perp = axis({gain[1], -gain[0], 0});
    double var = 0;
    for (size_t i = 0; i < 2; ++i)
      var += square(perp[i]) *
             (m.variance[i] + square(lag + t) * m.velocity_variance[i]);
    radius += std::min(radius, std::sqrt(var));
    Vec miss = sub(dx, scale(gain, t));
    if (dot(miss, miss) >= square(radius) ||
        (!m.low_profile && !id.empty() &&
         intentional(o, id, add(now, scale(other, t)),
                     width * (b.height + height)) &&
         ((o.family != Family::Meet && o.family != Family::Loose) ||
          (m.team != v.team && v.memory.ball && !o.dive && !o.lunge &&
           distance(v.memory.ball->position, now) <= height))))
      return;
    double entry =
        (approach -
         std::sqrt(std::max(0., square(approach) -
                                    a * (dot(dx, dx) - square(radius))))) /
        a;
    if (step_around && !m.low_profile)
      return;
    if (entry >= soon && (step_around || !m.low_profile))
      return;
    step_around = m.low_profile;
    soon = entry;
    auto right = axis({gain[1], -gain[0], 0});
    correction =
        axis(sub(scale(right, dot(miss, right) > 0 ? -1 : 1), axis(dx)));
  };
  for (auto &[id, m] : v.memory.tracks)
    consider(id, m);
  for (auto &m : v.memory.radar)
    consider({}, m);
  if (soon > h)
    return c;
  // Single-obstacle escape is a candidate, never a final instruction.
  // Compare constrained steps against every swept track, including
  // non-closing neighbours. A low trunk can stop anywhere along its
  // extrapolation. Also test the stationary envelope at both ends.
  // A track farther away than the sum of both maximum swept
  // lengths and the envelope radius cannot contribute to any step.
  struct Neighbour {
    Vec now, velocity;
    double radius;
    bool low;
  };
  thread_local std::vector<Neighbour> nearby;
  nearby.clear();
  auto collect = [&](const Id &id, const prism::Motion &m) {
    auto it = v.others.find(id);
    auto H = it == v.others.end() ? l.c.avg_height : it->second.build[0];
    if (H <= 0)
      H = l.c.avg_height;
    auto r = width * (b.height + H);
    auto lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
    auto vel = horizontal(m.velocity);
    auto current = add(m.position, scale(vel, lag));
    if (!m.low_profile && !id.empty() && o.family != Family::Meet &&
        o.family != Family::Loose && intentional(o, id, current, r))
      return;
    if (m.low_profile)
      r += H * std::max(b.com_height / b.height, 1 - b.com_height / b.height);
    const double swept = h * (norm(vel) + std::max(speed, own_limits.top) +
                              h * own_limits.drive);
    if (distance(b.position, current) <= swept + r)
      nearby.push_back({current, vel, r, m.low_profile});
  };
  for (auto &[id, m] : v.memory.tracks)
    collect(id, m);
  for (auto &m : v.memory.radar)
    collect({}, m);
  Command chosen = c;
  auto rank = [&](Command candidate) {
    auto k = own_limits;
    // Sweep chords over consecutive motor steps instead of projecting
    // one instantaneous turn all the way through the conflict.
    auto steps =
        std::max(1, int(std::ceil(h / secs(l.c.clocks(v.self.ratings).sense))));
    k.dt = h / steps;
    Body projected = b;
    candidate.jump = false;
    double ground = 0, worst = 0, sum = 0;
    for (int i = 0; i < steps; ++i) {
      auto origin = projected.position;
      move(projected, k, candidate);
      auto drift = scale(horizontal(sub(projected.position, origin)), 1 / k.dt);
      for (auto &[current, vel, r, low] : nearby) {
        auto dx = horizontal(sub(current, origin));
        auto miss = [&](Vec x, Vec gain) {
          auto t = closest_time(x, gain, k.dt);
          return norm(sub(x, scale(gain, t)));
        };
        double clear = miss(add(dx, scale(vel, i * k.dt)), sub(drift, vel));
        if (low)
          clear = std::min(
              {clear, miss(dx, drift), miss(add(dx, scale(vel, h)), drift)});
        auto risk = std::max(0., 1 - clear / r);
        if (low)
          ground = std::max(ground, risk);
        worst = std::max(worst, risk);
        sum += risk * risk;
      }
    }
    return std::array{ground, worst, sum};
  };
  chosen.direction = bearing(correction);
  chosen.drive = speed && (step_around || soon * own_limits.brake < speed)
                     ? -1
                     : std::min(0., c.drive);
  if (step_around)
    chosen.torso = chosen.direction;
  else if (chosen.drive < 0)
    chosen.direction = b.travel.angle;
  auto best = rank(chosen);
  // A stationary brake used to be the only zero-penetration answer
  // considered. Test forward progress on either flank before stopping.
  if (c.drive > 0) {
    auto desired_command = c;
    for (int side : {0, -1, 1}) {
      auto alt = desired_command;
      alt.direction += side * std::numbers::pi / 2;
      auto score = rank(alt);
      if (score < best ||
          (score == best && chosen.drive <= 0 && (side || !step_around))) {
        chosen = alt;
        best = score;
      }
    }
  }
  // A close upright contest allows braking in lane. Avoid a turn
  // toward a third body. Low trunks never get this exception.
  if (best[1] > 0 &&
      (best[0] > 0 || step_around || chosen.drive >= 0 ||
       (o.family != Family::Meet && o.family != Family::Loose))) {
    for (int side : {0, 1, -1}) {
      auto alt = c;
      alt.direction = b.travel.angle + side * std::numbers::pi / 2;
      alt.drive = side ? 0 : -1;
      auto score = rank(alt);
      if (score < best) {
        chosen = alt;
        best = score;
      }
    }
  }
  return chosen;
}
} // namespace cx::decision
