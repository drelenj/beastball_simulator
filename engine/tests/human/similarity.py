"""Run from H1 tree with a Release build. Freeze accepted lab sources before retirement."""

from scale import *
import subprocess

b = Path(sys.argv[1]).resolve()
t = Path("engine/tests")


def part(s):
    return (t / s).read_text()


src = (
    part("nulla/lab.cpp")
    .split('#include "catalog.hpp"')[0]
    .replace("namespace nulla {", "double L=1,T=1,V=1;\nnamespace nulla {")
)
src = src.replace(
    "for (size = 0; size < 3; size++)", "for (size = 1; size < 2; size++)"
).replace(
    "auto a = bodies[size];",
    'if (rating!=.7 || label!="speed") continue; auto a = bodies[size];',
)
src += "void Suite::pursuit()" + part("nulla/first.hpp").split("void Suite::pursuit()")[
    1
].replace("18, 50", "18/L, 50/L").replace(
    "18. + gap, 50", "(18. + gap)/L, 50/L"
).replace(
    "18 + gap / 4.", "(18 + gap / 4.)/L"
).replace(
    "ms * 2.", "ms * T * 2."
).replace(
    "5000;", "5000/T;"
).replace(
    "4000 &&", "4000/T &&"
).replace(
    "contact + 750", "contact + 750/T"
).replace(
    "{0, 1}", "{1}"
)
src += (
    part("nulla/solve.hpp")
    .split("  double hi =")[0]
    .replace("1581;", "std::round(1581/T);")
    + "evaluate(law.shed);}}\n"
)
src += (
    part("decision/floating.hpp")
    .replace("#pragma once", "")
    .replace("{15, 50, 0}", "{15/L, 50/L, 0}")
    .replace("0, -.5}", "0, -.5/L}")
    .replace("forward, .5)", "forward, .5/L)")
    .replace("0, .3}", "0, .3/L}")
    .replace(
        "floating(l, a, q,",
        "q.p=scale(q.p,1/L); q.v=scale(q.v,1/V);q.spin=scale(q.spin,T);point=scale(point,1/L);lead=ms*std::llround(lead/T/ms);eta=std::llround(eta/T);floating(l, a, q,",
    )
)
src += (
    part("air/accuracy.cpp")
    .split("int main")[0]
    .replace("{.6, .8, 1.}", "{1.}")
    .replace('{0., p["top"] / 2, p["top"]}', "{0.}")
    .replace("double(range)", "double(range)/L")
    .replace("<= .7)", "<= .7/L)")
)
src += """
int main(int argc,char**argv){
 if(argc==7){ L=1.370; T=.631;V=2.170; }
 std::filesystem::create_directories(argv[3]);nulla::Suite s(argv);
 s.pursuit();s.solve(std::lround(131/T));
 labs6::GridTest g(s.out,argv[4]);g.replay(s.l,s.bodies[1],argv[5]);
 lab::accuracy(s.m,s.out,25);
}
"""
(b / "paired.cpp").write_text(src)
subprocess.run(
    [
        "c++",
        "-std=c++20",
        "-O3",
        "-ffp-contract=off",
        "-Iengine/include",
        "-Iengine/tests/air",
        "-Iengine/tests/nulla",
        "-Iengine/tests/decision",
        b / "paired.cpp",
        b / "libcx_core.a",
        "-o",
        b / "paired",
    ],
    check=True,
)
import shutil

for file in Path("engine/rules").glob("*-v1.txt"):
    if file.stem != "physical-v1":
        shutil.copyfile(file, b / file.name)
p = b / "loose-v1.txt"
p.write_text(p.read_text().replace("20 5\n", f"{(100/L)/5} 5\n", 1))
for i in range(2):
    subprocess.run(
        [
            b / "paired",
            (D if i else Path("engine/rules")) / "section13.txt",
            b / "epv-v1.txt" if i else "engine/rules/epv-v1.txt",
            b / str(i),
            (D if i else Path("audit/native/cx/decisions/cx6j")) / "grid.csv",
            "audit/native/cx/nulla/launch_bank.csv",
        ]
        + ["scaled"] * i,
        check=True,
    )
compare(b / "0", b / "1")
