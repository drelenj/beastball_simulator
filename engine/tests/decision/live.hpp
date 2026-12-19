#pragma once
#include "fixture.hpp"
namespace labs6 {
// Post-play observer only. Search for positive witnesses, never tell an
// athlete about the path, hidden readiness, or the result of this search.
struct Reach {
  std::optional<contact::Player> start;
  std::vector<State> path;
  Tick ready = -1;
  void sample(const Ball &b) {
    if (start)
      path.push_back({b.position, b.velocity, b.spin});
  }
  void solve(CSV &out, int seed, Tick release, const League &l,
             const contact::Player &guard) {
    search(out, seed, release, l, "actual");
    if (start)
      start = guard;
    search(out, seed, release, l, "stationary");
  }
  void search(CSV &out, int seed, Tick release, const League &l, Id from) {
    double nearest = 1e9;
    int when = -1, rise = -1;
    Id witness = "unresolved";
    if (start && start->a.body.position[0] < l.pitch.length &&
        !start->d.grounded && !start->d.falling) {
      Handling h{l.p};
      Limits k(start->a.ratings, l.p);
      auto &origin = start->a.body;
      double apex = std::sqrt(2 * k.leap / k.gravity);
      // Try the last approach to the plane first. Each candidate is
      // executed at 1 ms using the actual traction and posture laws.
      for (int n = int(path.size()) - 1; n >= 0 && when < 0; n -= 2) {
        auto ball = path[n];
        if (ball.p[0] > l.pitch.length ||
            ball.p[2] > origin.standing_reach + k.leap + l.c.two_window)
          continue;
        if (distance(ball.p, origin.position) >
            k.top * (n + 1) * k.dt + origin.height + origin.standing_reach)
          continue;
        for (int mode = 0; mode < 7 && when < 0; ++mode) {
          auto u = *start;
          auto &b = u.a.body;
          Vec goal = ball.p;
          Vec mark = goal;
          mark[0] =
              std::min(mark[0], l.pitch.length - b.height * l.p["foot_length"]);
          if (mode == 5 || mode == 6)
            mark[0] = origin.position[0];
          auto diff = horizontal(sub(mark, b.position));
          auto heading = bearing(diff);
          double t =
              mode == 2 ? apex
              : mode == 3
                  ? apex - std::sqrt(
                               2 *
                               std::max(
                                   0., k.leap -
                                           std::max(0., goal[2] -
                                                            b.standing_reach)) /
                               k.gravity)
                  : std::sqrt(
                        2 *
                        (b.com_height - b.parts[size_t(Part::Torso)].radius) /
                        k.gravity);
          int launch = n + 1 - int(std::round(t / k.dt));
          bool legal = true;
          contact::replan(u);
          for (int j = 0; j <= n; j++) {
            auto dx = horizontal(sub(mark, b.position));
            double speed = norm(horizontal(b.velocity));
            Command c{};
            c.direction = c.torso = c.gaze =
                mode == 0 ? b.torso.angle : bearing(dx);
            u.d.spent = 0;
            c.drive = (mode == 0 || mode == 6) ||
                              norm(dx) <= speed * speed / (2 * k.brake)
                          ? -1
                          : 1;
            if (mode >= 2 && mode != 5 && j == launch &&
                b.jump == Jump::Grounded && !u.d.leg_pin) {
              if (mode == 4 || mode == 6)
                dive(b, k, heading,
                     mode == 6
                         ? 0
                         : k.dive_share * std::sqrt(2 * k.gravity * k.leap));
              else
                c.jump = true;
            }
            contact::locomote(l.law, u, k, c);
            if (b.position[0] > l.pitch.length || b.position[0] < 0 ||
                b.position[1] < 0 || b.position[1] > l.pitch.width) {
              legal = false;
              break;
            }
          }
          if (!legal)
            continue;
          for (int hand = 0; hand < 3; hand++) {
            Attempt q{hand ? Action::Swat : Action::Catch,
                      hand ? Hold::One : Hold::Two,
                      ready,
                      true,
                      hand == 2,
                      goal};
            auto arms = h.arms(b, q);
            auto gap = [&](int i) {
              return norm(
                  sub(goal, scale(add(arms[i].tip, arms[i].wrist), .5)));
            };
            nearest = std::min(nearest,
                               hand ? gap(!q.left) : std::max(gap(0), gap(1)));
            if (h.contact(u.a, q, ball, ready + n * ms, l.flight.material)) {
              when = n;
              rise = mode >= 2 && mode != 5 && launch >= 0 ? launch : -1;
              witness = Id(mode == 0                ? "brake"
                           : mode == 1 || mode == 5 ? "run"
                           : mode == 4 || mode == 6 ? "dive"
                                                    : "jump") +
                        (hand ? "_swat" : "_two");
              break;
            }
          }
        }
      }
    }
    out.row(seed, release / ms, from, start ? start->a.body.position[0] : -1,
            ready < 0 ? -1 : (ready - release) / ms, witness,
            when < 0 ? -1 : (ready - release) / ms + when,
            rise < 0 ? -1 : (ready - release) / ms + rise,
            nearest == 1e9 ? -1 : nearest);
  }
};
inline Id stance(const contact::Player &u) {
  auto &b = u.a.body;
  // A loss of balance borrows the diving transform, including after
  // landing. The dynamics state disambiguates it from an intentional dive.
  return b.prone || u.d.grounded ? "prone"
         : u.d.falling           ? "falling"
         : b.diving              ? "diving"
         : u.air()               ? "airborne"
                                 : "standing";
}
struct Live {
  CSV oracle, choices, path, strikes, menus;
  Live(Path p)
      : oracle(p / "oracle.csv",
               "seed,release,start,x0,ready,witness,contact,jump_or_dive,gap"),
        choices(p / "responses.csv",
                "seed,release,elapsed,id,x,y,z,bx,by,bz,vx,vy,vz,age_ms,choice,"
                "ep,guard,stay,meet,tx,ty,tz,dt,jump,dive,attempt,signal"),
        path(p / "tracking.csv",
             "seed,release,elapsed,id,x,y,z,bx,by,bz,choice,attempt,gap,set_"
             "margin,jump,dive,prone"),
        strikes(p / "strike_context.csv",
                "seed,ms,actor,target,team,source,state,intent,partner,seen,"
                "age_ms,radar_near,initiated,flagrant,impulse_Ns,head_delta_v,"
                "movement,striker_state"),
        menus(p / "launches.csv",
              "seed,release,kind,arc,tx,ty,tz,flight_s,hard_p,hard_ep,lob_p,"
              "lob_ep,pass_signal_ms") {}
  struct Offer {
    std::array<std::optional<Option>, 2> best;
    void read(const Menu &m) {
      best = {};
      for (auto &o : m.actions)
        if (o.family == Family::Shot && o.arc != Arc::Bounce) {
          auto &b = best[o.arc == Arc::High];
          if (!b || o.score.value > b->score.value)
            b = o;
        }
    }
  };
  void launch(int seed, Tick t, const Option &o, const Offer &f, Tick signal) {
    auto value = [&](int i, bool ep) {
      auto &b = f.best[i];
      return b ? std::to_string(ep ? b->score.value
                                   : b->score.mass[size_t(Result::Goal)])
               : Id("NA");
    };
    menus.row(seed, t / ms, o.family == Family::Shot ? "shot" : "pass",
              int(o.arc), o.target[0], o.target[1], o.target[2], o.flight,
              value(0, false), value(0, true), value(1, false), value(1, true),
              signal < 0 ? -1 : signal / ms);
  }
  void choice(int seed, Tick now, Tick release, const Athlete &a,
              const prism::AthleteView &v, const Menu &m) {
    auto &b = a.body.position;
    auto t = v.memory.ball.value_or(prism::Motion{});
    auto &o = m.choice;
    auto best = [&](Family f) {
      double value = -1e9;
      for (auto &y : m.actions)
        if (y.family == f)
          value = std::max(value, y.score.value);
      return value == -1e9 ? Id("NA") : std::to_string(value);
    };
    bool heard = false;
    for (auto &w : v.board.heard)
      if (w.team == v.team &&
          w.code == std::to_string(int(prism::Meaning::Pass)) &&
          w.subject == a.id)
        heard = true;
    choices.row(seed, release / ms, (now - release) / ms, a.id, b[0], b[1],
                b[2], t.position[0], t.position[1], t.position[2],
                t.velocity[0], t.velocity[1], t.velocity[2],
                v.memory.ball ? (v.clocks.now - t.captured) / ms : -1,
                int(o.family), o.score.value, best(Family::Guard),
                best(Family::Stay), best(Family::Meet), o.target[0],
                o.target[1], o.target[2], o.flight, o.jump, o.dive,
                int(o.contest), heard);
  }
  void track(int seed, Tick now, Tick release, const Athlete &a, const Motor &m,
             const Ball &ball, const Handling &h) {
    auto &b = a.body;
    auto q = m.attempt(b);
    auto arms = h.arms(b, q);
    auto gap = [&](int i) {
      return norm(
          sub(ball.position, scale(add(arms[i].wrist, arms[i].tip), .5)));
    };
    auto d = q.hold == Hold::One ? gap(!q.left) : std::max(gap(0), gap(1));
    path.row(seed, release / ms, (now - release) / ms, a.id, b.position[0],
             b.position[1], b.position[2], ball.position[0], ball.position[1],
             ball.position[2], int(m.action.family), int(q.action), d,
             (now - q.committed) / ms - h.p["set_s"] * second / ms, int(b.jump),
             b.diving, b.prone);
  }
};
} // namespace labs6
