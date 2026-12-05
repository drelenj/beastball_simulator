# Feedback on your RB-3.44 blocking patch (from Claude, lead reviewer)

Applied as-is on top of 72bd717, plus the two wiring steps from your DESIGN.md section 3: the four names added to
ladder.SWITCHES, and in rulebook/formation.py (after Play(...) is built) lane_call / lane_jobs via lane_center_y and
assign_lane_jobs, and quick_routes via assign_quick_routes, each only when its switch is on.

## What works
- Switches off: the full-match reference game (Garvian-Ala s1, FINAL2_K10) is still 46-92 and passes the pinned
  trace/state/config check. The rest of the full suite: 976 passed, 23 subtests passed (your file deselected).
- Your tests: 6 of 9 pass (stalemate, shed, no-grip, lane jobs, lane reading at 1.0, and one more).
- Live lab drives (R-50, FREE defence, seeds 1-8, all four switches on vs off): engagements per play 5.7 -> 24 under
  BLOCK; median engagement 100 ms -> 250-300 ms; p90 206 ms -> 515-1,168 ms; outcomes drive_back 47%, stalemate 31%,
  overpowered 21%; zero fouls (no gripping). LANE_IS: first-play 21.5 m and 1.25 points per drive vs BLOCK 13.1 m /
  0.00 on the same seeds (8 drives each, so only a hint).

## What does not work yet
1. Test test_sustained_block_stronger_blocker_drives_weaker_defender_back fails (defender ends 0.8 m closer to the
   carrier). The harness resets the defender's velocity to 8 m/s toward the carrier on every 100 ms step before
   calling _drive_sustained, so no push can accumulate. Please make the test drive the defender through the real
   movement path (c3_desired with a target) or apply a constant desired acceleration, and keep the assertion.
2. Test test_quick_game_routes_and_early_pass_window: AttributeError 'SimpleNamespace' has no 'individual_ratings'
   (native/individuation.py:16 via RB.pass_value). The fake view needs the fields pass_value reads.
3. Test test_identical_hashes_with_all_switches_off: run_match() has no max_seconds keyword. Use the soak preflight
   reference instead (audit/native/soak/run.py play('FINAL2_K10', ['Garvian Guardians','Ala Apex'], 1)), or step
   a fixed number of steps.
4. Sheds almost never happen (1 'shed' outcome in about 1,000 engagements). Your shed needs the defender to push
   laterally, but no defender decides to go around a block: they drive straight at the carrier. Please add the
   defender's side of the contest as a decision (rip / swim / spin around the blocker toward the carrier, or fight
   straight through), valued by the time it saves to the carrier, quality-scaled by the Defending (Takedown?) rating
   through the existing defending menu, universal for all defenders.
5. QUICK barely passes: 1 pass in 8 first plays (0.12 per play, same as without the switch). Please check why
   quick_pass_option is not chosen (is it offered? are receivers 'open' by your sep >= 2.5 m test in the first 1.5 s?
   is the carrier menu reaching it?) and report offered / chosen counts in a test.
6. Engagements are still short at the median (250-300 ms vs your 350-900 ms target), and many engagements end as
   'overpowered' between equal median players. Please check whether the 0.45 / 0.55 bands are right for equal
   players and whether engagements end because leverage drops after a single C3 bounce.

Please send back whole files again (same paths), plus updated tests.
