#include "break.hpp"
#include <map>
int main(){
  auto m=load_match("engine/rules/section13.txt");
  ofstream tr("results/paths.csv"), ref("results/references.csv"), raw("results/trials.csv"),
    report("results/summary.csv"), checks("results/checks.txt");
  int ok=0,failed=0;
  auto check=[&](bool good,string name){
    checks<<(good?"PASS ":"FAIL ")<<name<<'\n';
    if(good)ok++;else failed++;
  };
  check(m.ball.material.diameter==.2 && m.ball.material.mass==.45,"CX ball diameter and mass");
  check(std::abs(m.standards["two_window"]-.168)<1e-8,"Two-hand radius includes ball radius");
  auto larger=m.rules; larger.values["diameter"]=larger["max_diameter"];
  Match alt(larger,m.standards);
  check(alt.standards["two_window"]>m.standards["two_window"] &&
        alt.ball.material.drag>m.ball.material.drag,"Larger diameter affects both drag and hand window");
  tr<<"setup,call,ms,owner";
  for(string i:{"c","w","t","d","e","p"}) tr<<','<<i<<"x,"<<i<<"y,"<<i<<"a";
  tr<<",x,y,z,gain,gap,result\n";
  string schema="hands,setup,call,start_ms,shift_m,wing_m,seed,choice,result,release_ms,catch_ms,end_ms,switch_ms,receiver_depth_m,relative_vx,world_vx,speed_mps,projected_lead_m,catch_gap_m,last_gain_m,last_gap_m,adjustment_m\n";
  ref<<schema;raw<<schema;
  auto row=[](ofstream& out,const Setup& s,BreakCall c,int start,double shift,double wing,int seed,const Stats& z){
    out<<s.name<<','<<names[c]<<','<<start<<','<<shift<<','<<wing<<','<<seed<<','<<names[z.selected]<<','
      <<z.result<<','<<z.release<<','<<z.catch_ms<<','<<z.end<<','<<z.change<<','<<z.depth<<','<<z.rel<<','
      <<z.vx<<','<<z.flight<<','<<z.lead<<','<<z.catch_gap<<','<<z.gain<<','<<z.gap<<','<<z.reach<<'\n';
  };
  report<<"hands,setup,call,start_ms,n,released,caught,entry,reach,cut_pass,miss,drop,motor,timeout,mean_entry_s\n";
  int n=0;
  for(auto s:sets){
    std::map<BreakCall,Stats> base;
    for(auto c:{Keep,Cut,Lead,Trail,ReadBreak,ReadPressure}){
      auto z=simulate(m,s,c,-1,&tr);base[c]=z;ref<<"tracking,";row(ref,s,c,400,0,3.5,-1,z);
      string key=s.name+" "+names[c]+" ";
      check(z==simulate(m,s,c),key+"replay");
      if(c==Lead || c==Trail){
        check(z.release==839 && (c==Lead?(z.rel>0 && z.depth>0):(z.rel<0 && z.depth<0)),key+"release time and direction");
        check(z.change<0 || z.change>=z.release+160,key+"delayed pursuit");
      }
      if(c==ReadBreak || c==ReadPressure)check(z==base[z.selected] && z.result=="entry",key+"matches selected branch and reaches zone");
    }
    if(s.name=="draw"){
      check(base[Lead].result=="entry" && base[Trail].result=="cut_pass","Inside pursuit leaves forward lane");
      check(simulate(m,s,Lead,-1,nullptr,400,0,10).result=="motor","Reject excessive lead power");
      check(simulate(m,s,Lead,-1,nullptr,700).result=="reach","Windup cannot ignore early pressure");
    }
    if(s.name=="wide"){
      check(base[Lead].result=="cut_pass" && base[Lead].catch_ms<0,"Wide defender can deny a pass");
      check(base[Trail].vx>0 && base[Trail].rel<0 && base[Trail].result=="entry","Runner momentum carries trailing pass downfield");
    }
    if(s.name=="split")check(base[Keep].result=="reach" && base[Cut].result=="entry","Plant escapes where straight carry fails");
    for(bool track:{true,false})for(int start:{400,600})for(auto c:{Keep,Cut,Lead,Trail,ReadBreak,ReadPressure}){
      if(!track && start==600)continue;
      if((!track || start==600) && c!=Lead && c!=Trail)continue;
      std::map<string,int> outcomes;
      int caught=0,released=0,count=0;
      double sum=0;
      bool valid=true;
      for(double shift:{-.85,0.,.85})for(double wing:{2.5,3.5,4.5})for(int rep=0;rep<10;rep++){
        int seed=count;
        auto z=simulate(m,s,c,seed,nullptr,start,shift,wing,track);
        raw<<(track?"tracking,":"fixed,");row(raw,s,c,start,shift,wing,seed,z);
        if(rep==0 && wing==3.5 && shift==0)valid&=z==simulate(m,s,c,seed,nullptr,start,shift,wing,track);
        bool pass=z.selected==Lead || z.selected==Trail;
        valid&=(track?z.reach<=.250001:z.reach==0);
        valid&=(z.release<0 || z.release==start+439) && (z.catch_ms<0 || (z.release>=0 && z.catch_ms>z.release));
        valid&=(z.result!="entry" || (z.gap>.95 && z.gain>=22 && (!pass || z.catch_ms>0)));
        valid&=(z.result!="cut_pass" || z.catch_ms<0);
        released+=z.release>=0;caught+=z.catch_ms>=0;outcomes[z.result]++;count++;n++;
        if(z.result=="entry")sum+=z.end*.001;
      }
      check(valid && count==90 && !outcomes["timeout"],(track?"tracking ":"fixed ")+s.name+" "+names[c]+" "+std::to_string(start)+" seeded replay and event invariants");
      report<<(track?"tracking,":"fixed,")<<s.name<<','<<names[c]<<','<<start<<','<<count<<','<<released<<','<<caught;
      for(string k:{"entry","reach","cut_pass","miss","drop","motor","timeout"})report<<','<<outcomes[k];
      report<<',';if(outcomes["entry"])report<<sum/outcomes["entry"];
      report<<std::endl;
    }
  }
  // Explore unseen combinations of marker width, pressure, pursuit and depth.
  // Each strategy sees the same start and launch streams.
  for(int batch=0;batch<2;batch++){
  string testname=batch?"holdout":"mixed";
  ofstream mix("results/"+testname+".csv");
  mix<<"seed,stop_y,cover_y,chase_y,mark,shift_m,wing_m,choice,pressure_choice,keep,cut,lead,trail,read,pressure\n";
  Random layout(67000+batch);
  int success[6]{},possible=0;
  bool agrees=true;
  for(int i=0;i<120;i++){
    Setup s{"mixed",.5-5*layout.random(),-3-6*layout.random(),1+5*layout.random(),layout.random()<.5};
    double shift=4*layout.random()-2, wing=1.5+4*layout.random();
    Stats runs[6];
    bool any=false;
    for(auto c:{Keep,Cut,Lead,Trail,ReadBreak,ReadPressure}){
      auto z=simulate(m,s,c,100+batch*120+i,nullptr,400,shift,wing);
      runs[c]=z; n++;
      if(z.result=="entry"){success[c]++;any=true;}
    }
    possible+=any;
    agrees&=runs[ReadBreak]==runs[runs[ReadBreak].selected];
    agrees&=runs[ReadPressure]==runs[runs[ReadPressure].selected];
    mix<<100+batch*120+i<<','<<s.stop_y<<','<<s.cover_y<<','<<s.chase_y<<','<<s.mark<<','<<shift<<','<<wing<<','<<names[runs[ReadBreak].selected]<<','<<names[runs[ReadPressure].selected];
    for(auto& z:runs)mix<<','<<z.result;
    mix<<'\n';
  }
  check(agrees,testname+" reads match chosen actions");
  for(auto c:{Keep,Cut,Lead,Trail,ReadBreak,ReadPressure})checks<<names[c]<<" "<<testname<<" entries "<<success[c]<<"/120\n";
  checks<<"At least one branch enters in "<<possible<<"/120 "<<testname<<" starts\n";
  }
  checks<<ok<<" passed, "<<failed<<" failed\n";
  std::cout<<n<<" runs, "<<ok<<" checks passed, "<<failed<<" failed\n";
  return failed?1:0;
}
