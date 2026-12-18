# CX-1 headless foundation

C++20, CMake 3.20 or newer. The library and CLI require only the standard library. The C ABI contains lifetime and transport stubs in capi/cx.h. All operations except destruction return CX_UNIMPLEMENTED. There is no C# implementation or match loop.

From the repository root, build the standalone proof executable with

```sh
cmake -S engine -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
build/cx proof engine/rules/section13.txt
```

For the research harness use CPython 3.13 in an environment with the compiler development headers. Use a separate build directory. On multi-configuration generators the extension resides in the configuration directory, e.g. build-py/Release.

```sh
python -m pip install pybind11==3.0.1 numpy==2.5.3 openpyxl==3.1.5
cmake -S engine -B build-py -DCMAKE_BUILD_TYPE=Release -DCX_PYTHON=ON -Dpybind11_DIR="$(python -m pybind11 --cmakedir)" -DPython_EXECUTABLE="$(python -c 'import sys;print(sys.executable)')"
cmake --build build-py --config Release
export PYTHONPATH="$PWD/build-py"
python -m engine.tests.rules
python -m engine.tests.rng
python -m engine.tests.harness PARITY
python -m engine.tests.harness SPEC
python -m engine.tests.bench
```

PARITY compares geometry against the installed Native implementation on the 100 captures in audit/native/cx/data. An assertion reports the first differing field and the exact input. The gzip files are capture envelopes. Use `engine.python.snapshot.harvest(path)[1]` to get a wire file for `cx hash FILE`. The two printed SHA-256 digests cover the Python projection and the entire message, respectively. SPEC cases live in tests/spec.json. Add a case type with a reference independent of the Python simulation and a separate Python comparison. Each physical case owns its tolerances. The current proof step visits recorded geometry. No match throughput may be inferred from it.

The [field contract](../audit/native/cx/STATE.md) defines defaults, limits and floating point policy. The [checkpoint](../audit/native/HP-002_CX1_CHECKPOINT.md) links the reference study.

## CX-2 movement labs

[Steps 1–2 checkpoint](../audit/native/HP-002_CX2_CHECKPOINT.md) and [ideal specification](../audit/native/cx/IDEAL_SPEC_v1.md). The earlier state document records CX-1. Live CX-2 timestamps use integer microseconds. Historical CX-1 wire captures retain their original time units. The CX-1 flight comparison explicitly requests the Earth anchor for that archived proof.

Load a rules path with `cx::load_match`. It also reads the sibling physical-v1.txt. Use `Cycle::step` for a one-tick advancement with supplied sensing and policy callbacks. ID registration is scoped to one Cycle and its fixed roster. Freeze fixtures are already validated hits. This is a movement harness with no match policy or game loop. Body segments, hand and eye heights are local offsets from the field origin of the body. The running jump follows the current horizontal velocity. Test schedules use a 1 ms grid with updates aligned to the start of the tick.

With the Python extension built as above, run from the checkout root

```sh
python -m engine.tests.standards
python -m engine.tests.labs
python -m engine.tests.python_chase
python -m engine.tests.plot_labs
```

Only the plot step needs matplotlib (3.10.8). The labs command accepts an output directory. Without it the CSVs, plots and roster signature are written by their respective commands under audit/native/cx/labs. Copy the build directory's trajectory.txt from CTest for the tick signature. Inspect gates.csv for measurements outside the spec. CI checks that the recorded verdicts and both bit signatures reproduce across platforms. Updating a signature requires a reviewed explanation of the changed measurement.

## CX-3 flight and hand contests

[Part 2](../audit/native/cx/IDEAL_SPEC_part2.md) supplies the motor laws. [Lab report](../audit/native/HP-002_CX3_CHECKPOINT.md) lists tested cases and misses. The library API lives in [air.hpp](include/cx/air.hpp). Units are SI, angles in radians, and event times in microseconds. The tests supply intents. There is no selection policy for throwing or airborne contests yet.

* Start a throw with `Windup::begin`. Call `finish` through release, using the current body and pin flags. An ended windup cannot be reused. Direct `Throwing::launch` without streams is the nominal release for trajectory calculations. Pass the angle and pace streams for a sampled execution.
* Use `Flight::advance` for free flight through floor contact, bounce and rolling. `ground` locates the first impact. `plane` is for direct throws before a bounce. `free` is the substep kernel. The older CX-1 proof retains Earth gravity and rulebook drag.
* For each millisecond of a scenario call `Handling::contact` with the actual body, prescribed reach point, palm normal, swing relative to body, commitment time and sight flag. Pass the resulting set of touches to `Window::sample` in a single frame, including empty frames. Through the simultaneous window the trajectory is provisional. Flush on a terminal frame. Resume from the resolved contact with the returned ball state, invalidating any unused predictions. `resolve` takes an already collected set of first contacts for a single encounter. It uses the same rolls as the window.
* Initialise `Credit` from release, call `touch` for actual touches and `crossing` for an eligible plane crossing. It tests the aperture and emits the §5 event and witness. Restart eligibility, own goals and non-throw awards belong to later adjudication work.

Build Release with CMake as above. With openpyxl and NumPy installed, run from the repository root. On a multi-configuration build pass the directory containing the executables, usually build/Release. The optional plot needs matplotlib. Windows CI builds the full Release grids with the Visual Studio ClangCL toolset (`cmake -S engine -B build -T ClangCL`). Separate jobs exercise the airborne contract in MSVC Debug and Release. See the [MSVC probe](tests/msvc/README.md) for compiler coverage.

```sh
python -m engine.tests.throw_labs --bin build --jobs 4
python -m engine.tests.throw_labs --report-only
python -m engine.tests.plot_air
python -m engine.tests.plot_spin
```

The default output is audit/native/cx/air. Use `--out` for another directory. Workers divide the distance grid and results are sorted before hashing. The signature covers every raw table in row order, including 2,000 stream probes. The report records misses without changing lab targets. CI compares both the verdict list and the raw data signatures to the reviewed branch data.

## CX-3D moving throws and spin

[Protocol and results](../audit/native/HP-002_CX3D_CHECKPOINT.md). A `Request` specifies a technique, standing-equivalent speed up to `cap`, azimuth, elevation, hand and mode. For spin, pass a nonzero world-axis vector and a nonnegative command up to `spin_max` rad/s. `Delivery::ball()` carries position, world velocity and angular velocity into `Flight`. A sampled windup uses distinct aim, pace, spin-rate and spin-axis streams. Zero spin consumes neither spin stream. The Magnus coefficient defaults to zero.

Use approach velocity for nominal `launch`. A planted `Windup` brakes along the initial travel direction as required, halves the plant-entry velocity once and holds that residual through release. The caller owns position integration. `Delivery` reports the body, arm and world vectors, arm ceiling, dispersions and brake, plant, load and action intervals. An on-run release uses the current travel velocity. The decision layer will choose the technique and mode.

Part 2 v2.4 uses intended arm speed relative to the body divided by the arm ceiling for this technique, movement, direction and spin. Compute effort before Touch noise. Full effort gives the same angle factor of one for every throw. The remaining movement and technique factors still apply. Touch speed SD uses the intended arm speed in m/s.

The same `throw_labs` command runs T1–T10. T2 retains the historical fixed-speed disk control. Its separate technique sweep uses actual movement ceilings. T9 runs the original full grid and the three cardinal directions at matched arm speed. The backward ceiling sets the common speed in the latter. Both directional σ orders are gated. Disk hit rates are descriptive. T10 includes the spin-adjusted motor and the original controlled-impact sweeps. Compare `signature.txt` and `gates.csv` after a run. The [compiler probes](tests/msvc/README.md) run separately from the deterministic grids.

To reproduce the [CX-3C comparison](../audit/native/cx/air/signature-change-3d.csv), use a checkout containing the reviewed CX-3C commit `2ec994ed` and run `python -m engine.tests.effort_diff` after `throw_labs`, passing the same optional `--out` directory. It verifies every unchanged signature and checks the two changed grids by row and field.

## CX-4 perception and MESH

Run from repository root with the Release build above. Use `build/Release` for multi-configuration generators.

```sh
ctest --test-dir build -C Release -R prism -V
python -m engine.tests.prism_report build/perception
diff audit/native/cx/perception/signature.txt build/perception/signature.txt
build/cx_prism engine/rules/section13.txt build/perception --cost
```

* Construct `prism::Core` with a stable on-field roster and match seed. Keep the match alive. Place bodies in world coordinates including platform height. Use public personnel to designate the callers via `scrimmage`, or specify fixture callers with `ref.whistle`. Queue play, adjustment or preload on `ref.send`. Use `ref.hurry`, `ref.release` with externally adjudicated set and legality flags, and `ref.timeout` for rule events.
* Supply one immutable match frame per millisecond to `step` before physics. The core owns its clocks. Supply visible event cues at capture, with the incoming ball for a catch and outgoing ball for a release. The observer must actually sight the actor. Learning ball events additionally requires optical ball evidence. Other participants' private commands do not belong here.
* Decision functions consume `AthleteView` synchronously. The snapshot of information lasts only for this tick. Use `predict` for players and `predict_ball` for the physical trajectory, including bounces. `estimate_landing` estimates a first ground point from an airborne sighting. It corrects curvature bias in the estimated statistic. It runs only on request.
* Signal senders use `signal`. An opponent's subsequent observation can label a heard signal via `MessageBoard::infer`. The scenario supplies the follow-up observation in this phase. The receiver never receives the opponent's job or plan.
* To regenerate the league coefficients from the supplied workbook use `python -m engine.tests.build_priors`. This rewrites the trailing regression section of the standards file. Tests use the committed values.

See the [checkpoint](../audit/native/HP-002_CX4_CHECKPOINT.md) for the statistical controls and open limitations.
