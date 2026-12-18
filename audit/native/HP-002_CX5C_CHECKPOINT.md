# OWNER BRIEFING

1. **Accomplished.** Perception and contact together took 14.43 microseconds per moving tick with players spread out and 25.69 in a crowd. Both five-run medians met the targets of 17 and 31.
2. **Available now.** The engine skips distant blockers and contact pairs. The moving tests check the exact contact sequence and each head ruling in addition to the existing decisions and tracks.
3. **Unproven.** These are two 30-second workloads with prescribed movement. Neither measures a complete match or the future decision layer.
4. **Blocking.** Both workloads still cost more than the whole-engine allowance of about 6.3 microseconds per elapsed millisecond if repeated continuously.
5. **Recommended action.** Have Claude review the culling bounds and the head replay comparison. Retain both moving workloads for later testing of dead time and adaptive stepping.

## Evidence

**DESIGN COMPLETE** against the CX-5C request and [CX-5B review](cx/CX5B_LEAD_REVIEW.md) from `2bf3d8548`. **IMPLEMENTED** on `codex/cx-5c`, base `538d70f2`, engine [b88e6042](https://github.com/drelenj/beastball_simulator/commit/b88e6042d4bdf1e5a2be898c7e56bc00f6a5e30e). **TESTED** on the following paths. No change to physics, clock rates, rules, ratings, Python simulation or reference files.

| Gate | Evidence |
|---|---|
| Spread ≤ 17 | PASS. 32.31 → 14.43 µs/tick, down 55.3%. Four of five trials under 17. |
| Crowd ≤ 31 | PASS. 63.66 → 25.69 µs/tick, down 59.6%. All five under 31. |
| C++ Release | PASS. 7/7 local CTest groups. Standards scan passed with 249 sourced parameters. Rule scan matched 36 rows and 86 numeric entries. |
| CX-1 to CX-5B | PASS. Foundation, RNG, movement and T1–T10 proofs passed. All 13 perception and 14 contact signature lines matched. No reference changes. |
| Moving decisions and tracks | PASS. All 28 final track hashes and the 4,452-choice digest per scene matched the archived [spread](cx/contact/moving/spread.csv) and [crowd](cx/contact/moving/crowd.csv) files. |
| Contact and head evidence | PASS. Zero contacts and checks in spread. All 207,845 contacts and 1,076 head checks in the crowd matched. C11 and late re-entry tests passed. |
| Allocation | PASS. Zero calls to instrumented C++ allocation operators on all 60,000 measured ticks, including tick zero. |
| Sanitizers | PASS. [Linux job 155120338711](https://github.com/drelenj/beastball_simulator/actions/runs/50290851496/job/155120338711) ran ASan, UBSan and leak detection on perception, contact and both moving fixtures including the evidence comparison. Local LeakSanitizer could not inspect the sandbox. The local run on the preceding revision used ASan and UBSan with leak detection off. |
| Python | PASS. [Python suite](cx/performance/cx5c/python-suite.txt) on the unchanged simulation. 1830 passed, 23 subtests passed in 1606.71s (0:26:46). |
| Linux and Windows | PASS. [Run 50290851496](https://github.com/drelenj/beastball_simulator/actions/runs/50290851496) passed all six jobs including both Release proof suites and MSVC Debug and Release contracts. |

## Combined moving cost

[All five pairs](cx/performance/cx5c/moving.csv) measured on logical CPU 2 of an AMD EPYC 9V74 with GCC 14.2, C++20 Release, strict arithmetic, no contraction. A single measuring program linked against each library alternated order by trial. Python and the sanitizer workload used CPU 0 during the final timing batch. Each fixture supplied 28 athletes for 30,000 one-millisecond ticks. The spread fixture includes the platforms. The crowd supplies opposed block and swim actions. Timing starts after the fixture sets movement and ends before output hashing. The shared body frame is counted once. Stage medians do not sum to the independently measured total.

All values below are µs per tick. The two [CI columns per scene](cx/performance/cx5c/ci.csv) are single Release trials from the engine commit, excluding the separate evidence pass.

| Stage | Spread 5B | Spread 5C | Linux | Windows | Crowd 5B | Crowd 5C | Linux | Windows |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Geometry | 5.85 | 3.37 | 2.92 | 3.13 | 5.41 | 3.51 | 2.84 | 3.05 |
| History | 5.28 | 0.69 | 0.46 | 0.47 | 6.37 | 1.17 | 0.60 | 0.63 |
| Broad | 1.41 | 0.48 | 0.30 | 0.28 | 1.22 | 0.65 | 0.40 | 0.38 |
| Resolution | 1.25 | 0.18 | 0.14 | 0.13 | 10.35 | 5.35 | 4.99 | 2.97 |
| Head | 0.00 | 0.00 | 0.00 | 0.00 | 0.95 | 0.68 | 0.61 | 0.24 |
| Balance | 1.65 | 0.74 | 0.65 | 0.53 | 1.80 | 0.83 | 0.79 | 0.64 |
| Occlusion | 6.99 | 2.20 | 1.53 | 1.94 | 25.35 | 3.52 | 2.96 | 2.46 |
| Capture | 5.50 | 4.43 | 3.65 | 3.05 | 8.24 | 6.63 | 5.46 | 4.60 |
| Memory | 1.86 | 1.29 | 1.12 | 0.89 | 2.49 | 2.03 | 1.51 | 1.22 |
| Beliefs | 1.27 | 0.67 | 0.49 | 0.48 | 0.73 | 0.37 | 0.16 | 0.17 |
| Mesh | 0.36 | 0.17 | 0.14 | 0.15 | 0.39 | 0.21 | 0.15 | 0.15 |
| View | 0.35 | 0.21 | 0.14 | 0.15 | 0.20 | 0.15 | 0.07 | 0.08 |
| **Total** | **32.31** | **14.43** | **11.67** | **11.29** | **63.66** | **25.69** | **20.66** | **16.68** |

The [four gprof profiles and stage leaders](cx/performance/cx5c/README.md) cover both moving fixtures before and after. Over three crowded trials, calls to the capsule test fell from 71,654,667 to 8,297,418. The same 1,094,643 motion samples were taken. Crowded occlusion fell from 25.35 to 3.52 µs per tick. An intermediate build (`eab65ade`) measured 17.75 spread and 27.92 crowded. It still recalculated contact heights on level translation. The final build reuses them when both height and vertical speed remain unchanged under the same local shape. A full rebuild checks every resulting capsule across position, velocity and posture changes. Trial variation means the full difference between batches cannot be attributed to that change alone.

## Engineering checks

**Visibility.** For an upright subject the three target points have the same horizontal projection. Given the horizontal sight vector d, the signed cross product with d is linear. Its extremes over a blocking box occur at corners, and over a segment at its endpoints. Reject a box beyond the finite projected line, reject a capsule outside its radius times |d|, then check vertical overlap per remaining ray. Roundoff padding widens the candidate set. The existing finite 3D test decides visibility. Stop testing a covered part and stop traversing after all parts are covered. A nonvertical subject uses the three independent rays. Ball visibility keeps its own ray. A changed scene invalidates cached geometry, and an observer projects only on a due sensing frame. The optical test compares the masks with three independent rays through 1,024 additional seeded moving scenes.

**Capture and memory.** Time and stable athlete index order the two due queues. Merge in order and deliver before drift when both clocks fire. The sorted observation list appends directly and received tracks merge with a forward cursor. The same four trigonometric series for a sample run side by side. The MT twist, draw sequence and polynomial order are unchanged. The nonzero polar radius squared is at least 2⁻¹⁰⁴ for 53-bit uniforms, so reading its binary64 exponent and replacing it with the half-interval exponent gives the old frexp result exactly. No noise or observation was removed.

**Shared pose.** Translation reuses local shapes. Any changed limb, dive, torso or posture invalidates the cached shape. A level translation reuses the vertical coordinates. The bounding sphere updates the extremal endpoints including near ties, with a full scan outside the conservative numerical range. Ground contact uses the previous geometric test only for an unchanged shape, elevation and prone flag. Falling athletes retain the landing test.

**Head evidence.** On each horizontal axis the bound for athlete i is reachᵢ + speedᵢ × (126 + 2) ms. Reach encloses the current anatomical sphere and is at least height, span and standing reach. Speed bounds both horizontal components and is at least the league speed ceiling. If one projected separation exceeds the sum of the two bounds, the athletes cannot close to contact within the rewind plus interpolation sample under those bounds. The list also contains a displacement allowance. Each tick checks containment of the actual pose, reach and speed before reuse.

Only nearby athletes write head and neck samples. No full 17-part strike record is written each millisecond. The shared motion journal keeps a root position, velocity and shape index per athlete and tick, including isolated athletes. This is necessary for impulses, altered poses and externally supplied positions that can invalidate the forward bound. Shape records change only with local geometry. A verdict reconstructs the requested striking segment using the same two rounded additions. A missing victim sample is reconstructed at its original timestamp before the original interpolation and sweep. This preserves the whole rewind on re-entry. C11 forces late re-entry across ring rollover and compares the sparse and dense verdicts. The moving tests also compare every recorded head event with the CX-5B build. Indexed athlete-ticks were 120,000 of 840,000 spread and 840,000 of 840,000 crowded.

**Pairs.** Padded athlete boxes contain each current box until a rebuild. Retest current boxes in original stable order, retaining active-pair separation handling. Inside a possible pair, reuse a segment list only under translation smaller than one skin per athlete on each axis. Its initial three-skin expansion exceeds two skins of relative travel. Rebuild on either local shape change or displacement beyond that allowance. The original overlap, finite contact, impulse and tie rules apply in the same order. The carried ball skips rigs outside its box. Bounds and padding affect work only.

**Allocation scope.** The moving test counts C++ new and new[] calls inside perception, shared preparation and contact, starting at tick zero. The initial [Windows run](https://github.com/drelenj/beastball_simulator/actions/runs/50289618281) caught allocation on the first tick. Windows' standard library can allocate sentinels even for empty or moved maps. The revised path reuses cue and plan containers, publishes the public state once per decision tick and splices a prepared stoppage witness into the referee log. The athlete view borrows public state until the next publication or tick. This check covers the two moving workloads, including the drive stoppage. It does not bound arbitrary new messages, longer identifiers or growth of an undrained event log over a whole match.

## Remaining cost and scope

If sustained through 3,984 seconds of elapsed match time, the two final rates would use 57.5 and 102.3 seconds for perception and contact alone. This extrapolation omits real play selection, physics beyond the fixture and the actual live/dead mix. A 25-second full match is unproven. The largest remaining measured stages are capture and geometry in spread, capture and resolution in the crowd.

## Proposals for review

Keep the same timing fixtures and contact evidence when the later blocks introduce cheap dead-ball processing and adaptive stepping. Measure the time spent at each effective tick rate in a full match before revising any budget. Neither change is included here.
