#pragma once
// Read-only observer. -1 for arrival/release indicates no delivered ball
// estimate.
struct IntentTrace {
  Tick changed = -1;
  int serial = 0;
  Option last{};
  std::string mode = "idle";
  double path = 0, turn = 0;
  static std::string pack(const Option &o) {
    std::ostringstream s;
    s << int(o.family) << '/' << o.partner << '/' << o.score.value << '/'
      << int(o.owner) << '/' << o.perceived << '/' << o.target[0] << '/'
      << o.target[1] << '/' << o.shadow;
    return s.str();
  }
  static std::string alternatives(const Menu &m, bool bow) {
    std::vector<const Option *> v;
    for (auto &o : m.actions)
      if (bow || &o != &m.actions[m.selected])
        v.push_back(&o);
    auto n = bow ? v.size() : std::min(v.size(), size_t(5));
    std::partial_sort(v.begin(), v.begin() + n, v.end(), [](auto *x, auto *y) {
      return x->perceived > y->perceived;
    });
    std::string s;
    for (size_t j = 0; j < n; ++j) {
      if (j)
        s += "|";
      s += pack(*v[j]);
    }
    return s;
  }
};
