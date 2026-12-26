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
  eye = world(b, {b.eye_forward, 0, b.eye_height},
              b.diving || b.prone ? b.dive_axis : direction(b.torso.angle, 0));
  axis = direction(b.gaze.angle, 0);
}
Camera::Camera(const Athlete &a, const Rules &p) {
  orient(a.body);
  half = deg *
         (p["cone_base"] + p["cone_vision"] * skill(a.ratings, Rating::Vision));
  radar = (p["radar_base"] +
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
      centre != b.com_height || eyes != b.eye_height || tilt != b.dive_tilt ||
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
  bool initial = !revision || borrowed;
  borrowed = false;
  shared = nullptr;
  for (size_t i = 0; i < roster.size(); ++i) {
    auto &a = *roster[i];
    auto &b = a.body;
    if (!initial && previous[i].same(b))
      continue;
    previous[i] = {b.position,          b.dive_axis,  b.dive_tilt,
                   b.torso.angle,       b.com_height, b.eye_height,
                   b.diving || b.prone, b.parts};
    ++revision;
    volumes[i].transform(b);
  }
}
void Scene::borrow(const GeometryFrame &frame) {
  if (frame.poses.size() != roster.size() || frame.ids.size() != roster.size())
    throw std::invalid_argument("frame size");
  for (size_t i = 0; i < source.size(); ++i)
    if (frame.ids[source[i]] != *keys[i])
      throw std::invalid_argument("frame order");
  shared = &frame;
  borrowed = true;
  ++revision;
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
    auto &body = volume(id);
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
  auto &parts = volume(target).parts;
  auto &torso = parts[size_t(Part::Torso)];
  auto &head = parts[size_t(Part::Head)];
  auto in = [&](Vec point) {
    return c.angle(point) <= c.half && clear(c.eye, point, observer, target);
  };
  return (in(scale(add(head.from, head.to), 1. / 2)) ? Head : 0u) |
         (in(torso.to) ? Upper : 0u) | (in(torso.from) ? Lower : 0u);
}
namespace {
// In upright poses the three rays to an athlete have the same ground
// projection. One rectangle/line test rejects a blocker for all three.
// Ambiguous edges (including tangencies) go to the original 3D tests.
struct Column {
  double x, y, dx, dy, loX, hiX, loY, hiY, len, pad;
  Column(Vec a, Vec b)
      : x(a[0]), y(a[1]), dx(b[0] - x), dy(b[1] - y), loX(std::min(x, b[0])),
        hiX(std::max(x, b[0])), loY(std::min(y, b[1])), hiY(std::max(y, b[1])),
        len(std::sqrt(dx * dx + dy * dy)),
        pad(std::sqrt(std::numeric_limits<double>::epsilon()) *
            (1 + std::abs(x) + std::abs(y) + len)) {}
  bool possible(const Bounds &b) const {
    if (b.lo[0] > hiX + pad || b.lo[1] > hiY + pad || b.hi[0] < loX - pad ||
        b.hi[1] < loY - pad)
      return false;
    double a = (dx >= 0 ? b.lo[1] : b.hi[1]) - y,
           c = (dy >= 0 ? b.hi[0] : b.lo[0]) - x;
    double d = (dx >= 0 ? b.hi[1] : b.lo[1]) - y,
           e = (dy >= 0 ? b.lo[0] : b.hi[0]) - x;
    return dx * a - dy * c <= len * pad && dx * d - dy * e >= -len * pad;
  }
  bool possible(const Segment &s) const {
    double a = dx * (s.from[1] - y) - dy * (s.from[0] - x);
    double b = dx * (s.to[1] - y) - dy * (s.to[0] - x);
    double bound = len * (s.radius + pad);
    return std::min(a, b) <= bound && std::max(a, b) >= -bound;
  }
};
unsigned column_mask(const Scene &s, size_t observer, size_t j, const Camera &c,
                     Vec head, Vec upper, Vec lower) {
  Column ray(c.eye, head);
  unsigned mask = Full;
  auto occlude = [&](Vec to, const Segment &part, unsigned flag) {
    if (!(mask & flag))
      return;
    if (std::max(part.from[2], part.to[2]) + part.radius + ray.pad <
            std::min(c.eye[2], to[2]) ||
        std::min(part.from[2], part.to[2]) - part.radius - ray.pad >
            std::max(c.eye[2], to[2]))
      return;
    if (hit(c.eye, to, part))
      mask &= ~flag;
  };
  for (size_t k = 0; k < s.roster.size(); k++) {
    if (k == observer || k == j)
      continue;
    auto &v = s.volume(k);
    if (!ray.possible(v.bounds))
      continue;
    for (auto &part : v.parts) {
      if (!ray.possible(part))
        continue;
      occlude(head, part, Head);
      occlude(upper, part, Upper);
      occlude(lower, part, Lower);
      if (!mask)
        return 0;
    }
  }
  return mask;
}
// Four independent sine polynomials side by side. Same range reduction,
// operation order and rounding as motion.cpp, no change to the draws.
auto bearings(double a, double b) {
  constexpr auto pi = std::numbers::pi;
  std::array<double, 2 * 2> v{pi / 2 + a, a, pi / 2 + b, b};
  for (auto &x : v) {
    x -= 2 * pi * std::floor((x + pi) / (2 * pi));
    if (x > pi / 2)
      x = pi - x;
    if (x < -pi / 2)
      x = -pi - x;
  }
  auto term = v, sum = v;
  for (int n = 2; n <= sine_terms; n += 2)
    for (size_t k = 0; k < v.size(); k++) {
      term[k] *= -v[k] * v[k] / (n * (n + 1));
      sum[k] += term[k];
    }
  return sum;
}
} // namespace
double velocity_sd(const Rules &p, double blur, double speed) {
  return (p["motion_min"] + p["motion_loss"] * blur) +
         speed * p["motion_fraction"];
}
Noise::Noise(const Rules &p, double blur)
    : range(p["range_min"] + p["range_loss"] * blur),
      bearing(p["bearing_min"] + p["bearing_loss"] * blur),
      motion((p["motion_min"] + p["motion_loss"] * blur)),
      fraction(p["motion_fraction"]), radar(p["radar_noise"]),
      edge(p["edge_loss"]), ball_divisor(p["ball_divisor"]),
      fix_angle(deg * p["fix_deg"]), fix_gain(p["k_fix"]),
      build{p["height_error"], p["reach_error"], p["mass_error"]} {}
static Motion sample(const Camera &c, Vec point, Vec v, double factor,
                     const Noise &p, Random &r, bool radar, const double *torso=nullptr) {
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
  auto angles = bearings(azimuth, elevation);
  Vec local{quarter * angles[0], quarter * angles[1], 0};
  Vec tilt{angles[2] * quarter, 0, angles[3]};
  auto axis =
      add(scale(add(scale(forward, local[0]), scale(side, local[1])), tilt[0]),
          scale(up, tilt[2]));
  Motion m;
  // Same visual bearing innovation. A radar return or hidden chest
  // never gets the field, even for a previously sighted athlete.
  if (torso) m.shoulder = *torso + azimuth;
  m.position = add(c.eye, scale(axis, range + dr * errors[2]));
  for (size_t i = 0; i < 3; ++i)
    m.velocity[i] = v[i] + dv * errors[i + 3];
  // The observer must not be able to invert the noise widths to recover
  // true range, gaze offset or speed. Infer covariance from this reading.
  if (exact_execution) {
    m.position = point;
    m.velocity = v;
  }
  double perceived = norm(sub(m.position, c.eye));
  double gain =
      radar ? p.radar
            : p.precision(c.angle(m.position)) *
                  (1 + p.edge * sq(std::min(1., c.angle(m.position) / c.half)));
  double radial = perceived * p.range * gain;
  if (torso) m.shoulder_sd=deg*p.bearing*gain;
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
  auto gain_at = [&](double angle) {
    return n.precision(angle) * (1 + n.edge * sq(angle / c.half));
  };
  auto factor = [&](Vec x) { return gain_at(c.angle(x)); };
  if (dirty) {
    revision = s.revision;
    eye = c.eye;
    axis = c.axis;
    targets.resize(s.roster.size());
    for (size_t j = 0; j < targets.size(); ++j) {
      if (j == i)
        continue;
      auto &parts = s.volume(j).parts;
      auto &h = parts[size_t(Part::Head)];
      auto &t = parts[size_t(Part::Torso)];
      auto head = scale(add(h.from, h.to), 1. / 2);
      auto x = s.roster[j]->body.position;
      auto same = [&](Vec v) { return v[0] == head[0] && v[1] == head[1]; };
      if (same(t.to) && same(t.from)) {
        auto angle = c.angle(head);
        unsigned mask =
            angle <= c.half ? column_mask(s, i, j, c, head, t.to, t.from) : 0;
        targets[j] = {mask,
                      mask ? (same(x) ? gain_at(angle) : factor(x)) : n.radar};
      } else {
        auto mask = s.visible(c, i, j);
        targets[j] = {mask, mask ? factor(x) : n.radar};
      }
    }
  }
  if (dirty || ball != pos) {
    ball = pos;
    double angle = c.angle(pos);
    detail = angle <= c.half && s.clear(c.eye, pos, i, s.roster.size());
    gain = detail ? gain_at(angle) : n.radar;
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
  Reading scratch;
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
    // The roster is already sorted and unique.
    auto &obs = parts ? f.seen.data.emplace_back().second : scratch;
    if (parts)
      f.seen.data.back().first = id;
    obs.track = sample(c,pos,body.velocity,rays.targets[j].gain,p,r,!parts,
                       parts & Upper ? &body.torso.angle : nullptr);
    obs.track.captured=obs.track.updated=now;
    obs.track.parts = parts;
    // Only an optically exposed trunk carries a visible posture cue.
    // Never transmit true tilt, joints, height or a hidden fall state.
    obs.track.low_profile = (parts & (Upper|Lower)) &&
                            (body.stoop>0 || body.dive_tilt>0 || body.diving || body.prone);
    obs.carrying.reset();
    if (parts & Upper)
      obs.carrying = body.pose != Pose::Empty;
    obs.track.team = b->team;
    if (!parts) {
      f.anonymous.push_back(obs.track);
      continue;
    }
    if (parts == Full) {
      auto errors = normals<3>(r);
      size_t index = 0;
      auto noisy = [&](double x, double fraction) {
        return x * (1 + fraction * (1 + c.blur) * p.precision(c.angle(pos)) *
                            errors[index++]);
      };
      obs.build = Vec{noisy(body.height, p.build[0]),
                      noisy(body.standing_reach, p.build[1]),
                      noisy(body.mass, p.build[2])};
    }
    if ((parts & Upper) && cues.contains(id))
      obs.cue = cues.at(id);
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
