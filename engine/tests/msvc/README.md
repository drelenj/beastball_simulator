# MSVC 19.52 arm calculation

This is a standalone reproducer for the access violation at the nested minimum and maximum in `Handling::arms`. From a Visual Studio x64 developer shell in this directory, run each executable separately.

```bat
cl /std:c++20 /EHsc /MD /fp:strict /DNDEBUG /O2 /Zi repro.cpp /Fefast.exe
fast.exe
cl /std:c++20 /EHsc /MD /fp:strict /DNDEBUG /Od /Zi repro.cpp /Fecontrol.exe
control.exe
```

The target is half a metre from the shoulder. The tip should be at 0.625 m. The program prints that value and returns zero on success. On x64 19.52.37032 the optimized build raised 0xc0000005 and the control returned zero in [job 154505676553](https://github.com/drelenj/beastball_simulator/actions/runs/50110447733/job/154505676553). The test contains only standard headers, two arms, one target and vector arithmetic. The isolated scalar clamp alone returned the expected value in job 154504606907.

From `engine/`, run `python tests/msvc/probe.py` to repeat the reduction, both engine probes and nine pairs of timed trials. Each trial processes 100,000 simultaneous catch contests on the same precomputed contacts. Only the flags on contest.cpp change. The timing includes possession, grip and live deflection resolution. It excludes contact detection, which faults in the optimized binary. Require a matching checksum. Raw measurements in [msvc.csv](../../../audit/native/cx/air/msvc.csv) are from [job 154503407553](https://github.com/drelenj/beastball_simulator/actions/runs/50109800698/job/154503407553). Wall time varies with runner load.

Keep the single-file workaround on native 19.52. Retest on the next serviced 19.52 build and 19.53 x64 with the same strict floating-point options. Check the reduction, both full probes and airborne contracts before retiring the workaround. The diagnostic subprocesses allow the known optimized access violation. The shipped library must pass its contracts.
