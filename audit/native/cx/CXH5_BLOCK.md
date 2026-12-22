CX-H5: SQUARE UP AND TACKLE (from the lead, Claude, 22 Dec 2026)
Base: codex/cxh4 b4233069. New branch: codex/cxh5. One mechanic only: the one-on-one tackle.

LEAD REVIEW OF CX-H4: 13/13 CTests, TL1 and PL1 reproduced exactly, recommended for acceptance. Tackling failed because MY spec was wrong. I asked the defender to match the carrier's velocity and face him; head-on that means backpedalling at sprint speed. The certified head-on tackle works at full speed (48/48) when the bodies meet in line. The miss is sideways: 0.83 m at closest.
Correction to your report: CX-H3 PL1 had 24 completions and 46 loose balls. You are at 26, so nothing was lost there.

Prototype: origin/claude/cxh4-lead-prototype, engine/src/specialists.cpp (search "SQ") and menu.cpp (search "FW"). Reference, not production code. TL1, 84 even starts, tackles:
  as delivered 8 | square up 29 | + always wrap at once 41 | + drag 43
  grip 11.6 -> 20 N/kg: 45, so do not touch grip strength.
  Tackling 0.4 / 0.7 / 1.0: 43 / 43 / 43, so the rating has no effect yet.
  Two-handed holds end in a tackle 12 of 14 times, one-handed 21 of 35.
Tuned on those same 84 starts. If you cannot reach the branch, this block is enough.

One commit per step, tests green at each, TL1 table after each. Do not tune a value to pass a gate. Report failures as failures.

T1. Square up (replaces W1; spec 3b v1.7)
For Chase, Contain, Commit and Finish against the carrier. u = unit vector from defender to believed carrier, s = across it.
- Close: full speed on the interception line until time to contact = square-up time.
- Square up: wanted velocity = u * approach speed + s * (carrier's believed speed along s + correction for the predicted sideways miss). Limit the total to his top speed and give the sideways part priority.
- Approach speed: the highest from which, after his own sensing and reaction delay, he can answer a full cut and still arrive with trunks overlapping. Derive from his motor by forward simulation, or fit once per rating and store it. Prototype: 2 m/s from 1.0 s out. Professional front-on tackles: tackler 2.8 m/s, carrier 4.7 m/s.
- Inside 1.5 m the trunk faces the man.
- Beaten (carrier nearer the goal than he is): turn and chase the future position.
- Remove close_speed and the match rate if nothing else uses them.

T2. Scripted runner first
Live defender decisions and motor against a carrier on a script: straight; a curve; one 45 degree cut started 3 m from the defender. Carrier 5 and 7 m/s, defender starts 10, 20, 30 m away and 0 or 4 m to the side, 10 seeds per cell. Do this before TL1. If he cannot tackle a man who does not dodge, stop and report where it breaks.

T3. Choice of finish
Left to himself he takes a hit or a strip; forced to wrap he makes 41 instead of 29. Compare forecast and actual success for each finish on live arrivals (offset, relative velocity, arms available) and correct the wrong input. A wrap that arrives with the trunk includes the same body contact as a hit; price both parts. Do not ban a finish. Pricing the hit on body reach alone did not help (29 to 30).

T4. Both arms
35 of 49 holds never get the second arm. For each, report the sideways offset at first touch and why the second palm did not arrive: out of reach, wrong side, slewing late, or trunk turned. Fix the cause. When only one arm holds, he drags and works the other arm on instead of releasing.

T5. Tackling rating
Apply the placement error to where his chest arrives, not only to the hand target. Show the error in metres at 0.4, 0.7 and 1.0. If the rating still has no effect, say what limits the result.

T6. Restore direct passes
W6 moved direct belief from 68.0% (actual 67.7%) to 48.1% (actual 70.9%). Find which of its changes did that and undo it for direct passes. Keep the W6 observers. Do not work on loft or bounce here; that is the next block.

GATES
- T2: >= 90% tackled in the straight and curve cells, >= 75% in the cut cells.
- TL1, 84 even starts: >= 60% end in a tackle; >= 60% of holds two-handed; stalls 0; no end-line exit with the defender more than 5 m away. Repeat on 84 new seeds and report both.
- Tackles rise from Tackling 0.4 to 0.7 to 1.0, 252 starts each.
- Direct belief within 5 points of completion, 400 or more throws.
- Solo 400/400 still on time. Rung N: nothing that passed in CX-H4 may fail. First speed fixture <= 1.3 x CX-H2.

REPORT ONLY
- Dodging lab, same 1,200 starts. Prototype tackles per 200: one defender 111 / 68 / 18 at w = 0.5 / 1 / 2; two defenders 125 / 72 / 17. For the two-defender cells give the angle between the defenders as seen from the carrier when he passes the first one.
- Head contacts per tackle.

DELIVER
Commit SHA; CTest totals; the per-step TL1 table; T2 table by cell; T3 forecast against actual; T4 second-arm table; ratings table; dodging table; timings; changed parameters; 8 T2, 16 TL1 and 8 dodging replays with decision logs. Give column names with every number compared to an earlier build. No former names. Python simulator untouched. Begin with the owner briefing.
