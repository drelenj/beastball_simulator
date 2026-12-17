"""Run with python tests/msvc/probe.py from engine in a VS x64 dev shell."""

import ctypes
import subprocess as sp
import os
import statistics
import tempfile
from pathlib import Path


def verify(probe, opt):
    if opt == "O2" and probe.returncode == 0xC0000005:
        print("Known optimized access violation, see tests/msvc/README.md")
    else:
        probe.check_returncode()


ctypes.windll.kernel32.SetErrorMode(2)
root = Path(os.environ["VSINSTALLDIR"]) / "VC" / "Tools" / "MSVC"


# Exercise all installed service releases and 19.53 beside the runner default.
def retest(dest):
    for compiler in root.glob("14.5[23]*/bin/Hostx64/x64/cl.exe"):
        tools = compiler.parents[3]
        print("CXTOOLSET", tools.name, flush=True)
        env = os.environ.copy()
        env["PATH"] = str(compiler.parent) + os.pathsep + env["PATH"]
        env["LIB"] = str(tools / "lib" / "x64") + os.pathsep + env["LIB"]
        for opt in ["O2", "Od"]:
            sp.check_call(
                [
                    compiler,
                    "/std:c++20",
                    "/EHsc",
                    "/MD",
                    "/fp:strict",
                    "/DNDEBUG",
                    "/" + opt,
                    "/I" + str(tools / "include"),
                    "tests/msvc/repro.cpp",
                    f"/Fo{dest}/r.obj",
                    f"/Fe{dest}/r.exe",
                ],
                env=env,
            )
            ret = sp.run([dest / "r.exe"], timeout=10)
            print("CXRETEST", tools.name, opt, hex(ret.returncode), flush=True)
            verify(ret, opt)


with tempfile.TemporaryDirectory() as tmp:
    dest = Path(tmp)
    retest(dest)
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
    flags = {
        "O2": ["/O2", "/DCX_PROBE_RAW"],
        "arms": ["/O2"],
        "Od": ["/Od", "/DCX_PROBE_RAW"],
    }
    times = {key: [] for key in flags}
    for opt in times:
        sp.check_call(
            cmd
            + [
                "/nologo",
                *flags[opt],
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
        for opt in list(times)[i % 3 :] + list(times)[: i % 3]:
            data = sp.check_output(
                [dest / f"{opt}.exe", "resolve"], text=True, timeout=20
            )
            digest, elapsed = data.split()
            print("CXPROBE", i, opt, digest, elapsed, flush=True)
            hashes.add(digest)
            times[opt].append(float(elapsed))
    assert len(hashes) == 1
    print("CXPROBE medians", {o: statistics.median(t) for o, t in times.items()})

    # Raw /O2 crashes before resolution. Time the two usable builds
    # including both reach calculations, capture and grip resolution.
    full = {"Od": [], "arms": []}
    hashes.clear()
    for i in range(10):
        for opt in list(full)[:: 1 if i % 2 else -1]:
            data = sp.check_output([dest / f"{opt}.exe", "full"], text=True, timeout=20)
            digest, elapsed = data.split()
            print("CXFULL", i, opt, digest, elapsed, flush=True)
            hashes.add(digest)
            full[opt].append(float(elapsed))
    assert len(hashes) == 1
    print("CXFULL medians", {o: statistics.median(t) for o, t in full.items()})
