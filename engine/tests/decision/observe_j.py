"""Add CX-6K's opening observers to a scratch copy of 1275a61e."""

from pathlib import Path
import shutil
import sys

here = Path(__file__).resolve().parent
old = Path(sys.argv[1]).resolve() / "engine/tests/decision"
assert old != here
p = old / "plays.cpp"
s = p.read_text()
k = (here / "plays.cpp").read_text()


def section(start, end):
    i = k.index(start)
    return k[i : k.index(end, i)]


def before(token, text):
    global s
    assert s.count(token) == 1
    s = s.replace(token, text + token)


shutil.copy(here / "intent.hpp", old)
before("struct Brain : Motor {", '#include "intent.hpp"\n')
s = s.replace("struct Brain : Motor {", "struct Brain : Motor {\n  IntentTrace trace;")
s = s.replace(
    "  std::unique_ptr<CSV> frames, ledger;",
    section("  std::unique_ptr<CSV> frames, ledger, log", "  if (auto folder"),
)
before(
    "  auto hidden = m;",
    '  CSV observe_pressure(Path(std::getenv("CX_LOG")) / (std::to_string(seed) + ".price"), "seed,line,depth,ms,shot_ep,shot_delay,other_ep,loss_ep,denial");\n',
)
before(
    "      b.price.decide(*result);",
    section(
        "      if (log) {\n        auto &t = b.trace;", "      b.price.decide(*result);"
    ),
)
before(
    "        pending.read(*result);",
    section(
        '        if (a.id == "A:01" && !running)', "        pending.read(*result);"
    ).replace("s.pressure.", "observe_pressure."),
)
s = s.replace(
    "        b.stride(p, time, l, b.k, cmd);\n",
    section(
        "        auto before = a.body.position;\n        b.stride",
        "      }\n      b.place",
    ).replace(
        "b.trace.mode = b.movement_mode;",
        'b.trace.mode = cmd.mode == Mode::Back ? "back" : cmd.mode == Mode::Shuffle ? "shuffle" : cmd.drive <= 0 ? "hold" : "forward";',
    ),
)
before(
    "    if (frames && (time / ms) % 33 == 0)", "    if (time > 1500 * ms) return;\n"
)
p.write_text(s)
# Expose the already stored suspended plan for the read-only observer.
h = old.parents[1] / "include/cx/decision.hpp"
h.write_text(
    h.read_text().replace(
        "  void interrupt();",
        "  void interrupt();\n  const auto &interruption() const { return suspended; }",
    )
)
