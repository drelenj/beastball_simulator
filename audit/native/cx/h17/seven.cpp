// Auxiliary comparison to the 7 m handball accuracy study. All trials
// have a given target. Repeat identical launches changing only angular error.
#include "spot.hpp"
using namespace labs6;
int main() {
  auto m = load_match("engine/rules/section13.txt");
  League l(m, "engine/rules/epv-v2.txt");
  auto a = athlete(m, "A");
  Throwing arm{l.p};
  a.body.pose = Pose::Loaded;
  const double z = 1.4 - arm.release_arm(a.body, Style::Over, false).tip[2];
  std::cout << "approach_m_s,accuracy,throws,mean_radial_m,sd_m,aim_only_m,speed_only_m,launch_m_s,floor\n";
  for (double v : {0.,4.25}) {
    a.body.velocity = {v,0,0};
    const auto solved = spot::Inverse{l.flight,arm,a,{7,0,z},{},1.,Style::Over}.solve();
    check(solved.solved, "7 m");
    for (int r=5; r<=10; ++r) {
      a.ratings.set(Rating::ThrowAccuracy, r/10.);
      double sum=0,sq=0,aim=0,pace=0,speed=0;
      int floors=0;
      constexpr int n=512;
      for (int i=0; i<n; ++i) {
        Cycle rng(i+1), isolated(i+1);
        auto b = a;
        auto q = solved.request;
        auto wind = Windup::begin(b,q,0,arm);
        auto shot = wind.finish(b,wind.release,arm,rng);
        check(bool(shot), "release");
        const auto goal = add(shot->point,{7,0,z});
        auto radial = [&](State s) {
          return spot::arrive(l.flight,s,goal,{});
        };
        auto actual = radial(shot->ball());
        double miss = norm(actual.miss);
        sum += miss;
        sq += miss*miss;
        floors += actual.floor;
        speed += norm(shot->world);
        aim += norm(radial(arm.launch(a,q,&isolated.stream("throw.aim",a.id)).ball()).miss);
        pace += norm(radial(arm.launch(a,q,nullptr,&isolated.stream("throw.touch",a.id)).ball()).miss);
      }
      std::cout << v << ',' << r/10. << ',' << n << ',' << sum/n << ','
                << std::sqrt((sq-sum*sum/n)/(n-1)) << ',' << aim/n << ','
                << pace/n << ',' << speed/n << ',' << floors << '\n';
    }
  }
}
