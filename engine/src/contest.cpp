#include "air_math.hpp"
#include "cx/contact.hpp"
#include <algorithm>
namespace cx::air {
namespace {
double air_control(const Rules &p, const Athlete &a, bool airborne) {
  return airborne ? p["air_base"] +
                        p["air_balance"] * skill(a.ratings, Rating::Balance)
                  : 1;
}
// Body origin is under the centre of mass. Rotate the skeleton about its
// centre of mass as it descends, preserving shoulder breadth and arm lengths.
struct Frame {
  Vec centre, up, across;
  explicit Frame(const Body &b) {
    auto forward =
        b.diving || b.prone ? b.dive_axis : direction(b.torso.angle, 0);
    across = {-forward[1], forward[0], 0};
    double c = 1 - b.dive_tilt;
    up = scale(forward, std::sqrt(1 - c * c));
    up[2] = c;
    centre = b.position;
    centre[2] +=
        c * b.com_height + b.dive_tilt * b.parts[size_t(Part::Torso)].radius;
  }
  Vec front() const {
    return {across[1] * up[2], -across[0] * up[2],
            -std::sqrt(std::max(0., 1 - up[2] * up[2]))};
  }
  Vec at(const Body &b, Vec local) const {
    auto x = add(centre, add(scale(up, local[2] - b.com_height),
                             scale(across, local[1])));
    if (!local[0])
      return x;
    return add(x, scale(front(), local[0]));
  }
};
} // namespace
double Handling::capacity(const Athlete &a, Hold hold, bool ready,
                          bool airborne) const {
  double v =
      p["catch_base"] + p["catch_slope"] * skill(a.ratings, Rating::Catching);
  if (!ready)
    v *= p["unset_share"];
  if (hold != Hold::Two)
    v *= p[hold == Hold::One ? "one_share" : "trap_share"];
  return v * air_control(p, a, airborne);
}
double Handling::probability(double speed, double v50) const {
  return 1 / (1 + exponential((speed - v50) / (p["catch_width"] * v50)));
}
// The palm servo stores world-axis offsets from each shoulder. Translation,
// jumping and torso rotation are body motion. The actuator budget applies
// only to hand travel relative to the shoulder. Both the capture solver
// and the body capsules consume these same joints.
void Handling::place(Body &b, Palms &state, Vec target, bool engage, double dt,
                     double speed, Vec facing) const {
  if (!engage && !state.active)
    return;
  Frame f(b);
  auto front = Vec{f.across[1] * f.up[2], -f.across[0] * f.up[2],
                   -std::sqrt(std::max(0., 1 - f.up[2] * f.up[2]))};
  auto local = [&](Vec x) {
    return Vec{dot(front, x), dot(f.across, x), dot(f.up, x)};
  };
  bool returning = false;
  for (int i = 0; i < 2; ++i) {
    auto &arm = b.parts[size_t(i ? Part::RArm : Part::LArm)];
    auto &hand = b.parts[size_t(i ? Part::RHand : Part::LHand)];
    double length = b.standing_reach - arm.from[2],
           half = length * p["hand_fraction"] / 2;
    auto shoulder = f.at(b, arm.from);
    auto old =
        state.active
            ? state.offset[i]
            : sub(f.at(b, scale(add(hand.from, hand.to), 1. / 2)), shoulder);
    double limit = length - half;
    auto desired = engage ? sub(add(target, state.error[i]), shoulder) : scale(f.up, limit);
    auto d = norm(desired);
    if (d > limit || b.diving)
      desired = d ? scale(desired, limit / d) : scale(f.up, limit);
    // A two-link arm can present the full palm with its wrist trailing
    // only inside the sphere centred half a hand upstream. Project the
    // commanded wrist into that workspace before the speed-limited servo.
    if (engage && norm(facing) && !b.diving) {
      auto wrist = sub(desired, scale(facing, half));
      if (norm(wrist) > length - 2 * half)
        desired =
            add(scale(unit(wrist), length - 2 * half), scale(facing, half));
    }
    if (i ? b.right_pinned : b.left_pinned)
      desired = old;
    auto change = sub(desired, old);
    double distance = norm(change);
    if (distance > speed * dt) {
      change = scale(change, speed * dt / distance);
      returning = true;
    }
    auto point = add(old, change);
    state.offset[i] = point;
    Vec axis = norm(point) ? unit(point) : f.up;
    hand.palm_normal = engage ? facing : Vec{};
    // Keep the wrist downstream without stretching the forearm.
    // At full extension the only feasible wrist is on the radial axis.
    if (engage && norm(facing) && !b.diving) {
      auto wrist = sub(point, scale(facing, half));
      auto reach = length - 2 * half;
      if (norm(wrist) <= reach)
        axis = facing;
      else if (norm(point) > 0) {
        // On the way to set, rotate as far downstream as the forearm
        // permits, without teleporting the palm or lengthening a link.
        auto k = std::clamp((dot(point, point) + half * half - reach * reach) /
                                (2 * half * norm(point)),
                            -1., 1.);
        auto tangent = sub(facing, scale(axis, dot(facing, axis)));
        if (norm(tangent) > std::sqrt(std::numeric_limits<double>::epsilon()))
          axis =
              add(scale(axis, k), scale(unit(tangent), std::sqrt(1 - k * k)));
      }
    }
    arm.to = hand.from = add(arm.from, local(sub(point, scale(axis, half))));
    hand.to = add(arm.from, local(add(point, scale(axis, half))));
    arm.elbow = {};
    if (engage && norm(facing) && !b.diving) {
      // Two equal arm links. Pick the elbow on the downstream side
      // of the shoulder-wrist chord. The bend vanishes at full reach.
      auto chord = sub(point, scale(axis, half));
      auto radial = norm(chord) ? unit(chord) : f.up;
      auto trail = sub(scale(radial, dot(radial, facing)), facing);
      auto length2 = (length - 2 * half) * (length - 2 * half);
      if (norm(trail) > std::sqrt(std::numeric_limits<double>::epsilon()))
        arm.elbow = local(
            scale(unit(trail),
                  std::sqrt(std::max(0., length2 - dot(chord, chord))) / 2));
    }
    hand.velocity = local(scale(change, 1 / dt));
    arm.velocity = scale(hand.velocity, 1. / 2);
    if (b.stoop) {
      hand.velocity = add(hand.velocity, b.bend_velocity);
      arm.velocity = add(arm.velocity, b.bend_velocity);
    }
    b.hand_height[i] = shoulder[2] + point[2] + axis[2] * half;
  }
  state.active = engage || returning;
  if (!state.active) {
    for (bool right : {false, true}) {
      auto &arm = b.parts[size_t(right ? Part::RArm : Part::LArm)];
      auto &hand = b.parts[size_t(right ? Part::RHand : Part::LHand)];
      arm.velocity = hand.velocity = {};
      hand.to = arm.from;
      hand.to[2] = b.standing_reach;
      arm.to = hand.from = hand.to;
      arm.to[2] = hand.from[2] =
          b.standing_reach -
          (b.standing_reach - arm.from[2]) * p["hand_fraction"];
    }
  }
}

// Native MSVC 19.52 miscompiles the nested reach expression below.
// Only the compiler comparison probe deliberately opts out (tests/msvc).
#if defined(_MSC_VER) && _MSC_VER == 1952 && !defined(__clang__) &&            \
    !defined(CX_PROBE_RAW)
#pragma optimize("", off)
#define CX_RESTORE_OPTIMIZATION
#endif
std::array<Arm, 2> Handling::arms(const Body &b, const Attempt &q) const {
  Frame frame(b);
  std::array<Arm, 2> result;
  for (int i = 0; i < 2; ++i) {
    const auto &arm = b.parts[size_t(i ? Part::RArm : Part::LArm)];
    const auto &hand = b.parts[size_t(i ? Part::RHand : Part::LHand)];
    Vec shoulder = frame.at(b, arm.from);
    if (q.placed) {
      Vec velocity = add(
          b.velocity, sub(frame.at(b, add(arm.from, hand.velocity)), shoulder));
      result[i] = {shoulder, frame.at(b, hand.from), frame.at(b, hand.to),
                   velocity};
      continue;
    }
    double length = b.standing_reach - arm.from[2];
    double palm = hand.to[2] == b.standing_reach ? hand.to[2] - hand.from[2]
                                                 : length * p["hand_fraction"];
    auto delta = sub(q.target, shoulder);
    bool extended = b.diving || b.prone;
    Vec axis = extended || !norm(delta) ? frame.up : unit(delta);
    // A bent arm can bring the palm centre to the target. In a dive
    // the arm is fully extended along the body's long axis.
    double reach =
        extended ? length
                 : std::min(length, std::max(palm, norm(delta) + palm / 2));
    result[i] = {shoulder, add(shoulder, scale(axis, reach - palm)),
                 add(shoulder, scale(axis, reach)), add(b.velocity, q.swing)};
  }
  return result;
}
#ifdef CX_RESTORE_OPTIMIZATION
#pragma optimize("", on)
#undef CX_RESTORE_OPTIMIZATION
#endif
bool Handling::presented(const Body &b, int i, Vec relative) const {
  auto n = b.parts[size_t(i ? Part::RHand : Part::LHand)].palm_normal;
  return !norm(n) || -dot(n, relative) >= p["palm_cos"] * norm(relative);
}
// A two-handed attempt can finish as a trap. The ball reaches one hand, a
// forearm or the chest in front of him while both hands are near enough to
// close on it. Tested one step early, before the body collision would send it off.
bool Handling::cradled(const Body &b, const std::array<Arm, 2> &reach,
                       const State &ball, const Material &m) const {
  Frame frame(b);
  const auto &torso = b.parts[size_t(Part::Torso)];
  auto offset = sub(ball.p, frame.at(b, torso.from));
  auto front = frame.front();
  double z = dot(offset, frame.up), radius = m.diameter / 2;
  if (dot(offset, front) <= 0 || z < 0)
    return false;
  // Leave the ball alone while its path still enters both palm windows.
  double enter = 0, exit = std::numeric_limits<double>::infinity();
  for (int i = 0; i < 2; ++i) {
    auto d = sub(ball.p, scale(add(reach[i].wrist, reach[i].tip), 1. / 2));
    auto v = sub(ball.v, reach[i].velocity);
    double a = dot(v, v), h = dot(d, v), c = dot(d, d) - p["two_window"] * p["two_window"];
    double root = std::sqrt(std::max(0., h * h - a * c));
    if (!a || h * h < a * c || !presented(b, i, v)) {
      exit = -1;
      break;
    }
    enter = std::max(enter, (-h - root) / a);
    exit = std::min(exit, (-h + root) / a);
  }
  if (exit > enter)
    return false;
  double step = p["tick_us"] / second;
  // Sweep the actual relative path. Speed alone also admitted tangential
  // near misses and balls already moving away from the surface.
  auto hits = [&](Vec from, Vec to, double thick, Vec velocity) {
    auto end = add(ball.p, scale(sub(ball.v, velocity), step));
    auto gap = contact::closest({from, to}, {ball.p, end});
    return gap.squared <= (radius + thick) * (radius + thick);
  };
  bool hit = z <= torso.to[2] - torso.from[2] &&
             hits(frame.at(b, torso.from), frame.at(b, torso.to),
                  torso.radius, b.velocity);
  for (int i = 0; i < 2; ++i) {
    const auto &arm = b.parts[size_t(i ? Part::RArm : Part::LArm)];
    auto palm = scale(add(reach[i].wrist, reach[i].tip), 1. / 2);
    double length = b.standing_reach - arm.from[2];
    if (norm(sub(ball.p, palm)) > length / 2)
      return false;
    auto root = scale(add(arm.from, arm.to), 1. / 2);
    auto elbow = frame.at(b, add(root, arm.elbow));
    hit = hit || hits(elbow, reach[i].wrist, arm.radius, reach[i].velocity) ||
          hits(reach[i].wrist, reach[i].tip,
               b.parts[size_t(i ? Part::RHand : Part::LHand)].radius,
               reach[i].velocity);
  }
  return hit;
}
std::optional<Touch> Handling::contact(const Athlete &a, const Attempt &q,
                                       const State &ball, Tick at,
                                       const Material &m) const {
  if (q.action == Action::Leave || at < q.committed)
    return {};
  auto &b = a.body;
  auto reach = arms(b, q);
  auto distance = [&](int i) {
    if (q.action == Action::Catch &&
        !presented(b, i, sub(ball.v, reach[i].velocity)))
      return std::numeric_limits<double>::infinity();
    return norm(sub(scale(add(reach[i].tip, reach[i].wrist), 1. / 2), ball.p));
  };
  auto hold = q.action == Action::Swat ? Hold::One : q.hold;
  if (hold == Hold::One) {
    if ((q.left ? b.left_pinned : b.right_pinned) ||
        distance(!q.left) >
            p[q.action == Action::Swat ? "swat_window" : "one_window"])
      return {};
  } else {
    if (b.left_pinned || b.right_pinned)
      return {};
    if (hold == Hold::Two) {
      if (std::max(distance(0), distance(1)) > p["two_window"]) {
        if (q.action != Action::Catch || !q.placed || !q.sighted ||
            !cradled(b, reach, ball, m))
          return {};
        hold = Hold::Trap;
      }
    } else {
      Frame frame(b);
      const auto &torso = b.parts[size_t(Part::Torso)];
      auto offset = sub(ball.p, frame.at(b, torso.from));
      double z = dot(offset, frame.up);
      if (z < 0 || z > torso.to[2] - torso.from[2] ||
          norm(sub(offset, scale(frame.up, z))) > torso.radius + m.diameter / 2)
        return {};
      for (int i = 0; i < 2; i++)
        if (dot(sub(ball.p, reach[i].wrist), frame.across) * (i ? 1 : -1) > 0)
          return {};
    }
  }
  bool ready =
      q.sighted && (at - q.committed) >= std::llround(p["set_s"] * second);
  bool air = b.jump == Jump::Airborne || b.jump == Jump::Takeoff;
  auto velocity = hold == Hold::Trap ? b.velocity : reach[!q.left].velocity;
  if (q.placed && hold == Hold::Two)
    velocity = scale(add(reach[0].velocity, reach[1].velocity), 1. / 2);
  auto relative = sub(velocity, ball.v);
  auto normal = norm(q.normal) > 0
                    ? unit(q.normal)
                    : (norm(relative) > 0 ? unit(relative) : Vec{0, 0, 1});
  auto chance = probability(norm(relative), capacity(a, hold, ready, air));
  double grip = skill(a.ratings, Rating::Strength) *
                (hold == Hold::Two ? 2 : 1) * air_control(p, a, air);
  double error = 0;
  if (q.action == Action::Swat) {
    double max = rated(p, Rating::ThrowPower, skill(a.ratings, Rating::ThrowPower));
    error = Throwing{p}.dispersion(
        skill(a.ratings, Rating::BallHandling),
        max > 0 ? std::min(1., norm(q.swing) / max) : 1, norm(b.velocity));
  }
  return Touch{a.id,   a.team,   at,     q.action, hold, ball,
               normal, velocity, chance, grip,     error};
}

Outcome resolve(std::span<const Touch> input, const Material &m, const Rules &p,
                Cycle &cycle) {
  // One proposal per actor, from the unmodified millisecond trajectory.
  if (input.empty())
    throw std::invalid_argument("contact required");
  std::vector<const Touch *> order;
  std::set<Id> ids;
  for (auto &t : input) {
    if (!ids.insert(t.id).second || t.action == Action::Leave || t.at % ms)
      throw std::invalid_argument("invalid touch");
    order.push_back(&t);
  }
  std::sort(order.begin(), order.end(), [](auto a, auto b) {
    return std::tie(a->at, a->id) < std::tie(b->at, b->id);
  });
  auto &first = *order.front();
  Outcome out;
  out.first = first;
  out.ball = first.ball;
  auto rel = sub(out.ball.v, first.velocity);
  if (first.action == Action::Swat) {
    auto &r = cycle.stream("air.swat", first.id);
    auto yaw = normal(r) * first.aim_error;
    auto pitch = normal(r) * first.aim_error;
    Vec axis =
        unit(around(around(first.normal, yaw, 0), pitch, std::numbers::pi / 2));
    double hand = p["hand_mass"];
    auto impulse = scale(axis, -(1 + p["swat"]) * dot(rel, axis) * m.mass *
                                   hand / (m.mass + hand));
    out.ball.v = add(out.ball.v, scale(impulse, 1 / m.mass));
    out.recoil = sub(first.velocity, scale(impulse, 1 / hand));
    return out;
  }
  Tick until = first.at + std::llround(p["simultaneous_ms"] * ms);
  auto eligible = [&](auto t) {
    return t->at <= until && t->action == Action::Catch;
  };
  bool opposed = std::any_of(order.begin(), order.end(), [&](auto t) {
    return eligible(t) && t->team != first.team;
  });
  std::vector<const Touch *> secured;
  double total = 0;
  for (auto t : order) {
    if (!eligible(t) || (!opposed && t != &first))
      continue;
    out.rolled.push_back(t->id);
    if (exact_execution ? t->chance >= 1. / 2 : cycle.stream("air.catch", t->id).random() < t->chance) {
      out.secured.push_back(t->id);
      secured.push_back(t);
      total += t->grip;
    }
  }
  if (!secured.empty()) {
    auto winner = secured.back();
    if (exact_execution) {
      winner = *std::max_element(secured.begin(), secured.end(),
        [](auto a, auto b){return a->grip < b->grip;});
    } else if (secured.size() > 1) {
      double ticket = cycle.stream("air.grip", first.id).random() *
                      (total ? total : double(secured.size()));
      for (auto t : secured) {
        ticket -= total ? t->grip : 1;
        if (ticket < 0) {
          winner = t;
          break;
        }
      }
    }
    out.holder = winner->id;
    out.ball = {winner->ball.p, winner->velocity};
    return out;
  }
  auto bounced = sub(
      rel, scale(first.normal, (1 + p["deflect"]) * dot(rel, first.normal)));
  if (norm(bounced)) {
    auto &r = cycle.stream("air.deflection", first.id);
    double angle = exact_execution ? 0 : p["cone_deg"] * deg * r.random();
    auto axis = exact_execution ? unit(bounced) : around(unit(bounced), angle, 2 * std::numbers::pi * r.random());
    out.ball.v = add(first.velocity, scale(axis, norm(bounced)));
  }
  return out;
}
std::optional<Outcome> Window::sample(Tick at, std::span<const Touch> frame,
                                      const Material &m, const Rules &p,
                                      Cycle &c, bool final_frame) {
  if (at % ms || (previous && at != *previous + ms))
    throw std::invalid_argument("contact frame clock");
  previous = at;
  for (auto &t : frame) {
    if (t.at != at)
      throw std::invalid_argument("off-clock touch");
    if (std::none_of(candidates.begin(), candidates.end(),
                     [&](auto &u) { return u.id == t.id; }))
      candidates.push_back(t);
  }
  if (candidates.empty())
    return {};
  auto &first = *std::min_element(
      candidates.begin(), candidates.end(), [](auto &a, auto &b) {
        return std::tie(a.at, a.id) < std::tie(b.at, b.id);
      });
  if (!final_frame && first.action != Action::Swat &&
      at - first.at < std::llround(p["simultaneous_ms"] * ms))
    return {};
  auto result = resolve(candidates, m, p, c);
  candidates.clear();
  previous.reset();
  return result;
}
bool Credit::crossing(const Match &m, Tick time, int end, Vec centre, Cycle &c,
                      bool carried) const {
  if (!goal(m.field, centre[1], centre[2], m.ball.material.diameter / 2))
    return false;
  auto w = score(m, time, end, carried);
  w.keys["goal_radius"] = m.rules["goal_radius"];
  w.keys["diameter"] = m.rules["diameter"];
  w.state["crossing_y"] = centre[1];
  w.state["crossing_z"] = centre[2];
  c.events.push_back({time, actor, "goal"});
  c.witnesses.push_back(std::move(w));
  return true;
}
void Credit::touch(const Touch &t) {
  if (t.team == offence) {
    actor = t.id;
    point = t.ball.p;
    time = t.at;
  }
}
Witness Credit::score(const Match &m, Tick crossing, int goal_end,
                      bool carried) const {
  if ((goal_end != 0 && goal_end != 1) || crossing < time || actor.empty())
    throw std::invalid_argument("scoring event");
  auto &r = m.rules;
  double x = point[0] - goal_end * m.field.length,
         y = point[1] - m.field.width / 2;
  double distance = std::sqrt(x * x + y * y);
  auto key = carried || distance < r["carry_radius"] ? "carry_points"
             : distance < r["middle_band"]           ? "close_points"
             : distance < r["deep_band"]             ? "middle_points"
                                                     : "deep_points";
  return {"goal/" + actor + "/" + std::to_string(crossing),
          actor,
          crossing,
          "goal",
          "5",
          {{"length", m.field.length},
           {"width", m.field.width},
           {"carry_radius", r["carry_radius"]},
           {"middle_band", r["middle_band"]},
           {"deep_band", r["deep_band"]},
           {key, r[key]}},
          {{"last_us", double(time)},
           {"x", point[0]},
           {"y", point[1]},
           {"z", point[2]},
           {"goal_end", double(goal_end)},
           {"distance", distance},
           {"carried", double(carried)},
           {"points", r[key]}}};
}
} // namespace cx::air
