"""Isolated x64 retest. Run from engine in a VS x64 developer shell.

Use exact VSIX payload hashes from the Microsoft VS Insiders 18.14.12515.351
channel manifest. All files are temporary and the VS install stays intact.
"""

import ctypes
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import tempfile
from urllib.parse import unquote
from zipfile import ZipFile


def extract(entry, folder):
    url = entry["url"]
    if not url.startswith("https://download.visualstudio.microsoft.com/download/pr/"):
        raise ValueError(url)
    package = folder / "source.vsix"
    sp.check_call(["curl.exe", "--retry", "3", "-fsSL", url, "-o", package])
    if hashlib.sha256(package.read_bytes()).hexdigest() != entry["sha256"]:
        raise ValueError("SDK package hash")
    with ZipFile(package) as archive:
        for name in archive.namelist():
            if not name.startswith("Contents/") or name.endswith("/"):
                continue
            target = (folder / unquote(name)).resolve()
            if not target.is_relative_to(folder):
                raise ValueError(name)
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(archive.read(name))


def exercise(folder):
    (compiler,) = folder.rglob("Hostx64/x64/cl.exe")
    tools = compiler.parents[3]
    print("CXSERVICE", tools.name, flush=True)
    env = os.environ.copy()
    for k, v in dict(
        PATH=compiler.parent, LIB=tools / "lib" / "x64", INCLUDE=tools / "include"
    ).items():
        env[k] = str(v) + os.pathsep + env[k]
    cmd = [
        compiler,
        "/std:c++20",
        "/EHsc",
        "/MD",
        "/fp:strict",
        "/DNDEBUG",
        "/O2",
        "/Zi",
        "/Iinclude",
        "/Isrc",
        f"/Fd{folder}/compile.pdb",
    ]
    support = [
        p for p in Path("src").glob("*.cpp") if p.stem not in ("contest", "main")
    ]
    sp.check_call(
        cmd + ["/MP", "/c", f"/Fo{folder}\\", "tests/msvc/bench.cpp", *support], env=env
    )
    deps = list(folder.glob("*.obj"))
    for opt in ["O2", "Od", "shipped"]:
        for test, args in [
            ("reduce", ["tests/msvc/repro.cpp"]),
            ("engine", ["/DCX_PROBE_RAW", "src/contest.cpp", *deps, "dbghelp.lib"]),
        ]:
            if opt == "shipped":
                if test == "reduce":
                    continue
                args = args[1:]  # Include the native 19.52 guard.
            sp.check_call(
                cmd
                + [
                    "/Od" if opt == "Od" else "/O2",
                    *args,
                    f"/Fo{folder}/test.obj",
                    f"/Fe{folder}/test.exe",
                    "/link",
                    "/INCREMENTAL:NO",
                ],
                env=env,
            )
            for action in (["arms", "contact"] if test == "engine" else ["standalone"]):
                result = sp.run([folder / "test.exe", action], env=env, timeout=15)
                print(
                    "CXSERVICE",
                    tools.name,
                    opt,
                    action,
                    hex(result.returncode),
                    flush=True,
                )
                if opt != "O2" or result.returncode not in (0, 0xC0000005):
                    result.check_returncode()


ctypes.windll.kernel32.SetErrorMode(2)
for payloads in json.loads(Path("tests/msvc/toolsets.json").read_text()).values():
    # MSVC’s PDB server may keep DLLs mapped until after the test exits.
    # Let the ephemeral runner reclaim locked files after that process exits.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp:
        for entry in payloads:
            extract(entry, Path(temp).resolve())
        exercise(Path(temp).resolve())
