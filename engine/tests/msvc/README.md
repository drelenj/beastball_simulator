# MSVC x64 reach probe

The standalone [reproducer](repro.cpp) uses standard headers, two arms, a target, and vector arithmetic. [Microsoft report](MICROSOFT_REPORT.md) contains the commands and results. The report awaits filing in [Visual Studio Developer Community](https://developercommunity.visualstudio.com/cpp) with a signed-in account. No ticket has been issued.

## Retest

The default Windows x64 compiler was 19.52.37032. [Windows job 154564951867](https://github.com/drelenj/beastball_simulator/actions/runs/50127307380/job/154564951867) also ran the two toolsets pinned in [toolsets.json](toolsets.json), downloaded from Microsoft's Visual Studio Insiders 18.14.12515.351 catalog into temporary directories and checked by SHA-256. Versions below come from the compiler banner. The serviced package's tools directory is still named 14.52.37025.

| x64 compiler | /O2 standalone | /O2 unguarded arms and contact | /Od controls | Shipped flags, arms and contact |
|---|---|---|---|---|
| 19.52.37032 | 0xc0000005 | 0xc0000005 | pass | pass |
| 19.52.37035 | 0xc0000005 | 0xc0000005 | pass | pass |
| 19.53.37101 Preview | pass | pass | pass | pass |

Native MSVC 19.52 disables optimization only within `Handling::arms` in [contest.cpp](../../src/contest.cpp), restoring command-line optimization immediately afterward. The unguarded engine probe defines `CX_PROBE_RAW` to disable that pragma. The standalone case has no pragma. An optimized 19.52 access violation is expected only in diagnostic children. Every production contract must complete normally.

Run in an x64 Native Tools Command Prompt from `engine/` with Python 3.13. The second command needs network access and leaves the installed tools unchanged. A push with `[toolsets]` in the head commit message runs both commands in CI.

```bat
python tests/msvc/probe.py
python tests/msvc/service.py
```

## Cost

The [spin build trials](../../../audit/native/cx/air/msvc-spin-3c.csv) in [job 154572714301](https://github.com/drelenj/beastball_simulator/actions/runs/50129511083/job/154572714301) repeated the two workloads with the updated ball state. Full reach and resolution took 277.318 ms guarded and 836.689 ms file-wide. Precomputed contacts took 81.708 ms raw, 85.000 ms guarded and 309.509 ms file-wide. All checksums were unchanged. The compiler versions and outcomes in the retest table also reproduced.

### Pre-spin comparison

[Same-job timings](../../../audit/native/cx/air/msvc-full-3c.csv) use 100,000 two-player contests per trial with identical inputs, rotated compiler-option order and a checksum per workload. All non-contest sources build with /O2. On native 19.52.37032 the medians were

| Timed work | Trials per option | /O2 raw | /O2 except arms | File /Od | Checksum |
|---|---:|---:|---:|---:|---:|
| Resolve precomputed contacts | 9 | 103.964 ms | 91.520 ms | 371.631 ms | 70185110 |
| Generate both contacts and resolve | 10 | crashes | 297.070 ms | 918.541 ms | 3070208274 |

The latter measures the guarded function directly in context. No valid fully optimized timing exists for that path on this compiler. The resolution-only row excludes the affected function and varies with layout and runner load. [Earlier timings](../../../audit/native/cx/air/msvc-3c.csv) are from [job 154558611590](https://github.com/drelenj/beastball_simulator/actions/runs/50125498818/job/154558611590).
