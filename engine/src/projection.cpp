#include "cx/core.hpp"
#include <charconv>

namespace cx {
namespace {
// Index the compact CPython projection without changing any number lexeme.
// Only consume the numeric leaves used by the proof. Unknown subtrees survive.
using Text = std::string_view;
struct Cursor {
  Text data;
  char peek() const {
    if (data.empty())
      throw std::invalid_argument("truncated JSON");
    return data.front();
  }
  char take() {
    auto c = peek();
    data.remove_prefix(1);
    return c;
  }
  void need(char c) {
    if (take() != c)
      throw std::invalid_argument("JSON delimiter");
  }
  Text key() {
    need('"');
    auto start = data;
    while (true) {
      auto c = take();
      if (c == '"')
        return start.substr(0, start.size() - data.size() - 1);
      if (c == '\\')
        take();
    }
  }
  Text value() {
    auto start = data;
    if (peek() == '"')
      key();
    else if (peek() == '{' || peek() == '[') {
      int level = 1;
      take();
      while (level) {
        if (peek() == '"') {
          key();
          continue;
        }
        char c = take();
        if (c == '[' || c == '{')
          ++level;
        if (c == ']' || c == '}')
          --level;
      }
    } else
      while (!data.empty() && peek() != ',' && peek() != '}')
        take();
    return start.substr(0, start.size() - data.size());
  }
  std::map<Text, Text> object() {
    std::map<Text, Text> entries;
    need('{');
    if (peek() != '}')
      while (true) {
        auto k = key();
        need(':');
        if (!entries.emplace(k, value()).second)
          throw std::invalid_argument("duplicate key");
        if (peek() != ',')
          break;
        take();
      }
    need('}');
    if (!data.empty())
      throw std::invalid_argument("trailing JSON");
    return entries;
  }
};
double number(Text x) {
  double v{};
  auto end = x.data() + x.size();
  auto [p, err] = std::from_chars(x.data(), end, v);
  if (err != std::errc{} || p != end || !std::isfinite(v))
    throw std::invalid_argument("snapshot number");
  return v;
}
} // namespace
Projection Snapshot::geometry() const {
  auto root = Cursor{reference}.object();
  Projection frame;
  for (auto [id, text] : Cursor{root.at("players")}.object()) {
    auto a = Cursor{text}.object();
    frame.players[Id(id)] = {number(a.at("x")), number(a.at("y")),
                             number(a.at("z"))};
  }
  auto b = Cursor{root.at("ball")}.object();
  frame.ball = {number(b.at("x")), number(b.at("y")), number(b.at("z"))};
  frame.radius = number(b.at("radius"));
  return frame;
}
} // namespace cx
