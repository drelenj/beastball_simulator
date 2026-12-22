#include "cx.h"
#include "cx/random.hpp"
#include <iostream>
#define CHECK(x)                                                               \
  do {                                                                         \
    if (!(x))                                                                  \
      throw std::runtime_error(#x);                                            \
  } while (0)
int main(int argc, char **argv) {
  using namespace cx;
  CHECK(argc == 2);
  auto m = load_match(argv[1]);
  auto other=m.rules; other.values["diameter"] += .002;
  Match larger(other,m.standards);
  for(auto key: {"one_window","two_window","swat_window"})
    CHECK(std::abs(larger.standards[key]-m.standards[key]-.001)<1e-12);
  CHECK(m.rules.values.size() > 60);
  CHECK(m.field.goal_point(0, 0, m.field.goal_radius));
  CHECK(!m.field.goal_point(m.field.goal_depth, 0, 1));
  m.roster.resize(2);
  m.roster[0].id = "a";
  m.roster[1].id = "b";
  m.index_roster();
  CHECK(m.roster[0].perceived.others.contains("b"));
  CHECK(m.coaches[0].tendencies["play"] == 1 &&
        m.roster[0].tendencies["carry"] == 1);
  for(double width:{70.,100.}) {
    auto f=m.field; f.width=width; auto y=width/2;
    CHECK(zone(f, f.zone_radius, y)==-1);
    CHECK(zone(f,0,y)==0 && zone(f,f.length,y)==1);
    CHECK(goal(f,y,1,m.ball.material.diameter/2));
    CHECK(!goal(f,y+f.goal_radius,1,m.ball.material.diameter/2));
  }
  CHECK(sha256("abc") ==
        "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
  Random r(1);
  CHECK(r.random() == 0.13436424411240122);
  auto state = r.getstate();
  double x = r.random();
  r.setstate(state);
  CHECK(r.random() == x);
  Snapshot snap{"{}", "{}"};
  CHECK(Snapshot::read(snap.write()).write() == snap.write());
  bool invalid = false;
  try {
    Snapshot::read(snap.write() + "?");
  } catch (const std::invalid_argument &) {
    invalid = true;
  }
  CHECK(invalid);
  cx_match *handle = nullptr;
  CHECK(cx_create(nullptr, &handle) == CX_UNIMPLEMENTED);
  std::cout << "CX foundation ok\n";
}
