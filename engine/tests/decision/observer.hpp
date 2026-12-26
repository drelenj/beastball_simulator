#pragma once
#include "fixture.hpp"
namespace labs6 {
// Joined by play, actor and sim tick. Observations never enter a view.
struct Force {
  CSV largest, summary;
  using Row =
      std::tuple<int, Tick, size_t, size_t, int, int, double, double, double,
                 double, double, double, double, double, double>;
  std::multimap<double, Row> top;
  std::vector<double> values;
  bool head;
  Force(Path path, const char *header, bool impact = false)
      : largest(path, header),
        summary(path.string() + ".distribution.csv", "n,mean,p50,p90,p99,max"),
        head(impact) {}
  void row(int seed, Tick t, size_t i, size_t j, int src, int dst,
           double overlap, double dt, double closing, double ma, double mb,
           double a, double b, double impulse, double force) {
    values.push_back(head ? impulse : force);
    top.emplace(values.back(), Row{seed, t, i, j, src, dst, overlap, dt,
                                   closing, ma, mb, a, b, impulse, force});
    if (top.size() > 20)
      top.erase(top.begin());
  }
  void finish() {
    if (values.empty())
      return;
    std::sort(values.begin(), values.end());
    auto n = values.size();
    summary.row(n, std::accumulate(values.begin(), values.end(), 0.) / n,
                values[n / 2], values[n * 9 / 10], values[n * 99 / 100],
                values.back());
    for (auto i = top.rbegin(); i != top.rend(); i++)
      if (head) {
        auto [seed, t, a, b, src, dst, overlap, dt, closing, ma, mb, x, y, j,
              f] = i->second;
        largest.row(seed, t, a, b, src, dst, overlap, dt, closing, ma, mb, x, y,
                    j);
      } else
        std::apply([&](auto... v) { largest.row(v...); }, i->second);
  }
};
struct Recorder {
  CSV shots, passes, catches;
  Force forces;
  CSV incidents;
  Force strikes;
  explicit Recorder(Path path)
      : shots(path / "shots.csv",
              "seed,release_ms,metres,speed,flight_ms,kx,ky,action,seen_ms,"
              "response_ms,keeper_contact,first_touch,outcome,actor,points,"
              "settled_ms,keeper_touch_ms,response_action"),
        passes(path / "passes.csv",
               "seed,release_ms,snap40,target,speed,closest_ms,hand_gap,window,"
               "attempt,commit_ms,ready_margin_ms,relative,v50,first_touch,"
               "outcome"),
        catches(path / "live_catch.csv", CatchSample::header),
        forces(path / "impulses.csv",
               "seed,ms,a,b,site_a,site_b,overlap_m,dt,closing,effective_a,"
               "effective_b,support_a,support_b,impulse,force"),
        incidents(path / "incidents.csv",
                  "seed,start_ms,end_ms,a,b,teammates,initiators,flagrant"),
        strikes(path / "head_impulses.csv",
                "seed,ms,a,b,site_a,site_b,overlap_m,dt,closing,effective_a,"
                "effective_b,support_a,support_b,impulse_Ns",
                true) {}
};
struct Observe {
  Recorder &out;
  int seed;
  bool snap;
  size_t split = 13;
  size_t index(const Id &id)const {
    return (id[0]=='A'?0:split)+std::stoi(id.substr(2))-(split==1&&id[0]=='A');
  }
  struct Episode {
    Tick begin, last;
    unsigned mask;
  };
  using Pair = std::pair<size_t, size_t>;
  std::map<Pair, Episode> heads;
  std::vector<contact::PairImpulse> impulses, strikes;
  size_t cursor{};
  struct FlightLog {
    Tick at;
    Option action;
    Vec from;
    double speed;
    Vec keeper;
    Family mode;
    Tick seen = -1, response = -1, near = -1, commit = -1, margin = -1;
    double gap = std::numeric_limits<double>::max(), window{}, relative{},
           cap{};
    Tick first_contact = -1, keeper_touch = -1;
    int response_action = -1;
    bool attempting{};
    CatchSample sample{};
    Id touch = "none", save = "none";
  };
  std::optional<FlightLog> current;
  Credit credit;
  void close(Pair key, Episode ep) {
    auto [a, b] = key;
    out.incidents.row(seed, ep.begin / ms, ep.last / ms, a, b, (a<split)==(b<split),
                      ep.mask, (a<split)!=(b<split) && ep.mask != 0);
  }
  void frame(contact::Arena &ar, Tick time) {
    auto record = [&](Force &file, size_t i, size_t j, const contact::Touch &t,
                      const contact::Impact &q) {
      auto u = std::max(0., dot(sub(t.a.velocity, t.b.velocity), t.normal));
      auto lhs = q.impulse * (1 / q.mass_a + 1 / q.mass_b);
      auto rhs = (1 + ar.law.restitution) * u + q.reaction_a / q.mass_a +
                 q.reaction_b / q.mass_b;
      // Trunks solve the full collision. A limb may give, never add.
      const bool gives = contact::limb(ar.players[i], t.a, t.point) ||
                         contact::limb(ar.players[j], t.b, t.point);
      check(gives ? lhs < rhs + 1e-9 : std::abs(lhs - rhs) < 1e-9,
            "pair impulse exceeds closing momentum and support");
      file.row(seed, time / ms, i, j, int(t.a.site), int(t.b.site), t.overlap,
               ar.law.dt, u, q.mass_a, q.mass_b, q.reaction_a, q.reaction_b,
               q.impulse, q.impulse / ar.law.dt);
    };
    for (auto &q : impulses)
      if (q.impact.impulse > 0)
        record(out.forces, q.i, q.j, q.contact, q.impact);
    impulses.clear();
    for (auto &q : strikes)
      record(out.strikes, q.i, q.j, q.contact, q.impact);
    strikes.clear();
    for (auto &c : ar.contacts) {
      if (int(c.source) > int(contact::Site::Neck) &&
          int(c.destination) > int(contact::Site::Neck))
        continue;
      Pair key = std::minmax(c.first, c.second);
      auto &ep = heads.try_emplace(key, Episode{time, time, 0}).first->second;
      ep.last = time;
    }
    for (; cursor < ar.events.size(); cursor++) {
      auto &e = ar.events[cursor];
      if (e.name != "head contact")
        continue;
      size_t i=index(e.actor),j=index(e.target);
      if (e.initiated)
        heads.at(std::minmax(i, j)).mask |= i < j ? 1 : 2;
      check((e.verdict == contact::Finding::Flagrant) ==
                ((i<split)!=(j<split) && e.initiated),
            "head team ruling");
    }
    std::erase_if(heads, [&](auto &row) {
      if (row.second.last == time)
        return false;
      close(row.first, row.second);
      return true;
    });
  }
  void finish() {
    for (auto &[k, e] : heads)
      close(k, e);
  }
  void release(Tick t, const Option &o, const Ball &b, const Athlete &k,
               Family mode, const Id &actor) {
    credit = {"A", actor, b.position, t};
    current =
        FlightLog{t, o, b.position, norm(b.velocity), k.body.position, mode};
  }
  void first(const Id &id, bool hand, Tick t) {
    if (!current)
      return;
    auto &x = *current;
    if (x.touch == "none") {
      x.touch = id + (hand ? "_hand" : "_body");
      x.first_contact = (t - x.at) / ms;
    }
    if (id == "B:11" && x.save == "none") {
      x.save = hand ? "hand" : "body";
      x.keeper_touch = (t - x.at) / ms;
    }
  }
  void receiver(const Athlete &a, const Attempt &q, Tick now, const Ball &b,
                const Handling &h) {
    if (!current || current->action.family != Family::Pass ||
        current->action.partner != a.id)
      return;
    auto &x = *current;
    auto arms = h.arms(a.body, q);
    auto gap = [&](int j) {
      return norm(sub(b.position, scale(add(arms[j].wrist, arms[j].tip), .5)));
    };
    bool one = q.hold == Hold::One || q.action == Action::Swat;
    double d = one ? gap(!q.left) : std::max(gap(0), gap(1));
    if (d >= x.gap)
      return;
    x.sample.sample(h, a, q, {b.position, b.velocity, b.spin}, now);
    x.gap = d;
    x.window = h.p[q.action == Action::Swat ? "swat_window"
                   : one                    ? "one_window"
                                            : "two_window"];
    x.near = now - x.at;
    x.attempting = x.sample.active;
    x.commit = q.committed - x.at;
    x.margin = now - q.committed - std::llround(h.p["set_s"] * second);
    x.relative = x.sample.rel;
    x.cap = h.capacity(a, q.hold, x.attempting && q.sighted && x.margin >= 0,
                       a.body.jump == Jump::Airborne ||
                           a.body.jump == Jump::Takeoff);
  }
  void result(Tick t, Id outcome, const Match &m) {
    if (!current)
      return;
    auto &x = *current;
    if (x.action.family == Family::Shot) {
      double pts = 0;
      if (outcome == "goal") {
        auto w = credit.score(m, t, 1);
        pts = w.state.at("points");
      }
      out.shots.row(seed, x.at / ms,
                    distance(x.from, {m.field.length, m.field.width / 2, 0}),
                    x.speed,
                    x.first_contact < 0 ? (t - x.at) / ms : x.first_contact,
                    x.keeper[0], x.keeper[1], int(x.mode), x.seen, x.response,
                    x.save, x.touch, outcome, credit.actor, pts,
                    (t - x.at) / ms, x.keeper_touch, x.response_action);
    } else {
      x.sample.write(out.catches, seed, -1, x.at, x.touch, outcome);
      out.passes.row(seed, x.at / ms, snap, x.action.partner, x.speed,
                     x.near / ms, x.gap, x.window, x.attempting, x.commit / ms,
                     x.margin / ms, x.relative, x.cap, x.touch, outcome);
    }
    current.reset();
  }
};
} // namespace labs6
