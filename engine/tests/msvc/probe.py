"""Run with python tests/msvc/probe.py from engine in a VS x64 dev shell."""

import ctypes
import subprocess as sp
import statistics
import tempfile
from pathlib import Path


def verify(probe, opt):
    if opt == "O2" and probe.returncode == 0xC0000005:
        print("Known optimized access violation, see tests/msvc/README.md")
    else:
        probe.check_returncode()


ctypes.windll.kernel32.SetErrorMode(2)
with tempfile.TemporaryDirectory() as tmp:
    dest = Path(tmp)
    cmd = [
        "cl",
        "/std:c++20",
        "/EHsc",
        "/MD",
        "/fp:strict",
        "/DNDEBUG",
        "/O2",
        "/Zi",
        "/Iinclude",
        "/Isrc",
        f"/Fd{dest}/compile.pdb",
    ]
    for option in ["O2", "Od"]:
        sp.check_call(
            cmd
            + [
                "/" + option,
                "tests/msvc/repro.cpp",
                f"/Fo{dest}/r.obj",
                f"/Fe{dest}/r.exe",
            ]
        )
        ret = sp.run([dest / "r.exe"], timeout=10)
        print("CXREDUCE", option, hex(ret.returncode), flush=True)
        verify(ret, option)
    support = [
        p for p in Path("src").glob("*.cpp") if p.stem not in ("contest", "main")
    ]
    sp.check_call(cmd + ["/MP", "/c", f"/Fo{dest}\\", "tests/msvc/bench.cpp", *support])
    deps = [o for o in dest.glob("*.obj") if o.name != "r.obj"]
    times = {"O2": [], "Od": []}
    for opt in times:
        sp.check_call(
            cmd
            + [
                "/nologo",
                "/" + opt,
                "src/contest.cpp",
                f"/Fo{dest}/contest.obj",
                *deps,
                f"/Fe{dest}/{opt}.exe",
                "dbghelp.lib",
                "/link",
                "/DEBUG",
                "/INCREMENTAL:NO",
            ]
        )
        for mode in ("arms", "contact"):
            result = sp.run(
                [dest / f"{opt}.exe", mode], capture_output=True, text=True, timeout=10
            )
            print(
                "CXPROBE",
                opt,
                mode,
                hex(result.returncode),
                result.stdout.strip(),
                result.stderr.strip(),
                flush=True,
            )
            verify(result, opt)
    hashes = set()
    for i in range(9):
        for opt in list(times)[:: 1 if i % 2 == 0 else -1]:
            data = sp.check_output(
                [dest / f"{opt}.exe", "resolve"], text=True, timeout=20
            )
            digest, elapsed = data.split()
            print("CXPROBE", i, opt, digest, elapsed, flush=True)
            hashes.add(digest)
            times[opt].append(float(elapsed))
    assert len(hashes) == 1
    print("CXPROBE medians", {o: statistics.median(t) for o, t in times.items()})
