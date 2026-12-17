# x64 MSVC 19.52 access violation with /O2 in a two-element loop using std::min and std::max

**Component** Visual C++ compiler, x64 host and target

A standalone C++20 program using standard library headers and no external libraries prints `0.625000` and returns 0 with /Od. The same source raises an access violation with /O2 on MSVC 19.52. This also occurs when selecting a target within arm span in a larger application. The target lies at distance 0.5. With a palm length of 0.25 and a span of 1, the tip is at 0.625. The input is fully initialized.

**Reproduction**

Save the attached source as repro.cpp and run these commands in an x64 Native Tools Command Prompt. Run the two executables separately.

```bat
cl /std:c++20 /EHsc /MD /fp:strict /DNDEBUG /O2 /Zi repro.cpp /Fefast.exe
fast.exe
echo %ERRORLEVEL%
cl /std:c++20 /EHsc /MD /fp:strict /DNDEBUG /Od /Zi repro.cpp /Fecontrol.exe
control.exe
echo %ERRORLEVEL%
```

**Observed results on Windows x64**

| cl.exe | /O2 | /Od |
|---|---|---|
| 19.52.37032 | 0xC0000005 | 0 |
| 19.52.37035 | 0xC0000005 | 0 |
| 19.53.37101 Preview | 0 | 0 |

In the larger application, the optimized crash maps to the nested expression in the reach calculation. Wrapping only the function computing both arms with `#pragma optimize("", off)` and restoring optimization immediately afterward avoids the fault. Can you confirm whether the preview includes a fix and whether it can be serviced for 19.52?
