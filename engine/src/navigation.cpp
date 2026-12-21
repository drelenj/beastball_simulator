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
// Finite-horizon ORCA. A plane accepts velocities x with n.x >= d.
// Project the preferred velocity on the intersection of a speed disk
// and half planes. Each violated line reduces the problem to a segment.
namespace {
struct Plane {
  Vec n;
  double d;
};
using Planes = std::vector<Plane>;
double det(Vec a, Vec b) { return a[0] * b[1] - a[1] * b[0]; }
Vec left(Vec a) { return {-a[1], a[0], 0}; }
bool project(const Planes &lines, size_t motor, double cap, Vec preferred,
             double slack, Vec &v) {
  v = norm(preferred) > cap ? scale(unit(preferred), cap) : preferred;
  auto offset = [&](size_t i) { return lines[i].d - (i < motor ? 0 : slack); };
  for (size_t i = 0; i < lines.size(); ++i) {
    auto n = lines[i].n;
    double d = offset(i);
    if (dot(v, n) >= d)
      continue;
    if (d > cap)
      return false;
    auto p = scale(n, d), t = left(n);
    double hi = std::sqrt(std::max(0., cap * cap - d * d)), lo = -hi;
    for (size_t j = 0; j < i; ++j) {
      auto slope = dot(t, lines[j].n), rhs = offset(j) - dot(p, lines[j].n);
      if (slope > 0)
        lo = std::max(lo, rhs / slope);
      else if (slope < 0)
        hi = std::min(hi, rhs / slope);
      else if (rhs > 0)
        return false;
      if (lo > hi)
        return false;
    }
    v = add(p, scale(t, std::clamp(dot(preferred, t), lo, hi)));
  }
  return true;
}
} // namespace
Command steer(const AthleteView &v, const League &l, const Option &o,
              Command c) {
  auto &b = v.self.body;
  if (b.prone || b.jump != Jump::Grounded)
    return c;
  auto h = l.p["avoid_s"],
       width = std::max(l.p["shoulder_width"] / 2,
                        std::sqrt(square(l.p["foot_length"]) +
                                  square(l.p["hip_width"] / 2))) +
               l.c.limb_radius;
  auto k = Limits(v.self.ratings, l.p);
  Vec u = horizontal(b.velocity);
  double speed = norm(u);
  Vec forward = speed ? scale(u, 1 / speed) : direction(c.direction, 0);
  auto lateral = left(forward);
  // Project the requested cut as well as acceleration. The actual step
  // still runs through move(), including hip, gaze and shared traction.
  auto direction_wanted = direction(c.direction, 0);
  double top = k.top * (c.holding_set ? k.set_run : 1.) *
               (c.mode == Mode::Back      ? k.back
                : c.mode == Mode::Shuffle ? k.shuffle
                                          : 1.);
  auto cap = std::max(speed, top);
  auto accel = top > 0 ? k.drive * std::max(0., 1 - speed / top) : 0.;
  auto dv = h * (c.drive < 0 ? k.brake : accel) * c.drive;
  Vec desired = scale(direction_wanted, std::clamp(speed + dv, 0., cap));
  thread_local Planes lines;
  lines.clear();
  bool blocked = false;
  auto plane = [&](Vec n, double d) {
    lines.push_back({n, d});
    blocked |= dot(desired, n) < d;
  };
  auto obstacle = [&](Vec dx, Vec other, double r, bool share) {
    double d2 = dot(dx, dx), rr = r * r;
    auto rv = sub(u, other);
    if (d2 > square(r + h * (norm(other) + cap)))
      return;
    // At a stationary obstacle an axial approach projects onto the
    // cutoff circle as pure braking, then stalls. Select its supporting
    // tangent on the passing side instead. Keep the half-plane in the
    // joint solve (including the ordinary traction polygon).
    if (!share && other == Vec{} && d2 > rr && dot(dx, desired) > 0 &&
        norm(sub(dx, scale(desired, closest_time(dx, desired, h)))) < r) {
      double side = det(dx, u) ? det(dx, u) : det(dx, desired);
      auto tangent =
          scale(sub(scale(left(dx), (side > 0 ? 1. : -1.) * std::sqrt(d2 - rr)),
                    scale(dx, r)),
                1 / d2);
      plane(tangent, 0);
      return;
    }
    auto w = sub(rv, scale(dx, 1 / h));
    auto len = norm(w);
    Vec n;
    double delta;
    if (d2 <= rr || (dot(w, dx) < 0 && square(dot(w, dx)) > rr * dot(w, w))) {
      // Already intersecting perceived envelopes need a separating
      // velocity. Use the motor step for an existing overlap.
      auto tau = d2 <= rr ? k.dt : h;
      if (d2 <= rr) {
        w = sub(rv, scale(dx, 1 / tau));
        len = norm(w);
      }
      n = len ? scale(w, 1 / len) : scale(forward, -1);
      delta = r / tau - len;
    } else {
      // Orthogonal projection onto the nearer tangent of the cone.
      double side = det(dx, w) > 0 ? 1. : -1.;
      n = scale(sub(scale(left(dx), side * std::sqrt(d2 - rr)), scale(dx, r)),
                1 / d2);
      delta = -dot(rv, n);
    }
    plane(n, dot(u, n) + (share ? delta / 2 : delta));
  };
  auto neighbour = [&](const Id &id, const prism::Motion &m) {
    auto lag = secs(std::max<Tick>(0, v.clocks.now - m.updated));
    auto vel = horizontal(m.velocity);
    auto now = add(m.position, scale(vel, lag));
    auto dx = horizontal(sub(now, b.position));
    auto it = v.others.find(id);
    double height = it == v.others.end() ? 0 : it->second.build[0];
    if (height <= 0)
      height = l.c.avg_height;
    double r = width * (b.height + height);
    if (!m.low_profile && !id.empty() &&
        intentional(
            o, id, add(now, scale(vel, closest_time(dx, sub(desired, vel), h))),
            r))
      return;
    if (m.low_profile) {
      r += height *
           std::max(b.com_height / b.height, 1 - b.com_height / b.height);
      obstacle(dx, {}, r, false);
      if (norm(vel))
        obstacle(add(dx, scale(vel, h)), {}, r, false);
    }
    obstacle(dx, vel, r, !m.low_profile && m.team == v.team);
  };
  for (auto &[id, m] : v.memory.tracks)
    neighbour(id, m);
  for (auto &m : v.memory.radar)
    neighbour({}, m);
  if (!blocked)
    return c;
  // Bound the horizon velocity correction by the part-1 traction
  // envelope. Inscribe chords, with separate brake and drive halves.
  auto obstacles = lines.size();
  const int sides = int(l.p["orca_edges"]);
  Vec previous{};
  for (int i = 0; i <= sides; ++i) {
    auto d = direction((i % sides) * 2 * std::numbers::pi / sides, 0);
    auto budget =
        (1 - k.balance) * (std::abs(d[0]) + std::abs(d[1])) + k.balance;
    Vec point =
        add(u, scale(add(scale(forward, d[0] * (d[0] < 0 ? k.brake : accel)),
                         scale(lateral, k.side * d[1])),
                     h / budget));
    if (i && norm(sub(point, previous))) {
      auto n = unit(left(sub(point, previous)));
      lines.push_back({n, dot(point, n)});
    }
    previous = point;
  }
  std::rotate(lines.begin(), lines.begin() + obstacles, lines.end());
  auto fixed = lines.size() - obstacles;
  Vec best = u, trial{};
  if (project(lines, fixed, cap, desired, 0, trial))
    best = trial;
  else {
    // Minimise the worst remaining normal-speed deficit in a crowd.
    // Never relax the motor constraints, even inside overlapping tracks.
    double lo = 0, hi = 0;
    for (size_t i = fixed; i < lines.size(); ++i)
      hi = std::max(hi, lines[i].d - dot(u, lines[i].n));
    for (int i = 0; i < int(l.p["orca_steps"]); ++i) {
      auto slack = (lo + hi) / 2;
      if (project(lines, fixed, cap, desired, slack, trial)) {
        best = trial;
        hi = slack;
      } else
        lo = slack;
    }
  }
  double change = norm(best) - speed;
  if (norm(best))
    c.direction = bearing(best);
  double limit = change < 0 ? k.brake : accel;
  c.drive = limit ? std::clamp(change / (h * limit), -1., 1.) : 0;
  return c;
}
} // namespace cx::decision
