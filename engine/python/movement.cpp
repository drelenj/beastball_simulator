#include "cx/motion.hpp"
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
namespace py = pybind11;
using namespace cx;
struct Trial {
  Body b;
  Limits limits;
  Timing clocks;
  Trial(const Match &m, std::map<Rating, double> profile, double speed,
        double standing)
      : limits(make(profile), m.standards),
        clocks(timing(make(profile), m.standards)) {
    b.velocity[0] = speed;
    b.standing_reach = standing;
    b.hand_height.fill(standing);
  }
  static Ratings make(const std::map<Rating, double> &profile) {
    Ratings r;
    for (auto [k, v] : profile)
      r.set(k, v);
    return r;
  }
  std::vector<double> advance(int n, double heading, double torso, double gaze,
                              double drive, int mode, bool jump) {
    if (n < 0 || mode < 0 || mode > 2)
      throw std::invalid_argument("trial inputs");
    for (int i = 0; i < n; i++)
      move(b, limits,
           {heading, torso, gaze, Mode(mode), drive, jump && i == 0});
    return {b.position[0],   b.position[1], b.position[2],  b.velocity[0],
            b.velocity[1],   b.velocity[2], b.travel.angle, b.torso.angle,
            b.gaze.angle,    b.travel.rate, b.torso.rate,   b.gaze.rate,
            b.hand_height[0]};
  }
};
void bind_movement(py::module_ &m) {
  py::class_<Trial>(m, "Trial")
      .def(py::init<const Match &, std::map<Rating, double>, double, double>())
      .def("advance", &Trial::advance)
      .def_property_readonly("timing_us", [](const Trial &t) {
        auto a = t.clocks;
        return std::array<Tick, 4>{a.sense, a.cadence, a.reaction,
                                   a.latest_lead};
      });
}
