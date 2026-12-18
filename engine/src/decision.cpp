#include "menu.hpp"
#include <fstream>
#include <numeric>
namespace cx::decision {
Vec horizontal(Vec x) {
  x[2] = 0;
  return x;
}
Vec axis(Vec v) {
  v = horizontal(v);
  return norm(v) ? unit(v) : Vec{};
}
double distance(Vec a, Vec b) { return norm(horizontal(sub(a, b))); }
double bearing(Vec d) {
  // Half angle reduction, then the alternating atan series. Avoid differing
  // libm rounding.
  double x = std::abs(d[0]), y = std::abs(d[1]);
  if (x + y == 0)
    return 0;
  double z = y / (std::sqrt(x * x + y * y) + x);
  z /= 1 + std::sqrt(1 + z * z);
  double sum = z, t = z;
  for (int n = 3; n < std::numeric_limits<double>::digits; n += 2) {
    t *= -z * z;
    double next = sum + t / n;
    if (next == sum)
      break;
    sum = next;
  }
  sum *= 2 * 2;
  if (d[0] < 0)
    sum = std::numbers::pi - sum;
  return d[1] < 0 ? -sum : sum;
}
double probability(double x, double sd) {
  if (sd <= 0)
    return x >= 0;
  x /= sd;
  if (std::abs(x) > std::numeric_limits<double>::digits)
    return x > 0;
  double a = std::abs(x);
  double density =
      exponential(-square(a) / 2) / std::sqrt(2 * std::numbers::pi);
  if (a > 3) {
    double d = a;
    for (int i = std::numeric_limits<double>::digits; i > 0; --i)
      d = a + i / d;
    return x < 0 ? density / d : 1 - density / d;
  }
  double sum = x, t = x;
  for (int n = 3; n < 2 * std::numeric_limits<double>::digits; n += 2) {
    t *= square(x) / n;
    if (sum + t == sum)
      break;
    sum += t;
  }
  return fraction(1. / 2 + density * sum);
}
void Score::add(Result y, double w, double after, double now) {
  mass[size_t(y)] += w;
  value += w * (after + now);
}
League::League(const Match &m, const std::string &file)
    : p(m.standards), r(m.rules), flight(m), law(m), pitch(m.field) {
  nx = size_t(pitch.length / p["ep_bin"]);
  int order = int(p["disk_nodes"]);
  if (order <= 0)
    throw std::invalid_argument("disk quadrature");
  for (int i = 0; i < order; i++)
    disk_angles.push_back(
        square(sine(std::numbers::pi * (i + 1. / 2) / (2 * order))));
  std::ifstream input(file);
  Id schema, digest;
  input >> schema >> digest;
  if (schema != "cx-ep/1" ||
      digest !=
          "8d8acae60eab1946eec538d1a287f1ad7276a11062b225787b59a2a7079e0ee9")
    throw std::runtime_error("EPV seed");
  cells.resize((size_t(Phase::Toss) + 1) * size_t(r["tackles"]) * 2 * 3 * nx);
  std::vector<bool> seen(cells.size());
  size_t phase, count, time, side, i;
  Cell cell;
  while (input >> phase >> count >> time >> side >> i >> cell.gross >>
         cell.net) {
    auto j =
        (((phase * size_t(r["tackles"]) + count) * 2 + time) * 3 + side) * nx +
        i;
    if (seen.at(j))
      throw std::runtime_error("duplicate EPV");
    seen[j] = true;
    cells[j] = cell;
    best = std::max(best, cell.net);
    baseline += cell.gross;
  }
  if (std::find(seen.begin(), seen.end(), false) != seen.end())
    throw std::runtime_error("missing EPV");
  baseline /= cells.size();
}
double League::at(Vec x, int sign, int count, double clock, Phase phase,
                  Side who, double recovery) const {
  if (who == Side::Loose)
    return recovery * at(x, sign, count, clock) +
           (1 - recovery) * at(x, sign, 0, clock, Phase::Live, Side::Other);
  bool lost = who == Side::Other || count >= int(r["tackles"]) || clock <= 0;
  if (lost) {
    sign = -sign;
    if (who == Side::Own)
      phase = Phase::Scrim;
    count = 0;
    clock = r["drive_s"];
  }
  double dir = sign > 0 ? x[0] : pitch.length - x[0];
  if (phase == Phase::Scrim)
    dir = std::clamp(dir, r["line_min"], pitch.length - r["line_min"]);
  if (phase == Phase::Snap40)
    dir = r["snap40_spot"];
  double u = std::clamp(dir / p["ep_bin"] - 1. / 2, 0., double(nx - 1));
  auto i = size_t(u);
  double y = std::abs(x[1] - pitch.width / 2);
  size_t b = y > p["ep_mid"];
  double lo = b ? p["ep_mid"] : p["ep_short"],
         hi = b ? p["ep_wide"] : p["ep_mid"];
  auto width = [&](size_t t) {
    auto row = [&](size_t lane) {
      auto j = (((size_t(phase) * size_t(r["tackles"]) + count) * 2 + t) * 3 +
                lane) *
               nx;
      auto point = [&](size_t n) {
        auto c = cells.at(j + n);
        return lost ? -c.gross : c.net;
      };
      return point(i) + (u - i) * (point(std::min(i + 1, nx - 1)) - point(i));
    };
    return row(b) + fraction((y - lo) / (hi - lo)) * (row(b + 1) - row(b));
  };
  return width(0) +
         fraction((clock - p["ep_early"]) / (p["ep_late"] - p["ep_early"])) *
             (width(1) - width(0));
}
double League::response(const Id &name, double ratio, double sd) const {
  double z = (p["d_" + name] - ratio) /
             std::sqrt(square(p["d_" + name + "_width"]) + square(sd));
  return z < -std::numeric_limits<double>::digits ? 1
                                                  : 1 / (1 + exponential(z));
}
Racer racer(const prism::Motion &m, const prism::Knowledge &k) {
  auto mean = [&](Ability a) { return std::max(0., k.traits[size_t(a)].mean); };
  return {m.position,
          m.velocity,
          mean(Ability::Speed),
          mean(Ability::Start),
          mean(Ability::Brake),
          mean(Ability::Side),
          k.traits[size_t(Ability::Speed)].sd};
}
double travel(const Racer &r, Vec d, double t, double effort) {
  if (t <= 0 || !r.top)
    return 0;
  auto u = axis(d);
  double start = dot(horizontal(r.velocity), u);
  auto across = norm(sub(horizontal(r.velocity), scale(u, start)));
  double turn = r.side ? across / r.side : 0;
  t = std::max(0., t - turn);
  double x = 0;
  if (start < 0) {
    double h = r.brake ? std::min(t, -start / r.brake) : t;
    x = h * (start + r.brake * h / 2);
    t -= h;
    start = 0;
  }
  double k = r.drive * effort / r.top;
  if (k && k * t > std::numeric_limits<double>::max_exponent)
    return x + r.top * t - (r.top - start) / k;
  return x + (k ? r.top * t - (r.top - start) * (1 - exponential(-k * t)) / k
                : start * t);
}
double arrival(const Racer &r, Vec point) {
  auto d = horizontal(sub(point, r.pos));
  auto length = norm(d);
  if (!length)
    return 0;
  if (!(r.top > 0 && r.drive > 0))
    return std::numeric_limits<double>::infinity();
  double lo = 0, hi = length / r.top + r.top / r.drive + 1;
  while (travel(r, d, hi) < length)
    hi *= 2;
  for (size_t i = 0; i < std::numeric_limits<double>::digits / 3; i++) {
    auto t = (lo + hi) / 2;
    (travel(r, d, t) < length ? lo : hi) = t;
  }
  return hi;
}
namespace {
auto hypotheses(const AthleteView &v, const League &l, const Id &id, Vec anchor,
                double t, std::map<double, Vec> &cache) {
  auto &m = v.memory.tracks.at(id);
  auto r = racer(m, v.others.at(id));
  auto x = m.position;
  auto ball = v.memory.ball ? v.memory.ball->position : x;
  auto future =
      v.memory.ball ? add(ball, scale(v.memory.ball->velocity, t)) : x;
  if (v.memory.ball &&
      v.memory.ball->position[2] > l.flight.material.diameter / 2) {
    auto [entry, inserted] = cache.try_emplace(t);
    if (inserted)
      entry->second = prism::predict_ball(*v.memory.ball, t, l.flight).p;
    future = entry->second;
  }
  Vec mark = x;
  double best = std::numeric_limits<double>::infinity();
  for (auto &[key, other] : v.memory.tracks)
    if (other.team != m.team && distance(x, other.position) < best) {
      best = distance(x, other.position);
      mark = other.position;
    }
  if (m.team != v.team && distance(x, v.self.body.position) < best)
    mark = v.self.body.position;
  auto toward = [&](Vec dst) {
    auto u = axis(sub(dst, x));
    return add(x, scale(u, std::min(distance(x, dst), travel(r, u, t))));
  };
  return std::array<Vec, size_t(Tactic::Count)>{add(x, scale(m.velocity, t)),
                                                toward(ball), toward(mark),
                                                toward(anchor), toward(future)};
}
} // namespace
void Predictor::observe(const AthleteView &v, const League &l) {
  ball_cache.clear();
  for (auto &[id, m] : v.memory.tracks) {
    auto &b = beliefs[id];
    if (m.captured <= b.last)
      continue;
    if (b.last < 0) {
      b.anchor = m.position;
      b.weights.fill(1. / b.weights.size());
    } else {
      double sigma =
          m.variance[0] + m.variance[1] +
          square(prism::growth(skill(v.self.ratings, Rating::Anticipation),
                               secs(m.captured - b.last), l.p));
      double rate = skill(v.self.ratings, Rating::Instinct);
      double sum = 0;
      for (size_t i = 0; i < b.weights.size(); ++i) {
        auto error = square(distance(m.position, b.expected[i]));
        auto fit = sigma ? 1 / (1 + error / sigma) : double(!error);
        b.weights[i] *= 1 + rate * fit;
        sum += b.weights[i];
      }
      for (auto &w : b.weights)
        w /= sum;
    }
    b.last = m.captured;
    b.expected =
        hypotheses(v, l, id, b.anchor, secs(timing(v.self.ratings, l.p).sense),
                   ball_cache);
  }
}
Projection Predictor::forecast(const AthleteView &v, const League &l,
                               const Id &id, double t) const {
  auto &m = v.memory.tracks.at(id);
  auto &k = v.others.at(id);
  bool ally = k.team == v.team;
  auto job = v.own.play.jobs.find(id);
  auto now = v.clocks.now;
  Tick end = now + std::llround(t * second);
  bool route = ally && job != v.own.play.jobs.end() &&
               job->second.route.upper_bound(now) != job->second.route.end();
  bool meet = ally && called(v, id, Meaning::Handoff, l);
  bool signal = ally && (meet || called(v, id, Meaning::Request, l) ||
                         called(v, id, Meaning::Pass, l));
  double growth =
      prism::growth(skill(v.self.ratings, Rating::Anticipation), t, l.p);
  double variance = (m.variance[0] + m.variance[1]) / 2 + square(growth) +
                    square(k.traits[size_t(Ability::Speed)].sd * t);
  if (route || signal) {
    auto q = prism::forecast(m, std::max(m.updated, end), k,
                             skill(v.self.ratings, Rating::Anticipation), l.p,
                             route ? &job->second : nullptr);
    if (meet && !route) {
      auto delta = sub(v.self.body.position, m.position);
      q.position = add(
          m.position, scale(axis(delta),
                            std::min(distance(m.position, v.self.body.position),
                                     travel(racer(m, k), delta, t))));
    }
    return {q.position, q.velocity, std::sqrt(variance), true};
  }
  auto it = beliefs.find(id);
  Belief empty;
  empty.weights.fill(1. / empty.weights.size());
  empty.anchor = m.position;
  auto &b = it == beliefs.end() ? empty : it->second;
  auto estimates = hypotheses(v, l, id, b.anchor, t, ball_cache);
  Vec mean{};
  for (size_t i = 0; i < b.weights.size(); i++)
    mean = add(mean, scale(estimates[i], b.weights[i]));
  for (size_t i = 0; i < b.weights.size(); i++)
    variance += b.weights[i] * square(distance(mean, estimates[i]));
  return {mean, t ? scale(sub(mean, m.position), 1 / t) : m.velocity,
          std::sqrt(variance), false};
}
double Noise::draw(const League &l, const Id &id, Tick now, Tick cadence,
                   double r, Random &random) {
  auto &e = history[id];
  if (e.at != now) {
    double rho = e.at < 0 ? 0
                          : exponential(-double(now - e.at) /
                                        (l.p["persistence_ticks"] * cadence));
    e.z = rho * e.z + std::sqrt(std::max(0., 1 - rho * rho)) * normal(random);
    e.at = now;
  }
  return e.z * l.p["quality_ep"] * (1 - r);
}
void Clock::wake(Tick t, Timing limits) {
  next = std::min(next, t + limits.reaction);
}
bool Clock::due(const AthleteView &v, const Facts &f, Timing t) {
  auto now = v.clocks.now;
  auto &b = v.memory.ball;
  bool seen = b && (last_ball < 0 || b->captured > last_ball + t.sense);
  bool event = seen || control != f.control || (f.engaged && !contact) ||
               phase != v.clocks.phase || signals != v.board.heard.size() ||
               whistles != v.public_state.rule_events.size();
  for (auto &[id, m] : v.memory.tracks) {
    auto cue = v.memory.cues.find(id);
    auto c = cue == v.memory.cues.end() ? prism::Cue::None : cue->second;
    auto &prev = delivered[id];
    if (m.captured > prev.first) {
      if (c == prism::Cue::Secure && prev.second != c)
        event = true;
      prev = {m.captured, c};
    }
  }
  if (event)
    wake(now, t);
  if (b)
    last_ball = b->captured;
  phase = v.clocks.phase;
  contact = f.engaged;
  control = f.control;
  signals = v.board.heard.size();
  whistles = v.public_state.rule_events.size();
  if (next > now)
    return false;
  next = now + t.cadence;
  return true;
}
Judge::End Judge::end(const Field &f, Vec prev, Vec b, int sign, bool tackled,
                      bool changed, bool expired, bool grounded_ball) {
  double x = sign == 1 ? f.length : 0;
  if ((b[0] - x) * sign >= 0 && (prev[0] - x) * sign < 0) {
    auto c = add(prev, scale(sub(b, prev), (x - prev[0]) / (b[0] - prev[0])));
    if (f.goal_point(0, c[1] - f.width / 2, c[2]))
      return Goal;
  }
  if (b[0] < 0 || b[0] > f.length ||
      (grounded_ball && (b[1] < 0 || b[1] > f.width)))
    return Boundary;
  if (changed)
    return Turnover;
  if (tackled)
    return Tackle;
  return expired ? ClockExpired : Live;
}
} // namespace cx::decision
