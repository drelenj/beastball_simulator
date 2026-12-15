# Beastball decision and performance audit
**RB-3-50c · 13v13 · 15 December 2026 · Decision brief for the simulator builder**

**Finding.** The simulator can throw farther than its decision system allows. It can also exclude short throws, safer alternatives after a failure, second choices on scripted plays, shots and legal exchanges before the athlete evaluates them. Removing PASS_MAX_M alone will leave independent restrictions in place.

**Design correction.** My prior advice to preserve the 3–30 m window and redesign Flood around it is withdrawn. Keep the playbook geometry for the first comparison. In the earlier Designer Answers, treat numbers for trailing, leverage, closing, reaction and opening as coaching cues. They describe what a player expects to work. They must never define which legal actions exist.

## What the builder should change first

1. **One set of possible actions per player.** Generate ordinary actions from that athlete’s observations, remembered tracks, own motion and role. Add coordinated and specialist options. Keep a complete receiver list even when a play specifies a primary. Include legal throws to space, including a remembered run with uncertainty. Never enumerate invisible players from world state to give the carrier targets.
2. **Evaluate the throw before rejecting its distance.** Combine candidate catch location, release timing, throw speed and flight path. Use the same ball material, gravity, reach and fatigue model as execution. A maximum-speed flight establishes possible range. A slower flight may be the better pass. For a lead, solve where the receiver could be when it arrives.
3. **Separate risk from impossibility.** An interceptor who might arrive, a possible drop, a missed connection going out of bounds or an imperfect stance reduces expected value. A rule forbidding the action, missing control, a genuine physical commitment or no reachable trajectory can prevent it. An athlete can act on a mistaken belief. The motor and referee must still resolve the real attempt.
4. **Make tactics influence preference.** The call orders attention, assigns routes and predicts teammate commitments. It cannot delete an unrelated outlet. Pressure changes the time available. Expiry ends the scripted preference. Personal reaction time continues to apply.
5. **Make exclusions inspectable.** Log every perceived target and candidate family with provenance, plus whether the player considered, valued, chose, attempted and completed it. Record the exact reason for any exclusion. Never describe an unsearched trajectory as physically impossible.

## What I reproduced

| Isolated scene | Result in the checked-out code |
|---|---|
| Same clear forward pass at 30.00 and 30.01 m | The ordinary candidate vanished at 30.01 m. A 2 m target was also excluded. |
| Same open 9 m target at 599 and 600 ms of control | Only carry appeared at 599 ms. Pass joined carry at 600 ms. |
| Open lateral pass from (20, 50) to (20, 60) | At the computed 59.48 m/s, estimated miss-to-line time was 0.673 s. Switching A4 on removed the candidate. |
| Two open receivers, 11 and 14 m away | Both appeared initially. Supplying a prior geometry failure for a pass removed both on the next base read. |
| Quick route at 22.00 and 22.01 m | The helper produced a 48 m/s throw at 22.00 and none at 22.01. The ordinary menu is separate. |
| Restart helper at 3.99, 4, 34, 34.01 m | Only 4 and 34 survived. This probe did not exercise a mandatory snap. |
| Flood, S holding after the first pass | At 30 m J and protect reached the selector. At 30.01 m it received carry and protect. A synthetic 12 m ordinary pass option valued at 100 was supplied in both cases and omitted from both menus. |
| Empty goal at 32.00 and 32.01 m | The standard base menu contained a shot at 32.00 only. Both distances had a flight solution. |
| Runner moving forward at 8 m/s past a stationary giver | The stride check passed with estimated top speed 30 m/s and failed at 36 m/s. Actual motion was unchanged. |

### How many longer throws are physically plausible?

I reclassified the 641 recorded PC6 handler decisions from the four-game audit. There were 228 true first-pass predicates. The ordered categories were 27 selected target labels, 64 late, 23 pressured, 27 unseen, 68 long and 19 other. Several predicates can occur on one decision. This is a count of observed opportunities, not 228 possessions or pass attempts.

**All 68 distances in the long category had a trajectory** at both 35 and 45 m/s with RB3’s quadratic-drag solver. Distances ranged from 30.35 to 44.67 m. At 35 m/s the calculated flight times ranged from 0.881 to 1.313 s. Flood and Sail accounted for 37 S-to-J observations, Seam for 14 R-to-E and Glance for seven R-to-J.

This is a controlled distance check using a stationary target at the release height of 1.6 m, with no intervening players. It does not establish which actual throwers would complete those passes, or even how many would choose to attempt them. The original sample is PC6. No PC7 or league scoring improvement is claimed.

## What should remain authoritative

- **Player knowledge.** Delivered sensory evidence, learned and scouted beliefs, authorized public signals, communicated calls and own-body feedback. Test with paired worlds that differ only outside the player’s knowledge.
- **Physical execution.** Actual acceleration, fatigue, braking, reach, throw and catch mechanics, body orientation, occupied hands, reaction delay, release error, ball flight and contact. Review provisional estimates, preserve physical constraints.
- **Rules.** Legal restarts, snap hold, offside, field and goal geometry, possession and tackle clocks, eligibility, Keeper Zone residence, protection, valid contact, budgets and immunity. Distinguish the player’s estimate of legality from the referee’s eventual ruling.
- **Finite computation.** Search can be bounded by a conservative physical proof or a documented approximation. Keep at least one evaluation per plausible receiver and refine around competing trajectories. If the search budget is exhausted, label it as incomplete and compare with a higher-resolution reference. Never replace the 30 m cap with a different fixed range or a nearest-N receiver list.

## Scope and confidence

The source is [drelenj/beastball_simulator at 1e9df9f](https://github.com/drelenj/beastball_simulator/commit/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce), branch codex/rb-3-50c. I followed [soak configuration](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/soak/run.py#L27), [trial construction](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/blitz1/trial.py#L34) and [runtime patches](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/substrate.py#L122). Both means a shared path in FINAL4_K10 and FINAL4_K10_PC7, conditional on the situation. Cards refers to the 22 attack scripts. Quick, Restart, Called and Situational identify narrower paths. Older branches are identified where relevant.

The accompanying mechanical inventory scans 107 non-test Python files and 27,040 lines directly in native, native/rulebook, native/emergence, core_src and b1. Its 11,611 syntax matches include harmless checks, legacy code and tools. They are search leads. The register below contains 54 reviewed items, including 13 with direct probe evidence, calibration questions and one false positive. A trace is source evidence, not a measured incidence. This is a broad audit of the active match path, not a proof that every possible action, generated patch, historical simulator, training tool or optional switch combination has been exercised.

**Validation.** Two targeted runs passed 162 existing tests on Python 3.12.16. The runs cover card reads, Keeper behavior, contact timing, handoffs, shooting, flight, movement and blocking. Some freeze existing restrictions as expected behavior. Passing them does not establish that the design satisfies the new requirement. No simulator edits, new league runs or full-suite run were made.

## Decision register

P0 means remove or redesign the exclusion first. P1 means revise or verify the model before promoting it. P2 means calibrate or preserve a documented assumption. Probe means the specific example was exercised in isolation. Trace identifies a code path. Source links are pinned to the reviewed commit.

### Passes

**01 · Ordinary pass window**  
P0 · Both · Probe · [cognition_rb3:347](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L347) · [cognition:407](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L407)

The base pass list discards teammates below 3 m or above 30 m before it evaluates a flight. The same builder supplies Keeper distribution.

**Recommendation.** Generate stationary, led and space passes to every eligible tracked teammate and credible remembered run. Check reach and timing per delivery. Include short flips alongside handoffs.

**02 · Card distance filter**  
P0 · Cards · Probe · [attack_options:234](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L234)

A second independent 3–30 m check precedes projected aim. Editing the ordinary evaluator alone still leaves abbreviated card choices.

**Recommendation.** Use the common generator for the named read and every other target. Verify 2.99, 3, 30 and 30.01 m in both mirrors.

**03 · Missed-pass boundary veto**  
P0 · Both · Probe · [cognition_rb3:356](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L356) · [cognition_rb3:482](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L482) · [rulebook/config:65](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/config.py#L65)

A4 rejects a pass when a straight-line miss would reach a boundary in under 1 s beyond the receiver. It divides remaining distance by requested speed. An open lateral 10 m pass failed. A faster throw can be disfavored solely for being faster.

**Recommendation.** Charge turnover risk times estimated miss probability. Evaluate the actual path, boundary, pursuit, possible recovery and score context.

**04 · New handler lockout**  
P0 · Both · Probe · [cognition_rb3:193](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L193) · [cognition_rb3:374](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L374) · [cognition_rb3:385](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L385)

For the first 600 ms without recognized pressure, ordinary passes need 10 m gain and 4 m clearance. A 9 m target in an empty lane reappeared at exactly 600 ms.

**Recommendation.** Use actual control, preparation time, pre-catch observation and risk. Do not add a generic hold after secure control.

**05 · Pass speed ceiling**  
P0 · Both · Probe · [ladder:38](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/ladder.py#L38) · [throw_speed:15](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/throw_speed.py#L15) · [port:597](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L597)

The active nominal request is capped by estimated catch safety, 80 m/s and half the player's maximum. The older helper also halves the ceiling. At power 1.0 and catching .70 the 40 m nominal request was 59.48 m/s versus 134.1 available before fatigue.

**Recommendation.** Try a range of powers up to current capacity. Model missed catches, touch error and timing in value. Never default every throw to maximum.

**06 · Flat lane rejects all techniques**  
P0 · Both · Probe · [cognition_rb3:353](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L353) · [paired_policy:20](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/paired_policy.py#L20) · [paired_policy:64](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/paired_policy.py#L64) · [prism_core:379](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L379)

The horizontal interception estimate excludes negative margins before route-specific alternatives. Height influences flight time but the interceptor need not reach ball height. A player in the middle of a 20 m line denied all three tested heights.

**Recommendation.** Compare simultaneous 3D reachable volumes, body orientation, hands readiness and actual flight. A possible interception is a risk, not an impossible throw.

**07 · Receiver chosen before delivery**  
P0 · Both · Trace · [prism_core:171](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L171) · [prism_core:194](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L194) · [prism_core:209](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L209) · [prism_core:485](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L485)

Only the selected pass enters the technique chooser. With no threats it returns direct. With pass_speed enabled, fast, loft and bounce use nominal speed despite distinct factors. Wait is skipped below 1.6 m/s receiver speed. Bounce targets two thirds of the path.

**Recommendation.** Compare receiver, timing, speed and flight together. Trace bounce through the second leg to a catch. Check whether a slow runner benefits from a delayed throw.

**08 · Quick-only restrictions**  
P0 · Quick · Probe · [play_options:149](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/play_options.py#L149) · [play_options:192](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/play_options.py#L192) · [play_options:218](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/play_options.py#L218)

Only listed routes qualify. Quick requires 3–22 m, 2.6 m separation now and at projected arrival, 1.35 and 1.1 m margins, speed at most 48 m/s, aim clamping and 7.5 m boundary spacing. This helper uses time since control. A regular pass may survive separately.

**Recommendation.** Use quick timing to score rhythm. Retain a longer outlet, a contested catch and early throws to the edge in the same menu.

**09 · Emergency outlet filter**  
P0 · Both · Trace · [contact_layer:273](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/contact_layer.py#L273) · [contact_layer:293](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/contact_layer.py#L293)

The Archer-response pass helper requires 3–20 m, 2.8 m separation, additional standard clearance and A4 checks, reduced lead speed, 7 m boundary spacing and 1.2 m margin. Only its best pass is proposed.

**Recommendation.** Let the threat change the expected cost of holding possession. Reuse all eligible throws. Verify the chooser executes the speed it priced.

**10 · Restart distribution**  
P0 · Restart · Probe · [cognition_v3:138](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_v3.py#L138) · [cognition_v3:175](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_v3.py#L175) · [cognition:214](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L214)

Generic restart options require 4–34 m, a track no older than 1 s and targets within 0.6–99.4 m. A1 adds a lane veto. The older helper also uses 4–34. Mandatory snap geometry is a separate case.

**Recommendation.** Preserve required taker, spot, snap and restart legality. Test free distributions to near and far teammates, including legal edge catches.

**11 · Lead and catch-point clipping**  
P1 · Both · Trace · [cognition:238](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L238) · [cognition_rb3:463](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L463) · [turnovers:18](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/turnovers.py#L18) · [attack_options:236](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L236)

The ordinary lead clamps both coordinates to 2–98 m, with distance/speed flight time. The card lead uses another projected aim and keep-in logic. A valid catch point can move several metres from the runner.

**Recommendation.** Use the same material and release time in prediction and execution. Model playable catch volume at the line instead of silently moving the point.

**12 · Range value saturation**  
P1 · Both · Trace · [cognition_rb3:186](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L186) · [cognition_rb3:358](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L358)

Gain is clipped to −15 through +25 m. Space and clearance rewards plateau at 10 m. The distance cost continues. Long throws would be undervalued even after the ban disappears.

**Recommendation.** Compare expected next possession value, field location, chance to score, tackle count and turnovers. Check whether value really plateaus.

**13 · Failure suppresses unrelated options**  
P0 · Both · Probe · [port:669](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L669) · [cognition:309](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L309) · [cognition:412](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L412)

A rejected_geometry:pass outcome removes the pass category from the next base read. Two open teammates disappeared together. The base logic also checks a banned category for shots and press. Specialist paths can differ.

**Recommendation.** Remember the specific failed attempt and reason. Re-evaluate different receivers, arcs, speeds and changed circumstances immediately when the athlete has control and resources.

### Finishing

**14 · Shot selection distance**  
P0 · Both · Probe · [cognition:380](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L380) · [emergence/params:16](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/emergence/params.py#L16) · [port:170](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L170)

Default policy ends shots at 32 m. Even the policy setting has an 8–60 m range. A shot existed at 32 m and vanished at 32.01 in the same empty scene.

**Recommendation.** Use policy to weight risk. Generate any reachable legal finish, including a last-possession long attempt.

**15 · Shot power**  
P0 · Both · Probe · [cognition_rb3:569](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L569) · [prism_core:133](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L133) · [port:700](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L700)

A shot uses min(80, half maximum). Power .70 gives 50.29 m/s against a 100.58 m/s fresh capability. The selected shot speed is not the athlete’s throwing limit.

**Recommendation.** Generate controllable speeds through current maximum and model the accuracy cost. Compare fast, placed and lofted attempts from the same spot.

**16 · One Keeper lane can cancel every shot**  
P0 · Both · Trace · [cognition_rb3:561](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L561) · [cognition_rb3:600](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L600) · [cognition_rb3:610](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L610) · [prism_core:144](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L144)

The initial 9 by 3 aim grid is trimmed by a 0.3 m inset. It chooses by Keeper margin, requires 0.3 m and can discard the whole shot when a field defender blocks that one lane. Later finishing refinement cannot restore a missing shot.

**Recommendation.** Test every plausible aperture before ranking. Include size, height, release point, reach, Keeper momentum and rebound value. Test a blocked best lane with a clear second lane.

**17 · Carry route sampling**  
P1 · Both · Trace · [paired_policy:117](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/paired_policy.py#L117) · [prism_core:395](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L395) · [cognition_rb3:622](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L622)

The specialized finish menu appears inside 20 m with three straight and two bent paths. A separate direct-goal heuristic uses 30 m approach and 5 m clearance. These are local proposal limits. Ordinary carrying can still exist.

**Recommendation.** Compare a continuous reachable set of run lines against throwing, including a breakaway that starts outside 20 m.

### Play selection

**18 · First feasible option wins the card slot**  
P0 · Cards · Probe · [prism_core:454](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L454) · [attack_options:209](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L209) · [attack_options:244](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L244) · [attack_options:248](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L248)

The selector stops at the first feasible scripted action, then admits selected finishes, contact and protection choices. Ordinary outlet passes drop out. A 12 m alternative supplied at value 100 never reached either tested final menu.

**Recommendation.** Union ordinary and scripted options before ranking. Award a coordination benefit to the planned route. Preserve self-protection and open improvisation.

**19 · Timeout, pressure and frozen roles**  
P0 · Cards · Trace · [attack_options:180](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L180) · [attack_options:201](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L201) · [attack_options:231](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L231) · [rulebook/attacks:113](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/attacks.py#L113)

One designated frozen role, predicted pressure or lateness can remove the whole read list. Late scripted passes generally leave only S. The quick 1.5 s and 4 s clocks serve the playbook.

**Recommendation.** Expire scripted priority only. Remove the affected player or unavailable action. Score live alternatives until actual loss of control or a rule deadline.

**20 · Scan and keep state**  
P1 · Cards · Trace · [attack_options:204](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L204) · [attack_options:263](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L263) · [rulebook/attacks:116](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/attacks.py#L116)

The empty-list scan can recur inside the quick window. Scan uses retain. With a runner, retain can set keep, and any nonempty mesh label makes the script record kept.

**Recommendation.** Separate looking, protecting, committing to keep, exchange rejection and release. Test a missed observation followed by a legal give.

**21 · Fixed aim and second handler**  
P1 · Cards · Trace · [attack_options:158](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L158) · [attack_options:164](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L164) · [rulebook/attacks:96](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/attacks.py#L96) · [rulebook/attacks:135](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/attacks.py#L135)

A numbered carry aims at depth +4. Only named linked handlers continue the script. The handler’s own entry has zero velocity in the read tuples.

**Recommendation.** Keep coached landmarks and continuations. Use real self-motion when estimating races. A different catcher gets immediate live choices.

**22 · Formation eligibility**  
P1 · PC7 · Trace · [rulebook/book22:56](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/book22.py#L56) · [rulebook/playbook:78](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/playbook.py#L78) · [rulebook/atlas:170](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/atlas.py#L170)

JET is offered only at exactly 10 m on scrimmage, VERT beyond 10 m, OPEN excludes motion, and some defensive schemes are filtered by distance. These constrain the coach’s menu and differ from player physics.

**Recommendation.** Separate authored call availability from actual rules. Build legal variants where the geometry fits. Preserve snap-lane and neutral-zone checks.

**23 · Route and read switches**  
P1 · Cards · Trace · [attack_reads:11](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_reads.py#L11) · [rulebook/attacks:159](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/attacks.py#L159) · [rulebook/attacks:240](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/attacks.py#L240)

Sign tests and relative proximity sort reads. A route may wait for a fixed width or depth while its passing window opens earlier. These jobs can be valid tactics.

**Recommendation.** Use the designer’s earlier numeric cue answers as graded evidence of coverage. Never use them to forbid an otherwise possible action.

### Exchanges

**24 · Minimum runner speed and direction**  
P0 · Both · Probe · [read_handoff:83](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/read_handoff.py#L83) · [read_handoff:211](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/read_handoff.py#L211) · [read_handoff:328](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/read_handoff.py#L328) · [rulebook/handoff_block:229](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/handoff_block.py#L229)

Immediate read requires passing speed at least 25% of the runner’s estimated top speed and positive forward velocity. An 8 m/s runner passed the speed test with a 30 m/s rating and failed at 36. The motor instead checks actual hand reach, timing and transfer energy.

**Recommendation.** Keep an in-stride bonus for the play. Admit standing, lateral, slower and reversing transfers wherever rules, control and reach permit. The probe isolates the stride test only.

**25 · Transfer assumptions**  
P1 · Both · Trace · [read_handoff:223](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/read_handoff.py#L223) · [cognition_rb3:454](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L454) · [rulebook/handoff_block:234](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/handoff_block.py#L234)

A return to the last giver is suppressed for 2 s. Predicted hand separation uses combined reach, while execution includes a ball radius of slack and penalizes difficult contact.

**Recommendation.** Keep timing uncertainty and realistic transfer error. Use the same physical envelope. Treat repeated exchanges as a risk rather than a ban unless the owner adds a rule.

**26 · Mesh and Jet timing**  
P1 · Situational · Trace · [read_handoff:317](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/read_handoff.py#L317) · [rulebook/plays:18](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/plays.py#L18) · [port:737](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L737)

A coordinated meet may be refused inside one exchange interval. Jet staging has fixed tolerances, and the special toss uses a 0.35 s horizon and receiver speed check. These are mode-specific limits.

**Recommendation.** Keep control and reach checks. If the planned play misses, allow a feasible ordinary transfer or throw during the remaining possession.

**27 · Read substitutes for other carries**  
P1 · Both · Trace · [prism_core:338](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L338) · [prism_core:395](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L395) · [prism_core:405](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L405) · [prism_core:720](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L720)

A live read can replace a normal carry with its own keep line. A continuing mesh may return before the general menu. The paired values are anchored to a common average for a committed defender.

**Recommendation.** Preserve real motor commitments. Until commitment, allow a third path or different exchange and compare actual outcomes of keep and give independently.

### Movement

**28 · Carry and lane choices**  
P1 · Both · Trace · [cognition:393](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L393) · [cognition_rb3:391](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L391) · [play_options:18](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/play_options.py#L18)

Ordinary initial carry aims 10 m forward with 6 m drift near a threat. Four extra escape angles are tried under pressure with no safe pass. Lane reading uses five fixed offsets. A viable third path can be absent.

**Recommendation.** Seed paths with the play call and refine around predicted gaps, braking and lateral acceleration. Allow escape carries even with a pass available.

**29 · Off-ball positioning**  
P1 · Both · Trace · [emergence/positioning:9](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/emergence/positioning.py#L9) · [emergence/positioning:44](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/emergence/positioning.py#L44) · [cognition:193](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L193)

Generic positioning samples stay or eight 6 m moves, clipped to 3–97 m. The wrapper passes no carrier position to the optional lane term. Spacing bonuses saturate.

**Recommendation.** Include current velocity, a reachable stop, pass windows, open edges and runs that improve confirmed teammates’ options.

**30 · Race estimates**  
P1 · Both · Trace · [cognition_rb3:247](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L247) · [cognition_rb3:682](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L682) · [attack_options:9](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/attack_options.py#L9)

Opponent ETA starts with a typical acceleration of 8.75 and a planning speed of 31.2928 m/s. Own time-to-cover accounts for moving away but does not credit existing forward speed. Channel rejects a tied race.

**Recommendation.** Estimate opponent capabilities from scouting and observations. Use the same acceleration and directional model for self, team and rival. Record uncertainty in arrival margins.

**31 · Pursuit by proximity rank**  
P1 · Both · Trace · [cognition:495](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L495) · [cognition_rb3:501](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L501) · [prism_core:769](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L769)

Base loose-ball pursuit requires no more than one closer teammate or a near-ball exception. An in-flight estimate is limited to 0.8 s. The route can favor two nearby slow players over the fastest arriving player.

**Recommendation.** Compare time to a playable intercept, coverage costs and known commitments. Avoid assigning players with a shared hidden ranking.

**32 · Zone behavior overrides**  
P1 · Both · Trace · [cognition_rb3:670](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L670) · [cognition_rb3:782](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L782) · [cognition_rb3:825](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L825) · [rulebook/zone_residence:110](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/zone_residence.py#L110)

The legal five-second residence clock coexists with earlier departure margins, involvement distances and fixed timing tests that can replace an intended action. Defender reentry also has a separate behavior timer.

**Recommendation.** Enforce the clock at the rule layer. Let the player estimate the odds of finishing, marking or exiting in time, including legal late risks.

**33 · Technique and direction discretization**  
P1 · Both · Trace · [individuation:27](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/individuation.py#L27) · [prism_motion:5](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_motion.py#L5) · [port:561](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L561)

Movement aim is rounded to an agility-dependent angular grid. Spin, dodge and hurdle use fixed multipliers including a .36 jump-height fraction for a hurdle. These are execution assumptions.

**Recommendation.** Validate attainable angles, speed loss and height by action and athlete. Compare successful and failed attempts around a threshold before removing a motor restriction.

### Defense

**34 · Press permission by headcount**  
P0 · Both · Trace · [cognition:513](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L513) · [cognition:523](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L523) · [prism_core:516](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L516)

The base press builder requires no more than one closer field teammate. It does not compare their arrival times. Press-linked contact options can be lost downstream.

**Recommendation.** Generate pursuit, contain and help for each eligible defender. Use expected arrival, teammate intent and cost of abandoning a mark to rank them.

**35 · Coaching forbids pressure**  
P1 · Called · Trace · [play_options:400](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/play_options.py#L400) · [play_options:409](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/play_options.py#L409) · [prism_core:516](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L516) · [rulebook/book22:109](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/book22.py#L109)

Several directives return allow_press false. General man help uses 5 m, zonal marking 10 m and help 12.5 m. An available faster helper may be suppressed.

**Recommendation.** Price assignment discipline and reaction delay. Keep a legal emergency response when abandoning a mark prevents a higher-value chance.

**36 · Baseline leash**  
P1 · Situational · Trace · [rulebook/config:53](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/config.py#L53) · [cognition_rb3:105](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L105) · [prism_core:680](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L680)

The older behavioral instruction aims to keep defenders near a mark or within a 25 m ball leash. It is explicitly provisional. The PRISM live path is distinct from its restart and legacy paths.

**Recommendation.** Keep as a team preference. Instrument actual overrides by path. Do not attribute every live decision to this baseline.

**37 · Carrier identity confidence**  
P1 · Both · Trace · [cognition:321](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L321) · [paired_policy:73](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/paired_policy.py#L73) · [prism_core:528](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L528)

Base possession inference uses 1.8 m. The fresh contact test uses matching captures, 1.6 m, a .25 m nearest advantage, height and relative speed. It can disagree with base inference.

**Recommendation.** Use one calibrated possession belief with action-specific confidence costs. Preserve actual eligibility checks on contact and Keeper protection.

### Contact

**38 · Fixed reach and engagement distances**  
P1 · Both · Trace · [contact_layer:19](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/contact_layer.py#L19) · [contact_layer:97](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/contact_layer.py#L97) · [rulebook/handoff_block:378](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/handoff_block.py#L378) · [rulebook/handoff_block:400](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/handoff_block.py#L400)

Decision windows include .42 s, 4.2 m, 2.6 m and 1.65–1.85 m depending on job. Certain actual off-ball and carrier contact paths use a 2 m centre test. These do not scale uniformly with anatomy.

**Recommendation.** Separate preparation distance from legal contact. Derive reach from position, posture, body dimensions, existing contact and approach. Preserve all legal-contact limits.

**39 · Block commitment and force**  
P1 · Both · Trace · [rulebook/handoff_block:29](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/handoff_block.py#L29) · [rulebook/handoff_block:332](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/handoff_block.py#L332) · [rulebook/handoff_block:341](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/handoff_block.py#L341) · [rulebook/handoff_block:519](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/handoff_block.py#L519)

Block validity uses a 2.5 s commitment limit and ends with the real carrier over 4 m past or over 9 m away. Multiple blockers are capped at 1.85 times the strongest. A discrete contact cooldown is 850 ms.

**Recommendation.** Use physical leverage, contact geometry and recovery for force and readiness. A tactical release should depend on perceived carrier progress. Test blind-side blocks with identical observations.

**40 · Protection and contact rewards**  
P2 · Both · Trace · [substrate:135](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/substrate.py#L135) · [prism_core:18](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L18) · [contact_layer:121](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/contact_layer.py#L121)

Brace has a .35 strip-hazard multiplier in the contact patch. Evasion and contact use preset values. These are physics or ranking assumptions, distinct from a missing option.

**Recommendation.** Calibrate against grip, balance, pressure and skill. Check for dominant actions and sharply different outcomes under tiny speed changes.

### Perception

**41 · Visible player discarded by memory rank**  
P1 · Both · Trace · [port:443](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L443) · [prism_core:15](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L15)

The ordinary PRISM track pool has 20 slots and 2 s retention at .70 focus, adjusted by rating. Ball first, then proximity, then recency can drop a currently visible distant outlet behind closer old tracks.

**Recommendation.** Separate current perception from remembered tracks. Preserve physically visible options subject to attention. Use role, intended read, recent gaze and uncertainty when allocating memory. Never expose unobserved truth.

**42 · Special latency exception**  
P1 · Cards · Trace · [rulebook/port:349](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/port.py#L349) · [port:390](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L390)

The exchange path can inject a runner observed in a frame captured at the current instant. Other tracks come from delayed observations. This is an actual sighting, but its availability depends on a job flag.

**Recommendation.** Give accelerated processing a consistent physiological or rules basis. Compare identical catches with and without the play call. Preserve truthful own control.

**43 · Identity and skill knowledge**  
P1 · Both · Trace · [port:340](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L340) · [rulebook/port:79](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/port.py#L79) · [rulebook/port:268](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/port.py#L268) · [rulebook/port:288](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/port.py#L288)

Frame signals include direct holder identity. The pass estimator receives exact team catching baselines and the read solver receives roster speed for tracked teammates. These are preloaded priors, not live fatigue readings.

**Recommendation.** Document which information is public, self-known or scouted. Keep legal public signals. Replace unauthorized exact attributes with learned beliefs and verify that a hidden rival cannot change a decision.

**44 · Specialist visibility and fixed recognition cutoffs**  
P1 · Both · Trace · [perception:25](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/perception.py#L25) · [port:323](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L323) · [port:358](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L358) · [cognition:283](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L283)

Within 2 m visibility can bypass blocking. Platform visibility bypasses the occlusion mask and field cone. A field player's draw cue ends beyond 70 m. The Archer target helper requires a track at most 700 ms old.

**Recommendation.** Validate each sensor assumption against the fictional sport. Separate public indicators, line of sight and declining confidence. Never relax actual target eligibility, zone or freeze rules.

### Keeper

**45 · Threat horizon and save menu**  
P1 · Both · Trace · [cognition_rb3:994](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L994) · [prism_core:587](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L587) · [prism_core:615](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L615) · [b1/emergence_intents:253](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/b1/emergence_intents.py#L253)

Course prediction stops at 3 s and a save is driven by a predicted goal crossing. The settle alternative uses a 40 m check. Particular predicted motor plans can shrink the menu. A dangerous pass across goal can deserve intervention without a goal crossing.

**Recommendation.** Evaluate legal claims, positioning and interceptions from reachable ball states, with the risk of leaving goal. Retain real reaction, reach, launch and landing limits.

**46 · Distribution and role restrictions**  
P1 · Both · Trace · [cognition:379](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L379) · [cognition:403](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L403) · [cognition:439](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L439) · [rulebook/test_rb348_read_handoff:82](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/test_rb348_read_handoff.py#L82)

Keeper does not receive the base field shoot or carry proposal. The shared pass builder applies the same range and hold restrictions. Keeper can access read handoffs. A +4 pass preference is also present.

**Recommendation.** Map each allowed Keeper action to an explicit rule. Remove unsupported distribution restrictions. Verify role legality before adding Keeper carries or shots.

### Archer

**47 · Priority becomes exclusion**  
P1 · PC7 · Trace · [rulebook/book22:170](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/book22.py#L170) · [blitz_archery:136](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/blitz_archery.py#L136) · [rulebook/port:320](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/port.py#L320)

The defensive front selector can keep only preferred targets or drop save-tagged ones. SAVE_BUDGET clears the list on the offensive directive, where current eligibility may already preclude action.

**Recommendation.** Keep possession, immunity, zone, role and budget constraints authoritative. Use defensive priorities as values. Test that a legal alternative survives a failed preferred action.

### Execution

**48 · Limited trajectory search**  
P1 · Both · Trace · [rulebook/ball_material:85](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/ball_material.py#L85) · [rulebook/ball_material:111](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/ball_material.py#L111) · [substrate:172](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/substrate.py#L172)

The configured quadratic-drag launch solver seeks the flatter root between −1.2 radians and 45 degrees for a single requested speed. It rejects a near-vertical horizontal gap under .05 m. A failed bracket is not a proof over all releases.

**Recommendation.** Search legal release heights, powers and both relevant arc families, refining near the range limit. Verify solutions with the same stepping model used in play. Mark numerical failure separately.

**49 · Wind-up geometry rejection**  
P1 · Both · Trace · [port:597](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L597) · [port:700](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L700) · [port:711](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L711)

The port recomputes the launch from the release position. A change over 60 degrees from the admitted velocity rejects it even if a solution exists. The limit is shared across throwers.

**Recommendation.** Keep the body-speed limit. Replace a universal redirection angle with available wind-up time, rotation, balance, movement and release mechanics, or document it as an explicit ability constraint.

**50 · Readiness step function**  
P1 · Both · Trace · [reaction_clock:7](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/reaction_clock.py#L7) · [reaction_clock:59](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/reaction_clock.py#L59) · [reaction_clock:80](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/reaction_clock.py#L80)

Set speed equals braking times .40 s. Above the threshold a fixed unset delay can apply based on the start of a ball course or command.

**Recommendation.** Use personal remaining recovery and approach direction. Test crossing the boundary by .01 m/s, including a player who plants during flight.

**51 · Power and catching curves**  
P2 · Both · Trace · [roster:51](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/roster.py#L51) · [roster:67](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/roster.py#L67) · [ladder:25](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/ladder.py#L25) · [rulebook/config:37](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/config.py#L37)

Speed maps linearly to 44.704 m/s. Throw ratings through .40 share a 67.05 m/s floor. Catch capacity also floors its normalized skill and uses a steep energy curve. Those are model definitions, not evidence for halving power again.

**Recommendation.** Retain the owner’s physical scale. Validate ratings plateaus, fatigue and catch energy with identical throws across ratings. Distinguish model calibration from a tactical veto.

**52 · Fatigue and rotation**  
P2 · Both · Trace · [rulebook/fatigue_rotation:14](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/fatigue_rotation.py#L14) · [rulebook/fatigue_rotation:116](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/fatigue_rotation.py#L116) · [rulebook/fatigue_rotation:146](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/rulebook/fatigue_rotation.py#L146)

Physical and technique outputs update at 500 ms intervals. Workload excludes the Archer from the active exertion branch. Team rest and return thresholds are .60 and .75. These are separate from match eligibility.

**Recommendation.** Calibrate workload by role and compare adjacent update times. Keep rotation policy out of physical limits. Confirm whether role-specific exertion should be modeled.

**53 · Speed cap false positive**  
P2 · Both · Trace · [core_src/match:1310](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/core_src/match.py#L1310) · [substrate:123](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/substrate.py#L123) · [cognition_rb3:688](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition_rb3.py#L688)

The frozen movement code shows an off-ball .88 multiplier. Native RB3 patches that exact top-speed line to use maximum speed and fatigue. The planning_speed path also bypasses the old exit fraction.

**Recommendation.** Do not remove a multiplier from historical code based on a search result. Check active motor readback at each effort and fatigue level.

**54 · Dribble availability**  
P1 · Both · Trace · [cognition:842](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/cognition.py#L842) · [prism_core:367](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/prism_core.py#L367) · [port:567](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/native/port.py#L567)

The motor admits a dribble. A fallback exists when no teammate is tracked, but dribble is absent from the ordinary PRISM carrier option allowlist. Motor support does not establish regular menu access.

**Recommendation.** Check governing dribble eligibility, then test controlled self-release alongside other legal actions regardless of teammate visibility. Preserve possession and repeat-use rules.

## Implementation sequence and acceptance tests

**A · Instrument unchanged behavior.** Keep FINAL4_K10 and PC7 replayable. At each choice record profile, seed, time, actor, action family, receiver, observed age, candidate origin, script preference, belief-based capability estimate, flight alternatives, failure reason, ranked value, selected intent, motor result and official outcome. Put actual state in a separate observer stream. Record all failed predicates as well as the first one. Track unique players and plays alongside decision counts.

**B · Restore open choices.** Replace distance and possession-age bans, failed-category suppression and automatic miss vetoes. Keep play calls, athlete parameters and defense fixed. Verify that a feasible ordinary outlet reaches the final menu on each of the 22 cards, including after a frozen primary, expired quick read and failed mesh. Ensure an action present as both a scripted and ordinary option receives one valuation, without a duplicate chance in stochastic selection.

**C · Unify flight and interception.** Sweep short flips, long diagonals, moving targets, returns, rebounds and contested windows. Test three throwers with different release speeds and fatigue levels against different receivers. Include one deliberately unreachable case and one where a loft works but a flat throw fails. For each accepted trajectory, independently advance the same material model to the target time. Separate numerical nonconvergence from failure of the physical envelope.

**D · Exercise the rest of the field.** Test moving and stationary exchanges, a faster third pursuer, a legal early exit from coverage, a shot around a defender, recoveries near a boundary and Keeper interventions. Vary speed, mass and reach independently. Swap a hidden opponent’s ratings and location with unchanged delivered evidence. The candidate list and valuation should be unchanged under the same random draws until evidence changes. Test both mirrors and legal restart types.

**E · Compare outcomes.** Use identical rosters, opponent, starting state, clock and paired seeds. Separate identical-observation tests from live games, which can diverge immediately. Report feasibility recall against a finer reference, false exclusions, catch and interception rates, range by athlete capability, role differences, decisions per second, simulation throughput, scoring, rule violations and replay determinism. Do not demand a quota of deep throws or first reads. The player may rationally choose a short outlet.

**Stop conditions.** No verified legal and physically reachable option should disappear solely because of a tactical threshold. No action should use hidden attributes or future outcomes. No physical or official limit should be weakened to improve offensive results. Investigate every decision discontinuity at the former 3, 4, 20, 22, 30, 32 and 34 m edges, 600 ms hold, 25% stride test and 1 s miss boundary.

## Evidence

The package includes the reviewed findings in CSV form, a source inventory, the two Python scripts, reproduced output, and test summaries. The original [decision audit](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/atlas50c/AUDIT.md), [classification](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/atlas50c/funnel.py), [records](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/atlas50c/decisions.json.gz) and [branch checkpoint](https://github.com/drelenj/beastball_simulator/blob/1e9df9fd4b918b36a3f685b3d6adb3ebad63b3ce/audit/native/HP-002_RB350C_CHECKPOINT.md) remain the reference for historical outcomes.
