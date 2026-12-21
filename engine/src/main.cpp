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
      auto m = cx::load_match(argv[2]);
      std::cout << m.field.length << " x " << m.field.width << "\n";
      return 0;
    }
    std::cerr << "cx proof RULES | cx hash SNAPSHOT\n";
    return 2;
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
    return 1;
  }
}
