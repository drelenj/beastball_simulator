"""Pin CX-5 vs CX-5B on one CPU. Build cx_shared in Release first.

python -m engine.tests.shared_report BUILD OLD_SOURCE OLD_LIBCX_CORE_A TEMP CPU
OLD_SOURCE is the engine directory from 215a8a71. Use the same C++ compiler
and Release flags for the two builds. The only edit to CX-5 is an extra
timer around the perception geometry refresh in a temporary copy.
"""
import csv
import os
from pathlib import Path
import statistics
import subprocess
import sys


def compile_reference(source, archive, temp):
    text = (source / 'src/perception.cpp').read_text()
    assert text.count('    scene.refresh();') == 1
    timed = text.replace('namespace cx::prism {',
                         'namespace cx::prism {\nStageCost::Duration old_geometry;')
    timed = timed.replace('    scene.refresh();', '''    auto geom_start = Clock::now();
    scene.refresh();
    old_geometry += Clock::now() - geom_start;''')
    (temp / 'reference.cpp').write_text(timed)
    subprocess.run([os.environ.get('CXX', 'c++'), '-O3', '-DNDEBUG', '-std=c++20',
                    '-ffp-contract=off', '-fno-fast-math', '-DCX5_BASELINE',
                    '-I', source / 'include', 'engine/tests/contact/moving.cpp',
                    temp / 'reference.cpp', archive, '-o', temp / 'before'], check=True)


def collect(build, source, archive, temp, cpu, reference=compile_reference):
    temp.mkdir(exist_ok=True, parents=True)
    reference(source, archive, temp)
    stages = {}
    # Alternate execution order. Geometry includes shared world transforms and
    # contact subdivision. History is separate. Occlusion excludes transforms.
    for i in range(5):
        for name in (('old', 'new') if i % 2 == 0 else ('new', 'old')):
            dest = temp / name
            exe = temp / 'before' if name == 'old' else build / 'cx_shared'
            subprocess.run(['taskset', '-c', cpu, exe, 'engine/rules/section13.txt',
                            dest, '1'], check=True)
            for scene in ('spread', 'crowd'):
                with (dest / (scene + '1.csv')).open() as f:
                    for row in csv.DictReader(f):
                        key = scene, row['stage'], name
                        stages.setdefault(key, []).append(float(row['us_per_tick']))
        for scene in ('spread.csv', 'crowd.csv'):
            assert (temp / 'old' / scene).read_bytes() == (temp / 'new' / scene).read_bytes()
    with (temp / 'moving.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(('scene','stage','version','median_us','us1','us2','us3','us4','us5'))
        for scene, stage, name in stages:
            trials = stages[scene, stage, name]
            writer.writerow((scene, stage, name, statistics.median(trials), *trials))


if __name__ == '__main__':
    collect(*map(Path, sys.argv[1:5]), sys.argv[5])
