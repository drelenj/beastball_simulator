"""Build a Linux/GCC profiling overlay from a CX-6P or CX-6Q checkout.

Run at repository root after a CMake Release build. No change to the
timed lab binary. Run the two overlay binaries separately on the same CPU.
"""
import argparse
import pathlib
import subprocess

FUNCTIONS = (
    "Predictor::observe", "Policy::rank", "Search::support", "Search::ground",
    "Search::passes", "Search::deliver", "FlightTable::advance", "FlightTable::ground",
    "Search::signals", "Predictor::forecast", "Search::throws", "Search::batch",
    "Search::prepare",
)

PROBE = r"""
#include <chrono>
#include <cstdio>
struct Measurement {
    const char *name;
    long long calls{}, ns{};
    ~Measurement() {
        std::printf("%s,%lld,%.3f\n",name,calls,double(ns)/1000);
    }
};
struct Timer {
    Measurement &m;
    using Clock = std::chrono::steady_clock;
    Clock::time_point t=Clock::now();
    ~Timer() {
        ++m.calls;
        m.ns+=std::chrono::duration_cast<std::chrono::nanoseconds>(Clock::now()-t).count();
    }
};
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("build", type=pathlib.Path)
    parser.add_argument("out", type=pathlib.Path)
    parser.add_argument("--engine", default=pathlib.Path("engine"), type=pathlib.Path)
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    src = args.engine / "src"
    code = PROBE + "".join((src / (name + ".cpp")).read_text() + "\n"
                           for name in ("flight_table", "decision", "menu", "delivery"))
    for name in FUNCTIONS:
        if name + "(" in code:
            start = code.index("{", code.index(name + "(")) + 1
            probe = f'static Measurement log_entry{{"{name}"}}; Timer span_timer{{log_entry}};'
            code = code[:start] + probe + code[start:]
    unit = args.out / "pricing.cpp"
    unit.write_text(code)
    objects = args.build / "CMakeFiles/cx_decide.dir/tests/decision"
    subprocess.run([
        "c++", "-std=c++20", "-O3", "-DNDEBUG", "-fno-fast-math",
        "-ffp-contract=off", "-fno-math-errno", "-fPIC", "-I", args.engine / "include",
        "-I", src, unit, objects / "plays.cpp.o", objects / "probes.cpp.o",
        args.build / "libcx_core.a", "-o", args.out / "profile"
    ], check=True)


if __name__ == "__main__":
    main()
