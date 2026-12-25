#include "attacks.hpp"
#include <map>
int main(){
  auto m=load_match("engine/rules/section13.txt");
  ofstream f("results/paths.csv"), ss("results/references.csv"), raw("results/replicates.csv"),
     checks("results/checks.txt"), report("results/sweep.csv");
  int ok=0,fail=0;
  auto test=[&](bool b,string label){
    checks<<(b?"PASS ":"FAIL ")<<label<<'\n';
    if(b)++ok;else ++fail;
  };
  f<<"drill,ms,stage,px,py,pz,rx,ry,rz,bx,by,bz,kx,ky,kz,x,y,z,result,points\n";
  ss<<"drill,condition,result,points,pass_peak_m,catch_ms,catch_lift_m,shot_ms,release_lift_m,release_z,range_m,speed_mps,end_ms,end_x,end_y,end_z,keeper_drift_m\n";
  raw<<"drill,condition,seed,result,caught,shot,points,pass_peak_m,trigger_error_m,keeper_drift_m\n";
  report<<"drill,condition,n,caught,shots,goals,points,pass_miss,pass_cut,drop,outside_motor,blocked,saved,wide,floor\n";
  constexpr int N=100;
  bool bounds=true,complete=true,causal=true;
  for(auto d:drills){
    bool feed=d.pass_ms>=0;
    for(string cond:{"nominal","feet","ground","early","late","offset"}){
      if(!feed && cond=="feet")continue;
      if(cond=="offset" && d.key!="centre")continue;
      auto q=d;
      Option o;
      o.lead=cond!="feet";o.jump=cond!="ground";
      o.timing=cond=="early"?-100:cond=="late"?100:0;
      if(cond=="offset"){q.target_y=-1.85;q.target_z=2.05;}
      if(cond=="ground" && d.key=="wall")q.key="flat";
      auto a=play(m,q,o,cond=="nominal" || q.key=="flat"?&f:nullptr);
      ss<<d.key<<','<<cond<<','<<a.result<<','<<a.points<<','<<a.pass_peak<<','<<a.caught<<','<<a.catch_lift
        <<','<<a.shot<<','<<a.shot_lift<<','<<a.shot_height<<','<<a.range<<','<<a.shot_speed<<','<<a.end
        <<','<<a.final[0]<<','<<a.final[1]<<','<<a.final[2]<<','<<a.keeper_drift<<'\n';
      if(cond=="nominal"){
        auto b=play(m,q,o);
        test(a.final==b.final && a.result==b.result && a.end==b.end,q.key+" exact replay");
        test(a.shot_lift>0 && a.shot_height>2.5,q.key+" shot released airborne");
        test(a.keeper_drift<.05,q.key+" keeper stays within 5 cm of starting depth");
        if(feed)test(a.caught>q.pass_ms && a.shot>=a.caught+439,q.key+" controlled pass before shot load and action complete");
        if(d.key=="wing")test(a.pass_peak>3 && a.catch_lift>.3 && a.points==2,"lob, airborne catch, release and 2 point finish");
        if(d.key=="seam")test(a.catch_lift==0 && a.points==2,"moving reception, then takeoff and close finish");
        if(d.key=="wall")test(a.range>10 && a.points==3,"jump clears block for three");
        if(d.key=="centre")test(a.result=="saved" && a.points==0,"keeper stops central attempt");
      }
      if(cond=="feet")test(a.caught<0 && a.shot<0,d.key+" aiming at current position misses moving hands");
      if(q.key=="flat")test(a.result=="blocked" && a.points==0,"same shot from ground intercepted by raised block");
      if(cond=="offset")test(a.result=="goal","high outside target clears central keeper");
      std::map<string,int> n;int caught=0,shots=0,pts=0;
      for(int j=0;j<N;j++){
        o.seed=j;
        auto r=play(m,q,o);
        if(j==19 && cond=="nominal"){
          auto other=play(m,q,o);
          test(r.result==other.result && r.final==other.final,q.key+" seeded repeat");
        }
        raw<<d.key<<','<<cond<<','<<j<<','<<r.result<<','<<(r.caught>=0)<<','<<(r.shot>=0)<<','<<r.points
           <<','<<r.pass_peak<<','<<(r.min_error==100?-1:r.min_error)<<','<<r.keeper_drift<<'\n';
        ++n[r.result];caught+=r.caught>=0;shots+=r.shot>=0;pts+=r.points;
        bounds &= std::isfinite(norm(r.final)) && r.keeper_drift<.05 && (r.points>0)==(r.result=="goal");
        causal &= !feed || r.shot<0 || (r.caught>0 && r.shot>=r.caught+439);
        complete &= r.result!="timeout";
      }
      report<<d.key<<','<<cond<<','<<N<<','<<caught<<','<<shots<<','<<n["goal"]<<','<<pts;
      for(auto key:{"pass_miss","pass_cut","drop","outside_motor","blocked","saved","wide","floor"})report<<','<<n[key];
      report<<'\n';
    }
  }
  test(bounds,"all finite, points follow goals and keeper holds depth");
  test(complete,"every trial resolves");
  test(causal,"no pass-dependent shot before catch plus motor delay");
  double y=m.field.width/2;
  test(goal(m.field,y,2.90,.10) && !goal(m.field,y,2.91,.10),"whole ball under crown");
  test(!goal(m.field,y+2.5,2.,.10) && goal(m.field,y+2.5,1.,.10),"curved goal excludes upper corner");
  test(!goal(m.field,y,.09,.10),"ball clears ground");
  for(auto [distance,value]:{std::pair{2.99,7},{3.,2},{10.,3},{20.,4}}){
    Credit cr{"A","r",world(m,{-distance,0,2}),0};
    test(cr.score(m,ms,1,false).state.at("points")==value,"scoring band at "+std::to_string(distance)+" m");
  }
  test(f&&ss&&report&&raw,"output streams valid");
  checks<<ok<<" passed, "<<fail<<" failed\n";
  std::cout<<ok<<" passed, "<<fail<<" failed\n";
  return fail?1:0;
}
