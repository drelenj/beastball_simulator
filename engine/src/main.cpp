#include "cx/core.hpp"
#include <fstream>
#include <iostream>
int main(int argc, char **argv) {
  try {
    if (argc == 3 && std::string_view(argv[1]) == "hash") {
      std::ifstream file(argv[2], std::ios::binary);
      std::string buf((std::istreambuf_iterator<char>(file)), {});
      auto s = cx::Snapshot::read(buf);
      std::cout << s.state_hash() << " " << s.hash() << "\n";
      return 0;
    }
    if (argc == 3 && std::string_view(argv[1]) == "proof") {
      cx::Match m(cx::Rules::load(argv[2]));
      auto z = cx::freeze(m.rules, 0);
      auto x = cx::landing({{0, 0, 2}, 45, 0.4, 0}, m.ball.material, 0.001);
      std::cout << "landing_m " << x[0] << " thaw_ms " << z[0]
                << " immunity_end_ms " << z[1] << "\n";
      return 0;
    }
    std::cerr << "cx proof RULES | cx hash SNAPSHOT\n";
    return 2;
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
