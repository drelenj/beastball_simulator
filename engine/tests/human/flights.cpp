#include "../air/lab.hpp"
#include "cx/flight_table.hpp"
using namespace lab;
int main(int argc, char **argv) {
  auto m = load_match(argv[1]);
  Flight f(m);
  decision::FlightTable table(m);
  CSV file(argv[2], "speed,time,arrival,curve,aim_m,spin_aim_m,table_m");
  Vec from{0, m.field.width / 2, 1.9}, to{20, from[1], 1.4};
  for (auto v : {23.5, 30.}) {
    auto start = f.aim(from, to, v).value();
    auto cross = [&](State s) {
      double t = 0;
      while (s.p[0] < to[0] && t < 2) {
        double dt = std::min(f.dt, (to[0] - s.p[0]) / s.v[0]);
        s = f.free(s, dt);
        t += dt;
        if (to[0] - s.p[0] < 1e-9)
          break;
      }
      return std::pair{t, s};
    };
    auto [t, a] = cross(start);
    auto err = norm(sub(a.p, to));
    auto table_error = norm(sub(table.advance(start, t).p, to));
    start.spin = {0, 0, 30};
    double curve = cross(start).second.p[1] - to[1];
    auto compensated = f.aim(from, to, v, start.spin).value();
    auto [tc, b] = cross(compensated);
    auto miss = norm(sub(b.p, to));
    file.row(v, t, norm(a.v), curve, err, miss, table_error);
    file.out.flush();
    auto close = [](double x, double y) { return std::abs(x / y - 1) <= .01; };
    check(close(t, v == 30 ? .74594 : .96434) &&
              close(norm(a.v), v == 30 ? 24.5235 : 19.3526) &&
              close(curve, v == 30 ? .91144 : 1.18513),
          "reference flight");
    check(err < .02 && miss < .02 && table_error < .02 &&
              norm(sub(table.advance(compensated, tc).p, to)) < .02,
          "aim");
  }
  auto kick = f.rebound({{0, 0, m.ball.material.diameter / 2}, {1, 0, -1}});
  check(std::abs(kick.v[0] - .6) < 1e-12 && std::abs(kick.v[2] - .6) < 1e-12,
        "gripping bounce");

  double worst=0;
  int bounced=0;
  for(double spin:{-60.,0.,30.,90.})
    for(double speed:{12.,18.,23.5,30.})
      for(double vz:{-1.,2.,5.,9.,12.}) {
        State launch{from,{speed,0,vz},{0,0,spin}};
        for(int step=1;step<=18;step++){
          std::vector<Impact> hits;
          auto truth=f.advance(launch,step/10.,&hits);
          if(hits.size()>1)break;
          bounced+=!hits.empty();
          auto fast=table.advance(launch,step/10.);
          worst=std::max(worst,norm(sub(truth.p,fast.p)));
        }
      }
  std::cout<<"flight max "<<worst<<" one bounce samples "<<bounced<<"\n";
  check(bounced>0 && worst<=.01,"forecast error");
}
