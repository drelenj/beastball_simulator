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
  // Linearize launch dispersion in the two axes normal to the pass.
  // Timing shifts along the path are not a lateral miss. A contact
  // still needs a successful hands roll before it is control.
  auto capture = [&](State sample, double span, const TrackView &player) {
    auto relative = sub(sample.v, player.run.velocity);
    double speed = norm(relative);
    auto tangent = speed ? scale(relative, 1 / speed) : Vec{};
    auto arm = unit(d.relative);
    auto transverse = norm(sub(arm, scale(tangent, dot(tangent, arm))));
    auto bearing_error = norm(d.relative) * span * d.sigma_angle;
    auto pitch_error =
        quadrature(bearing_error, transverse * span * d.sigma_speed);
    // Elliptical Gaussian approximated by an equal-area isotropic disk.
    double variance = bearing_error * pitch_error;
    double hit = variance ? 1 - exponential(-std::min(
                                    double(std::numeric_limits<double>::digits),
                                    square(p["two_window"]) / (2 * variance)))
                          : 1;
    double ready = elapsed + span >= p["set_s"] ? 1 : p["unset_share"];
    double capacity = std::max(std::numeric_limits<double>::epsilon(),
                               player.catching * ready);
    return std::pair(hit, Handling{p}.probability(speed, capacity));
  };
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
        auto sample = l.flight.free(start, span);
        auto point = sample.p;
        double at = elapsed + from + span;
        double sd =
            quadrature(op.projected.sd, deviation * (from + span) / o.flight);
        double reach = op.reach + travel(op.run, sub(point, op.run.pos), at);
        auto jump = v.others.at(op.id).traits[size_t(Ability::Leap)].mean;
        double vertical =
            op.build[1] + std::min(jump, square(at) * l.flight.gravity / 2);
        auto chance = probability(reach - distance(point, op.run.pos), sd) *
                      probability(vertical - point[2], sd);
        auto [touch, success] = capture(sample, from + span, op);
        chance *= touch;
        if (chance > hazard) {
          grip = success;
          hazard = chance;
          position = point;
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
    double on = probability(radius - quadrature(end.p[1] - goal[1], end.p[2]),
                            deviation) *
                probability(end.p[2], deviation);
    double dist = distance(d.point, goal);
    auto &r = l.r;
    double pts = dist <= r["carry_radius"] ? r["carry_points"]
                 : dist < r["middle_band"] ? r["close_points"]
                 : dist < r["deep_band"]   ? r["middle_points"]
                                           : r["deep_points"];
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
    auto &motion = v.memory.tracks.at(t->id);
    double sd = quadrature(
        std::sqrt((motion.variance[0] + motion.variance[1]) / 2),
        prism::growth(skill(a.ratings, Rating::Anticipation), total, p));
    auto expected = add(t->run.pos, scale(t->run.velocity, total));
    if (t->projected.known)
      expected = prediction.forecast(v, l, t->id, total).pos;
    else
      sd = quadrature(sd, distance(expected, t->projected.pos));
    auto [contact, grip] = capture(end, o.flight, *t);
    double spatial =
        contact *
        probability(t->reach - error - distance(target, expected), sd);
    double caught = grip * spatial;
    // A missed reception is still a moving ball. Estimate its first floor
    // contact using the same drag and ground crossing as the flight lab.
    auto floor = l.flight.ground(end);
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
  int variant = key;
  std::array<size_t, 3> sampled{}, found{};
  // Reduce stepping work by bounding the *next* refinement, never by
  // dropping receivers. Rotate the starting technique across the quadrature.
  auto budget = size_t(p["arc_samples"]);
  std::vector<Impact> hits;
  auto test = [&](Request q, Arc arc, double span, bool refine) {
    auto index = size_t(arc);
    if (!refine && found[index] &&
        sampled[index] >= budget + size_t(arc == Arc::Bounce)) {
      menu.unsearched++;
      return;
    }
    menu.trials++;
    if (refine)
      menu.refined++;
    auto cap = model.cap(a, q.style);
    if (cap <= 0 || span <= 0)
      return;
    auto target = aim;
    Vec correction{};
    q.speed = cap;
    double action = secs(model.launch(a, q).action);
    for (int iter = 0; iter < int(p["correction_steps"]); iter++) {
      q.speed = cap;
      auto step = air::detail::motion(p, a.ratings, own.velocity, q);
      auto dt = delay + action +
                secs(model.load(a, q.style) + step.plant + step.brake);
      auto point =
          add(model.release_arm(a.body, q.style, q.left).tip, displacement(dt));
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
        auto upward = std::sqrt(2 * g * (rise + p["two_window"]));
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
      q.azimuth = bearing(rel);
      q.elevation = bearing({norm(horizontal(rel)), rel[2], 0});
      auto factor =
          step.factor * (1 - p["spin_cost"] * q.spin_rate / p["spin_max"]);
      if (factor <= 0 || q.elevation > p["up_deg"] * deg ||
          q.elevation < -p["down_deg"] * deg)
        return;
      q.speed = std::min(cap, norm(rel) / factor);
      if (q.speed <= 0)
        return;
      auto d = model.launch(a, q);
      double ready = delay + secs(d.load + d.action + d.plant + d.brake);
      d.point = add(d.point, displacement(ready));
      if (ready >= clock || d.point[2] < rad || !legal(d.point, false))
        return;
      if (iter == 0) {
        // Gravity has no horizontal component. In the absence of Magnus
        // and floor contact, drag can only reduce horizontal range.
        if (arc != Arc::Bounce && !l.flight.magnus &&
            norm(horizontal(d.world)) * span + p["two_window"] <
                distance(d.point, target))
          return;
        sampled[index]++;
      }
      hits.clear();
      auto landed = l.flight.advance(d.ball(), span, &hits);
      auto miss = sub(target, landed.p);
      if (hits.size() <= 1 && hits.empty() == (arc != Arc::Bounce) &&
          norm(miss) <= p["two_window"]) {
        Option o{};
        o.family = t ? Family::Pass : Family::Shot;
        o.partner = name;
        o.target = target;
        o.variant = variant;
        found[index]++;
        o.arc = arc;
        o.request = q;
        o.delay = delay;
        o.flight = span;
        o.pose = a.body.pose;
        o.heading = q.azimuth;
        o.planned = t && t->projected.known;
        deliver(o, d, landed, ready + span, norm(miss), target, t, hits);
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
  auto stride = int(p["fan_count"]) * int(p["fan_count"]);
  auto styles = int(Style::Pitch) + 1;
  for (int h = 0; h < styles; h++) {
    auto style = Style((h + key / stride) % styles);
    if (a.body.pose == Pose::Extended && style != Style::Touch)
      continue;
    for (int k : {0, 1}) {
      auto mode = ThrowMode((k + key / stride / styles) % 2);
      if (mode == ThrowMode::Planted && norm(own.velocity) > p["plant_limit"] &&
          !limits.brake)
        continue;
      Request q{style, model.cap(a, style), bearing(sub(aim, here)),
                0,     a.body.right_pinned, mode};
      if (!q.speed)
        continue;
      auto point = model.release_arm(a.body, style, q.left).tip;
      auto delta = sub(aim, point);
      double len = std::max(rad, norm(delta));
      double ideal = std::sqrt(2 * len / g);
      auto step = air::detail::motion(p, a.ratings, own.velocity, q);
      double fast = len / std::max(rad, q.speed * step.factor +
                                            dot(step.body, axis(delta)));
      double upper = 2 * q.speed * step.factor / g;
      variant = key + (h * 2 + k) * int(p["fan_count"]);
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
        q.spin_rate = side ? p["spin_max"] : 0;
        q.spin_axis = scale(q.spin_axis, side);
        if (side && norm(q.spin_axis) == 0)
          continue;
        ++variant;
        test(q, Arc::Bounce, ideal, false);
      }
    }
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
  double upper = t ? l.best : l.r["carry_points"];
  if (!t) {
    // Bound all speed refinements at a fixed aperture by a perfect goal
    // from the closest reachable release, with no interception or error.
    double min_range =
        distance(here, goal) - a.body.arm_span -
        norm(own.velocity) *
            (delay + p["braced_s"] + p["over_s"] + p["plant_s"] +
             (limits.brake ? norm(own.velocity) / limits.brake : 0));
    if (min_range > l.r["carry_radius"])
      upper = l.r["deep_points"];
    upper =
        std::max(l.best, upper + ep(goal, 0, 0, Side::Other, Phase::Snap40));
  }
  double step = 1. / 2;
  for (int i = 0; i < int(p["refine_steps"]); i++) {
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
  int key = 0;
  auto stride = int(p["fan_count"]) * int(p["fan_count"]);
  for (auto &t : people)
    if (t.own) {
      key = 0;
      if (!t.active) {
        fail(t.id, Arc::Direct, "unavailable player §9");
        continue;
      }
      exchange(t);
      auto space =
          add(t.projected.pos, scale(forward, travel(t.run, forward, cadence)));
      for (auto target : {t.run.pos, t.projected.pos, space}) {
        target[2] = t.build[0] * p["shoulder"];
        if (!legal(target, true)) {
          fail(t.id, Arc::Direct, "zone return or boundary §7");
          continue;
        }
        for (bool late : {false, true})
          throws(&t, target, key += stride, late);
      }
    }
  key = 0;
  if (a.role == "Keeper")
    return;
  auto radius = l.pitch.goal_radius;
  for (int i = 0; i < int(p["aperture_cols"]); i++) {
    double y = radius * ((2 * i + 1) / p["aperture_cols"] - 1);
    auto h = std::sqrt(square(radius) - square(y));
    for (int j = 0; j < int(p["aperture_rows"]); j++) {
      double z = std::max(l.flight.material.diameter / 2,
                          h * (j + 1. / 2) / p["aperture_rows"]);
      for (bool late : {false, true})
        throws(nullptr, {goal[0], goal[1] + y, z}, key += stride, late);
    }
  }
}
} // namespace cx::decision
