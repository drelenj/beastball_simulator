#include "../air/lab.hpp"
#include <chrono>
#define NOMINMAX
#include <windows.h>

#include <dbghelp.h>

static LONG WINAPI location(EXCEPTION_POINTERS *e) {
  auto proc = GetCurrentProcess();
  SymInitialize(proc, nullptr, TRUE);
  IMAGEHLP_LINE64 line{};
  line.SizeOfStruct = sizeof(line);
  DWORD offset{};
  auto addr = (DWORD64)e->ExceptionRecord->ExceptionAddress;
  if (SymGetLineFromAddr64(proc, addr, &offset, &line))
    std::cerr << "fault at " << line.FileName << ":" << line.LineNumber << "+"
              << offset << "\n";
  return EXCEPTION_EXECUTE_HANDLER;
}
int main(int argc, char **argv) {
  using namespace lab;
  SetUnhandledExceptionFilter(location);
  auto m = load_match("rules/section13.txt");
  auto a = prototype(m);
  a.body.position = {m.field.length - 2, m.field.width / 2, 0};
  Vec pt = add(a.body.position, {.5, 0, 2});
  Attempt q{Action::Catch, Hold::Two, 0, true, false, pt};
  State ball{pt, {10, 0, 0}};
  Handling h{m.standards};
  auto mat = Flight(m).material;
  std::string mode(argv[1]);
  if (mode == "arms") {
    auto arms = h.arms(a.body, q);
    double d = norm(sub(scale(add(arms[0].tip, arms[0].wrist), .5), ball.p));
    std::cout << "distance " << d << "\n";
    return d < .001 ? 0 : 1;
  }
  if (mode == "contact") {
    auto t = h.contact(a, q, ball, 200 * ms, mat);
    if (t)
      std::cout << "chance " << t->chance << "\n";
    return t && t->chance > .9 ? 0 : 1;
  }
  // Same simultaneous proposals, seeds and streams in both binaries.
  std::array<Touch, 2> pair{};
  for (int i = 0; i < 2; i++) {
    auto &t = pair[i];
    t.id = i ? "B:lab" : "A:lab";
    t.team = i ? "B" : "A";
    t.at = 200 * ms;
    t.action = Action::Catch;
    t.hold = Hold::Two;
    t.ball = ball;
    t.normal = {-1, 0, 0};
    t.grip = 1.4;
    t.chance = .5;
  }
  auto b = a;
  b.id = "B:lab";
  b.team = "B";
  const bool include_reach = mode == "full";
  Cycle c(17);
  auto begin = std::chrono::steady_clock::now();
  unsigned checksum = 0;
  for (int n = 0; n < 100000; n++) {
    if (include_reach) {
      pair[0] = h.contact(a, q, ball, 200 * ms, mat).value();
      pair[1] = h.contact(b, q, ball, 200 * ms, mat).value();
    }
    auto out = resolve(pair, mat, m.standards, c);
    checksum = checksum * 31 + out.holder.size() + (out.holder == pair[0].id);
  }
  double seconds =
      std::chrono::duration<double>(std::chrono::steady_clock::now() - begin)
          .count();
  std::cout << checksum << " " << seconds << "\n";
}
