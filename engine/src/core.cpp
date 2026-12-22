#include "cx/core.hpp"
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <sstream>
#include <utility>
#include <numbers>
namespace cx {
Rules Rules::load(const std::string &path) {
  std::ifstream input(path);
  if (!input)
    throw std::runtime_error("missing rules");
  Rules r;
  for (std::string line; std::getline(input, line);) {
    line = line.substr(0, line.find('#'));
    if (line.empty() || line.front() == '#')
      continue;
    auto at = line.find('=');
    if (at == line.npos)
      throw std::runtime_error("invalid row");
    std::istringstream keys(line.substr(0, at)), vals(line.substr(at + 1));
    for (std::string k; keys >> k;) {
      double v;
      if (!(vals >> v) || !std::isfinite(v) || (v < 0 && !k.starts_with("coef_") && k!="leap_a" && k!="throw_a") ||
          !r.values.emplace(k, v).second)
        throw std::runtime_error("invalid rule " + k);
    }
    std::string extra;
    if (vals >> extra)
      throw std::runtime_error("unexpected rule value");
  }
  return r;
}
Match load_match(const std::string &p) {
  return Match(
      Rules::load(p),
      Rules::load((std::filesystem::path(p).parent_path() / "physical-v2.txt")
                      .string()));
}
Match::Match(Rules r, Rules params)
    : standards(std::move(params)), rules(std::move(r)),
      field{rules["length"],          rules["width"],
            rules["goal_radius"],     rules["goal_depth"],
            rules["zone_radius"]},
      ball{{},
           {},
           {rules["mass"], rules["diameter"], standards["air_density"] * std::numbers::pi * rules["diameter"] * rules["diameter"] / (8 * rules["mass"]),
            1 / (1 + standards["inertia_ratio"]), standards["restitution"], standards["roll"],standards["cd_low"],standards["cd_high"],standards["cd_begin"],standards["cd_end"]},
           {}} {
  const double radius = ball.material.diameter / 2;
  standards.values["two_window"] = standards.values["swat_window"] = radius + standards["two_clearance"];
  standards.values["one_window"] = radius + standards["one_clearance"];
}
double Material::resistance(double speed) const {
 const double w=std::clamp((speed-begin)/(end-begin),0.,1.);
 return drag*(cd_low+w*(cd_high-cd_low));
}
void Match::index_roster() {
  for (auto &a : roster) {
    a.perceived.others.clear();
    for (const auto &b : roster)
      if (&a != &b) {
        if (b.id.empty() || a.id == b.id)
          throw std::invalid_argument("invalid athlete identity");
        a.perceived.others.try_emplace(b.id);
      }
  }
}
// CX1 framing preserves CPython's exact JSON number lexemes and object order.
std::string Snapshot::write() const {
  std::string out = "CX1\n";
  for (auto *s : {&reference, &extension}) {
    if (s->empty() || s->front() != '{' || s->back() != '}')
      throw std::invalid_argument("invalid projection");
    auto n = static_cast<uint64_t>(s->size());
    for (int k = 0; k < 8; k++)
      out.push_back(char(n >> (8 * k)));
    out += *s;
  }
  return out;
}
Snapshot Snapshot::read(std::string_view bytes) {
  if (!bytes.starts_with("CX1\n"))
    throw std::invalid_argument("snapshot version");
  bytes.remove_prefix(4);
  Snapshot s;
  for (auto *dest : {&s.reference, &s.extension}) {
    if (bytes.size() < 8)
      throw std::invalid_argument("snapshot length");
    uint64_t n = 0;
    for (int k = 0; k < 8; k++)
      n |= uint64_t(static_cast<unsigned char>(bytes[k])) << (k * 8);
    bytes.remove_prefix(8);
    if (n > bytes.size() || n < 2 || bytes[0] != '{' || bytes[n - 1] != '}')
      throw std::invalid_argument("snapshot payload");
    *dest = bytes.substr(0, n);
    bytes.remove_prefix(n);
  }
  if (!bytes.empty())
    throw std::invalid_argument("trailing data");
  return s;
}
int zone(const Field &f, double x, double y) {
  if (x >= 0 && x <= f.length && y >= 0 && y <= f.width) {
    if (std::hypot(x, y - f.width / 2) < f.zone_radius)
      return 0;
    if (std::hypot(x - f.length, y - f.width / 2) < f.zone_radius)
      return 1;
  }
  return -1;
}
bool goal(const Field &f, double y, double z, double radius) {
  constexpr double eps =
      1e-7; // Same numerical boundary tolerance as geometry.legal_goal.
  return z >= radius - eps &&
         std::hypot(y - f.width / 2, z) + radius <= f.goal_radius + eps;
}
// Isolated proof only. Midpoint integration to the first surface crossing.
Vec landing(const Throw &t, const Material &m, double dt, double gravity) {
  Vec x = t.release;
  double planar = t.speed * std::cos(t.elevation);
  Vec v{planar * std::cos(t.azimuth), planar * std::sin(t.azimuth),
        t.speed * std::sin(t.elevation)};
  auto acceleration = [&](Vec w) {
    double speed=std::hypot(w[0],w[1],w[2]); double k= -m.resistance(speed)*speed;
    return Vec{k * w[0], k * w[1], k * w[2] - gravity};
  };
  if (!(dt > 0 && x[2] > m.diameter / 2))
    throw std::domain_error("initial state");
  for (int step = 0; step < 10000000; step++) {
    auto a = acceleration(v);
    Vec mid;
    for (int i = 0; i < 3; i++)
      mid[i] = v[i] + dt * a[i] / 2;
    auto am = acceleration(mid);
    bool hit = x[2] + dt * mid[2] <= m.diameter / 2;
    double h = hit ? (m.diameter / 2 - x[2]) / mid[2] : dt;
    for (int i = 0; i < 3; i++) {
      x[i] += mid[i] * h;
      v[i] += dt * am[i];
    }
    if (hit)
      return x;
  }
  throw std::runtime_error("flight proof did not converge");
}
} // namespace cx
