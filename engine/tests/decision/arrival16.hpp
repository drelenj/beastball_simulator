#pragma once
namespace labs6 {
// Observer only. A first approach ends when range begins to grow inside
// the one-step envelope, or at the end of the carrier spell.
struct DirectControl {
  Id player;
  Tick since{};
  bool changed(const Id &holder,bool contested,Tick now,Tick threshold){
    if(contested || holder.empty() || holder.front()!='B'){
      player.clear();
      return false;
    }
    if(player!=holder){
      player=holder;
      since=now;
    }
    return now-since>=threshold;
  }
};
struct Arrival16 {
  double gap=1e9, closing{}, relative{}, angle{}, side{}, reach{}, support{};
  Tick at=-1;
  bool engaged{},touch{},grip{},done{},avoids{},aimed{};
  int action{};
  void see(Tick now,Brain &b,contact::Player &p,contact::Player &c,
           const contact::Pair &pair,const League &l){
    if(done)return;
    auto &d=p.a.body;
    auto &r=c.a.body;
    Vec x=horizontal(sub(r.position,d.position));
    auto delta=horizontal(sub(d.velocity,r.velocity));
    auto range=norm(x);
    auto arm=d.standing_reach-d.parts[size_t(Part::LArm)].from[2];
    auto leg=d.parts[size_t(Part::LLeg)];
    double step=norm(sub(leg.to,leg.from))*(l.law.step_base+l.law.step_balance*skill(p.a.ratings,Rating::Balance));
    reach=arm+r.parts[size_t(Part::Torso)].radius;
    touch|=pair.touching;
    grip|=pair.hold.active;
    if(range<gap){
      if(!engaged){
        closing=dot(delta,axis(x));
        relative=norm(delta);
        angle=std::abs(std::remainder(d.travel.angle-r.travel.angle,2*std::numbers::pi));
        side=x[0]*std::sin(r.travel.angle)-x[1]*std::cos(r.travel.angle);
        support=b.feet.remaining;
        avoids=b.movement=="avoidance";
        aimed=b.action.partner==c.a.id;
        action=int(b.action.family);
      }
      gap=range;
      at=now;
      engaged|=range<=reach+step;
    }else if(engaged && range>gap)done=true;
  }
};
}
