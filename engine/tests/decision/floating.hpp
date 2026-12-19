#pragma once
#include "../../src/air_math.hpp"
#include "fixture.hpp"
namespace labs6 {
struct GridTest {
  struct Shape {
    double height, span, reach, mass;
    void apply(Body &b, const Rules &p) const {
      b.height = height;
      b.arm_span = span;
      b.standing_reach = reach;
      b.mass = mass;
      build_body(b, p);
    }
  };
  int from{}, to{};
  std::array<Shape, 9> grid;
  CSV fh, body;
  GridTest(Path out, Path data)
      : fh(out / "floating.csv",
           "seed,passer,receiver,m,route,catching,gap,margin_ms,belief,"
           "window,secure,catchable"),
        body(out / "body.csv",
             "seed,m,route,passer,receiver,reachable,body,"
             "forearm,solid_hand,back_or_edge,window,secure,gap,margin_ms") {
    std::ifstream in(data);
    std::string line;
    getline(in, line);
    for (auto &g : grid) {
      getline(in, line);
      std::replace(line.begin(), line.end(), ',', ' ');
      std::istringstream row(line);
      int i;
      double ratio;
      check(bool(row >> i >> g.height >> ratio >> g.span >> g.reach >> g.mass),
            "body input");
    }
  }
  // Replay the exact release once. Ratings share flight, optical noise,
  // motor innovations and the uniform catch draw.
  void floating(const League &l, Athlete a, State ball, Vec point, int seed,
                int metres, int route, Tick lead, Tick eta) {
    // Place the fixture from the announcement and the known passer spot.
    auto forward = unit(horizontal(sub(point, Vec{15, 50, 0})));
    auto rest = add(point, Vec{0, 0, -.5});
    prism::Camera lens(a, l.p);
    lens.eye = add(add(rest, scale(forward, .5)), Vec{0, 0, .3});
    lens.axis = scale(forward, -1);
    Cycle rng(seed);
    auto &sensor = rng.stream("fh.sensor", a.id);
    auto &motor = rng.stream("motor.palms", a.id);
    double ticket = rng.stream("air.catch", a.id).random();
    std::array<Vec, 2> draw{};
    for (auto &u : draw)
      for (double &x : u)
        x = normal(motor);
    auto clock = l.c.clocks(a.ratings);
    auto period = clock.sense;
    prism::Tracks tracks;
    prism::Profiles profile;
    prism::Playbook book;
    prism::MessageBoard board;
    PublicState pub;
    prism::Officials ref;
    FlightRead filter, twin;
    struct Strike {
      Vec target;
      Tick at;
      State estimate;
      Tick epoch;
    };
    std::vector<Strike> commands{{point, -lead, {}, 0}};
    std::vector<State> arc;
    Tick due = eta;
    bool possible = false;
    for (Tick t = 0; t <= eta + clock.cadence; t += ms) {
      arc.push_back(ball);
      // Independent speed-only oracle over the same observed interval
      // as the actuator. No dependency on actual catch or motor error.
      possible |= norm(sub(ball.p, rest)) <=
                  l.c.two_window + l.c.palm_speed * double(t + lead) / second;
      if (t % period == seed % int(period / ms) * ms) {
        if (filter.latest) {
          // Centre the next sight on the delivered projection.
          auto &last = *filter.latest;
          auto expected =
              l.table.advance({last.position, last.velocity, last.spin},
                              double(second + t - last.updated) / second);
          auto look = horizontal(sub(expected.p, lens.eye));
          if (norm(look) > 0)
            lens.axis = unit(look);
        }
        auto angle = lens.angle(ball.p);
        if (angle < lens.half) {
          double gain =
              (1 + 2 * std::pow(angle / lens.half, 2)) *
              (angle <= l.p["fix_deg"] * std::numbers::pi / 180 ? l.p["k_fix"]
                                                                : 1.);
          auto &obs = tracks.ball.emplace(
              prism::sample(lens, ball.p, ball.v, gain, l.p, sensor));
          obs.captured = obs.updated = second + t;
          ref.now = second + t + period;
          auto observe = [&](FlightRead &r) {
            r.observe({a.team,
                       {a.body, a.ratings},
                       tracks,
                       profile.known,
                       book,
                       board,
                       pub,
                       ref},
                      l);
          };
          observe(filter);
          auto hidden = ball;
          hidden.p = {};
          std::swap(hidden, ball);
          observe(twin);
          std::swap(hidden, ball);
          check(filter.latest->position == twin.latest->position &&
                    filter.latest->velocity == twin.latest->velocity,
                "FH D2");
          auto &m = *filter.latest;
          State x{m.position, m.velocity, m.spin};
          double dt =
              double(std::max(eta, t + period) + second - m.updated) / second;
          double earliest =
              double(ref.now + clock.latest_lead - m.updated) / second;
          for (int k = 0; k < 3; k++) {
            auto q = l.table.advance(x, dt);
            if (dot(q.v, q.v) > 0)
              dt = std::max(earliest,
                            dt + dot(sub(point, q.p), q.v) / dot(q.v, q.v));
          }
          // Freeze the current interception inside its Reflex window.
          // Reacquire if that opportunity passed without contact.
          if (t + period > due || due - (t + period) >= clock.latest_lead) {
            due = m.updated - second + Tick(std::llround(dt * second));
            commands.push_back(
                {l.table.advance(x, dt).p, t + period, x, m.updated - second});
          }
        }
      }
      ball = l.flight.advance(ball, l.flight.dt);
    }
    for (double rating : lab::ratings) {
      a.ratings.set(Rating::Catching, rating);
      Handling h{l.p};
      auto cap = h.capacity(a, Hold::Two, true, false);
      auto sigma = l.p["lambda_L"] *
                   (l.p["palm_floor"] + l.p["palm_loss"] * (1 - rating));
      Vec palms[2] = {rest, rest};
      size_t k = 0;
      double best = 1e9, belief = 0;
      bool secure = false, window = false;
      Tick margin{};
      for (Tick t = -lead; t < Tick(arc.size()) * ms; t += ms) {
        if (k + 1 < commands.size() && commands[k + 1].at <= t)
          k++;
        auto goal = commands[k].target;
        Vec vel{};
        for (int i = 0; i < 2; i++) {
          auto delta = sub(add(goal, scale(draw[i], sigma)), palms[i]);
          if (norm(delta) > l.c.palm_speed * l.law.dt)
            delta = scale(unit(delta), l.c.palm_speed * l.law.dt);
          palms[i] = add(palms[i], delta);
          vel = add(vel, scale(delta, .5 / l.law.dt));
        }
        if (t < 0)
          continue;
        auto &s = arc[t / ms];
        auto gap = std::max(norm(sub(s.p, palms[0])), norm(sub(s.p, palms[1])));
        if (gap < best) {
          best = gap;
          margin = t + lead - Tick(std::llround(l.c.set_s * second));
          belief =
              k ? norm(sub(l.table
                               .advance(commands[k].estimate,
                                        double(t - commands[k].epoch) / second)
                               .p,
                           s.p))
                : -1;
        }
        if (gap <= l.c.two_window) {
          window = true;
          secure = ticket <
                   h.probability(norm(sub(s.v, vel)),
                                 margin >= 0 && k
                                     ? cap
                                     : h.capacity(a, Hold::Two, false, false));
          break;
        }
      }
      fh.row(seed, from, to, metres, route, rating, best, margin / ms, belief,
             window, secure, possible);
    }
  }
};
} // namespace labs6
