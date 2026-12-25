#include "drills.hpp"
#include "coverage.hpp"
using namespace coverage;
struct Scores {
  double nearest=1e6,final_gap=0,mean_gap=0,band=0,peak=0,reverse=-1;
  Body end{};
  int phases=0;
  bool valid=true;
};
Scores play(const Rules&p,Plan d,bool baseline=false,int mirror=1,double rate=.85,
            int first=-1,ofstream* log=nullptr,CoverTuning cfg={},bool sell=true,double trust=.8){
  bool moving=d.def_speed>0;
  Actor a(p,rate,0,0,d.speed,0,mirror*first),
        b(p,rate,d.depth,d.width*mirror,d.def_speed,0,mirror);
  if(!moving)b.b.travel.angle=b.b.torso.angle=b.b.gaze.angle=mirror*180*rad;
  Reader old(p,rate,trust);
  old.active=run(moving?0:mirror*180,d.def_speed);
  Cover cover(old.time,mirror*(d.width<0?-1:1),moving,old.active,mirror*d.width,cfg);
  Scores r;
  for(int t=0;t<=d.ms_end;++t){
    double gap=dist(a,b);
    r.nearest=std::min(r.nearest,gap);
    r.peak=std::max(r.peak,b.b.position[0]);
    if(b.b.velocity[0]<-.05 && r.reverse<0)r.reverse=.001*t;
    if(t>0){
      r.mean_gap+=gap/d.ms_end;
      r.band+=(gap>=.60 && gap<=2.)/double(d.ms_end);
    }
    if(t==d.ms_end){r.final_gap=gap;r.end=b.b;}
    Sample s{a.b.position[0],a.b.position[1],a.b.velocity[0],a.b.velocity[1]};
    Order o=baseline?Order{Phase::Square,old.read(t,b.b,a.b)}:
       cover.step(t,b.b,b.k,cover.sense(t)?&s:nullptr);
    r.phases|=1<<int(o.phase);
    if(log && t%10==0){
      *log<<d.name<<','<<t;
      trace(*log,a);trace(*log,b);
      *log<<','<<gap<<','<<int(o.phase)<<','<<label(o.phase)<<','<<o.seen_ms<<','<<o.read_ms<<'\n';
    }
    if(t==d.ms_end)break;
    auto prev=b.b;
    a.step(d.name=="vertical"?run(0,10):script(d.name,t,a,mirror,sell,true));b.step(o.aim);
    r.valid &= std::isfinite(gap) && std::abs(speed(b.b)-speed(prev))<=.001*std::max(b.k.drive,b.k.brake)+1e-7
      && speed(b.b)<b.k.top+1e-7 && std::abs(yaw(b.b.torso.angle-prev.torso.angle))<=b.k.torso*.001+1e-8
      && std::hypot(b.b.position[0]-prev.position[0],b.b.position[1]-prev.position[1])<=b.k.top*.001+1e-8
      && (o.read_ms<0 || (t-o.read_ms>=old.time.reaction/ms && o.seen_ms<=o.read_ms));
  }
  return r;
}
int main(int argc,char**argv){
  auto p=read_standards(argc>1?argv[1]:"engine/rules/physical-v2.txt");
  ofstream f("results/defense_traces.csv");
  f<<"drill,ms";
  for(string s:{"r","d"})for(string key:{"x","y","speed","travel","chest","gaze","foot","step","target","authority"})f<<','<<s<<'_'<<key;
  f<<",gap,phase,label,seen_ms,read_ms\n"<<std::fixed<<std::setprecision(6);
  if(p["tick_us"]!=1000)throw std::runtime_error("requires a 1 ms CX clock");
  ofstream testfile("results/defense_checks.txt"),summary("results/defense_summary.csv"),
           pairs("results/defense_pairs.csv"),probe("results/vertical_probe.csv");
  int passed=0,failed=0;
  auto test=[&](bool ok,string name){
    testfile<<(ok?"PASS  ":"FAIL  ")<<name<<'\n';
    ok?++passed:++failed;
  };
  summary<<"drill,controller,nearest_m,mean_m,end_m,fraction_0.60_to_2m,def_max_x_m,first_vx_below_minus_0.05_s\n";
  auto record=[&](string d,string who,Scores r){
    summary<<d<<','<<who<<','<<r.nearest<<','<<r.mean_gap<<','<<r.final_gap<<','<<r.band<<','<<r.peak<<','<<r.reverse<<'\n';
  };
  for(auto d:plans){
    auto a=play(p,d,false,1,.85,-1,&f),m=play(p,d,false,-1),r=play(p,d);
    record(d.name,"cover",a);record(d.name,"reader",play(p,d,true));
    record(d.name,"reader_no_chest",play(p,d,true,1,.85,-1,nullptr,{},true,0.));
    auto late=CoverTuning{};late.open_lead=0;
    record(d.name,"cover_no_lead",play(p,d,false,1,.85,-1,nullptr,late));
    test(a.valid && a.nearest>=.60,d.name+" motion limits, observation delay and clearance screen");
    test(a.end.position==r.end.position && a.mean_gap==r.mean_gap && a.phases==r.phases,d.name+" exact repeat");
    test(std::abs(a.end.position[0]-m.end.position[0])<1e-7 && std::abs(a.end.position[1]+m.end.position[1])<1e-7
      && std::abs(a.mean_gap-m.mean_gap)<1e-7 && std::abs(a.nearest-m.nearest)<1e-7,d.name+" mirror with swapped supports");
    test(a.end.position!=play(p,d,true).end.position,d.name+" controller influences defender path");
    auto has=[&](Phase ph){return bool(a.phases&(1<<int(ph)));};
    if(d.name=="release")test(has(Phase::Pedal)&&has(Phase::Shuffle)&&has(Phase::Open),"backpedal, shuffle and turn requested");
    if(d.name=="return")test(has(Phase::Brake)&&has(Phase::Drive)&&a.reverse>1.365,"brake and drive after runner reverses");
    if(d.name=="bend")test(has(Phase::Open)&&has(Phase::Recover),"fast approach triggers opening and recovery");
    if(d.name=="glance")test(std::abs(a.end.position[1]+.98)<.1,"stays on chosen shoulder through gaze fake");
  }
  auto tm=timing(card(.85),p);
  Actor self(p,.85,3,0,0,180);
  Cover one(tm,1,false,run(180,0),0),two=one;
  Sample straight{0,0,3,0},cut{0,.2,3,3};
  bool causal=true,diverged=false;
  for(int t=0;t<=tm.cadence/ms+tm.reaction/ms;t++){
    auto a=one.step(t,self.b,self.k,&straight);
    auto b=two.step(t,self.b,self.k,t<100?&straight:&cut);
    bool same=a.phase==b.phase && a.aim.heading==b.aim.heading && a.aim.pace==b.aim.pace && a.aim.eyes==b.aim.eyes;
    if(t<tm.cadence/ms+tm.reaction/ms)causal&=same;else diverged=!same;
    if(t<tm.reaction/ms)causal&=a.read_ms<0;
  }
  test(causal && diverged,"changed sighting only affects commands at next cadence plus latency");
  auto straightplan=plans[3];straightplan.name="vertical";
  test(play(p,plans[3]).end.position==play(p,straightplan).end.position,"same leg motion with different gaze produces identical defense");
  pairs<<"drill,rating,depth_m,width_m,runner_foot,reader_min,cover_min,reader_mean,cover_mean,reader_end,cover_end,reader_band,cover_band\n";
  int n=0,clear=0;bool valid=true;
  for(auto d:plans)for(double rate:{.65,.85,1.})for(double depth:{-.45,0.,.45})
  for(double width:{-.35,0.,.35})for(int foot:{-1,1}){
    auto q=d;q.depth+=depth;q.width+=width;
    auto o=play(p,q,true,1,rate,foot),a=play(p,q,false,1,rate,foot);
    valid &= a.valid && o.valid;
    clear+=std::min(o.nearest,a.nearest)>=.60;
    pairs<<q.name<<','<<rate<<','<<q.depth<<','<<q.width<<','<<foot<<','<<o.nearest<<','<<a.nearest
         <<','<<o.mean_gap<<','<<a.mean_gap<<','<<o.final_gap<<','<<a.final_gap<<','<<o.band<<','<<a.band<<'\n';
    ++n;
  }
  test(n==216 && clear>0 && clear<n,"paired cases include both screened and retained paths");
  test(valid,"all paired trials respect motion and observation bounds");
  probe<<"depth_m,runner_speed,cover_min,cover_end,cover_mean,cover_band\n";
  bool good=true,positive=true;
  for(double depth:{3.,4.,5.,6.,7.})for(double v:{0.,2.,4.,6.}){
    Plan d={"vertical",3000,v,depth,-1.1,0};
    auto a=play(p,d);
    probe<<depth<<','<<v<<','<<a.nearest<<','<<a.final_gap<<','<<a.mean_gap<<','<<a.band<<'\n';
    good &= a.valid;positive &= a.reverse<0;
  }
  test(good,"twenty vertical approach probes respect movement limits");
  test(positive,"no retreat toward the approaching runner in vertical probes");
  test(bool(f && summary && pairs && probe),"result streams writable");
  testfile<<passed<<" passed, "<<failed<<" failed\n";
  std::cout<<passed<<" passed, "<<failed<<" failed\n";
  return failed?1:0;
}
