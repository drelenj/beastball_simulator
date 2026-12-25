#include "drills.hpp"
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
  double rating_probe[3]{};
  int n=0,kept=0,positive=0,wins=0,losses=0;
  double total=0,safe=0;
  for(double rating:{.65,.85,1.})for(double depth:{2.2,2.65,3.1,3.55})
  for(double off:{-.45,0.,.45})for(int foot:{-1,1})for(double trust:{0.,.4,.8}){
    Plan d=plans[0];d.depth=depth;d.width=off;
    auto a=trial(p,d,nullptr,1,trust,true,true,foot,rating);
    auto b=trial(p,d,nullptr,1,trust,false,true,foot,rating);
    if(depth==3.1 && off==0 && foot==-1 && trust==.8)rating_probe[rating<.8?0:rating<.9?1:2]=a.finish;
    double delta=a.gap1-b.gap1;
    sweep<<rating<<','<<depth<<','<<off<<','<<foot<<','<<trust<<','<<a.gap1<<','<<b.gap1
         <<','<<delta<<','<<a.min_gap<<','<<b.min_gap<<','<<a.finish-b.finish<<'\n';
    n++;total+=delta;positive+=delta>0;
    if(std::min(a.min_gap,b.min_gap)>=.60){
      kept++;safe+=delta;wins+=delta>.05;losses+=delta<-.05;
    }
  }
  test(rating_probe[0]!=rating_probe[1] && rating_probe[1]!=rating_probe[2] && rating_probe[0]!=rating_probe[2],"all three sweep ratings change the reference release");
  test(n==216 && kept>0 && kept<n,"paired sweep and proximity screen");
  checks<<passed<<" passed, "<<failed<<" failed\n";
  std::cout<<passed<<" passed, "<<failed<<" failed\n";
  ofstream report("results/sweep.txt");
  report<<"Pairs "<<n<<" | positive "<<positive<<" | mean gap change at 1s "<<total/n<<" m\n"
        <<"Both paths clear 0.60 m "<<kept<<" | mean change "<<safe/kept
        <<" m | gain > 5 cm "<<wins<<" | loss > 5 cm "<<losses<<" | within 5 cm "<<kept-wins-losses<<"\n";
  return failed?1:0;
}
