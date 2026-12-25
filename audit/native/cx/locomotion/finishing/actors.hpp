#pragma once
#include "footwork.hpp"
#include <fstream>
#include <iostream>
#include <iomanip>
using namespace footwork;
using std::string;
using std::ofstream;
Ratings card(double value){
  Ratings r;
  r.value.fill(value);
  return r;
}
struct Actor {
  Body b{};
  Limits k;
  Steps feet{};
  Actor(const Rules&p,double rating,double x,double y,double v,double deg,int foot=-1):
    k(card(rating),p){
    b.height=p["avg_height"]; b.mass=p["avg_mass"]; b.standing_reach=p["avg_reach"];
    b.arm_span=b.height;
    build_body(b,p);
    feet.support=foot;
    b.position={x,y,0};
    b.travel.angle=b.torso.angle=b.gaze.angle=deg*rad;
    b.velocity={v*std::cos(deg*rad),v*std::sin(deg*rad),0};
  }
  void step(Aim a){cx::move(b,k,feet.command(b,k,a));}
};
