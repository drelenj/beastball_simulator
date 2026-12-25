#include "menu.hpp"
#include <filesystem>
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
static double gaussian(double x, double sd) {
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

// Numerical tables over the representable normal tail. Cubic Hermite
// uses the analytic derivative at each knot. No gameplay threshold.
constexpr int resolution = table_stride;
constexpr int extent = std::numeric_limits<double>::digits;
Curves::Curves() {
  double unit = 1. / resolution;
  for (int i = 0; i <= resolution * extent; i++) {
    double x = i * unit, e = exponential(-x);
    auto put = [&](Row &row, double value, double slope) {
      auto b = row.data() + Curves::coefficients * i;
      b[0] = value;
      b[1] = slope;
      if (i) {
        auto a = b - coefficients;
        double d = value - a[0];
        a[2] = 3 * d - 2 * a[1] - slope;
        a[3] = a[1] + slope - 2 * d;
      }
    };
    put(cdf, gaussian(-x, 1),
        -exponential(-x * x / 2) * unit / std::sqrt(2 * std::numbers::pi));
    put(negexp, e, -e * unit);
  }
  // sample() returns zero at and above the last index.
  for (auto row : {cdf.data(), negexp.data()})
    std::fill_n(row + coefficients * extent * resolution, coefficients, 0.);
}
namespace {
const Curves fn;
inline double sample(const auto &row, double x) {
  if (!(x < extent))
    return 0;
  double y = x * resolution;
  int i = int(y);
  double t = y - i;
  auto a = row.data() + Curves::coefficients * i;
  return a[0] + t * (a[1] + t * (a[2] + t * a[3]));
}
} // namespace
const Curves &curves() { return fn; }
double decay(double x) {
  if (reference_math)
    return exponential(-x);
  return sample(fn.negexp, std::max(0., x));
}
double probability(double x, double sd) {
  if (reference_math)
    return gaussian(x, sd);
  if (sd <= 0)
    return x >= 0;
  double tail = sample(fn.cdf, std::abs(x / sd));
  return x >= 0 ? 1 - tail : tail;
}
void Score::add(Result y, double w, double after, double now) {
  mass[size_t(y)] += w;
  value += w * (after + now);
  if (y == Result::Drop)
    loose_ep += w * (after + now);
}
League::League(const Match &m, const std::string &file)
    : p(m.standards), r(m.rules), c(p, r), flight(m), table(m), law(m),
      pitch(m.field) {
  response_params = {{{p["d_strip"], p["d_strip_width"]},
                      {p["d_escape"], p["d_escape_width"]},
                      {p["d_fall"], p["d_fall_width"]}}};
  std::ifstream grid(std::filesystem::path(file).parent_path() /
                     "tackle-v1.txt");
  TackleNode row{};
  while (grid >> row.speed >> row.angle >> row.strength) {
    for (int i = 0; i < 3; i++) {
      if (i) {
        double u, h, f;
        grid >> u >> h >> f;
        if (u != row.speed || h != row.angle || f != row.strength)
          throw std::runtime_error("tackle axes");
      }
      int key;
      if (!(grid >> key >> row.chance[i]) || key != i)
        throw std::runtime_error("tackle data");
    }
    row.angle *= deg;
    tackles.push_back(row);
  }
  // Observed secure / reached, normalized to the first leg. Kept
  // with the league priors, separate from physical catch capacity.
  std::ifstream fit(std::filesystem::path(file).parent_path() / "reception-v1.txt");
  std::string version;
  double first, reached, hop, rebounded;
  if (!(fit>>version>>first>>reached>>hop>>rebounded) ||
      version!="reception/1" || !(first>0 && reached>=first && hop>=0 &&
                                 rebounded>0 && rebounded>=hop))
    throw std::runtime_error("invalid reception counts");
  bounce_share=hop*reached/(first*rebounded);
  if (tackles.empty())
    throw std::runtime_error("missing tackle calibration");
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
  if (schema != "cx-ep/2" || digest != "PROVISIONAL")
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
  // Optional at bootstrap. Training writes a new immutable table between
  // batches. No statistics from a match flow back into its athletes.
  auto source =
      std::filesystem::path(file).parent_path() / "expectations-v1.txt";
  if (std::filesystem::exists(source)) {
    std::ifstream stream(source);
    for (auto &x : expectations)
      if (!(stream >> x.save >> x.commit >> x.strip >> x.respond >>
            x.tackle_rate >> x.loss_rate))
        throw std::runtime_error("action prior");
    stream >> std::ws;
    const bool split = !stream.eof();
    for (auto &outlets : movement_prior)
      for (size_t i=0; i<outlets.size(); ++i)
        for (auto &rate : outlets[i]) {
          rate = expectations[i].respond;
          if (split && (!(stream >> rate) || !(rate>=0 && rate<=1)))
            throw std::runtime_error("receiver response prior");
        }
    if (split)
      for (auto &d : release_drift)
        if (!(stream >> d.position_sd >> d.velocity_sd >> d.covariance) ||
            d.position_sd < 0 || d.velocity_sd < 0 ||
            std::abs(d.covariance) > d.position_sd * d.velocity_sd)
          throw std::runtime_error("receiver drift prior");
    std::ifstream observations(source.parent_path() / "presentation-v2.txt");
    if (observations) {
      for (auto &cell : presentation.emplace()) {
        int offered, attempting;
        if (!(observations >> offered >> attempting >> cell.palm)
            || offered < attempting || attempting <= 0
            || !(cell.palm >= 0 && cell.palm <= 1))
          throw std::runtime_error("invalid presentation bank");
        cell.attempt = double(attempting) / offered;
      }
    }
    std::ifstream fit(source.parent_path() / "presentation-v4.txt");
    bool legacy_fit = !fit;
    if (legacy_fit)
      fit.open(source.parent_path() / "presentation-v3.txt");
    if (fit) {
      for (auto &row : presentation_model.emplace())
        for (size_t i = 0; i < (legacy_fit ? size_t(RouteKnown) : row.size()); ++i)
          if (!(fit >> row[i]) || !std::isfinite(row[i]))
            throw std::runtime_error("receiver model");
    } else {
      std::ifstream legacy(source.parent_path() / "windows-v1.txt");
      if (legacy)
        for (auto &row : windows.emplace()) {
          if (!(legacy >> row.attempt >> row.palm) || row.attempt < 0 ||
              row.attempt > 1 || row.palm < 0 || row.palm > 1)
            throw std::runtime_error("window observations");
        }
    }
    fitted = true;
  }

}
std::array<double, 3> League::given_grip(double speed, double angle,
                                         double strength) const {
  // Interpolate the three response surfaces on the sampled support.
  auto interp = [&](auto &&self, auto lo, auto hi,
                    int axis) -> std::array<double, 3> {
    if (hi - lo == 1)
      return lo->chance;
    auto value = [&](const auto &n) {
      return axis == 0 ? n.speed : axis == 1 ? n.angle : n.strength;
    };
    double x = axis == 0 ? speed : axis == 1 ? std::abs(angle) : strength;
    auto i = std::lower_bound(lo, hi, x,
                              [&](auto &n, double y) { return value(n) < y; });
    auto band = [&](auto it) {
      auto v = value(*it);
      auto left = std::lower_bound(
          lo, hi, v, [&](auto &n, double y) { return value(n) < y; });
      auto right = std::upper_bound(
          lo, hi, v, [&](double y, auto &n) { return y < value(n); });
      return self(self, left, right, axis + 1);
    };
    if (i == hi)
      return band(i - 1);
    if (i == lo || value(*i) == x)
      return band(i);
    auto a = band(i - 1), b = band(i);
    auto t = (x - value(*(i - 1))) / (value(*i) - value(*(i - 1)));
    return add(a, scale(sub(b, a), t));
  };
  return interp(interp, tackles.begin(), tackles.end(), 0);
}
std::pair<double, double> ContactLaw::mix(ContactPrior prior,
                                          Tick horizon) const {
  double engaged = prior.acquisition <= horizon ? prior.acquired : 0;
  double lost = engaged * prior.rip * strip;
  double driven =
      engaged * (1 - prior.rip) * dot(prior.actions, tackle) * (1 - escape);
  return {lost, 1 - (1 - tip) * (1 - driven)};
}
double League::at(Vec x, int sign, int count, double clock, Phase phase,
                  Side who, double recovery) const {
  if (who == Side::Loose || who == Side::Rebound) {
    // Mix possession values at this spot, without legacy loose-ball bins.
    return recovery * at(x, sign, count, clock) +
           (1 - recovery) * at(x, sign, 0, clock, Phase::Live, Side::Other);
  }
  bool lost = who == Side::Other || count >= int(c.tackles) || clock <= 0;
  if (lost) {
    sign = -sign;
    if (who == Side::Own)
      phase = Phase::Scrim;
    count = 0;
    clock = c.drive_s;
  }
  double dir = sign > 0 ? x[0] : pitch.length - x[0];
  if (phase == Phase::Scrim)
    dir = std::clamp(dir, c.line_min, pitch.length - c.line_min);
  if (phase == Phase::Snap40)
    dir = c.snap40_spot;
  double u = std::clamp(dir / c.ep_bin - 1. / 2, 0., double(nx - 1));
  auto i = size_t(u);
  double y = std::abs(x[1] - pitch.width / 2);
  size_t b = y > c.ep_mid;
  double lo = b ? c.ep_mid : c.ep_short, hi = b ? c.ep_wide : c.ep_mid;
  auto width = [&](size_t t) {
    auto row = [&](size_t lane) {
      auto j =
          (((size_t(phase) * size_t(c.tackles) + count) * 2 + t) * 3 + lane) *
          nx;
      auto point = [&](size_t n) {
        auto c = cells.at(j + n);
        return lost ? -c.gross : c.net;
      };
      return point(i) + (u - i) * (point(std::min(i + 1, nx - 1)) - point(i));
    };
    double base = row(b);
    return y <= lo
               ? base
               : base + fraction((y - lo) / (hi - lo)) * (row(b + 1) - base);
  };
  double early = width(0);
  return clock <= c.ep_early ? early
                             : early + fraction((clock - c.ep_early) /
                                                (c.ep_late - c.ep_early)) *
                                           (width(1) - early);
}
double League::response(const Id &name, double ratio, double sd) const {
  auto [mid, width] = response_params[name == "strip"    ? 0
                                      : name == "escape" ? 1
                                                         : 2];
  double z = (mid - ratio) / std::sqrt(width * width + sd * sd);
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
// In the approach frame only the time varies across launch samples.
static double advance_run(const Racer &r, double start, double turn, double k,
                          double t) {
  t = std::max(0., t - turn);
  double x = 0;
  if (start < 0) {
    double h = r.brake ? std::min(t, -start / r.brake) : t;
    x = h * (start + r.brake * h / 2);
    t -= h;
    start = 0;
  }

  if (k && k * t > std::numeric_limits<double>::max_exponent)
    return x + r.top * t - (r.top - start) / k;
  return x +
         (k ? r.top * t - (r.top - start) * (1 - decay(k * t)) / k : start * t);
}
double travel(const Racer &r, Vec d, double t, double effort) {
  if (t <= 0 || !r.top)
    return 0;
  auto u = axis(d);
  double start = dot(horizontal(r.velocity), u);
  auto across = norm(sub(horizontal(r.velocity), scale(u, start)));
  double turn = r.side ? across / r.side : 0;
  return advance_run(r, start, turn, r.drive * effort / r.top, t);
}
double Approach::at(double t) const {
  auto &r = actor->run;
  return t > 0 && r.top ? advance_run(r, start, turn, k, t) : 0.;
}
double arrival(const Racer &r, Vec point) {
  auto d = horizontal(sub(point, r.pos));
  auto length = norm(d);
  if (!length)
    return 0;
  if (!(r.top > 0 && r.drive > 0))
    return std::numeric_limits<double>::infinity();
  if (reference_math) {
    double lo = 0, hi = length / r.top + r.top / r.drive + 1;
    while (travel(r, d, hi) < length)
      hi *= 2;
    for (size_t i = 0; i < std::numeric_limits<double>::digits / 3; i++) {
      auto t = (lo + hi) / 2;
      (travel(r, d, t) < length ? lo : hi) = t;
    }
    return hi;
  }
  auto u = axis(d);
  double v = dot(horizontal(r.velocity), u);
  double t =
      r.side ? norm(sub(horizontal(r.velocity), scale(u, v))) / r.side : 0;
  if (v < 0) {
    if (!r.brake)
      return std::numeric_limits<double>::infinity();
    t -= v / r.brake;
    length += v * v / (2 * r.brake);
    v = 0;
  }
  double k = r.drive / r.top, m = k * length / r.top, q = 1 - v / r.top;
  // Dimensionless monotone inverse. Start at the minimum of two upper
  // bounds (terminal intercept, and the acceleration-envelope bound).
  double x = q >= 0 ? m + q : m;
  if (q >= 0)
    x = std::min(x, m + std::sqrt(2 * m));
  for (int i = 0; i < std::numeric_limits<unsigned char>::digits; i++) {
    auto e = decay(x);
    auto slope = 1 - q * e;
    if (slope <= 0)
      break;
    double delta = (x - q * (1 - e) - m) / slope;
    x = std::max(0., x - delta);
    if (std::abs(delta) <= std::numeric_limits<double>::epsilon() * (1 + x))
      break;
  }
  return t + x / k;
}
namespace {
auto hypotheses(const AthleteView &v, const League &l, const prism::Motion &m,
                const prism::Knowledge &knowledge, Vec anchor, double t,
                BallCache &cache, Predictor::Horizon *memo = nullptr) {
  auto r = racer(m, knowledge);
  auto x = m.position;
  auto ball = v.memory.ball ? v.memory.ball->position : x;
  auto future =
      v.memory.ball ? add(ball, scale(v.memory.ball->velocity, t)) : x;
  if (v.memory.ball &&
      v.memory.ball->position[2] > l.flight.material.diameter / 2) {
    auto &state = *v.memory.ball;
    auto hit = std::find_if(cache.data.begin(), cache.data.end(), [&](auto &b) {
      return b.dt == t && b.p == ball && b.v == state.velocity &&
             b.w == state.spin;
    });
    if (hit == cache.data.end()) {
      hit = cache.data.begin() + cache.cursor++ % cache.data.size();
      *hit = {t, ball, state.velocity, state.spin,
              l.exact
                  ? prism::predict_ball(state, t, l.flight).p
                  : l.table.advance({ball, state.velocity, state.spin}, t).p};
    }
    future = hit->value;
  }
  Vec mark = x;
  double best = std::numeric_limits<double>::infinity();
  auto consider = [&](Vec dst) {
    double d = square(x[0] - dst[0]) + square(x[1] - dst[1]);
    if (d < best) {
      best = d;
      mark = dst;
    }
  };
  for (auto &[key, other] : v.memory.tracks)
    if (other.team != m.team)
      consider(other.position);
  if (m.team != v.team)
    consider(v.self.body.position);
  if (memo && !l.exact && memo->time == t && memo->athlete == r &&
      memo->anchor == anchor && memo->ball == ball && memo->future == future &&
      memo->mark == mark)
    return memo->points;
  auto toward = [&](Vec dst) {
    double d = distance(x, dst);
    if (!d)
      return x;
    auto u = scale(horizontal(sub(dst, x)), 1 / d);
    return add(x, scale(u, std::min(d, travel(r, u, t))));
  };
  auto result = std::array<Vec, size_t(Tactic::Count)>{
      add(x, scale(m.velocity, t)), toward(ball), toward(mark), toward(anchor),
      toward(future)};
  if (memo)
    *memo = {r, anchor, ball, future, mark, t, result};
  return result;
}
} // namespace
void Predictor::observe(const AthleteView &v, const League &l) {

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
          square((l.c.predict_min +
                  l.c.predict_loss *
                      (1 - skill(v.self.ratings, Rating::Anticipation))) *
                 l.c.drive * square(secs(m.captured - b.last)) / 2);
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
    b.observed = m.position;
    b.last = m.captured;
    b.expected = hypotheses(v, l, m, v.others.at(id), b.anchor,
                            l.c.sense_ms * ms / second, ball_cache);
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
      (l.c.predict_min +
       l.c.predict_loss * (1 - skill(v.self.ratings, Rating::Anticipation))) *
      l.c.drive * t * t / 2;
  double variance = (m.variance[0] + m.variance[1]) / 2 + square(growth) +
                    square(k.traits[size_t(Ability::Speed)].sd * t);
  if (route || signal) {
    auto start = m;
    // A noisy initial reading against a route is evidence of deviation,
    // not a cancellation. Condition the contradictory component on the
    // delivered velocity error, preserving a genuinely reversing track.
    double contrary = 0;
    if (route) {
      auto delta = sub(job->second.route.upper_bound(now)->second, m.position);
      auto normal = axis(delta);
      auto along = dot(m.velocity, normal);
      if (along < 0) {
        double variance_along = 0;
        for (int i = 0; i < 2; ++i)
          variance_along += square(normal[i]) * m.velocity_variance[i];
        contrary = square(along) / (square(along) + variance_along);
        start.velocity = {};
      }
    }
    auto q = prism::forecast(start, std::max(m.updated, end), k,
                             skill(v.self.ratings, Rating::Anticipation), l.p,
                             route ? &job->second : nullptr);
    if (contrary) {
      auto free = prism::forecast(m, std::max(m.updated, end), k,
                                  skill(v.self.ratings, Rating::Anticipation),
                                  l.p, nullptr);
      variance += contrary * (1 - contrary) *
                  square(distance(q.position, free.position));
      q.position =
          add(scale(q.position, 1 - contrary), scale(free.position, contrary));
      q.velocity =
          add(scale(q.velocity, 1 - contrary), scale(free.velocity, contrary));
    }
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
  auto estimates = hypotheses(v, l, m, k, b.anchor, t, ball_cache, &b.previous);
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
  return perturb(l, history[id], now, cadence, r, random);
}
Noise::Error &Noise::sample(uint64_t key) {
  auto hash = key * std::bit_cast<uint64_t>(std::numbers::pi);
  hash ^= hash >> std::numeric_limits<unsigned int>::digits;
  auto index =
      (hash * std::bit_cast<uint64_t>(std::numbers::e)) >>
      (std::numeric_limits<uint64_t>::digits - std::countr_zero(slots.size()));
  for (size_t i = 0; i < slots.size(); i++) {
    auto &s = slots[(index + i) & (slots.size() - 1)];
    if (!s.key || s.key == key) {
      s.key = key;
      return s.error;
    }
  }
  throw std::overflow_error("decision noise history capacity");
}
double Noise::perturb(const League &l, Error &e, Tick now, Tick /*cadence*/,
                      double r, Random &random) {
  if (e.at != now) {
    double rho =
        e.at < 0
            ? 0
            : exponential(-double(now - e.at) / (l.c.persistence * second));
    e.z = rho * e.z + std::sqrt(std::max(0., 1 - rho * rho)) * normal(random);
    e.at = now;
  }
  return e.z * l.c.quality * (1 - r);
}
void Clock::wake(Tick t, Timing limits) {
  next = std::min(next, t + limits.reaction);
}
bool Clock::due(const AthleteView &v, const Facts &f, Timing t) {
  auto now = v.clocks.now;
  auto &b = v.memory.ball;
  bool seen = b && (last_ball < 0 || b->captured > last_ball + t.sense);
  enum WakeBit {
    Sighting,
    Control,
    Contact,
    PhaseChange,
    Heard,
    Whistle,
    Catch,
    Release
  };
  unsigned event =
      (unsigned(seen) << Sighting) |
      (unsigned(control != f.control) << Control) |
      (unsigned(f.engaged && !contact) << Contact) |
      (unsigned(phase != v.clocks.phase) << PhaseChange) |
      (unsigned(signals != v.board.heard.size()) << Heard) |
      (unsigned(whistles != v.public_state.rule_events.size()) << Whistle);
  for (auto &[id, m] : v.memory.tracks) {
    auto cue = v.memory.cues.find(id);
    auto c = cue == v.memory.cues.end() ? prism::Cue::None : cue->second;
    auto &prev = delivered[id];
    if (m.captured > prev.first) {
      if (c == prism::Cue::Secure && prev.second != c)
        event |= 1u << Catch;
      if (c == prism::Cue::ThrowRelease && prev.second != c)
        event |= 1u << Release;
      prev = {m.captured, c};
    }
  }
  if (event && now + t.reaction < next) {
    pending = event;
    wake(now, t);
  }
  if (b)
    last_ball = b->captured;
  phase = v.clocks.phase;
  contact = f.engaged;
  control = f.control;
  signals = v.board.heard.size();
  whistles = v.public_state.rule_events.size();
  if (next > now)
    return false;
  trigger = pending;
  pending = 0;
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
