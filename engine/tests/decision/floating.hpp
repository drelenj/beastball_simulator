#pragma once
#include "../../src/air_math.hpp"
#include "fixture.hpp"
namespace labs6 {
inline constexpr auto price_columns =
    "seed,ms,receiver,slot,arc,flight_s,floor,p_catch,p_drop,loose_ep,ep,rank";
inline void audit_price(CSV &log, int seed, Tick t, const Menu &m,
                        const Option &pick) {
  auto emit = [&](Id key, const Option &o) {
    auto &p = o.score.mass;
    log.row(seed, t / ms, pick.partner, key, int(o.arc), o.flight,
            o.arc == Arc::Bounce,
            p[size_t(Result::Catch)] + p[size_t(Result::Immediate)],
            p[size_t(Result::Drop)], o.score.loose_ep, o.score.value,
            o.perceived);
  };
  emit("choice", pick);
  for (auto arc : {Arc::Direct, Arc::High}) {
    const Option *best = nullptr;
    for (auto &o : m.actions)
      if (o.family == Family::Pass && o.partner == pick.partner &&
          o.arc == arc && (!best || o.score.value > best->score.value))
        best = &o;
    if (best)
      emit(arc == Arc::Direct ? "direct" : "loft", *best);
  }
}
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
  CSV air_price, fh, body, launch, stage, offers;
  std::ifstream quotes;
  CSV counterfactual;
  bool pricing_only = std::getenv("CX_PRICES_ONLY") != nullptr;
  // Freeze the release, elapsed warning and declared rendezvous together.
  // No menu or body geometry participates in the locked FH comparison.
  void replay(const League &l, Athlete a, const Path &path) {
    a.id = "A:02";
    a.role = "field";
    a.body.pose = Pose::Empty;
    from = to = 4;
    std::ifstream in(path);
    std::string line;
    getline(in, line);
    int count = 0;
    while (getline(in, line)) {
      std::replace(line.begin(), line.end(), ',', ' ');
      std::istringstream row(line);
      int seed, metres, route;
      Tick lead, eta;
      State q;
      Vec point;
      row >> seed >> metres >> route >> lead >> eta;
      for (auto v : {&q.p, &q.v, &q.spin, &point})
        for (auto &x : *v)
          row >> x;
      check(bool(row) && seed == 100000 + count, "FH launch order");
      floating(l, a, q, point, seed, metres, route, lead, eta);
      count++;
    }
    check(count == 1800, "FH launch count");
  }
  void prices(int seed, const Menu &menu, const Option &selected) {
    if (from != 4 || to != 4 || quotes.is_open())
      return;
    audit_price(air_price, seed, 0, menu, selected);
    for (auto &o : menu.actions) {
      if (o.family != Family::Pass || (!pricing_only && &o != &selected))
        continue;
      auto &q = o.request;
      offers.row(seed, &o == &selected, int(o.arc), int(q.style), int(q.mode),
                 q.speed, q.elevation, q.azimuth, q.spin_rate, q.spin_axis[0],
                 q.spin_axis[1], q.spin_axis[2], o.delay, o.flight, o.target[0],
                 o.target[1], o.target[2], o.score.value, o.perceived,
                 o.score.mass[size_t(Result::Catch)] +
                     o.score.mass[size_t(Result::Immediate)],
                 o.score.mass[size_t(Result::Drop)]);
    }
  }
  GridTest(Path out, Path data)
      : air_price(out / "prices_air.csv", price_columns),
        fh(out / "floating.csv",
           "seed,passer,receiver,m,route,catching,gap,margin_ms,belief,"
           "window,secure,catchable"),
        body(out / "body.csv",
             "seed,m,route,passer,receiver,reachable,body,"
             "forearm,solid_hand,back_or_edge,window,secure,gap,margin_ms"),
        launch(
            out / "launch_bank.csv",
            "seed,m,route,lead_us,flight_us,x,y,z,vx,vy,vz,sx,sy,sz,tx,ty,tz"),
        stage(out / "fh_stage.csv",
              "seed,m,route,flight_us,belief,margin_ms,palm_to_command,ball_to_"
              "command,window,relative,capacity,p,ticket,front_probe,secure"),
        offers(out / "offers.csv",
               "seed,won,arc,style,mode,speed,elevation,azimuth,spin,sx,sy,sz,"
               "delay,flight,x,y,z,ep,rank,p_catch,p_drop"),
        counterfactual(out / "quote.csv",
                       "seed,original,replayed,k_value,k_catch,k_drop,k_loose_"
                       "ep,chosen_loose_ep") {
    if (auto file = std::getenv("CX_QUOTES"))
      quotes.open(file);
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
    if (from == 4 && to == 4)
      launch.row(seed, metres, route, lead, eta, ball.p[0], ball.p[1],
                 ball.p[2], ball.v[0], ball.v[1], ball.v[2], ball.spin[0],
                 ball.spin[1], ball.spin[2], point[0], point[1], point[2]);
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
      double placement{}, tracking{}, relative{}, capacity{}, probability{};
      int side = -1;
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
          placement =
              std::max(norm(sub(palms[0], goal)), norm(sub(palms[1], goal)));
          tracking = norm(sub(goal, s.p));
          relative = norm(sub(s.v, vel));
          // FH has no wrist normal. Observe the side if a free palm were
          // facing into the last delivered flight, without gating the roll.
          if (k) {
            auto incoming = l.table
                                .advance(commands[k].estimate,
                                         double(t - commands[k].epoch) / second)
                                .v;
            side = dot(unit(incoming), sub(s.v, vel)) >=
                   l.p["palm_cos"] * relative;
          }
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
          capacity =
              margin >= 0 && k ? cap : h.capacity(a, Hold::Two, false, false);
          probability = h.probability(relative, capacity);
          secure = ticket <
                   h.probability(norm(sub(s.v, vel)),
                                 margin >= 0 && k
                                     ? cap
                                     : h.capacity(a, Hold::Two, false, false));
          break;
        }
      }
      if (from == 4 && to == 4 && rating == lab::ratings[3])
        stage.row(seed, metres, route, eta, belief, margin / ms, placement,
                  tracking, window, relative, capacity, probability, ticket,
                  side, secure);
      fh.row(seed, from, to, metres, route, rating, best, margin / ms, belief,
             window, secure, possible);
    }
  }
};
} // namespace labs6
