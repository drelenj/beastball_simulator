#include "fixture.hpp"
using namespace labs6;

int main(int argc,char **argv) {
  check(argc==3,"rules EP");
  auto m=load_match(argv[1]);
  League l(m,argv[2]);
  m.roster={athlete(m,"A"),athlete(m,"B")};
  auto &a=m.roster[0], &d=m.roster[1];
  a.id="A:00";
  d.id="B:00";
  a.body.position={4,0,0};
  d.body.position={};
  m.situation.personnel.clear();
  for(auto &p:m.roster) m.situation.personnel.push_back({{},p.id,p.team,"field",true,false});
  Limits k(a.ratings,l.p);
  contact::Player p{a};
  contact::replan(p);
  auto q=p;
  Motor run,other;
  other.stepping=false;
  for(Tick t=0;t<4*second;t+=ms) {
    p.d.spent=q.d.spent=0;
    run.stride(p,t,l,k,{});
    other.stride(q,t,l,k,{});
    check(p.a.body.position==q.a.body.position && p.a.body.velocity==q.a.body.velocity,
          "ground controller changed straight sprint");
  }
  footwork::Steps leg;
  auto first=leg.command(a.body,k,{0,k.top,0,0});
  auto next=leg.command(a.body,k,{1,0,1,1});
  check(first.direction==next.direction && first.drive==next.drive &&
        next.torso==1 && next.gaze==1,"support must hold only feet");

  prism::Core core(m,14);
  auto observation=[&](double yaw,unsigned mask) {
    a.body.torso.angle=yaw;
    prism::Scene scene(m);
    prism::Camera c(d,m.standards);
    prism::Noise noise(m.standards,c.blur);
    prism::Rays rays;
    auto i=scene.index(d.id);
    rays.project(scene,i,c,m.ball.position,noise);
    rays.targets.at(scene.index(a.id)).mask=mask;
    prism::Frame f;
    Random r("CX-H14/visibility");
    prism::expose(f,m,scene,i,0,{},r,c,noise,rays);
    return f;
  };
  {
    auto saved=m.ball;
    auto savedPose=a.body.pose;
    m.ball.position={-20,0,0};
    m.ball.holder=a.id;
    a.body.pose=Pose::Tucked;
    auto occluded=observation(0,prism::Head);
    auto exposed=observation(0,prism::Upper);
    a.body.pose=Pose::Empty;
    m.ball.holder.clear();
    m.ball.velocity={0,0,2};
    m.ball.position[2]=m.ball.material.diameter/2;
    auto other=observation(0,prism::Head);
    check(!occluded.ball && !other.ball && !occluded.seen.at(a.id).carrying &&
          !other.seen.at(a.id).carrying,"D2 hidden carrier or bounce leaked");
    prism::Memory left,right;
    auto lp=core.minds.at(d.id).profiles,rp=lp;
    left.receive(occluded,lp,d,m.standards);
    right.receive(other,rp,d,m.standards);
    check(left==right && !left.landed && left.held.empty(),"D2 hidden possession");
    left.receive(exposed,lp,d,m.standards);
    check(left.held==a.id && !left.landed && left.ball,"visible carry");
    auto floor=other;
    floor.ball.emplace();
    floor.ball->position={4,0,m.ball.material.diameter/2};
    left.receive(floor,lp,d,m.standards);
    check(left.landed && left.held.empty(),"visible turf cancels hold");
    a.body.pose=savedPose;m.ball=saved;
  }
  auto one=observation(-1,prism::Head);
  auto two=observation(1,prism::Head);
  check(one.seen.at(a.id).track==two.seen.at(a.id).track &&
        !one.seen.at(a.id).track.shoulder,"covered chest leaked");
  auto clear=observation(1,prism::Upper);
  check(clear.seen.at(a.id).track.shoulder.has_value(),"missing optical cue");
  auto &mind=core.minds.at(d.id);
  mind.memory.receive(one,mind.profiles,d,m.standards);
  Motor left,right;
  left.action.family=Family::Mark;
  left.action.partner=a.id;
  right=left;
  auto hidden=m;
  hidden.roster[0].body.torso.angle=-1;
  hidden.roster[0].body.velocity={0,k.top,0};
  core.minds.at(a.id).own.play.jobs[a.id].route[second]={4,4,0};
  left.track(core.view(m,d),l,0);
  core.minds.at(a.id).own.play.jobs[a.id].route[second]={4,-4,0};
  right.track(core.view(hidden,d),l,0);
  check(left.action.target==right.action.target &&
        left.command.direction==right.command.direction &&
        left.command.drive==right.command.drive,"private cut or unseen torso leaked");
  // Both roles choose their feet from the same delivered evidence.
  // Swap the attack's private plan, an unseen velocity and a hidden chest.
  for(bool deep:{false,true}) {
    Motor x;
    x.attack=-1;
    x.action.family=deep?Family::Zone:Family::Mark;
    if(deep) x.action.play="deep";
    else x.action.partner=a.id;
    x.feet.remaining=.12;
    auto y=x;
    x.track(core.view(m,d),l,0);
    core.minds.at(a.id).own.play.jobs.clear();
    y.track(core.view(hidden,d),l,0);
    check(x.matching && y.matching && x.cover_id==a.id &&
          x.cover_request==y.cover_request && x.command.mode==y.command.mode &&
          x.command.torso==y.command.torso && x.command.gaze==y.command.gaze &&
          x.command.pace==y.command.pace && x.command.drive==y.command.drive &&
          x.command.direction==y.command.direction,"cover feet used hidden evidence");
    core.minds.at(a.id).own.play.jobs[a.id].route[second]={4,-4,0};
  }
  // Same two delivered sightings. An observed contradiction must
  // increase uncertainty even when the torso is subsequently hidden.
  auto &prior=clear.seen.data.front().second.track;
  prior.shoulder=1;
  prior.velocity={k.top,0,0};
  prior.velocity_variance={};
  mind.memory.receive(clear,mind.profiles,d,m.standards);
  two.at=timing(d.ratings,m.standards).sense;
  auto &later=two.seen.data.front().second.track;
  later.captured=later.updated=two.at;
  later.velocity={0,-k.top,0};
  later.velocity_variance={};
  mind.memory.receive(two,mind.profiles,d,m.standards);
  check(mind.profiles.known.at(a.id).distrust>0 && !mind.memory.tracks.at(a.id).shoulder,
        "failed to learn from a false cue or retained invisible torso");
}
