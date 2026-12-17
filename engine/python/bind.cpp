#include "cx/motion.hpp"
#include "cx/random.hpp"
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
namespace py = pybind11;
using namespace cx;
void bind_movement(py::module_ &);
PYBIND11_MODULE(_cx, m) {
  bind_movement(m);
  py::enum_<Rating>(m, "Rating")
      .value("Speed", Rating::Speed)
      .value("Acceleration", Rating::Acceleration)
      .value("Deceleration", Rating::Deceleration)
      .value("Agility", Rating::Agility)
      .value("Strength", Rating::Strength)
      .value("Balance", Rating::Balance)
      .value("Jump", Rating::Jump)
      .value("ThrowPower", Rating::ThrowPower)
      .value("Stamina", Rating::Stamina)
      .value("Durability", Rating::Durability)
      .value("Injury", Rating::Injury)
      .value("Vision", Rating::Vision)
      .value("Awareness", Rating::Awareness)
      .value("Clarity", Rating::Clarity)
      .value("Focus", Rating::Focus)
      .value("Reaction", Rating::Reaction)
      .value("Instinct", Rating::Instinct)
      .value("Anticipation", Rating::Anticipation)
      .value("Reflex", Rating::Reflex)
      .value("Playmaking", Rating::Playmaking)
      .value("Defending", Rating::Defending)
      .value("ZoneCoverage", Rating::ZoneCoverage)
      .value("InAirPursuit", Rating::InAirPursuit)
      .value("LiveBallPursuit", Rating::LiveBallPursuit)
      .value("Passing", Rating::Passing)
      .value("Finishing", Rating::Finishing)
      .value("Evasion", Rating::Evasion)
      .value("Takedown", Rating::Takedown)
      .value("Tackling", Rating::Tackling)
      .value("Blocking", Rating::Blocking)
      .value("BallHandling", Rating::BallHandling)
      .value("ThrowAccuracy", Rating::ThrowAccuracy)
      .value("Touch", Rating::Touch)
      .value("Catching", Rating::Catching)
      .value("Juke", Rating::Juke)
      .value("Spin", Rating::Spin)
      .value("Hurdle", Rating::Hurdle)
      .value("StiffArm", Rating::StiffArm)
      .value("Truck", Rating::Truck)
      .value("Goalkeeping", Rating::Goalkeeping)
      .value("Archery", Rating::Archery)
      .value("Disruption", Rating::Disruption)
      .value("Suppression", Rating::Suppression)
      .value("BowAccuracy", Rating::BowAccuracy);
  py::class_<Random>(m, "Random")
      .def(py::init([](py::object seed) {
        if (py::isinstance<py::str>(seed))
          return Random(seed.cast<std::string>());
        if (!py::isinstance<py::int_>(seed))
          throw py::type_error("int or str");
        auto n = seed.attr("__abs__")();
        std::vector<uint32_t> v;
        do {
          v.push_back(n.attr("__and__")(0xffffffffu).cast<uint32_t>());
          n = n.attr("__rshift__")(32);
        } while (!n.is(py::none()) && PyObject_IsTrue(n.ptr()));
        return Random(v);
      }))
      .def("random", &Random::random)
      .def("uniform", &Random::uniform)
      .def("getrandbits", &Random::bits)
      .def("geometry",
           [](const Match &s, size_t i) {
             auto &b = s.roster.at(i).body;
             return std::vector<double>{b.eye_height, b.standing_reach,
                                        b.com_height,
                                        b.parts[size_t(Part::Torso)].to[2],
                                        b.parts[size_t(Part::Torso)].from[2]};
           })
      .def("index", &Random::choice)
      .def("shuffle",
           [](Random &r, std::vector<unsigned> items) {
             r.shuffle<unsigned>(items);
             return items;
           })
      .def("gauss", &Random::gauss)
      .def("gammavariate", &Random::gamma)
      .def("getstate",
           [](const Random &r) {
             auto s = r.getstate();
             py::tuple w(625);
             for (size_t i = 0; i < 624; ++i)
               w[i] = s.words[i];
             w[624] = s.index;
             return py::make_tuple(3, w, s.spare);
           })
      .def("setstate", [](Random &r, py::tuple obj) {
        if (obj.size() != 3 || obj[0].cast<int>() != 3)
          throw py::value_error("version");
        auto w = obj[1].cast<py::tuple>();
        if (w.size() != 625)
          throw py::value_error("MT words");
        Random::State s;
        for (int i = 0; i < 624; ++i)
          s.words[i] = w[i].cast<uint32_t>();
        s.index = w[624].cast<unsigned>();
        s.spare = obj[2].cast<std::optional<double>>();
        r.setstate(s);
      });
  m.def("streams", &streams);
  py::class_<Match>(m, "Match")
      .def(py::init([](const std::string &path) { return load_match(path); }))
      .def("add",
           [](Match &s, Id id, Id team, Id role,
              const std::map<Rating, double> &ratings, double height,
              double reach, double standing, double mass) {
             Athlete a;
             a.id = id;
             a.team = team;
             a.role = role;
             for (auto [key, value] : ratings)
               a.ratings.set(key, value);
             a.body.height = height;
             a.body.reach = reach;
             a.body.arm_span = 2 * reach;
             a.body.mass = mass;
             a.body.standing_reach = standing;
             build_body(a.body, s.standards);
             s.roster.push_back(a);
           })
      .def("geometry",
           [](const Match &s, size_t i) {
             auto &b = s.roster.at(i).body;
             return std::vector<double>{b.eye_height, b.standing_reach,
                                        b.com_height,
                                        b.parts[size_t(Part::Torso)].to[2],
                                        b.parts[size_t(Part::Torso)].from[2]};
           })
      .def("index", &Match::index_roster)
      .def("rating",
           [](const Match &s, size_t n, Rating key) {
             return s.roster.at(n).ratings.value.at(size_t(key));
           })
      .def("known_others",
           [](const Match &s, size_t n) {
             return s.roster.at(n).perceived.others.size();
           })
      .def("zone", [](const Match &s, double x,
                      double y) { return zone(s.field, x, y); })
      .def("goal", [](const Match &s, double y, double z,
                      double r) { return goal(s.field, y, z, r); })
      .def("freeze", [](const Match &s, Tick t) { return freeze(s.rules, t); })
      .def("landing",
           [](const Match &s, Vec point, double speed, double el, double az,
              double dt) {
             auto proof = s.ball.material;
             proof.drag = s.rules["drag"];
             return landing({point, speed, el, az}, proof, dt,
                            s.standards["earth_g"]);
           })
      .def_property_readonly("standards",
                             [](const Match &s) { return s.standards.values; })
      .def_property_readonly("rules",
                             [](const Match &s) { return s.rules.values; });
  py::class_<Snapshot>(m, "Snapshot")
      .def("geometry",
           [](const Snapshot &s) {
             auto f = s.geometry();
             return py::make_tuple(f.players, f.ball, f.radius);
           })
      .def_static("read",
                  [](py::bytes bytes) {
                    return Snapshot::read(bytes.cast<std::string>());
                  })
      .def("write", [](const Snapshot &s) { return py::bytes(s.write()); })
      .def_property_readonly(
          "reference", [](const Snapshot &s) { return py::bytes(s.reference); })
      .def_property_readonly(
          "extension", [](const Snapshot &s) { return py::bytes(s.extension); })
      .def("state_hash", &Snapshot::state_hash)
      .def("hash", &Snapshot::hash);
}
