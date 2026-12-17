# CX-1 lead review

Lead: Claude, 17 Dec 2026. Reviewed: `codex/cx-1` @ `ceeb1c358c151b39ac3549265efaeb858dea500f`.

## Independent checks
| Check | Result |
|---|---|
| Tag `ref/rb-3-52` | Annotated tag object, resolves to `0eeb037a0207de4a69d38304564e91da8fd63805` |
| Python source untouched | `git diff 0eeb037a0..ceeb1c35` changes only `engine/`, `audit/`, `.github/workflows/cx.yml` and `BEASTBALL_RULEBOOK.md` (byte-identical to `claude/hp002-audit` @ 41608b745) |
| Local build (Linux, g++, Release, pybind11 3.0.1) | Builds; CTest 1/1; rules source check 36 rows, 83 values |
| RNG parity (local) | Passes: random, uniform, gauss, gammavariate, getrandbits, choice, shuffle, 10^6 each; int, negative, multiword, UTF-8 and NUL string seeds; state exchange |
| PARITY (local) | 100 snapshots byte-identical with matching Python state hashes; 100 goal-aperture and 4,400 zone comparisons; all eight required situation tags present |
| SPEC (local) | Flight: independent RK4 solution vs CX within 1 mm (Python 6.8 mm off, logged); rulebook 9.3: thaw 17,345 ms and immunity end 27,345 ms for a hit at 12,345, CX and Python agree |
| CI run 49929724683 | Success on Linux and Windows, head `ceeb1c35` |
| State model | Ten body segments; travel, torso and gaze headings; jump states; carry poses; per-athlete beliefs about others; ball material; release parameters; public coach state; flat player and coach tendency tables |
| Test quality | The flight SPEC uses an RK4 solution independent of both engines; the freeze SPEC reads its durations from the rules file; the snapshot test hashes both the wire and the Python state input |

## Classification
Concur with the classification as delivered (16 KEEP / 83 REBUILD / 9 NEW technical; 1 / 53 / 0 autonomy). The starred qualifications are accepted: RT-03 (flat resistance still live in `c3_holds_kick`), PM-09 (specific teammate signals exist beside null M2), BT-08 (live bounce scores; finishing flight ends at the ground), KA-02 (set and save choices exist beside the positioning formula), KA-08 (the installed release adds Bow Accuracy yaw), KA-12 (the loose-acquisition guard is separate from the thaw). Each corrects the lead's register; the registers stand corrected by these rows.
RR-05b is no longer pending: the owner answered all section 14 items on 16 Dec (CX-1 amendment 2), and rulebook 1.1 at 41608b745 already carries them.

## Items for CX-2
1. **Deceleration rating (owner question).** The state model adds a separate `Deceleration` rating. The owner ruled on 16 Nov that braking and turning come from Agility (no Deceleration knob); on 16 Dec he ruled that ratings must allow a fast player slow to speed up and slow down and an efficient speed-changer without top end. Leave the slot unset and derive braking from Agility until the owner rules.
2. **Archer ratings.** The K10 workbook's `disruption` column predates the 27 Nov rename (the top agent is now Archery, with Disruption and Suppression as sub-agents). The adapter stores it as Disruption and leaves Archery and Suppression unset. Record the mapping as a roster-data item (KA-13); author the three separately before Archer decisions are built.
3. **KA-07** stays an owner question (the 5 Dec ruling normalised league Keepers around 10 ft; the K10 record shows 11.41 ft and 568 kg).
4. **CX-2 order.** Concur with the proposed order: contracts and the first ideal-spec tests, then the body, locomotion and timing labs, then the throw lab and one airborne contest, then perception, beliefs, contact and open menus, then calibration, with tendencies last. Step 1 waits on the lead's ideal-spec document.

## Recommendation
CX-1 is IMPLEMENTED and TESTED as stated; recommend the owner ACCEPT it. Next: the lead writes the ideal spec (measurable targets and acceptance tests) for CX-2 steps 1 and 2.
