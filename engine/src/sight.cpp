#include "air_math.hpp"
#include "cx/perception.hpp"
namespace cx::prism {
using namespace air;
namespace {
double sq(double x) { return x * x; }
// Same torso frame as airborne handling, including a prone or diving body.
Vec world(const Body &b, Vec local, Vec f) {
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
void Camera::orient(const Body &b) {
  eye = world(b, {0, 0, b.eye_height},
              b.diving || b.prone ? b.dive_axis : direction(b.torso.angle, 0));
  axis = direction(b.gaze.angle, 0);
}
Camera::Camera(const Athlete &a, const Rules &p) {
  orient(a.body);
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
    auto next = r + term / n;
    if (next == r)
      break;
    r = next;
  }
  return 2 * (2 * r);
}
Scene::Scene(const Match &m, bool geometry) {
  for (const auto &a : m.roster)
    if (!players.emplace(a.id, &a).second)
      throw std::invalid_argument("duplicate player");
  for (auto &[id, a] : players) {
    roster.push_back(a);
    source.push_back(a - m.roster.data());
    keys.push_back(&id);
  }
  volumes.resize(roster.size());
  previous.resize(roster.size());
  if (geometry)
    refresh();
}
void Scene::bind(const Match &m) {
  if (m.roster.size() != players.size())
    throw std::invalid_argument("roster size");
  // Roster storage may move or be permuted between calls. Verify offsets
  // against immutable keys without dereferencing last tick's player pointers.
  bool current = true;
  for (size_t i = 0; i < source.size(); ++i) {
    auto &a = m.roster[source[i]];
    if (&a != roster[i] || a.id != *keys[i]) {
      current = false;
      break;
    }
  }
  if (current)
    return;
  for (auto &a : m.roster)
    players.at(a.id) = &a;
  size_t i = 0;
  for (auto &[id, a] : players) {
    roster[i] = a;
    source[i++] = a - m.roster.data();
  }
}
size_t Scene::index(const Id &id) const {
  if (id.empty())
    return roster.size();
  auto it = std::lower_bound(roster.begin(), roster.end(), id,
                             [](auto a, const Id &id) { return a->id < id; });
  if (it == roster.end() || (*it)->id != id)
    throw std::out_of_range(id);
  return it - roster.begin();
}
bool Scene::Geometry::same(const Body &b) const {
  if (position != b.position || heading != b.torso.angle ||
      centre != b.com_height || tilt != b.dive_tilt ||
      inclined != (b.diving || b.prone) || dive_axis != b.dive_axis)
    return false;
  for (size_t i = 0; i < parts.size(); ++i) {
    auto &x = parts[i], &y = b.parts[i];
    if (x.from != y.from || x.to != y.to || x.radius != y.radius)
      return false;
  }
  return true;
}
void Scene::refresh() {
  bool initial = !revision;
  for (size_t i = 0; i < roster.size(); ++i) {
    auto &a = *roster[i];
    auto &b = a.body;
    if (!initial && previous[i].same(b))
      continue;
    previous[i] = {b.position,    b.dive_axis,  b.dive_tilt,
                   b.torso.angle, b.com_height, b.diving || b.prone,
                   b.parts};
    ++revision;
    auto f = b.diving || b.prone ? b.dive_axis : direction(b.torso.angle, 0);
    auto &volume = volumes[i];
    volume.radius = 0;
    auto &parts = volume.parts;
    parts = a.body.parts;
    volume.centre = world(a.body, {0, 0, a.body.com_height}, f);
    auto point = [&](Vec v) { return world(a.body, v, f); };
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
  return clear(from, to, index(observer), index(target));
}
bool Scene::clear(Vec from, Vec to, size_t observer, size_t target) const {
  auto ray = sub(to, from);
  double length2 = dot(ray, ray);
  if (length2 == 0)
    return true;
  for (size_t id = 0; id < volumes.size(); ++id) {
    auto &body = volumes[id];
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
  return visible(c, index(observer), index(target));
}
unsigned Scene::visible(const Camera &c, size_t observer, size_t target) const {
  auto &parts = volumes[target].parts;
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
Noise::Noise(const Rules &p, double blur)
    : range(p["range_min"] + p["range_loss"] * blur),
      bearing(p["bearing_min"] + p["bearing_loss"] * blur),
      motion(p["lambda_v"] * (p["motion_min"] + p["motion_loss"] * blur)),
      fraction(p["motion_fraction"]), radar(p["radar_noise"]),
      edge(p["edge_loss"]), ball_divisor(p["ball_divisor"]),
      build{p["height_error"], p["reach_error"], p["mass_error"]} {}
static Motion sample(const Camera &c, Vec point, Vec v, double factor,
                     const Noise &p, Random &r, bool radar) {
  auto d = sub(point, c.eye);
  double range = norm(d);
  double dr = range * p.range * factor;
  double da = deg * p.bearing * factor;
  double dv = (p.motion + norm(v) * p.fraction) * factor;
  auto forward = range ? scale(d, 1 / range) : c.axis;
  auto side = Vec{-forward[1], forward[0], 0};
  side = norm(side) > 0 ? unit(side) : Vec{0, 1, 0};
  auto up = Vec{-side[1] * forward[2], side[0] * forward[2],
                side[1] * forward[0] - side[0] * forward[1]};
  // Independent bearing errors in the two local angular axes.
  auto errors = normals<2 * 3>(r);
  double azimuth = da * errors[0];
  double elevation = da * errors[1];
  // direction(azimuth,0) and direction(0,elevation) share the
  // same deterministic quarter-turn factors. Keep their rounded values.
  static const double quarter = sine(std::numbers::pi / 2);
  Vec local{quarter * sine(std::numbers::pi / 2 + azimuth),
            quarter * sine(azimuth), 0};
  Vec tilt{sine(std::numbers::pi / 2 + elevation) * quarter, 0,
           sine(elevation)};
  auto axis =
      add(scale(add(scale(forward, local[0]), scale(side, local[1])), tilt[0]),
          scale(up, tilt[2]));
  Motion m;
  m.position = add(c.eye, scale(axis, range + dr * errors[2]));
  for (size_t i = 0; i < 3; ++i)
    m.velocity[i] = v[i] + dv * errors[i + 3];
  // The observer must not be able to invert the noise widths to recover
  // true range, gaze offset or speed. Infer covariance from this reading.
  double perceived = norm(sub(m.position, c.eye));
  double gain =
      radar ? p.radar
            : 1 + p.edge * sq(std::min(1., c.angle(m.position) / c.half));
  double radial = perceived * p.range * gain;
  double tangent = perceived * deg * p.bearing * gain;
  m.velocity_variance.fill(
      sq((p.motion + norm(m.velocity) * p.fraction) * gain));
  for (size_t i = 0; i < 3; ++i)
    m.variance[i] =
        sq(radial * axis[i]) + sq(tangent) * std::max(0., 1 - sq(axis[i]));
  return m;
}
Motion sample(const Camera &c, Vec point, Vec v, double factor, const Rules &p,
              Random &r, bool radar) {
  return sample(c, point, v, factor, Noise(p, c.blur), r, radar);
}
// Cache only deterministic optical geometry. One changed blocker invalidates
// every observer. The moving ball never invalidates athlete-to-athlete rays.
void Rays::project(const Scene &s, size_t i, const Camera &c, Vec pos,
                   const Noise &n) {
  bool dirty = revision != s.revision || eye != c.eye || axis != c.axis;
  auto factor = [&](Vec x) { return 1 + n.edge * sq(c.angle(x) / c.half); };
  if (dirty) {
    revision = s.revision;
    eye = c.eye;
    axis = c.axis;
    targets.resize(s.roster.size());
    for (size_t j = 0; j < targets.size(); ++j) {
      if (j == i)
        continue;
      auto mask = s.visible(c, i, j);
      auto x = s.roster[j]->body.position;
      targets[j] = {mask, mask ? factor(x) : n.radar};
    }
  }
  if (dirty || ball != pos) {
    ball = pos;
    detail = c.angle(pos) <= c.half && s.clear(c.eye, pos, i, s.roster.size());
    gain = detail ? factor(pos) : n.radar;
  }
}
Frame capture(const Match &m, const Scene &scene, const Athlete &a, Tick now,
              const std::map<Id, Cue> &cues, Random &r) {
  Camera c(a, m.standards);
  Noise n(m.standards, c.blur);
  Rays rays;
  Frame f;
  auto i = scene.index(a.id);
  rays.project(scene, i, c, m.ball.position, n);
  expose(f, m, scene, i, now, cues, r, c, n, rays);
  return f;
}
void expose(Frame &f, const Match &m, const Scene &scene, size_t i, Tick now,
            const std::map<Id, Cue> &cues, Random &r, const Camera &c,
            const Noise &p, const Rays &rays) {
  auto &a = *scene.roster[i];
  f.seen.clear();
  f.anonymous.clear();
  f.ball.reset();
  f.at = now;
  auto read = [&](Vec pos, Vec v, bool detail, double factor) {
    auto track = sample(c, pos, v, factor, p, r, !detail);
    track.captured = track.updated = now;
    return track;
  };
  for (size_t j = 0; j < scene.roster.size(); ++j) {
    auto b = scene.roster[j];
    auto &id = b->id;
    if (i == j)
      continue;
    auto &body = b->body;
    auto pos = body.position;
    auto parts = rays.targets[j].mask;
    if (!parts && norm(sub(pos, a.body.position)) > c.radar)
      continue;
    Reading obs;
    obs.track = read(pos, body.velocity, parts != 0, rays.targets[j].gain);
    obs.track.parts = parts;
    obs.track.team = b->team;
    if (!parts) {
      f.anonymous.push_back(obs.track);
      continue;
    }
    if (parts == Full) {
      auto errors = normals<3>(r);
      size_t index = 0;
      auto noisy = [&](double x, double fraction) {
        return x * (1 + fraction * (1 + c.blur) * errors[index++]);
      };
      obs.build = Vec{noisy(body.height, p.build[0]),
                      noisy(body.standing_reach, p.build[1]),
                      noisy(body.mass, p.build[2])};
    }
    if ((parts & Upper) && cues.contains(id))
      obs.cue = cues.at(id);
    f.seen[id] = obs;
  }
  std::sort(
      f.anonymous.begin(), f.anonymous.end(),
      [](const Motion &l, const Motion &r) { return l.position < r.position; });
  auto pos = m.ball.position;
  f.ball_detail = rays.detail;
  if (rays.detail || norm(sub(pos, c.eye)) <= c.radar / p.ball_divisor)
    f.ball = read(pos, m.ball.velocity, rays.detail, rays.gain);
}
} // namespace cx::prism
