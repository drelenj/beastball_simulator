# Moving fixture profiles

The four flat profiles are from separate Linux Release builds with GCC 14.2 and `-pg`. The CX-5B runs preceded the edits. Each process runs one moving fixture three times, 90,000 ticks altogether. Its only fixture selection change is the outer loop. All four final scene CSVs matched the inherited files. The unprofiled paired clock results in [moving.csv](moving.csv) measure elapsed time per tick. They exclude movement supplied by the fixture, serialisation and hashing. The profiler sees that scaffolding as well as the engine, so its percentages cannot be used as stage timings.

## Functions by stage

Leading symbols by self samples or, for functions that did not receive a sample, the measured entry point. Percentages are shares of all samples in the respective process. Zero means below the 10 ms sampling resolution. Functions may include inlined callees. In particular, history selection shares work with the broad phase inside `prepare`, and the grouped ray test is in `project`. Symbol attribution in optimized gprof output can include compiler aliases. For actual head checks and verdicts use the explicit witness stream.

| Stage | [Spread before](base-spread.gprof) | [Spread after](post-spread.gprof) | [Crowd before](base-crowd.gprof) | [Crowd after](post-crowd.gprof) |
|---|---|---|---|---|
| Geometry | WorldPose::transform 9.25%, subdivide 3.96% | WorldPose::transform 9.36%, subdivide 4.68% | WorldPose::transform 5.11%, subdivide 2.75% | WorldPose::transform 5.07%, subdivide 3.26% |
| History | HeadHistory::record 10.57% | HeadHistory::append 2.34% | HeadHistory::record 8.06% | HeadHistory::append 3.99% |
| Broad phase | Arena::step 5.29% | Arena::prepare 2.34%, Arena::step 1.17% | Arena::step 1.18% | Arena::step 1.45%, Arena::prepare 0.72% |
| Resolution | meet 1.32% | no pair reaches resolve | meet 8.25%, Arena::resolve 3.54% | Arena::resolve 11.23%, meet 3.99% |
| Head verdict | no checks | no checks | HeadHistory::initiated 0.79% | HeadHistory::initiated 0.00% |
| Balance | ground 1.76%, capture 1.32% | capture 2.34%, advance_balance 1.75% | capture 1.96%, ground 0.98% | capture 1.45%, Arena::groundings 0.72% |
| Occlusion | Camera::angle 11.45%, Scene::clear 10.13% | Rays::project 7.02%, Camera::angle 6.43% | Scene::clear 33.40%, Camera::angle 2.75% | Rays::project 6.88%, hit 4.71% |
| Capture | sample 8.37%, expose 3.08% | sample 19.88%, expose 7.02% | sample 6.29%, expose 1.77% | sample 12.32%, expose 4.35% |
| Memory | Memory::advance 1.76%, Memory::receive 1.32% | Memory::receive 2.92%, Memory::advance 0.58% | Memory::receive 1.96%, Memory::advance 1.18% | Memory::advance 2.54%, Memory::receive 1.81% |
| Beliefs | Profiles::see 0.44% | Profiles::see 1.75% | Profiles::see 0.00% | Profiles::see 0.00% |
| MESH | Referee::step 0.00%, Core::sync 0.00% | Referee::step 0.00%, Core::sync 0.00% | Referee::step 0.00%, Core::sync 0.00% | Referee::step 0.00%, Core::sync 0.00% |
| View | Core::view 0.00% | Core::publish 0.00%, Core::current_view 0.00% | Core::view 0.00% | Core::current_view 0.36% |

| Instrumented calls over three trials | Spread before | Spread after | Crowd before | Crowd after |
|---|---:|---:|---:|---:|
| Camera::angle | 4,417,014 | 1,688,247 | 3,999,408 | 1,479,444 |
| Scene::clear | 2,138,013 | 32,868 | 1,690,470 | 20,016 |
| Rays::project | 40,020 | 40,020 | 40,020 | 40,020 |
| prism::sample | 567,687 | 567,687 | 1,094,643 | 1,094,643 |
| Memory::receive | 39,936 | 39,936 | 39,936 | 39,936 |
| Memory::advance | 13,356 | 13,356 | 13,356 | 13,356 |
| contact::meet | 21,420,000 | 0 | 71,654,667 | 8,297,418 |
| ground | 2,520,001 | 84 | 2,520,001 | 84 |

The old `clear` count falls because upright bodies now share one traversal. Single rays still use the original path. The previous spread `meet` traffic included the carried ball. Samples, memory deliveries and decisions retain their cadence. Changes in percentages also reflect the smaller total time and where the compiler puts arithmetic.

## Reproduction

Run at the repository root on Linux with the CX-5B commit available. Choose an available core for CPU. The examples use core 2. Use an empty directory for the gprof run.

```bash
work=$(mktemp -d)
mkdir "$work/base"
git archive 538d70f2 engine | tar -x -C "$work/base"
cmake -S "$work/base/engine" -B "$work/old" -DCMAKE_BUILD_TYPE=Release
cmake --build "$work/old" --target cx_core -j2
cmake -S engine -B "$work/new" -DCMAKE_BUILD_TYPE=Release
cmake --build "$work/new" -j2
ctest --test-dir "$work/new" --output-on-failure
python -m engine.tests.tick_report "$work/new" "$work/base/engine" "$work/old/libcx_core.a" "$work/pairs" 2
bash engine/tests/tick_profile.sh "$work/profiles" 2
```

The paired driver links the same measuring code to each library and alternates order for five trials. A separate pass sets `CX_WITNESS=1`. It checks each inherited signature file, hashes the ordered contact stream including both ids, anatomical sites, point and normal in binary64, and checks one digest per head event including time, force, spot, verdict, participants and possession. The expected files in the parent folder came from the CX-5B library.
