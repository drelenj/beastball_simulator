#include "cx/solid.hpp"
namespace cx::contact {
using namespace air;
namespace {
Vec cross3(Vec x, Vec y) {
  return {x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2],
          x[0] * y[1] - x[1] * y[0]};
}
} // namespace
std::optional<Deflection> Solid::resolve(Arena &ar, Vec previous,
                                         const Window &hands, bool event) {
  auto &b = ar.ball;
  if (!b.holder.empty() || hands.pending() || event)
    return {};
  double r = b.material.diameter / 2, m = b.material.mass, dt = ar.law.dt;
  auto dx = sub(b.position, previous);
  if (!std::isfinite(norm(dx)))
    throw std::logic_error("ball nonfinite");
  size_t who = 0;
  double first = 2;
  const Capsule *strike = nullptr;
  Vec normal{}, centre{};
  for (size_t i = 0; i < ar.players.size(); i++) {
    auto &p = ar.players[i];
    auto &body = p.a.body;
    bool own = p.a.id == source;
    if (own) {
      auto arm = left ? Part::LArm : Part::RArm;
      for (auto &s : p.rig)
        if (s.part == arm) {
          if (norm(sub(previous, s.a)) >
              body.standing_reach - body.parts[size_t(arm)].from[2] + r) {
            source.clear();
            own = false;
          }
          break;
        }
    }
    // The same tick-start geometry as the athlete contacts. Sweep the
    // centre in each segment's translating frame, including grazing hits.
    for (auto &s : p.rig) {
      if (own && (s.site == Site::Arm || s.site == Site::Forearm) &&
          left == s.left())
        continue;
      Capsule ray{previous, sub(b.position, scale(s.velocity, dt)), {}, r};
      if (!std::isfinite(norm(s.a) + norm(s.b) + norm(s.velocity)))
        throw std::logic_error("rig nonfinite " + p.a.id + " tilt " +
                               std::to_string(body.dive_tilt) + " air " +
                               std::to_string(body.diving) + " vz " +
                               std::to_string(body.velocity[2]) + " pos " +
                               std::to_string(s.a[2]));
      auto hit = meet(s, ray);
      if (!hit)
        continue;
      auto path = sub(ray.b, ray.a);
      auto near = closest(s, ray);
      double lo = 0, hi = dot(path, path)
                              ? std::clamp(dot(sub(near.b, previous), path) /
                                               dot(path, path),
                                           0., 1.)
                              : 0;
      auto at = [&](double t) {
        auto x = add(previous, scale(path, t));
        return closest(s, Capsule{x, x});
      };
      double rad = r + s.radius;
      if (at(0).squared <= rad * rad)
        hi = 0;
      else
        for (int j = 0; j < std::numeric_limits<double>::digits; j++) {
          auto mid = (lo + hi) / 2;
          if (at(mid).squared <= rad * rad)
            hi = mid;
          else
            lo = mid;
        }
      auto gap = at(hi);
      auto n = gap.squared ? unit(sub(gap.b, gap.a)) : hit->normal;
      if (dot(sub(b.velocity, s.velocity), n) >= 0)
        continue;
      if (hi > first || (hi == first && p.a.id >= ar.players[who].a.id))
        continue;
      first = hi;
      strike = &s;
      who = i;
      normal = n;
      centre = add(add(gap.a, scale(s.velocity, dt * hi)), scale(n, rad));
    }
  }
  if (!strike)
    return {};
  auto &player = ar.players[who];
  double inv = 1 / m + 1 / effective(ar.law, player, *strike, normal);
  Vec radial = scale(normal, -r);
  Vec relative = add(sub(b.velocity, strike->velocity), cross3(b.spin, radial));
  double vn = dot(relative, normal);
  double j = -(1 + e) * vn / inv;
  auto slip = sub(relative, scale(normal, vn));
  double inertia = ar.flight.inertia_ratio * m * r * r;
  auto impulse = scale(normal, j);
  if (double speed = norm(slip); speed > 0)
    impulse =
        sub(impulse,
            scale(slip, std::min(mu * j / speed, 1 / (inv + r * r / inertia))));
  b.velocity = add(b.velocity, scale(impulse, 1 / m));
  b.spin = add(b.spin, scale(cross3(radial, impulse), 1 / inertia));
  auto &v = player.a.body.velocity;
  v = sub(v, scale(impulse, 1 / player.a.body.mass));
  b.position = add(centre, scale(b.velocity, dt * (1 - first)));
  b.position[2] = std::max(b.position[2], r);
  return Deflection{who, strike->site, centre, normal, impulse, first};
}
} // namespace cx::contact
