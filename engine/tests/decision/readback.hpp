#pragma once
#include "cx/meeting.hpp"
#include "fixture.hpp"

namespace labs6 {
// Observer side only. Nothing in this type is referenced by a policy.
struct Readback {
  CSV passes, controls, estimates, grounds;
  explicit Readback(Path p)
      : passes(p / "leads.csv",
               "seed,release,decision,receiver,route,known,track_x,track_y,vx,"
               "vy,eta,fx,fy,tx,ty,initial_x,initial_y,release_vx,release_vy,"
               "signal,delivery"),
        controls(p / "controls.csv", "seed,release,stage,hand,stop,at_ms"),
        estimates(p / "errors.csv",
                  "seed,release,elapsed,age,observed_position_error,observed_"
                  "velocity_error,arrival_error,integrator_error,point_error,"
                  "dt,filtered_position,filtered_velocity,filtered_arrival"),
        grounds(p / "grounds.csv", "seed,ms,id,cause,carrier,credited,action,"
                                   "speed,held,site,z,vz,tilt") {}
};
struct Trace {
  Tick issued{};
  prism::Motion target{};
  cx::decision::Projection projection{};
  bool job{};
  double eta{};
  void decide(Tick time, const prism::AthleteView &input, const Agent &a,
              const League &l, const Option &o) {
    if (o.family != Family::Pass)
      return;
    issued = time;
    prism::AthleteView v{input.team,         input.self,  a.last_tracks(input),
                         input.others,       input.own,   input.board,
                         input.public_state, input.clocks};
    target = v.memory.tracks.at(o.partner);
    auto j = v.own.play.jobs.find(o.partner);
    job = j != v.own.play.jobs.end() &&
          j->second.route.upper_bound(v.clocks.now) != j->second.route.end();
    auto d = Throwing{l.p}.launch(
        {.ratings = v.self.ratings, .body = v.self.body}, o.request);
    eta = o.delay + o.flight +
          double(d.load + d.action + d.plant + d.brake) / second;
    projection = receiving_point(a.predictor, v, l, o.partner, eta);
  }
  void release(Readback &out, int seed, Tick time, const Option &o,
               const Body &b, Tick message, Tick delivery) {
    out.passes.row(seed, time / ms, issued / ms, o.partner, job,
                   projection.known, target.position[0], target.position[1],
                   target.velocity[0], target.velocity[1], eta,
                   projection.pos[0], projection.pos[1], o.target[0],
                   o.target[1], b.position[0], b.position[1], b.velocity[0],
                   b.velocity[1], message < 0 ? -1 : message / ms,
                   delivery < 0 ? -1 : delivery / ms);
  }
};
struct CheckFlight {
  std::array<int, 5> touch{}, saved{};
  State launch{};
  Tick release{};
  void start(const Ball &b, Tick t) {
    *this = {};
    launch = {b.position, b.velocity, b.spin};
    release = t;
  }
  static State measured(const prism::Motion &m, const League &l) {
    State r{m.position, m.velocity, m.spin};
    r.p[2] = std::max(r.p[2], l.flight.material.diameter / 2);
    return r;
  }
  void inspect(Readback &out, int seed, Tick now, const prism::AthleteView &v,
               const Option &o, const Ball &b, const League &l,
               const FlightRead &filter) {
    if (!v.memory.ball || o.contest == Action::Leave)
      return;
    auto &m = *v.memory.ball;
    double lag = double(v.clocks.now - m.updated) / second;
    auto sight = measured(m, l);
    auto estimated = l.flight.advance(sight, lag);
    auto exact = l.flight.advance({b.position, b.velocity, b.spin}, o.flight);
    auto forecast = l.flight.advance(estimated, o.flight);
    auto fast = l.table.advance(estimated, o.flight);
    auto &used = filter.latest ? *filter.latest : m;
    auto smooth = l.flight.advance(
        measured(used, l), double(v.clocks.now - used.updated) / second);
    auto final = l.flight.advance(smooth, o.flight);
    out.estimates.row(
        seed, release / ms, (now - release) / ms,
        (v.clocks.now - m.captured) / ms, norm(sub(estimated.p, b.position)),
        norm(sub(estimated.v, b.velocity)), norm(sub(exact.p, forecast.p)),
        norm(sub(fast.p, forecast.p)), norm(sub(o.target, fast.p)), o.flight,
        norm(sub(smooth.p, b.position)), norm(sub(smooth.v, b.velocity)),
        norm(sub(final.p, exact.p)));
  }
  // Fix the actual trunk trajectory and commitment. Change only
  // where the hands aim. Resolve each first touch in a private stream.
  void frame(int seed, Tick t, const Athlete &a, const Motor &motor,
             const prism::AthleteView &v, const Ball &ball, const League &l,
             Tick ready) {
    if (ready < 0 || t < ready)
      return;
    Handling h{l.p};
    State current{ball.position, ball.velocity, ball.spin};
    for (size_t i = 0; i < touch.size(); ++i) {
      if (touch[i])
        continue;
      auto q = motor.attempt(a.body);
      if (i < 4 && q.action == Action::Leave)
        continue;
      if (i)
        q.placed = false; // Observer-only ideal hand intervention.
      if (i == 1 && v.memory.ball) {
        auto &m = *v.memory.ball;
        q.target =
            l.flight
                .advance(measured(m, l),
                         double(std::max<Tick>(0, v.clocks.now - m.updated +
                                                      motor.meeting - t)) /
                             second)
                .p;
      }
      if (i == 2)
        q.target = l.flight
                       .advance(launch, double(std::max(motor.meeting, t) -
                                               release + ms) /
                                            second)
                       .p;
      if (i >= 3)
        q.target = current.p;
      if (i >= 1)
        q.normal = unit(sub(q.target, a.body.position));
      for (int k = 0; k < (i == 4 ? 3 : 1); ++k) {
        if (i == 4)
          q = {k ? Action::Swat : Action::Catch,
               k ? Hold::One : Hold::Two,
               ready,
               true,
               k == 2,
               current.p,
               q.normal};
        auto hit = h.contact(a, q, current, t, l.flight.material);
        if (!hit)
          continue;
        Cycle streams(seed);
        auto result = resolve(std::span<const Touch>(&*hit, 1),
                              l.flight.material, l.p, streams);
        touch[i] = 1 + int((t - release) / ms);
        auto path = result.ball;
        bool goal = false;
        if (result.holder.empty()) {
          for (Tick dt = 0; dt < second * l.c.drive_s && path.v[0] > 0;
               dt += ms) {
            path = l.flight.advance(path, l.flight.dt);
            if (path.p[0] >= l.pitch.length) {
              goal = norm(sub(path.p, Vec{path.p[0], l.pitch.width / 2, 0})) <=
                     l.pitch.goal_radius;
              break;
            }
          }
        }
        saved[i] = !goal;
        break;
      }
    }
  }
  void finish(Readback &out, int seed) {
    int n = 0;
    for (Id stage : {"issued", "exact_integrator", "exact_ball", "instant_aim",
                     "either_hand"}) {
      out.controls.row(seed, release / ms, stage, int(touch[n] != 0), saved[n],
                       touch[n] - 1);
      ++n;
    }
  }
};
} // namespace labs6
