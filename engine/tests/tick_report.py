"""Linux paired cost and bitwise evidence against CX-5B.

python -m engine.tests.tick_report BUILD BASE_ENGINE BASE_LIBCX_CORE_A TEMP CPU
Use a Release build of 538d70f2 for BASE_ENGINE and its library. Build both
versions with the same compiler. Keep evidence processing outside cost runs.
"""
import os
from pathlib import Path
import subprocess
import sys

from .shared_report import collect


def reference(source, archive, temp):
    subprocess.run([os.environ.get('CXX', 'c++'), '-O3', '-DNDEBUG', '-std=c++20',
                    '-ffp-contract=off', '-fno-fast-math', '-DCX5B_REFERENCE',
                    '-I', source / 'include', 'engine/tests/contact/moving.cpp',
                    archive, '-o', temp / 'before'], check=True)


if __name__ == '__main__':
    build, source, archive, temp = map(Path, sys.argv[1:5])
    os.environ.pop('CX_WITNESS', None)
    collect(build, source, archive, temp, sys.argv[5], reference)
    audit = Path('audit/native/cx')
    for exe, side in ((temp / 'before', 'old'), (build / 'cx_shared', 'new')):
        out = temp / side
        subprocess.run([exe, 'engine/rules/section13.txt', out, '1'],
                       env=dict(os.environ, CX_WITNESS='1'), check=True)
        for scene in ('spread', 'crowd'):
            for suffix, folder in (('.csv', 'contact/moving'), ('_evidence.csv', 'performance')):
                name = scene + suffix
                if (out / name).read_bytes() != (audit / folder / name).read_bytes():
                    raise SystemExit(f'{side} mismatch in {name}')
