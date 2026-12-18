#include "air_math.hpp"
#include "cx/perception.hpp"
namespace cx::prism {
using namespace air;
namespace {
double sq(double x) { return x * x; }
// Same torso frame as airborne handling, including a prone or diving body.
Vec world(const Body &b, Vec local) {
  auto f = b.diving || b.prone ? b.dive_axis : direction(b.torso.angle, 0);
  double c = 1 - b.dive_tilt, d = std::sqrt(1 - c * c);
  Vec up{f[0] * d, f[1] * d, c}, side{-f[1], f[0], 0},
      front{f[0] * c, f[1] * c, -d};
  auto centre = b.position;
  centre[2] +=
      c * b.com_height + b.dive_tilt * b.parts[size_t(Part::Torso)].radius;
  return add(centre, add(scale(up, local[2] - b.com_height),
                         add(scale(side, local[1]), scale(front, local[0]))));
}
// Shortest distance of the sight line to the finite capsule axis.
bool hit(Vec a, Vec b, const Segment &s) {
  auto u = sub(b, a), v = sub(s.to, s.from), w = sub(a, s.from);
  double A = dot(u, u), B = dot(u, v), C = dot(v, v), D = dot(u, w),
         E = dot(v, w);
  if (A == 0)
    return false;
  double det = A * C - B * B;
  auto clamp = [](double x) { return std::clamp(x, 0., 1.); };
  double t = det > 0 ? clamp((B * E - C * D) / det) : 0;
  double k = C ? clamp((B * t + E) / C) : 0;
  t = clamp((B * k - D) / A);
  auto delta = add(w, sub(scale(u, t), scale(v, k)));
  return dot(delta, delta) <= sq(s.radius);
}
} // namespace
Camera::Camera(const Athlete &a, const Rules &p) {
  eye = world(a.body, {0, 0, a.body.eye_height});
  axis = direction(a.body.gaze.angle, 0);
  half = deg *
         (p["cone_base"] + p["cone_vision"] * skill(a.ratings, Rating::Vision));
  radar = p["lambda_L"] *
          (p["radar_base"] +
           p["radar_awareness"] * skill(a.ratings, Rating::Awareness));
  blur = 1 - skill(a.ratings, Rating::Clarity);
}
double Camera::angle(Vec x) const {
  auto d = sub(x, eye);
  double u = dot(axis, d), v = std::abs(axis[0] * d[1] - axis[1] * d[0]);
  if (u < 0)
    return std::numbers::pi; // outside all legal cones
  if (v == 0)
    return 0;
  // Angle by half-angle reduction for reproducibility across libm versions.
  double t = v / (std::sqrt(u * u + v * v) + u);
  t = t / (1 + std::sqrt(1 + t * t));
  double term = t, r = t;
  for (int n = 3; n < std::numeric_limits<double>::digits; n += 2) {
    term *= -t * t;
    r += term / n;
  }
  return 2 * (2 * r);
}
Scene::Scene(const Match &m, bool geometry) {
  for (const auto &a : m.roster) {
    if (!players.emplace(a.id, &a).second)
      throw std::invalid_argument("duplicate player");
    if (!geometry)
      continue;
    auto &volume = volumes[a.id];
    auto &parts = volume.parts;
    parts = a.body.parts;
    volume.centre = world(a.body, {0, 0, a.body.com_height});
    auto point = [&](Vec v) { return world(a.body, v); };
    for (auto &s : parts) {
      s.from = point(s.from);
      s.to = point(s.to);
      volume.radius = std::max(
          volume.radius, s.radius + std::max(norm(sub(s.from, volume.centre)),
                                             norm(sub(s.to, volume.centre))));
    }
  }
}
bool Scene::clear(Vec from, Vec to, const Id &observer,
                  const Id &target) const {
  auto ray = sub(to, from);
  double length2 = dot(ray, ray);
  if (length2 == 0)
    return true;
  for (auto &[id, body] : volumes) {
    if (id == observer || id == target)
      continue;
    // Encloses every endpoint plus its radius, hence every capsule.
    auto d = sub(body.centre, from);
    auto diff = sub(d, scale(ray, std::clamp(dot(ray, d) / length2, 0., 1.)));
    if (dot(diff, diff) > sq(body.radius))
      continue;
    for (auto &s : body.parts)
      if (hit(from, to, s))
        return false;
  }
  return true;
}
unsigned Scene::visible(const Camera &c, const Id &observer,
                        const Id &target) const {
  auto &parts = volumes.at(target).parts;
  auto &torso = parts[size_t(Part::Torso)];
  auto &head = parts[size_t(Part::Head)];
  auto in = [&](Vec point) {
    return c.angle(point) <= c.half && clear(c.eye, point, observer, target);
  };
  return (in(scale(add(head.from, head.to), 1. / 2)) ? Head : 0u) |
         (in(torso.to) ? Upper : 0u) | (in(torso.from) ? Lower : 0u);
}
double velocity_sd(const Rules &p, double blur, double speed) {
  return p["lambda_v"] * (p["motion_min"] + p["motion_loss"] * blur) +
         speed * p["motion_fraction"];
}
Motion sample(const Camera &c, Vec point, Vec v, double factor, const Rules &p,
              Random &r, bool radar) {
  auto d = sub(point, c.eye);
  double range = norm(d);
  double dr = range * (p["range_min"] + p["range_loss"] * c.blur) * factor;
  double da = deg * (p["bearing_min"] + p["bearing_loss"] * c.blur) * factor;
  double dv = velocity_sd(p, c.blur, norm(v)) * factor;
  auto forward = range ? scale(d, 1 / range) : c.axis;
  auto side = Vec{-forward[1], forward[0], 0};
  side = norm(side) > 0 ? unit(side) : Vec{0, 1, 0};
  auto up = Vec{-side[1] * forward[2], side[0] * forward[2],
                side[1] * forward[0] - side[0] * forward[1]};
  // Independent bearing errors in the two local angular axes.
  auto local = direction(da * normal(r), 0);
  double elevation = da * normal(r);
  auto tilt = direction(0, elevation);
  auto axis =
      add(scale(add(scale(forward, local[0]), scale(side, local[1])), tilt[0]),
          scale(up, tilt[2]));
  Motion m;
  m.position = add(c.eye, scale(axis, range + dr * normal(r)));
  for (size_t i = 0; i < 3; ++i)
    m.velocity[i] = v[i] + dv * normal(r);
  // The observer must not be able to invert the noise widths to recover
  // true range, gaze offset or speed. Infer covariance from this reading.
  double perceived = norm(sub(m.position, c.eye));
  double gain = radar ? p["radar_noise"]
                      : 1 + p["edge_loss"] *
                                sq(std::min(1., c.angle(m.position) / c.half));
  double radial =
      perceived * (p["range_min"] + p["range_loss"] * c.blur) * gain;
  double tangent =
      perceived * deg * (p["bearing_min"] + p["bearing_loss"] * c.blur) * gain;
  m.velocity_variance.fill(sq(velocity_sd(p, c.blur, norm(m.velocity)) * gain));
  for (size_t i = 0; i < 3; ++i)
    m.variance[i] =
        sq(radial * axis[i]) + sq(tangent) * std::max(0., 1 - sq(axis[i]));
  return m;
}
Frame capture(const Match &m, const Scene &scene, const Athlete &a, Tick now,
              const std::map<Id, Cue> &cues, Random &r) {
  auto &p = m.standards;
  Camera c(a, p);
  Frame f;
  f.at = now;
  auto read = [&](Vec pos, Vec v, bool detail) {
    auto factor = detail ? 1 + p["edge_loss"] * sq(c.angle(pos) / c.half)
                         : p["radar_noise"];
    auto track = sample(c, pos, v, factor, p, r, !detail);
    track.captured = track.updated = now;
    return track;
  };
  for (auto &[id, b] : scene.players) {
    if (id == a.id)
      continue;
    auto &body = b->body;
    auto pos = body.position;
    auto parts = scene.visible(c, a.id, id);
    if (!parts && norm(sub(pos, a.body.position)) > c.radar)
      continue;
    Reading obs;
    obs.track = read(pos, body.velocity, parts != 0);
    obs.track.parts = parts;
    obs.track.team = b->team;
    if (!parts) {
      f.anonymous.push_back(obs.track);
      continue;
    }
    if (parts == Full) {
      auto noisy = [&](double x, double fraction) {
        return x * (1 + fraction * (1 + c.blur) * normal(r));
      };
      obs.build = Vec{noisy(body.height, p["height_error"]),
                      noisy(body.standing_reach, p["reach_error"]),
                      noisy(body.mass, p["mass_error"])};
    }
    if ((parts & Upper) && cues.contains(id))
      obs.cue = cues.at(id);
    f.seen[id] = obs;
  }
  std::sort(
      f.anonymous.begin(), f.anonymous.end(),
      [](const Motion &l, const Motion &r) { return l.position < r.position; });
  auto pos = m.ball.position;
  bool detail = c.angle(pos) <= c.half && scene.clear(c.eye, pos, a.id, {});
  f.ball_detail = detail;
  if (detail || norm(sub(pos, c.eye)) <= c.radar / p["ball_divisor"])
    f.ball = read(pos, m.ball.velocity, detail);
  return f;
}
} // namespace cx::prism
