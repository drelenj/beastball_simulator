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
  // A catch and swat at the same meeting, for example, share a path.
  auto duplicate = [](const Option &x, const Option &y) {
    return x.heading == y.heading && x.effort == y.effort &&
           x.family == y.family && x.move == y.move && x.target == y.target &&
           x.partner == y.partner;
  };
  for (auto &o : menu.actions)
    if (o.effort > 0) {
      if (!moving.empty() && duplicate(*moving.back().action, o))
        continue;
      auto dir = direction(o.heading, 0);
      moving.push_back({&o, scale(dir, travel(own, dir, h, o.effort) / h)});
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
  for (auto &d : people) {
    auto dx = horizontal(sub(d.run.pos, here));
    double width = breadth * (b.height + d.build[0]);
    // Project from the delivered track using the five already computed
    // one-frame intent velocities. Keep their dispersion and the part 3a
    // drift. Route and voice priors still use the planned point at h.
    Projection forecast{};
    if (d.own && (v.own.play.jobs.contains(d.id) ||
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
    double neck_band = (b.height + d.build[0]) * l.c.limb_radius;
    double loss_scale =
        (1 + law.restitution) * d.build[2] / (d.build[2] + b.mass);
    for (auto &[ptr, planned] : moving) {
      auto &o = *ptr;
      if (intentional(o, d.id, forecast.pos, width))
        continue;
      Vec relative = sub(planned, velocity);
      double t = closest_time(dx, relative, h);
      if (!t)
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
      double cost = l.baseline * (time / l.c.drive_s + fall);
      if (!d.own) {
        // Head/neck is narrower than the shoulder envelope. Its joint
        // probability is nested in the collision probability. Rewind
        // and the actual contact verdict belong only to the official.
        if (dot(planned, dx) > 0) {
          double high = fraction(probability(sep + neck_band, sd) -
                                 probability(sep - neck_band, sd));
          high *= probability(b.height - l.c.shoulder * d.build[0],
                              sd + b.height * l.c.limb_radius);
          o.collision_cost += high * (l.c.flagrant_award + l.baseline +
                                      l.baseline * l.c.major_s /
                                          (l.c.drive_s * l.c.surface_players));
        }
        if (frozen)
          cost += l.baseline;
      }
      o.collision_cost += hit * cost;
    }
  }
  const Option *last = nullptr;
  for (auto &o : menu.actions)
    if (o.effort > 0) {
      if (last && duplicate(*last, o))
        o.collision_cost = last->collision_cost;
      last = &o;
      o.score.value -= o.collision_cost;
    }
}
Command steer(const AthleteView &v, const League &l, const Option &o,
              Command c) {
  auto &b = v.self.body;
  if (c.drive < 0 || b.prone || b.jump != Jump::Grounded)
    return c;
  double h = l.p["avoid_s"],
         width = std::max(l.p["shoulder_width"] / 2,
                          std::sqrt(square(l.p["foot_length"]) +
                                    square(l.p["hip_width"] / 2))) +
                 l.c.limb_radius;
  Vec u = horizontal(b.velocity);
  double soon = h + 1;
  Vec correction{};
  for (auto &[id, m] : v.memory.tracks) {
    auto dx = horizontal(sub(m.position, b.position)),
         gain = sub(u, horizontal(m.velocity));
    double a = dot(gain, gain), approach = dot(gain, dx);
    if (approach <= 0 || !a)
      continue;
    auto k = v.others.find(id);
    double height = k == v.others.end() ? 0 : k->second.build[0];
    double radius = width * (b.height + (height > 0 ? height : l.c.avg_height));
    auto t = std::min(h, approach / a);
    Vec miss = sub(dx, scale(gain, t));
    if (dot(miss, miss) >= square(radius) ||
        intentional(o, id, add(m.position, scale(m.velocity, t)), radius))
      continue;
    double entry =
        (approach -
         std::sqrt(std::max(0., square(approach) -
                                    a * (dot(dx, dx) - square(radius))))) /
        a;
    if (entry >= soon)
      continue;
    soon = entry;
    auto right = axis({gain[1], -gain[0], 0});
    correction =
        axis(sub(scale(right, dot(miss, right) > 0 ? -1 : 1), axis(dx)));
  }
  if (soon <= h) {
    c.direction = bearing(correction);
    c.drive = 0; // request lateral traction only. Part 1 limits the turn.
  }
  return c;
}
} // namespace cx::decision
