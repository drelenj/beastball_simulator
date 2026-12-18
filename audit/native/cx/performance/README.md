# Reproducing the CX-4B timing

Compare `d40f48cf` and `2ad96097` in clean checkouts. The local machine used GCC 14.2, Release, AMD EPYC 9V74 and logical CPU 2. Replace 2 with an allowed CPU on other machines. The two measured programs use the same 28 athletes, 30,000 ticks, seed 9, phases, decision stub and possession end. Timing starts just before the tick loop and stops after it. It includes collecting the choices. Startup, streams, practice, referee setup and CSV writing are outside that interval on both revisions.

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --target cx_prism --parallel 2
# At d40f48cf
for i in 1 2 3 4 5
do
  taskset -c 2 build/cx_prism engine/rules/section13.txt build/base --cost
  diff audit/native/cx/perception/stress.csv build/base/stress.csv || exit 1
done
# At 2ad96097
taskset -c 2 python3 -m engine.tests.p10 build/cx_prism build/p10
```

The Linux gate pins one allowed CPU, takes the median over five full runs and checks stress.csv after each trial. The extra `--stages` run includes instrument overhead and checks calls to ordinary C++ new and new[] inside Core::step only. The fixture has short IDs, empty public history and no incoming messages. The result excludes setup, callers retaining results by value and harness output. New messages, learned evidence, growing histories and longer string IDs may allocate outside this workload. The step result is borrowed until the next tick.

## Profiling

Use a separate build on each revision. The raw GNU gprof flat profiles are [before](before.gprof) and [after](after.gprof). The 10 ms samples are coarse, especially on the faster build. Inlining moves self time into callers. Treat attributed C++ constructor counts with caution because aliases can count twice. Use the five unprofiled trials for speed. The same method produces the reports in this directory.

```sh
cmake -S engine -B pg -DCMAKE_BUILD_TYPE=Release -DCMAKE_CXX_FLAGS=-pg
cmake --build pg --target cx_prism --parallel 2
taskset -c 2 pg/cx_prism engine/rules/section13.txt pg/result --cost
gprof -b -p pg/cx_prism gmon.out
```

## Sensitivity to blocker motion

The [forced refresh](refresh.txt) build disables geometry reuse on every capture tick. Its only source edit in a temporary copy of sight.cpp replaces the condition `if (!initial && previous[i].same(b))` with `if (false)`. Each body then changes the scene revision on every refresh, invalidating all observer masks. Rebuild and use the same five-trial loop, followed by one `--stages` run. All 29 stress rows must still match. This diagnostic keeps the P10 geometry and draw count fixed. Actual movement changes visibility, occlusion work and observation counts. The changing-scene test in optical.cpp checks a moving blocker, velocity, dive, segment, ball and gaze changes and roster reorder against a fresh scene.

## Clock exposure

Run the existing reference driver at the repository root with the Python suite dependencies installed. The assertions compare the score, both hashes and config digest with the pinned preflight and require final status with invariants passed.

```python
from audit.native.cx.reference import driver, F, check
d = driver(F, 1)
d.play()
g = d.result()
print(check(g, F, 1), g["end_ms"], g["live_ms"])
```
