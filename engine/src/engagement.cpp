#include "cx/contact.hpp"
#include <numeric>
namespace cx::contact {
using namespace air;
namespace {
bool arm(Site s) { return s == Site::Arm || s == Site::Forearm; }
bool leg(Site s) {
  return s == Site::Thigh || s == Site::Shin || s == Site::Foot;
}
bool wrap(Act a) {
  return a == Act::Wrap || a == Act::Drive || a == Act::Contain;
}
bool shed(Act a) { return a == Act::Swim || a == Act::Rip; }
bool protected_target(const Player &p) {
  return p.d.protected_keeper;
}
} // namespace
bool band(Site s) {
  return arm(s) || s == Site::Upper || s == Site::Lower || s == Site::Hip;
}
Finding legality(const Player &a, const Player &b, Site s, bool carrier,
                 bool live, bool clear) {
  if (!live || b.d.protected_keeper)
    return Finding::Major;
  if (!clear)
    return Finding::Minor;
  if (s == Site::Head || s == Site::Neck)
    return Finding::NoCall; // separate §8.3a adjudicator
  if (!carrier && a.intent.takedown)
    return Finding::Major;
  if (a.intent.act == Act::BlockHold ||
      (!carrier && (wrap(a.intent.act) || !band(s))))
    return Finding::Minor;
  return Finding::Legal;
}
double quality(const Law &l, Site s, bool two, bool jersey) {
  if (jersey)
    return l.fabric;
  if (leg(s))
    return l.leg;
  if (arm(s))
    return l.arm;
  if (s == Site::Head || s == Site::Neck || s == Site::Ball)
    return 0;
  return two ? l.wrap : l.torso;
}
double grip(const Law &l, const Player &p, double q, bool two) {
  return l.hold * p.a.body.mass * skill(p.a.ratings, Rating::Strength) *
         (two ? 1 : l.one) * q * l.efficiency(p.a, Rating::Tackling);
}
// Only the striking segment and the held assembly exchange momentum
// here. Project the resulting change away from the nearest trunk point.
double jar_load(const Law &l, const Player &carrier, const Touch &t,
                double ball_mass) {
  if (t.b.site != Site::Ball &&
      (t.b.site != Site::Forearm || t.b.left() != carrier.d.left_ball))
    return 0;
  auto centre = carrier.a.body.position;
  auto &trunk = carrier.a.body.parts[size_t(Part::Torso)];
  centre[2] += std::clamp(t.point[2] - centre[2], trunk.from[2], trunk.to[2]);
  auto radial = sub(t.point, centre);
  if (!norm(radial))
    return 0;
  double outward = std::max(0., dot(t.normal, unit(radial)));
  double closing = std::max(0., dot(sub(t.a.velocity, t.b.velocity), t.normal));
  double assembly = carrier.a.body.mass * l.jar_share + ball_mass;
  double dv = (1 + l.restitution) * closing * t.a.mass / (t.a.mass + assembly);
  return assembly * dv * outward / l.punch;
}
double security(const Law &l, const Player &p) {
  auto &r = p.a.ratings;
  return l.security * p.a.body.mass * skill(r, Rating::Strength) *
         (l.control + l.handling * skill(r, Rating::BallHandling)) *
         l.poses.at(size_t(p.a.body.pose));
}
bool Hold::load(const Law &l, double applied, Tick elapsed) {
  last_load = applied;
  overload = applied > limit ? overload + elapsed : 0;
  if (overload >= l.tear)
    release("overload");
  return active;
}
void Hold::pin(Player &p) const {
  if (!active)
    return;
  auto &b = p.a.body;
  if (held.site == Site::Upper && two)
    b.left_pinned = b.right_pinned = true;
  if (arm(held.site))
    (held.left() ? b.left_pinned : b.right_pinned) = true;
  if (leg(held.site))
    p.d.leg_pin = true;
}
bool Block::update(const Law &l, Tick now, const Player &a, const Player &b,
                   const Touch *t, Act counter) {
  if (!t || !t->a.hand() || !band(t->b.site) || protected_target(b)) {
    engaged = cleared = false;
    return false;
  }
  if (cleared)
    return false;
  if (!engaged) {
    start = now;
    speed = slip = 0;
  }
  elapsed = now - start;
  engaged = true;
  if (shed(counter)) {
    // A lateral rip clears the side of the frame, a swim clears the
    // shoulder. Integrate relative hand travel against the blocker.
    double attack = push(l, b, counter).applied,
           retention = push(l, a, Act::Block).applied;
    auto &arm = a.a.body.parts[size_t(t->a.left() ? Part::LArm : Part::RArm)];
    double acceleration = (attack - retention) / (arm.mass + t->a.mass);
    double next = std::max(0., speed + acceleration * l.dt);
    slip += (speed + next) * l.dt / 2;
    speed = next;
    auto &body = b.a.body;
    double edge =
        counter == Act::Swim
            ? body.parts[size_t(Part::Torso)].to[2] + body.position[2] -
                  t->point[2]
            : std::abs(body.parts[size_t(Part::RArm)].from[1]) -
                  std::abs(dot(
                      sub(t->point, body.position),
                      direction(body.torso.angle + std::numbers::pi / 2, 0)));
    if (slip >= std::max(0., edge) + t->a.radius + t->b.radius) {
      engaged = false;
      cleared = true;
    }
  }
  return engaged;
}
Arena::Arena(const Match &m, int64_t seed)
    : streams(seed), law(m), flight(m), ball(m.ball),
      possession(m.situation.possession), tackles(m.situation.tackles) {
  for (auto &a : m.roster) {
    Player p{a};
    p.d.base = p.d.step_target = a.body.position;
    players.push_back(p);
    motion.paths.emplace_back(law, true);
    motion.frame.ids.push_back(a.id);
  }
  size_t n = players.size();
  order.resize(n);
  std::iota(order.begin(), order.end(), 0);
  std::sort(order.begin(), order.end(),
            [&](auto i, auto j) { return players[i].a.id < players[j].a.id; });
  for (size_t i = 1; i < n; i++)
    if (players[order[i]].a.id == players[order[i - 1]].a.id)
      throw std::invalid_argument("duplicate athlete");
  motion.frame.poses.resize(n);
  local.resize(n);
  possible.reserve(n * n);
  ranges.resize(n);
  for (auto &p : players)
    streams.stream("contact_motor", p.a.id);
  contacts.reserve(n * (n - 1) / 2 * count * count);
  events.reserve(2 * n * n);
  monitoring.reserve(2 * n * n);
  links.resize(n * n);
  nearby.resize(n * n);
  candidates.reserve(n * n);
  active.reserve(n * n);
}
void Arena::witness(size_t i, size_t j, const Touch &t, double force, Tick now,
                    Finding verdict, Id name, Id section) {
  auto &a = players[i].a;
  events.push_back({now, std::move(name), std::move(section), a.id,
                    players[j].a.id, a.team, possession, t.a.site, t.b.site,
                    force, verdict, t.point});
}
void Arena::head(size_t i, size_t j, size_t x, size_t y, const Touch &t,
                 double impulse, Tick now) {
  bool foul = motion.paths[i].initiated(x, motion.paths[j], y);
  witness(i, j, t, impulse / law.dt, now,
          foul && players[i].a.team != players[j].a.team ? Finding::Flagrant
                                                         : Finding::NoCall,
          "head contact", "8.3a");
  events.back().initiated = foul;
  // Keep the original isolated-pair force in the v1 rewind witness
  // for comparisons only. Severity starts at zero, pending resolution.
  events.back().impulse = 0;
  monitoring.push_back(
      {i, j, x * 2 + y, events.size() - 1, players[j].rig[0].velocity});
}
void Arena::lose(size_t i, size_t j, const Touch &t, double force, Tick now) {
  auto &b = players[j];
  if (ball.holder != b.a.id || force <= security(law, b))
    return;
  witness(i, j, t, force, now, Finding::Legal, "loose", "4.2");
  auto hand = b.d.left_ball ? Part::LHand : Part::RHand;
  for (auto &s : b.rig)
    if (s.part == hand)
      ball.velocity = s.velocity;
  ball.holder.clear();
  b.a.body.pose = Pose::Empty;
}
void Arena::action(size_t i, size_t j, const Touch *t, bool both, Tick now) {
  auto &a = players[i];
  auto &b = players[j];
  auto &link = pair(i, j);
  auto act = a.d.move == Move::StiffArm ? Act::StiffArm : a.intent.act;
  // Legality and attempts refer to possession at the impact. The same
  // impulse can already have jarred the ball out of the carrier's hand.
  bool carrier = j == carrier_at_start && a.a.team != b.a.team;
  bool hand = t && t->a.hand();
  auto finding =
      t ? legality(a, b, t->b.site, carrier, live, hold_clear) : Finding::Legal;
  if (t && (!link.touching || link.previous != finding) &&
      finding != Finding::Legal && finding != Finding::NoCall) {
    auto name = finding == Finding::Major ? "illegal contact"
                : act == Act::BlockHold     ? "holding in block"
                : wrap(act) && !carrier     ? "non-carrier grip"
                                            : "illegal contact";
    witness(i, j, *t, link.force, now, finding, name,
            finding == Finding::Major      ? "8.3"
                                           : "8.2");
  }
  link.touching = t;
  link.previous = finding;
  if (carrier && t && a.intent.takedown && !link.attempting &&
      finding == Finding::Legal) {
    witness(i, j, *t, link.force, now, Finding::Legal, "attempt", "6.2");
    link.attempting = true;
  }
  if ((!t && !link.hold.active) || !carrier || !a.intent.takedown)
    link.attempting = false;
  auto &h = link.hold;
  if (h.active) {
    if (ball.holder.empty()) h.release("ball_loose");
    else if (!carrier) h.release("possession_changed");
    else if (protected_target(b)) h.release("protected");
    else if (!live) h.release("dead");
    else if (!hold_clear) h.release("restricted");
    // Going to ground does not open his arms, and neither does a hit once
    // he has him. Reaching for the ball takes one hand off, not both.
    else if (act == Act::Strip || act == Act::Punch) {
      if (h.two) {
        h.two = false;
        h.q = quality(law, h.held.site, false, a.intent.jersey);
        h.limit = grip(law, a, h.q, false);
      }
    } else if (!wrap(act) && act != Act::Hit && !a.d.grounded)
      h.release(act == Act::Passive ? "hands_withdrawn" : "technique_changed");
  }
  if (!hand)
    link.grabbing = false;
  // Evaluate only this incoming truck impulse before acquiring a grip.
  bool knocked=false;
  if(hand && carrier && b.d.move==Move::Truck){
    auto trial=a;
    trial.a.body.velocity=add(trial.a.body.velocity,a.delta);
    knocked=!capture(law,a).outside && capture(law,trial).outside;
  }
  if (!knocked && !h.active && hand && carrier && !ball.holder.empty() && wrap(act) &&
      finding == Finding::Legal && !link.grabbing) {
    double q = quality(law, t->b.site, both, a.intent.jersey);
    if (q > 0) {
      h = {t->b, q, grip(law, a, q, both), both, true};
      h.first_left=t->a.left();
      // Allow elbow extension up to anatomical reach. Measure slack
      // from each shoulder to the gripped capsule at acquisition.
      double slack = std::numeric_limits<double>::infinity();
      for (auto &upper : a.rig) {
        if (upper.site != Site::Arm || (!both && upper.left() != t->a.left()))
          continue;
        const auto &parts = a.a.body.parts;
        auto &arm = parts[size_t(upper.part)];
        auto &hand = parts[size_t(upper.left() ? Part::LHand : Part::RHand)];
        auto shoulder = upper;
        shoulder.b = shoulder.a;
        double reach = norm(sub(arm.from, arm.to)) +
                       norm(sub(hand.from, hand.to)) + hand.radius +
                       t->b.radius;
        slack =
            std::min(slack, reach - std::sqrt(closest(shoulder, t->b).squared));
      }
      h.span =
          norm(sub(b.a.body.position, a.a.body.position)) + std::max(0., slack);
      link.grabbing = true;
    }
  }
  // The first hand can still be holding the acquired capsule even if
  // that hand is no longer compressing it in this step.
  if (h.active && !h.two && hand && finding==Finding::Legal &&
      (both || t->a.left()!=h.first_left)) {
    auto q=quality(law,t->b.site,true,a.intent.jersey);
    if(q>0) {
      h.q=std::max(quality(law,h.held.site,true,a.intent.jersey),q);
      h.limit=grip(law,a,h.q,true);
      h.two=true;
    }
  }
  if (h.active) {
    auto d = sub(b.a.body.position, a.a.body.position);
    d[2] = 0;
    auto n = norm(d) ? unit(d) : direction(a.a.body.torso.angle, 0);
    // Leg drive falls linearly to nothing at his own top speed, as in the
    // running law. A sprinter has little left to tear a grip with.
    const double top = law.top_floor + (law.top - law.top_floor) *
                                           skill(b.a.ratings, Rating::Speed);
    double effort = drive(law, b) * std::clamp(b.intent.effort, 0., 1.) *
                    std::max(0., 1 - ground_speed(b.a.body.velocity) / top);
    auto relative = sub(b.a.body.velocity, a.a.body.velocity);
    // A man coming in presses on the shoulder. Only going away or across
    // pulls the hands open, so closing speed is no load on the grip.
    relative = sub(relative, scale(n, std::min(0., dot(relative, n))));
    // The holder pulls on the gripped link. Translational impulse
    // passes to the whole body, as for a hit on the same segment.
    auto axis = norm(relative) ? unit(relative) : n;
    double coupled =
        h.held.mass +
        (b.a.body.mass - h.held.mass) *
            std::min(1.,
                     std::abs(dot(direction(b.a.body.torso.angle, 0), axis)));
    double mass = 1 / (1 / a.a.body.mass + 1 / coupled);
    double pull = mass * norm(relative) / law.step_time;
    // A palm in the holder's chest pushes him off his own hands.
    const double fend = b.d.move == Move::StiffArm && pair(j, i).touching
                            ? push(law, b, Act::StiffArm).applied
                            : 0;
    // In front he drives the runner back. From beside or behind he sits
    // down and drags, and his hands have to carry that too.
    Vec running = b.a.body.velocity;
    running[2] = 0;
    // A tackle is arms and legs. Told to wrap, he drives once he has him.
    const bool driving =
        act == Act::Drive || act == Act::Wrap || act == Act::Hit;
    const bool drag =
        driving && norm(running) && dot(n, running) > 0;
    const auto heave = drag ? scale(unit(running), -1) : n;
    const double legs = driving ? std::min(h.limit, drive(law, a)) : 0;
    double load = effort + pull + fend + (drag ? legs : 0);
    bool slipped = b.d.move == Move::Spin && h.q <= law.slip &&
                   !arm(h.held.site) && !leg(h.held.site);
    if (slipped) h.release("spin");
    else {
      // Bent arms give before the hands do. They pull with all they have
      // while they stretch, and only a man at full stretch can be torn off.
      const bool stretched =
          norm(sub(b.a.body.position, a.a.body.position)) >= h.span;
      h.load(law, stretched ? load : std::min(load, h.limit), ms);
    }
    if (h.active) {
      b.d.held = true;
      b.d.wrapped |= h.two || leg(h.held.site);
      h.pin(b);
      auto dir = norm(b.intent.direction) ? unit(b.intent.direction) : n;
      double resistance = std::min(h.limit, load);
      Vec tension = scale(norm(relative) ? unit(relative) : dir, resistance);
      const double drive_down =
          drag ? std::min(legs, h.limit - resistance) : legs;
      if (act == Act::Contain) {
        double support =
            std::min(a.available(law),
                     std::sqrt(std::max(0., h.limit * h.limit -
                                                resistance * resistance)));
        b.d.support += support;
        a.d.spent += support;
      }
      tension = add(tension, scale(heave, -drive_down));
      b.delta = add(b.delta, scale(sub(scale(dir, effort), tension),
                                   law.dt / b.a.body.mass));
      a.delta = add(a.delta, scale(add(tension, scale(heave, drive_down)),
                                   law.dt / a.a.body.mass));
      a.d.spent += drive_down;
      b.d.spent += effort;
      link.force = norm(tension);
      link.latest = now;
      link.involved = true;
      link.src = Site::Forearm;
      link.dst = h.held.site;
    }
  }
  auto &block = link.block;
  if (act == Act::Refit)
    act = Act::Block;
  if (act == Act::Block && finding == Finding::Legal && !carrier) {
    if (!block.update(law, now, a, b, t, b.intent.act))
      return;
  } else
    block = {};
  if (!hand || finding != Finding::Legal || protected_target(b))
    return;
  if (act == Act::StiffArm &&
      (a.a.body.pose == Pose::Braced || a.d.left_ball == t->a.left()))
    return;
  if ((act == Act::Push || act == Act::Block || act == Act::StiffArm ||
       shed(act)) &&
      band(t->b.site)) {
    double f = push(law, a, act).applied;
    auto n = norm(a.intent.direction) ? unit(a.intent.direction) : t->normal;
    b.delta = add(b.delta, scale(n, f * law.dt / b.a.body.mass));
    a.d.spent += f;
    if (act==Act::StiffArm && f>0) {
      // Nonpenetration constraint at the planted palm. Remove closing
      // speed with an equal and opposite impulse, no extra rebound.
      auto axis=sub(b.a.body.position,a.a.body.position);
      axis[2]=0;
      if(norm(axis)){
        axis=unit(axis);
        double closing=dot(sub(add(a.a.body.velocity,a.delta),add(b.a.body.velocity,b.delta)),axis);
        double impulse=std::max(0.,closing)/(1/a.a.body.mass+1/b.a.body.mass);
        // The arm holds him off with what is left of its strength.
        const auto arm=push(law,a,act);
        impulse=std::min(impulse,(arm.request-arm.applied)*law.dt);
        b.delta=add(b.delta,scale(axis,impulse/b.a.body.mass));
        a.delta=sub(a.delta,scale(axis,impulse/a.a.body.mass));
      }
    }
    link.force = f;
  }
}
void Arena::resolve(size_t i, size_t j, Tick now) {
  auto &a = players[i];
  auto &b = players[j];
  struct Contacts {
    std::optional<Touch> hand, other;
    bool left{}, right{};
    std::array<bool, count * 2> high{};
    void consider(const Touch &t) {
      if (t.b.high())
        return;
      if (t.a.hand()) {
        (t.a.left() ? left : right) = true;
        if (!hand || hand->overlap < t.overlap)
          hand = t;
      }
      if (!other || other->overlap < t.overlap)
        other = t;
    }
    const Touch *chosen() const {
      return hand ? &*hand : other ? &*other : nullptr;
    }
  } ab, ba;
  std::optional<Touch> collision;
  size_t winner_x{}, winner_y{};
  double closing = -1;
  bool yielding = false;
  auto high = [&](size_t i, size_t j, size_t x, size_t y, Contacts &c,
                  const Touch &t) {
    if (!t.b.high())
      return;
    auto idx = x * 2 + y;
    c.high[idx] = true;
    auto &prev = links[i * players.size() + j].high;
    if (prev[idx])
      return;
    auto time = profile ? Stage::Clock::now() : Stage::Clock::time_point{};
    head(i, j, x, y, t, impact(law, players[i], players[j], t).impulse, now);
    if (profile) {
      profile->verdict += Stage::Clock::now() - time;
      ++profile->rays;
    }
  };
  // Reject segments outside the other athlete's complete bounds
  // before the quadratic narrow phase. No distance cutoffs.
  auto inside = [](const Capsule &s, const Bounds &box) {
    for (size_t k = 0; k < 3; k++)
      if (std::max(s.a[k], s.b[k]) + s.radius < box.lo[k] ||
          std::min(s.a[k], s.b[k]) - s.radius > box.hi[k])
        return false;
    return true;
  };
  // A buffered neighbour list. Reuse only under pure translation and
  // only while both actual translations fit their individual skins.
  // A changed rotation/shape or a large jump invalidates immediately.
  auto &list = nearby[i * players.size() + j];
  auto &pa = motion.frame.poses[i];
  auto &pb = motion.frame.poses[j];
  const double skin = law.top * double(law.sample) / second;
  auto fits = [&](Vec x, Vec y) {
    for (size_t k = 0; k < 3; k++)
      if (std::abs(x[k] - y[k]) >= skin)
        return false;
    return true;
  };
  if (list.a != local[i].generation || list.b != local[j].generation ||
      !fits(pa.centre, list.centre_a) || !fits(pb.centre, list.centre_b)) {
    list.centre_a = pa.centre;
    list.centre_b = pb.centre;
    list.a = local[i].generation;
    list.b = local[j].generation;
    list.used = 0;
    // Extra skin for roundoff at the boundary.
    for (size_t x = 0; x < count; x++) {
      auto &sx = a.rig[x];
      Bounds box;
      for (size_t k = 0; k < 3; k++) {
        box.lo[k] = std::min(sx.a[k], sx.b[k]) - sx.radius - 3 * skin;
        box.hi[k] = std::max(sx.a[k], sx.b[k]) + sx.radius + 3 * skin;
      }
      for (size_t y = 0; y < count; y++)
        if (inside(b.rig[y], box))
          list.cells[list.used++] = {static_cast<unsigned char>(x),
                                     static_cast<unsigned char>(y)};
    }
  }
  for (size_t k = 0; k < list.used; k++) {
    auto [x, y] = list.cells[k];
    if (!inside(a.rig[x], pb.bounds) || !inside(b.rig[y], pa.bounds))
      continue;
    auto c = meet(a.rig[x], b.rig[y]);
    if (!c)
      continue;
    contacts.push_back({i, j, c->a.site, c->b.site, c->point, c->normal});
    auto rev = c->reverse();
    high(i, j, x, y, ab, *c);
    high(j, i, y, x, ba, rev);
    ab.consider(*c);
    ba.consider(rev);
    double speed =
        std::max(0., dot(sub(c->a.velocity, c->b.velocity), c->normal));
    // Trunk contact carries the bodies. A limb decides only without one.
    const bool soft = limb(a, c->a, c->point) || limb(b, c->b, c->point);
    if (collision && soft != yielding && speed > 0) {
      if (!soft)
        closing = -1;
      else if (closing > 0)
        continue;
    }
    if (speed > closing ||
        (speed == closing && collision->overlap < c->overlap)) {
      yielding = soft;
      winner_x = x;
      winner_y = y;
      collision = c;
      closing = speed;
    }
  }
  links[i * players.size() + j].high = ab.high;
  links[j * players.size() + i].high = ba.high;
  auto hit = [&](size_t i, size_t j, const Touch &t, double impulse) {
    auto &link = pair(i, j);
    auto &carrier = players[j];
    link.force = impulse / law.dt;
    if (j != carrier_at_start || players[i].a.team == carrier.a.team ||
        !impulse || t.b.high())
      return;
    if (legality(players[i], carrier, t.b.site, true, live, hold_clear) !=
        Finding::Legal)
      return;
    link.latest = now;
    link.involved = true;
    link.src = t.a.site;
    link.dst = t.b.site;
    if (auto load = jar_load(law, carrier, t, ball.material.mass))
      lose(i, j, t, load, now);
  };
  if (collision) {
    auto &t = *collision;
    if (profile)
      ++profile->contacts;
    auto q = impact(law, a, b, t);
    if (diagnostic)
      diagnostic->push_back({i, j, t, q});
    // Only the constraint actually solved carries impulse. Other
    // overlapping capsules still get the same motion-based verdict.
    auto attribute = [&](size_t actor, size_t target, size_t key,
                         const Touch &point) {
      if (!point.b.high())
        return;
      for (auto &sample : monitoring)
        if (sample.actor == actor && sample.target == target &&
            sample.key == key && sample.event < events.size()) {
          auto &e = events[sample.event];
          e.impulse += q.impulse;

          if (head_diagnostic) {
            auto resolved = q;
            if (actor != i) {
              std::swap(resolved.mass_a, resolved.mass_b);
              std::swap(resolved.reaction_a, resolved.reaction_b);
              std::swap(resolved.dv_a, resolved.dv_b);
            }
            head_diagnostic->push_back({actor, target, point, resolved});
          }
        }
    };
    attribute(i, j, winner_x * 2 + winner_y, t);
    attribute(j, i, winner_y * 2 + winner_x, t.reverse());
    a.delta = add(a.delta, q.dv_a);
    b.delta = add(b.delta, q.dv_b);
    a.d.spent += q.reaction_a / law.dt;
    b.d.spent += q.reaction_b / law.dt;
    hit(i, j, t, q.impulse);
    hit(j, i, t.reverse(), q.impulse);
  } else
    pair(i, j).force = pair(j, i).force = 0;
  action(i, j, ab.chosen(), ab.left && ab.right, now);
  action(j, i, ba.chosen(), ba.left && ba.right, now);
}
void Arena::groundings(Tick now) {
  for (auto j : order) {
    auto &p = players[j];
    if (p.d.grounded)
      continue;
    advance_balance(law, p, now);
    auto &floor = p.floor;
    auto &body = p.a.body;
    if (!p.d.falling &&
        (floor.generation != local[j].generation ||
         floor.z != body.position[2] || floor.prone != body.prone))
      floor = {local[j].generation, body.position[2], body.prone, ground(p)};
    auto site = p.d.falling ? landing_site(law, body) : floor.site;
    if (!site)
      continue;
    p.d.grounded = true;
    bool carrier = p.a.id == ball.holder;
    Event event{now,
                "ground",
                "6.2",
                p.a.id,
                p.a.id,
                p.a.team,
                possession,
                *site,
                *site,
                0,
                Finding::Legal,
                carrier ? ball.position : p.a.body.position};
    events.push_back(event);
    if (!carrier)
      continue;
    for (auto i : order) {
      auto &link = pair(i, j);
      if (link.involved && now - link.latest <= law.credit &&
          p.a.team != players[i].a.team) {
        event.credit.push_back(players[i].a.id);
        event.force += link.force;
        event.source = link.src;
        event.destination = link.dst;
      }
    }
    if (!event.credit.empty()) {
      event.name = "tackle";
      event.tackle_count = ++tackles;
      events.push_back(event);
      turnover = tackles >= law.tackles;
      live = false;
    }
  }
}
const GeometryFrame &Arena::prepare(Tick now) {
  auto &frame = motion.frame;
  if (prepared) {
    if (frame.time != now)
      throw std::logic_error("unresolved frame");
    return frame;
  }
  using Clock = Stage::Clock;
  auto start = profile ? Clock::now() : Clock::time_point{};
  frame.time = now;
  for (size_t i = 0; i < players.size(); ++i) {
    auto &p = players[i];
    auto &pose = frame.poses[i];
    bool level = pose.transform(p.a.body, local[i]);
    subdivide(p.rig, pose, law, level);
  }
  if (profile) {
    auto end = Clock::now();
    profile->pose += end - start;
    start = end;
  }
  // Two conservative boxes per athlete. One surrounds the current
  // anatomy. The other dilates the horizontal reach by the maximum
  // approach over the rewind interval plus an interpolation sample.
  // Padding affects only rebuild frequency. Every containment test
  // uses the actual tick, even after a teleport or an impulse.
  auto radius = [&](size_t i) {
    auto &b = players[i].a.body;
    double vmax =
        std::max({law.top, std::abs(b.velocity[0]), std::abs(b.velocity[1])});
    double reach = std::max(
        {b.standing_reach, b.arm_span, b.height, frame.poses[i].radius});
    return reach + vmax * double(law.rewind + law.sample) / second;
  };
  for (size_t i = 0; ready && i < players.size(); i++) {
    auto &bound = ranges[i];
    auto &box = frame.poses[i].bounds;
    auto &x = players[i].a.body.position;
    ready = std::max(std::abs(x[0] - bound.x), std::abs(x[1] - bound.y)) +
                radius(i) <
            bound.r;
    for (size_t k = 0; k < 3; k++)
      ready &= bound.envelope.lo[k] <= box.lo[k] &&
               bound.envelope.hi[k] >= box.hi[k];
  }
  if (!ready) {
    // Geometric mean of the short sample and full rewind displacements.
    double skin = law.top * std::sqrt(double(law.sample) * law.rewind) / second;
    for (size_t i = 0; i < players.size(); i++) {
      auto &x = players[i].a.body.position;
      ranges[i] = {frame.poses[i].bounds, x[0], x[1], radius(i) + skin, false};
      for (size_t k = 0; k < 3; k++) {
        ranges[i].envelope.lo[k] -= skin;
        ranges[i].envelope.hi[k] += skin;
      }
    }
    possible.clear();
    for (size_t a = 0; a < order.size(); a++)
      for (size_t b = a + 1; b < order.size(); b++) {
        auto i = order[a], j = order[b];
        auto &x = ranges[i];
        auto &y = ranges[j];
        if (std::abs(x.x - y.x) <= x.r + y.r &&
            std::abs(x.y - y.y) <= x.r + y.r)
          x.near = y.near = true;
        bool overlap = true;
        for (size_t k = 0; k < 3; k++)
          overlap &= x.envelope.lo[k] <= y.envelope.hi[k] &&
                     y.envelope.lo[k] <= x.envelope.hi[k];
        if (overlap)
          possible.emplace_back(i, j);
      }
    ready = true;
  }
  for (size_t i = 0; i < players.size(); i++) {
    auto &p = players[i];
    motion.paths[i].append(now, p.a.body, local[i], frame.poses[i], p.rig,
                           ranges[i].near);
  }
  if (profile)
    profile->history += Clock::now() - start;
  prepared = true;
  return frame;
}
void Arena::step(Tick now) {
  prepare(now);
  prepared = false;
  using Clock = Stage::Clock;
  auto start = profile ? Clock::now() : Clock::time_point{};
  auto split = [&](Stage::Cost Stage::*field) {
    if (profile) {
      auto end = Clock::now();
      profile->*field += end - start;
      start = end;
    }
  };
  contacts.clear();
  auto holder = players.size();
  for (auto i : order) {
    auto &p = players[i];
    auto &b = p.a.body;
    if (p.a.id == ball.holder)
      holder = i;
    p.d.held = p.d.wrapped = p.d.leg_pin = b.left_pinned = b.right_pinned = false;
    p.delta = {};
    p.d.support = 0;
    // A man going down has nothing to push from. A hold already taken stays.
    if (p.d.falling && !wrap(p.intent.act) && p.intent.act != Act::Hit)
      p.intent.act = Act::Passive;
    p.hand.command(law, streams, p.a,
                   p.d.move == Move::StiffArm ? Act::StiffArm : p.intent.act,
                   now, p.intent.hand_at);
  }
  carrier_at_start = holder;
  candidates.clear();
  for (auto [i, j] : possible) {
    auto &a = motion.frame.poses[i].bounds;
    auto &b = motion.frame.poses[j].bounds;
    bool separate = false;
    for (size_t k = 0; k < 3; k++)
      if (a.hi[k] < b.lo[k] || b.hi[k] < a.lo[k]) {
        separate = true;
        break;
      }
    if (!separate)
      candidates.emplace_back(i, j);
  }
  split(&Stage::detection);
  for (auto [i, j] : active) {
    if (std::find(candidates.begin(), candidates.end(), std::pair{i, j}) !=
        candidates.end())
      continue;
    links[i * players.size() + j].high.fill(false);
    links[j * players.size() + i].high.fill(false);
    if (pair(i, j).hold.active || pair(j, i).hold.active)
      candidates.emplace_back(i, j);
    else {
      action(i, j, nullptr, false, now);
      action(j, i, nullptr, false, now);
    }
  }
  for (auto [i, j] : candidates)
    resolve(i, j, now);
  active.swap(candidates);
  if (holder < players.size() && !ball.holder.empty()) {
    Capsule target{ball.position,      ball.position,
                   ball.velocity,      ball.material.diameter / 2,
                   ball.material.mass, Site::Ball};
    for (auto i : order) {
      auto &a = players[i];
      if (a.a.team == players[holder].a.team || !live ||
          !hold_clear || protected_target(players[holder]))
        continue;
      auto &box = motion.frame.poses[i].bounds;
      bool outside = false;
      for (size_t k = 0; k < 3; k++)
        if (target.a[k] + target.radius < box.lo[k] ||
            target.a[k] - target.radius > box.hi[k])
          outside = true;
      if (outside)
        continue;
      for (auto &s : a.rig) {
        auto touch = meet(s, target);
        if (!touch)
          continue;
        double f;
        if (s.hand() && a.intent.act == Act::Punch)
          f = law.hand * norm(sub(s.velocity, ball.velocity)) / law.punch *
              law.efficiency(a.a, Rating::Tackling);
        else if (s.hand() && a.intent.act == Act::Strip)
          f = law.rip * grip(law, a, law.wrap, true);
        else
          f = jar_load(law, players[holder], *touch, ball.material.mass);
        if (f > 0)
          lose(i, holder, *touch, f, now);
        if (ball.holder.empty())
          break;
      }
      if (ball.holder.empty())
        break;
    }
  }
  split(&Stage::resolution);
  // A closed wrap cannot stretch indefinitely. Resolve the separating
  // component as an inelastic constraint after external impulses. Each
  // pair transfers equal and opposite momentum. Sliding and closing are
  // free. The overload timer still controls when the grip opens.
  auto constrain = [&](size_t i, size_t j) {
    auto &link = pair(i, j);
    if (!link.hold.active)
      return;
    auto &a = players[i];
    auto &b = players[j];
    if (ball.holder.empty()) {
      link.hold.release("ball_loose");
      return;
    }
    auto &u = a.a.body;
    auto &v = b.a.body;
    auto d = sub(v.position, u.position);
    if (!norm(d))
      return;
    auto axis = unit(d);
    double separating =
        dot(axis, sub(add(v.velocity, b.delta), add(u.velocity, a.delta)));
    separating -= std::max(0., link.hold.span - norm(d)) / law.dt;
    if (separating <= 0)
      return;
    // Hands at full stretch pull no harder than they can grip.
    double hold =
        std::min(separating / (1 / u.mass + 1 / v.mass),
                 std::max(0., link.hold.limit - link.force) * law.dt);
    Vec impulse = scale(axis, hold);
    a.delta = add(a.delta, scale(impulse, 1 / u.mass));
    b.delta = sub(b.delta, scale(impulse, 1 / v.mass));
  };
  for (auto [i, j] : active) {
    constrain(i, j);
    constrain(j, i);
  }
  // Compare the entering head velocity with the last contacting
  // frame including this tick's resolved translation.
  std::erase_if(monitoring, [&](const HeadSample &h) {
    if (h.event >= events.size() ||
        !links[h.actor * players.size() + h.target].high[h.key])
      return true;
    auto &struck = players[h.target];
    events[h.event].head_delta_v =
        norm(sub(add(struck.rig[0].velocity, struck.delta), h.initial));
    return false;
  });
  for (auto &p : players) {
    auto &b = p.a.body;
    b.velocity = add(b.velocity, p.delta);
    p.d.spent = 0;
  }
  groundings(now);
  if (ball.holder.empty()) {
    auto next =
        flight.advance({ball.position, ball.velocity, ball.spin}, law.dt);
    ball.position = next.p;
    ball.velocity = next.v;
    ball.spin = next.spin;
  }
  split(&Stage::balance);
}
} // namespace cx::contact
