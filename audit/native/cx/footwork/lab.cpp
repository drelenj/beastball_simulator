#include "footwork.hpp"
#include <fstream>
#include <sstream>
#include <iostream>
#include <iomanip>
#include <deque>
using namespace footwork;
using std::string;
using std::ofstream;
Rules read_standards(const string& path) {
  std::ifstream f(path);
  if(!f)throw std::runtime_error("Cannot open "+path);
  Rules p;
  for(string line;std::getline(f,line);) {
    line=line.substr(0,line.find('#'));
    auto eq=line.find('=');
    if(eq==string::npos)continue;
    std::istringstream keys(line.substr(0,eq)),vals(line.substr(eq+1));
    for(string key;keys>>key;){
      double val;
      if(!(vals>>val)) throw std::runtime_error("Bad standard "+key);
      p.values[key]=val;
    }
  }
  return p;
}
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
struct Look {double x,y,vx,vy,chest;};
// Experimental isolated mark. Only uses delayed, sampled runner observations.
// No access to the runner's target, play clock, route, next foot or future state.
struct Reader {
  Timing time;
  int next=0;
  std::deque<std::pair<int,Aim>> pending;
  Look last{};
  Aim active{0,0,180*rad,180*rad,Mode::Back};
  double trust;
  Reader(const Rules&p,double r,double trust):time(timing(card(r),p)),trust(trust){}
  Aim read(int tick,const Body& b,const Body& a) {
    if(tick%(time.sense/ms)==0)
      last={a.position[0],a.position[1],a.velocity[0],a.velocity[1],a.torso.angle};
    if(tick>=next){
      next+=time.cadence/ms;
      double dx=last.x-b.position[0], dy=last.y-b.position[1];
      bool square=dx < -1.1 && speed(b)<5 && last.vx>=0;
      double chest_weight=square?trust:0.;
      double lateral=last.vy*(1-chest_weight)+
        chest_weight*std::sin(last.chest)*std::max(3.,std::hypot(last.vx,last.vy));
      double px=dx+.37*last.vx+(square?2.5:0.);
      double py=dy+.38*lateral;
      // Preserve outside leverage while running shoulder to shoulder.
      if(!square && std::abs(dx)<2 && std::abs(dy)<1.7 && last.vx>3 &&
          b.velocity[0]>4 && std::abs(last.vy)<.8)py+=std::copysign(1.05,-dy);
      double dir=std::atan2(py,px);
      double want=std::min(square?4.6:10.3,std::hypot(px,py)*3.6);
      if(speed(b)>1.4 && std::abs(yaw(dir-b.travel.angle))>65*rad)
        want=std::min(1.35,want);
      double chest=square?std::atan2(dy,dx):dir;
      pending.push_back({tick+int(time.reaction/ms),{dir,want,chest,chest,
          square?Mode::Shuffle:Mode::Forward}});
    }
    while(!pending.empty()&&pending.front().first<=tick){
      active=pending.front().second;pending.pop_front();
    }
    return active;
  }
};
struct Plan {string name; int ms_end; double speed,depth,width,def_speed;};
const Plan plans[]={{"release",2050,0,3.1,0,0},{"return",2440,7.6,-.55,1.25,7.5},
                    {"bend",2630,7.8,3.7,-.9,0},{"glance",2050,3.8,-1.1,-1.05,3.7}};
Aim script(const string& name,int t,const Actor& a,int mirror,bool sell,bool preview) {
  auto steer=[&](double d,double v){return run(mirror*d,v);};
  if(name=="release"){
    if(t<490) {
      Aim j=steer(9,t<300?2.9:1.9);
      if(sell&&t>=80)j.chest=j.eyes=mirror*53*rad;
      return j;
    }
    if(t<1030)return steer(-54,10);
    return steer(0,10);
  }
  if(name=="return"){
    double x=a.b.position[0];
    if(x<4.85 && std::abs(a.b.travel.angle)<1.e-9){
      double pace=preview?approach(7.6,1.55,5.-x,speed(a.b),a.k.brake,
                          a.feet.style.quick+(a.feet.style.long_step-a.feet.style.quick)*speed(a.b)/a.k.top):7.6;
      return steer(0,pace);
    }
    Aim turn=steer(-158, std::abs(a.b.travel.angle)<125*rad?1.65:9.7);
    turn.eyes=-mirror*176*rad;
    return turn;
  }
  if(name=="bend"){
    if(t<310)return steer(0,7.8);
    if(t<1250)return steer(42,8.7);
    return steer(-22,9.6);
  }
  Aim j=steer(0,10);
  if(t>=810 && t<1630)j.eyes=mirror*130*rad;
  return j;
}
double dist(const Actor& a,const Actor& b) {
  return std::hypot(a.b.position[0]-b.b.position[0],a.b.position[1]-b.b.position[1]);
}
struct Result{
  double min_gap=1e9,gap1=0,closest_t=0,peak_x=0,finish=0,min_speed=1e9;
  double dx1=0,dy1=0,reversed=-1;
  Body end{};
};
void trace(ofstream& f,const Actor&a){
  auto& b=a.b;
  f<<','<<b.position[0]<<','<<b.position[1]<<','<<speed(b)<<','<<b.travel.angle/rad
   <<','<<b.torso.angle/rad<<','<<b.gaze.angle/rad<<','<<a.feet.support<<','<<a.feet.count
   <<','<<a.feet.held.pace<<','<<a.feet.authority;
}
Result trial(const Rules&p,Plan plan,ofstream* log=nullptr,int mirror=1,double trust=.8,
             bool sell=true,bool preview=true,int foot=-1,double rate=.85){
  bool chase=plan.def_speed>0;
  Actor a(p,rate,0,0,plan.speed,0,mirror*foot),
        b(p,rate,plan.depth,mirror*plan.width,plan.def_speed,0,mirror);
  if(!chase)b.b.travel.angle=b.b.gaze.angle=b.b.torso.angle=mirror*180*rad;
  Reader player(p,rate,trust);
  player.active=run(chase?0:mirror*180,plan.def_speed);
  Result r;
  for(int i=0;i<=plan.ms_end;i++){
    if(log&&i%10==0){
      *log<<plan.name<<','<<i;
      trace(*log,a);trace(*log,b);
      *log<<','<<dist(a,b)<<'\n';
    }
    if(dist(a,b)<r.min_gap){r.min_gap=dist(a,b);r.closest_t=i*.001;}
    if(i==1000){r.gap1=dist(a,b);r.dx1=b.b.position[0]-a.b.position[0];
      r.dy1=b.b.position[1]-a.b.position[1];}
    r.peak_x=std::max(r.peak_x,a.b.position[0]);
    r.min_speed=std::min(r.min_speed,speed(a.b));
    if(r.reversed<0&&a.b.velocity[0]<0)r.reversed=i*.001;
    if(i==plan.ms_end)break;
    auto decision=player.read(i,b.b,a.b);
    a.step(script(plan.name,i,a,mirror,sell,preview));b.step(decision);
  }
  r.end=a.b;
  r.finish=dist(a,b);
  return r;
}
int main(int argc,char**argv){
  auto p=read_standards(argc>1?argv[1]:"engine/rules/physical-v2.txt");
  if(p["tick_us"]!=1000)throw std::runtime_error("requires 1 ms CX clock");
  ofstream f("results/traces.csv"),summary("results/summary.csv");
  f<<"drill,ms";
  for(string s:{"r","d"})for(string key:{"x","y","speed","travel","chest","gaze","foot","step","target","authority"})f<<','<<s<<'_'<<key;
  f<<",gap\n"<<std::fixed<<std::setprecision(6);
  summary<<"drill,variant,closest_m,closest_s,gap_1s_m,dy_1s_m,peak_x_m,reverse_s,end_gap_m,min_speed_mps\n";
  auto record=[&](Plan d,string label,Result r){
    summary<<d.name<<','<<label<<','<<r.min_gap<<','<<r.closest_t<<','<<r.gap1<<','<<r.dy1
           <<','<<r.peak_x<<','<<r.reversed<<','<<r.finish<<','<<r.min_speed<<'\n';
  };
  for(auto d:plans)record(d,"reference",trial(p,d,&f));
  record(plans[0],"no_sell",trial(p,plans[0],nullptr,1,.8,false));
  record(plans[0],"read_velocity",trial(p,plans[0],nullptr,1,0));
  record(plans[0],"opposite_foot",trial(p,plans[0],nullptr,1,.8,true,true,1));
  record(plans[1],"late_brake",trial(p,plans[1],nullptr,1,.8,true,false));
  ofstream checks("results/checks.txt");
  int passed=0,failed=0;
  auto test=[&](bool ok,string label){
    checks<<(ok?"PASS  ":"FAIL  ")<<label<<'\n';
    ok?++passed:++failed;
  };
  for(auto d:plans){
    auto a=trial(p,d),b=trial(p,d,nullptr,-1),repeat=trial(p,d);
    test(a.end.position==repeat.end.position && a.finish==repeat.finish,d.name+" repeatability");
    test(std::abs(a.end.position[0]-b.end.position[0])<1e-7 &&
         std::abs(a.end.position[1]+b.end.position[1])<1e-7 &&
         std::abs(a.finish-b.finish)<1e-7,d.name+" mirror with mirrored supports");
    test(a.min_gap>.60,d.name+" reference stays outside 0.60 m screening distance");
  }
  Actor base(p,.85,0,0,0,0);
  Body straight=base.b;
  for(int t=0;t<2500;t++){
    base.step(run(0,10.3));
    cx::move(straight,base.k,{});
  }
  test(base.b.position==straight.position,"straight sprint matches unwrapped CX");
  Actor hold(p,.85,0,0,6,0);
  hold.step(run(0,6));hold.step(run(90,6));
  test(hold.b.velocity[1]==0 && hold.b.torso.angle>0,"chest changes during committed step");
  for(int t=0;t<240;t++)hold.step(run(90,6));
  test(hold.b.velocity[1]>0 && hold.b.velocity[0]>0,"turn develops after support switch");
  Actor glance(p,.85,0,0,3.8,0);
  double gaze=0;
  for(int i=0;i<2050;i++){
    glance.step(script("glance",i,glance,1,true,true));
    gaze=std::max(gaze,glance.b.gaze.angle);
  }
  test(gaze>129*rad && glance.b.position[1]==0,"glance without lane drift");
  auto early=trial(p,plans[1]),late=trial(p,plans[1],nullptr,1,.8,true,false);
  test(early.peak_x<late.peak_x && early.peak_x<5.6 && early.reversed>0 &&
       early.reversed<late.reversed,"planned brake tightens comeback");
  auto bend=trial(p,plans[2]);
  test(bend.min_speed>plans[2].speed*.8 && bend.end.velocity[1]<0 &&
       bend.end.position[1]>2,"two linked turns retain at least 80 percent of starting speed");
  auto ref=trial(p,plans[0]),quiet=trial(p,plans[0],nullptr,1,.8,false);
  auto read=trial(p,plans[0],nullptr,1,0);
  test(ref.end.position==read.end.position && ref.gap1>read.gap1,"reader changes gap without changing runner");
  test(ref.dy1>quiet.dy1 && ref.end.position[1]<0,"reference sells left and exits right");
  auto foot=trial(p,plans[0],nullptr,1,.8,true,true,1);
  test(std::abs(foot.min_gap-ref.min_gap)>.05,"opposite first support changes clearance");
  Actor fast(p,1.,0,0,7.,0.),slow(p,.6,0,0,7.,0.);
  for(int i=0;i<300;i++){fast.step(run(0,0));slow.step(run(0,0));}
  test(speed(fast.b)<speed(slow.b),"deceleration rating changes stopping");
  Reader observer(p,.85,.8);
  Actor mark(p,.85,2,0,0,0),target(p,.85,0,0,4,0);
  bool delay=true;
  for(int i=0;i<observer.time.reaction/ms;i++)
    delay&=observer.read(i,mark.b,target.b).pace==0;
  test(delay && observer.read(observer.time.reaction/ms,mark.b,target.b).pace>0,
       "first defender response obeys CX latency");

  ofstream sweep("results/paired.csv");
  sweep<<"rating,depth_m,offset_m,first_foot,trust,sell_gap_1s,plain_gap_1s,delta_m,sell_nearest_m,plain_nearest_m,delta_end_m\n";
  int n=0,kept=0,positive=0,wins=0,losses=0;
  double total=0,safe=0;
  for(double rating:{.65,.85,1.})for(double depth:{2.2,2.65,3.1,3.55})
  for(double off:{-.45,0.,.45})for(int foot:{-1,1})for(double trust:{0.,.4,.8}){
    Plan d=plans[0];d.depth=depth;d.width=off;
    auto a=trial(p,d,nullptr,1,trust,true,true,foot,rating);
    auto b=trial(p,d,nullptr,1,trust,false,true,foot,rating);
    double delta=a.gap1-b.gap1;
    sweep<<rating<<','<<depth<<','<<off<<','<<foot<<','<<trust<<','<<a.gap1<<','<<b.gap1
         <<','<<delta<<','<<a.min_gap<<','<<b.min_gap<<','<<a.finish-b.finish<<'\n';
    n++;total+=delta;positive+=delta>0;
    if(std::min(a.min_gap,b.min_gap)>=.60){
      kept++;safe+=delta;wins+=delta>.05;losses+=delta<-.05;
    }
  }
  test(n==216 && kept>0 && kept<n,"paired sweep and proximity screen");
  checks<<passed<<" passed, "<<failed<<" failed\n";
  std::cout<<passed<<" passed, "<<failed<<" failed\n";
  ofstream report("results/sweep.txt");
  report<<"Pairs "<<n<<" | positive "<<positive<<" | mean gap change at 1s "<<total/n<<" m\n"
        <<"Both paths clear 0.60 m "<<kept<<" | mean change "<<safe/kept
        <<" m | gain > 5 cm "<<wins<<" | loss > 5 cm "<<losses<<" | within 5 cm "<<kept-wins-losses<<"\n";
  return failed?1:0;
}
