#include "air_math.hpp"
#include "cx/perception.hpp"
namespace cx::prism {
using namespace air;
namespace {
const Capacities<Id> key = {"top",  "drive",       "brake",     "lateral",
                            "leap", "catch_slope", "throw_max", "grip"};
double sq(double x) { return x * x; }
// Standard normal CDF. Half-normal series near zero, Laplace continued
// fraction in the tails. Keep the same evaluation order across toolchains.
double cdf(double x) {
  double a = std::abs(x);
  double density = exponential(-sq(a) / 2) / std::sqrt(2 * std::numbers::pi);
  if (a > 3) {
    double d = a;
    for (int i = std::numeric_limits<double>::digits; i > 0; --i)
      d = a + i / d;
    return x < 0 ? density / d : 1 - density / d;
  }
  double term = x, sum = x;
  for (int i = 3; i < 2 * std::numeric_limits<double>::digits; i += 2) {
    term *= sq(x) / i;
    if (sum + term == sum)
      break;
    sum += term;
  }
  return 1. / 2 + density * sum;
}
} // namespace
BuildLaw::BuildLaw(const Rules &p)
    : mean{p["avg_height"], p["avg_reach"], p["avg_mass"]} {
  for (size_t i = 0; i < key.size(); ++i) {
    auto &name = key[i];
    slope[i] = {p["coef_h_" + name], p["coef_r_" + name], p["coef_m_" + name]};
    sd[i] = p["sd_" + name];
  }
}
void Profiles::start(const Athlete &a, const Athlete &b, const Rules &p,
                     Random &r) {
  if (a.id == b.id)
    return;
  auto [it, fresh] = known.try_emplace(b.id);
  if (!fresh)
    return;
  auto &k = it->second;
  k.team = b.team;
  Capacities<double> practice{};
  if (a.team == b.team) {
    Limits l(b.ratings, p);
    practice = {l.top,
                l.drive,
                l.brake,
                l.side,
                l.leap,
                Handling{p}.capacity(b, Hold::Two, true, false),
                Throwing{p}.cap(b, Style::Over),
                skill(b.ratings, Rating::Strength)};
  }
  for (size_t i = 0; i < key.size(); ++i) {
    auto &t = k.traits[i];
    t = {p["mean_" + key[i]], p["sd_" + key[i]]};
    if (a.team == b.team) {
      t.sd *= p["practice"];
      t.mean = practice[i] + t.sd * normal(r);
    }
  }
}
void Profiles::see(const Id &id, Vec build, const Id &own, const Rules &p) {
  see(id, build, own, p, BuildLaw(p), known.at(id));
}
void Profiles::see(const Id &id, Vec build, const Id &own, const Rules &p,
                   const BuildLaw &law, Knowledge &k) {
  auto before = k.samples ? k.build : law.mean;
  ++k.samples;
  k.build = add(k.build, scale(sub(build, k.build), 1. / k.samples));
  if (k.team == own)
    return;
  auto current = sub(k.build, law.mean), previous = sub(before, law.mean);
  for (size_t i = 0; i < key.size(); ++i) {
    // Shift the prior without overwriting accumulated evidence.
    auto &t = k.traits[i];
    double w = sq(t.sd / law.sd[i]);
    double shift = dot(law.slope[i], current) - dot(law.slope[i], previous);
    if (bounds.empty() || (Ability(i) != Speed && Ability(i) != Arm)) {
      t.mean += w * shift;
      continue;
    }
    auto pair = std::pair{id, Ability(i)};
    auto b = bounds.extract(pair);
    if (b) {
      auto prior = b.mapped();
      t = prior.prior;
      t.mean += shift;
      learn(id, prior.strongest, prior.instinct, p);
    } else
      t.mean += w * shift;
  }
}
void Profiles::learn(const Id &id, Observed e, double instinct,
                     const Rules &p) {
  if (!(e.sd > 0 && e.modifier > 0))
    throw std::invalid_argument("no perceived scale");
  auto &n = known.at(id).traits.at(size_t(e.ability));
  // A record sprint or release is a nested lower bound. Replace the
  // preceding constraint, otherwise overlapping sightings count repeatedly.
  if (e.ability == Speed || e.ability == Arm) {
    auto [it, fresh] =
        bounds.try_emplace({id, e.ability}, Bound{n, e, instinct});
    if (!fresh) {
      auto &old = it->second.strongest;
      if (e.value / e.modifier < old.value / old.modifier ||
          (e.value / e.modifier == old.value / old.modifier &&
           e.sd / e.modifier >= old.sd / old.modifier))
        return;
      n = it->second.prior;
      old = e;
      it->second.instinct = instinct;
    }
  }
  double weight = p["evidence_base"] + p["evidence_skill"] * instinct;
  // Gaussian assumed-density filter. Temper likelihood, integrate the two
  // moments, then retain the matched Gaussian for the next observation.
  double total = 0, m1 = 0, m2 = 0;
  int bins = int(p["belief_bins"]);
  double span = p["belief_span"];
  for (int i = 0; i < bins; i++) {
    double z = span * (2. * i / (bins - 1) - 1);
    double capacity = (n.mean + z * n.sd) * e.modifier;
    if (capacity <= 0)
      continue;
    double likelihood;
    if (e.ability == Catch) {
      // Three-point Gauss-Hermite over noisy relative speed.
      auto chance = [&](double v) {
        return Handling{p}.probability(std::max(0., v), capacity);
      };
      double d = std::sqrt(3.) * e.sd;
      double hit = 2 * chance(e.value) / 3 +
                   (chance(e.value + d) + chance(e.value - d)) / (2 * 3);
      likelihood = e.secured ? hit : 1 - hit;
    } else {
      // A sprint or throw is a noisy lower bound, never an assertion
      // that the athlete was at capacity. Grip evidence is supplied by 3b.
      double x = (capacity - e.value) / e.sd;
      likelihood = cdf(x);
    }
    if (likelihood <= 0)
      continue;
    double w = exponential(-sq(z) / 2 + weight * log_positive(likelihood));
    total += w;
    m1 += z * w;
    m2 += z * z * w;
  }
  if (total > 0) {
    n.mean += n.sd * (m1 / total);
    n.sd *= std::sqrt(std::max(0., m2 / total - sq(m1 / total)));
  }
}
double growth(double anticipation, double dt, const Rules &p) {
  return (p["predict_min"] + p["predict_loss"] * (1 - anticipation)) *
         rated(p, Rating::Acceleration) * dt * dt / 2;
}
Motion forecast(const Motion &m, Tick at, const Knowledge &k,
                double anticipation, const Rules &p, const Assignment *prior) {
  if (at < m.updated)
    throw std::invalid_argument("negative forecast");
  auto f = m;
  double dt = double(at - m.updated) / second;
  double cap = std::max(0., k.traits[size_t(Speed)].mean);
  auto v = m.velocity;
  double pace = norm(v);
  if (pace > cap)
    v = scale(v, cap / pace);
  // The latest sighting can contradict the route. Once the prediction
  // starts, a later planned bend is not evidence of abandoning the job.
  Tick cursor = m.updated;
  if (prior) {
    for (auto next = prior->route.upper_bound(cursor);
         next != prior->route.end() && cursor < at; ++next) {
      auto d = sub(next->second, f.position);
      if (cursor == m.updated && dot(d, m.velocity) < 0)
        break;
      double length = norm(d);
      double remaining = double(next->first - cursor) / second;
      v = length > 0 ? scale(unit(d), std::min(cap, length / remaining))
                     : Vec{};
      Tick stop = std::min(at, next->first);
      f.position = add(f.position, scale(v, double(stop - cursor) / second));
      cursor = stop;
    }
  }
  if (cursor < at)
    f.position = add(f.position, scale(v, double(at - cursor) / second));
  f.velocity = v;
  f.updated = at;
  for (auto &x : f.variance)
    x += sq(growth(anticipation, dt, p));
  return f;
}
State predict_ball(const Motion &m, double dt, const Flight &flight) {
  auto pos = m.position;
  pos[2] = std::max(pos[2], flight.material.diameter / 2);
  return flight.advance({pos, m.velocity, m.spin}, dt);
}
Vec estimate_landing(const Motion &m, const Flight &flight) {
  // Landing is a nonlinear statistic of a noisy trajectory. Remove the
  // second-order plug-in bias (half the Hessian trace against covariance).
  // No change to the trajectory, its dynamics, or the sensor draws.
  auto land = [&](const Motion &x) {
    return flight.ground(predict_ball(x, 0, flight)).before.p;
  };
  auto centre = land(m), estimate = centre;
  for (size_t i = 0; i < 3; i++)
    for (bool velocity : {false, true}) {
      double sd = std::sqrt(velocity ? m.velocity_variance[i] : m.variance[i]);
      if (sd == 0)
        continue;
      auto high = m, low = m;
      (velocity ? high.velocity : high.position)[i] += sd;
      (velocity ? low.velocity : low.position)[i] -= sd;
      estimate =
          sub(estimate, sub(scale(add(land(high), land(low)), 1. / 2), centre));
    }
  return estimate;
}
void Memory::receive(const Frame &f, Profiles &profiles, const Athlete &a,
                     const Rules &p) {
  receive(f, profiles, a, p, Retention(a, p), BuildLaw(p), nullptr);
}
void Memory::receive(const Frame &f, Profiles &profiles, const Athlete &a,
                     const Rules &p, const Retention &params,
                     const BuildLaw &law, StageCost *cost) {
  cues.clear();
  radar = f.anonymous;
  size_t pos = 0;
  for (auto &[id, r] : f.seen) {
    while (pos < tracks.size() && tracks.data[pos].first < id)
      ++pos;
    if (pos < tracks.size() && tracks.data[pos].first == id)
    {
      auto &prev=tracks.data[pos].second;
      if (a.team!=r.track.team && prev.shoulder && prev.captured+timing(a.ratings,p).sense==f.at) {
        // Only learn a contradiction when the new velocity actually
        // broke away from the shoulder cue, above observation noise.
        auto &u=prev.velocity;
        auto &v=r.track.velocity;
        double across=u[0]*v[1]-u[1]*v[0];
        double ux=std::hypot(u[0],u[1]), vx=std::hypot(v[0],v[1]);
        double noise=prev.velocity_variance[0]*sq(vx)+r.track.velocity_variance[0]*sq(ux);
        if (sq(across)>noise && vx*ux>0) {
          double cue=u[0]*sine(*prev.shoulder)-u[1]*sine(*prev.shoulder+std::numbers::pi/2);
          if (cue*across<0 && sq(cue)>prev.velocity_variance[0]+sq(ux*prev.shoulder_sd))
            profiles.known.at(id).distrust+=skill(a.ratings,Rating::Instinct)*sq(cue/ux);
        }
      }
      prev=r.track;
    }
    else
      tracks.data.emplace(tracks.begin() + pos, id, r.track);
    ++pos;
    if (r.build) {
      auto start =
          cost ? StageCost::Clock::now() : StageCost::Clock::time_point{};
      profiles.see(id, *r.build, a.team, p, law, profiles.known.at(id));
      if (cost)
        cost->beliefs += StageCost::Clock::now() - start;
    }
    if (r.cue == Cue::None)
      continue;
    cues[id] = r.cue;
    // Only delivered optical evidence. The fixture supplies an observable
    // event, never the other athlete's capacities or a true speed.
    double instinct = skill(a.ratings, Rating::Instinct);
    double variance = r.track.velocity_variance[0];
    if (r.cue == Cue::Sprint)
      profiles.learn(id, {Speed, norm(r.track.velocity), std::sqrt(variance)},
                     instinct, p);
    if (f.ball && f.ball_detail &&
        (r.cue == Cue::ThrowRelease || r.cue == Cue::Secure ||
         r.cue == Cue::Drop)) {
      auto relative = sub(f.ball->velocity, r.track.velocity);
      profiles.learn(id,
                     {r.cue == Cue::ThrowRelease ? Arm : Catch, norm(relative),
                      std::sqrt(variance + f.ball->velocity_variance[0]),
                      r.cue == Cue::Secure},
                     instinct, p);
    }
  }
  if (f.ball) {
    // A free ball turns upward only off something. It never gains energy
    // by itself, so a rise in energy means somebody has played it.
    const auto &m = *f.ball;
    const double g = p["gravity"];
    auto energy = [&](const Motion &b) {
      return dot(b.velocity, b.velocity) / 2 + g * b.position[2];
    };
    if (ball && ball->captured < m.captured) {
      const double speed_sd = std::sqrt(m.velocity_variance[0] + ball->velocity_variance[0]);
      const double noise = 2 * speed_sd * std::max(norm(m.velocity), norm(ball->velocity)) +
                           2 * g * std::sqrt(m.variance[2] + ball->variance[2]);
      if (energy(m) > energy(*ball) + noise)
        landed = false;
      else if (ball->velocity[2] < 0 && m.velocity[2] > 2 * speed_sd)
        landed = true;
    }
    // At the height of a man's feet, clear of the noise in the sighting.
    if (m.position[2] + std::sqrt(m.variance[2]) <=
        2 * a.body.parts[size_t(Part::Torso)].radius)
      landed = true;
    for (const auto &[id, r] : f.seen)
      if (r.cue == Cue::ThrowRelease || r.cue == Cue::Secure)
        landed = false;
    // Whose hands is it in? It has to be at his body and moving with him
    // over the same capture interval.
    held.clear();
    double nearest = a.body.arm_span / 2;
    for (const auto &[id, r] : f.seen) {
      double apart = std::hypot(m.position[0] - r.track.position[0],
                                m.position[1] - r.track.position[1]) +
                     norm(sub(m.velocity, r.track.velocity)) * p["sense_ms"] / (second / ms);
      if (!landed && apart <= nearest && r.cue != Cue::ThrowRelease &&
          r.cue != Cue::Drop) {
        nearest = apart;
        held = id;
      }
    }
    ball = f.ball;
  }
  for (const auto &[id, r] : f.seen) {
    if (id == held && (r.cue == Cue::ThrowRelease || r.cue == Cue::Drop ||
                       (r.carrying && !*r.carrying)))
      held.clear();
    // The ball itself is hidden, but he can see a man carrying one. The
    // old throw is over and the ball is in those arms.
    if (r.carrying && *r.carrying && !f.ball) {
      double hands = ball ? std::min(ball->position[2], a.body.com_height)
                          : a.body.com_height;
      ball = r.track;
      ball->position[2] = hands;
      ball->velocity[2] = 0;
      held = id;
      landed = false;
    }
  }
  auto limit = params.limit;
  while (tracks.size() + radar.size() > limit) {
    if (tracks.empty()) {
      radar.pop_back();
      continue;
    }
    auto it = std::min_element(tracks.begin(), tracks.end(),
                               [](const auto &x, const auto &y) {
                                 return x.second.captured < y.second.captured;
                               });
    cues.erase(it->first);
    tracks.erase(it);
  }
}
Retention::Retention(const Athlete &a, const Rules &p) {
  limit = std::lround(p["track_base"] +
                      p["track_focus"] *
                          (skill(a.ratings, Rating::Focus) - p["focus_mid"]));
  double focus = skill(a.ratings, Rating::Focus),
         anticipation = skill(a.ratings, Rating::Anticipation);
  lifetime = std::llround(second *
                          (p["retain_base"] + focus * p["retain_focus"]));
  drift = (p["drift_min"] + p["drift_loss"] * (1 - focus));
  spread =
      (p["predict_min"] + p["predict_loss"] * (1 - anticipation)) * rated(p, Rating::Acceleration);
}
void Memory::advance(Tick at, bool live, const Flight &flight, const Athlete &a,
                     const Rules &p, Random &r) {
  advance(at, live, flight, Retention(a, p), r);
}
void Memory::advance(Tick at, bool live, const Flight &flight,
                     const Retention &params, Random &r) {
  auto lifetime = params.lifetime;
  auto drift = params.drift;
  auto spread = [&](double t) { return params.spread * t * t / 2; };
  auto stale = [&](const Motion &m) { return at - m.captured > lifetime; };
  std::erase_if(tracks.data, [&](auto &x) { return stale(x.second); });
  std::erase_if(radar, stale);
  if (!live && ball && stale(*ball))
    ball.reset();
  auto update = [&](Motion &m, bool isball) {
    double dt = double(at - m.updated) / second;
    if (dt <= 0)
      return;
    double age = double(at - m.captured) / second;
    if (isball && !held.empty()) {
      // Out of sight, not out of his hands. It goes where he goes.
      if (tracks.contains(held))
        m.velocity = tracks.at(held).velocity;
      m.velocity[2] = 0;
      m.position = add(m.position, scale(m.velocity, dt));
    } else if (isball) {
      auto next = predict_ball(m, dt, flight);
      m.position = next.p;
      m.velocity = next.v;
      m.spin = next.spin;
    } else
      m.position = add(m.position, scale(m.velocity, dt));
    double amount = drift * std::sqrt(dt);
    auto errors = normals<3>(r);
    for (size_t i = 0; i < 3; i++) {
      m.position[i] += amount * errors[i];
      m.variance[i] +=
          sq(amount) + m.velocity_variance[i] * (sq(age) - sq(age - dt));
      if (!isball)
        m.variance[i] += sq(spread(age)) - sq(spread(age - dt));
    }
    m.updated = at;
  };
  for (auto &[id, m] : tracks)
    update(m, false);
  for (auto &m : radar)
    update(m, false);
  if (ball)
    update(*ball, true);
}
} // namespace cx::prism
