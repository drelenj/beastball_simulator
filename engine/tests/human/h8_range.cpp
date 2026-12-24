// Standing, zero spin, Earth flight. At each observed launch and target
// height maximize horizontal distance to the descending height crossing.
// Informational envelope only. Rebounds may continue well beyond this.
#include "../air/lab.hpp"
using namespace lab;
int main(int argc, char **argv) {
  if(argc!=2) return 2;
  auto m=load_match(argv[1]);
  Flight law(m);
  auto athlete=prototype(m);
  double from,to,rating;
  while (std::cin>>from>>to>>rating) {
    athlete.ratings.set(Rating::ThrowPower,rating);
    const auto speed=Throwing{m.standards}.cap(athlete,Style::Over);
    auto range=[&](double angle) {
      State state{{0,0,from},scale(direction(0,angle),speed),{}};
      for (;;) {
        auto next=law.free(state,law.dt);
        if(next.p[2]<=to && next.v[2]<0)
          return state.p[0]+(next.p[0]-state.p[0])*(state.p[2]-to)/
                            (state.p[2]-next.p[2]);
        state=next;
      }
    };
    double lo=0,hi=m.standards["up_deg"]*std::numbers::pi/180;
    for(int i=0;i<36;++i) {
      double third=(hi-lo)/3;
      if(range(lo+third)<range(hi-third)) lo+=third;
      else hi-=third;
    }
    std::cout<<std::setprecision(12)<<range((lo+hi)/2)<<'\n';
  }
}
