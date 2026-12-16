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
