#include "cx/air.hpp"
#include <algorithm>
#include <numeric>
namespace cx::air {
Vec direction(double yaw, double elevation) {
  auto c = sine(std::numbers::pi / 2 + elevation);
  return {c * sine(std::numbers::pi / 2 + yaw), c * sine(yaw), sine(elevation)};
}
Flight::Flight(const Match &m)
    : material(m.ball.material), gravity(m.standards["gravity"]),
      dt(m.standards["tick_us"] / second),
      inertia_ratio(m.standards["inertia_ratio"]),
      friction(m.standards["floor_mu"]),
      tangent(m.standards["tangent_restitution"]),
      magnus(m.standards["lift_limit"]) {}
Vec Flight::acceleration(Vec v, Vec w) const {
 double speed=norm(v);
 auto a=scale(v,-material.resistance(speed)*speed);
 if(speed>0 && w!=Vec{}) {
 Vec cross{w[1]*v[2]-w[2]*v[1], w[2]*v[0]-w[0]*v[2], w[0]*v[1]-w[1]*v[0]};
 double cl=std::min(magnus,norm(w)*material.diameter/(2*speed));
 if(double n=norm(cross);n>0)
    a=add(a,scale(cross,material.drag*cl*speed*speed/n));
 }
 a[2]-=gravity;
 return a;
}
State Flight::free(State s, double h) const {
 auto mid=add(s.v,scale(acceleration(s.v,s.spin),h/2));
 return {add(s.p,scale(mid,h)),add(s.v,scale(acceleration(mid,s.spin),h)),s.spin};
}
// Inverse shooting with a free arrival time. Each correction replays the
// actual flight including spin. Return only a verified, in-air solution.
std::optional<State> Flight::aim(Vec p,Vec target,double speed,Vec spin) const {
 auto delta=sub(target,p);
 if(speed<=0 || norm(delta)==0)return {};
 double t=norm(delta)/speed;
 Vec v=scale(delta,1/t);
 for(int iteration=0;iteration<48;iteration++){
   State start{p,v,spin},end=start;
   for(double time=0;time<t;time+=dt)
     end=free(end,std::min(dt,t-time));
   auto miss=sub(target,end.p);
   if(norm(miss)<1e-7 && end.p[2]>=material.diameter/2)return start;
   Vec correction=add(v,scale(miss,1/t));
   double next=t*norm(correction)/speed;
   if(!(next>0 && next<=2*(speed+std::sqrt(2*gravity*p[2]))/gravity))return {};
   v=scale(correction,t/next);
   t=next;
 }
 return {};
}
namespace {
// Velocity at the floor contact relative to the floor.
Vec slip(const State &s, double r) {
  return {s.v[0] - r * s.spin[1], s.v[1] + r * s.spin[0], 0};
}
// d is tangential impulse divided by mass. Torque is (-r z) cross m*d.
void apply(State &s, Vec d, double r, double k) {
  s.v = add(s.v, d);
  s.spin[0] += d[1] / (r * k);
  s.spin[1] -= d[0] / (r * k);
}
void floor_motion(const Flight &f, State &s, double left) {
  double r = f.material.diameter / 2;
  auto contact = slip(s, r);
  double speed = norm(contact);
  if (speed > 0) {
    double stop = speed / (f.friction * f.gravity * (1 + 1 / f.inertia_ratio));
    double h = std::min(stop, left);
    auto before = s.v;
    apply(s, scale(contact, -f.friction * f.gravity * h / speed), r,
          f.inertia_ratio);
    s.p = add(s.p, scale(add(before, s.v), h / 2));
    if (left < stop)
      return;
    left -= h;
  }
  // Pure rolling. Axial twist does not contribute to roll.
  double u = norm(s.v);
  if (u > 0) {
    double duration = u / f.material.roll, h = std::min(left, duration);
    double final = left >= duration ? 0 : u - f.material.roll * h;
    s.p = add(s.p, scale(s.v, h * (u + final) / (2 * u)));
    s.v = scale(s.v, final / u);
  }
  s.spin = {-s.v[1] / r, s.v[0] / r, 0};
}
} // namespace
State Flight::rebound(State b) const {
  if (!(b.v[2] <= 0))
    throw std::invalid_argument("separating from ground");
  double radius = material.diameter / 2;
  auto contact = slip(b, radius);
  double speed = norm(contact);
  double normal = -(1 + material.restitution) * b.v[2];
  if (speed > 0) {
    double stick = (1 + tangent) / (1 + 1 / inertia_ratio);
    apply(b, scale(contact, -std::min(stick, friction * normal / speed)),
          radius, inertia_ratio);
  }
  b.v[2] = -b.v[2] * material.restitution;
  return b;
}
static Impact impact(const Flight &f, State s, double step) {
  auto radius = f.material.diameter / 2;
  double lo = 0, hi = step;
  // Root on the descending branch, including launch from the floor.
  for (int i = 0; i < std::numeric_limits<double>::digits; ++i) {
    double t = std::midpoint(lo, hi);
    auto sample = f.free(s, t);
    if (sample.p[2] > radius || sample.v[2] > 0)
      lo = t;
    else
      hi = t;
  }
  auto b = f.free(s, hi);
  b.p[2] = radius;
  auto out = f.rebound(b);
  // Resolve sub-tick hops as sustained contact.
  if (2 * out.v[2] <= f.dt * f.gravity)
    out.v[2] = 0;
  return {hi, b, out};
}
Impact Flight::ground(State s) const {
  double elapsed = 0;
  for (;;) {
    auto n = free(s, dt);
    if (n.p[2] <= material.diameter / 2 && n.v[2] <= 0) {
      auto hit = impact(*this, s, dt);
      hit.time += elapsed;
      return hit;
    }
    if (!std::isfinite(n.p[2]))
      throw std::domain_error("flight");
    elapsed += dt;
    s = n;
  }
}
State Flight::advance(State s, double duration,
                      std::vector<Impact> *hits) const {
  if (duration < 0 || !std::isfinite(duration) ||
      s.p[2] < material.diameter / 2)
    throw std::domain_error("flight state");
  double left = duration;
  while (left > 0) {
    if (s.p[2] == material.diameter / 2 && s.v[2] == 0) {
      floor_motion(*this, s, left);
      break;
    }
    double h = std::min(left, dt);
    auto n = free(s, h);
    if (n.p[2] > material.diameter / 2 || n.v[2] > 0) {
      s = n;
      left -= h;
      continue;
    }
    auto hit = impact(*this, s, h);
    hit.time += duration - left;
    if (hits)
      hits->push_back(hit);
    left = std::max(0., duration - hit.time);
    s = hit.after;
  }
  return s;
}
std::optional<State> Flight::plane(State s, double x) const {
  if (x == s.p[0])
    return s;
  double sign = x > s.p[0] ? 1 : -1;
  while (s.v[0] * sign > 0) {
    auto n = free(s, dt);
    if ((n.p[0] - x) * sign >= 0) {
      auto h = dt * (x - s.p[0]) / (n.p[0] - s.p[0]);
      auto at = free(s, h);
      if (at.p[2] >= material.diameter / 2)
        return at;
      return {};
    }
    if (n.p[2] <= material.diameter / 2)
      return {};
    s = n;
  }
  return {};
}
} // namespace cx::air
