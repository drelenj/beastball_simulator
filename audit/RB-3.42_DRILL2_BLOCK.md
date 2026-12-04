RB-3.42 — DRILL v2: learned value corrections for the near-goal carrier and the Archer, measured on GitHub Actions

ROLE AND RULES
You are Codex, builder for Beastball (repo drelenj/beastball_simulator). Claude is lead and independent reviewer; DreLen owns the sport and is the only one who ACCEPTS. Push only to codex/ branches. Use DESIGN COMPLETE / IMPLEMENTED / TESTED strictly; never claim ACCEPTED. Report starts with an OWNER BRIEFING in plain English: 1 accomplished, 2 what Native can do now, 3 unimplemented or unproven, 4 blocking, 5 recommended action; then evidence. Do not judge keeps; report numbers with standard errors and let the lead decide.
Standing principles: internal realism over real-world scaling; any change to a cognitive or physical ability applies to all athletes scaled by ability, no position-only constants; decision ratings measure decision QUALITY (error width 0.75 x (1 - r)), never tendency; learned values are the same for every athlete and enter only through PRISM option values. Canon is fixed (3 tackles per possession, 30 s play clock, Archer budget 5 arrows per possession and 5 freeze points per period, carrier 2 / off-ball 1).

BASE
Branch codex/rb-3-42-drill2 from codex/rb-3-41-parity @ 38dc22f260683bd56cce25c1f86f224376e0183e. Baseline config is FINAL2 (audit/blitz1 trial FINAL2 switches). FINAL2_C6A and FINAL2_C6B were measured and NOT kept; leave them in place untouched. CPython 3.13. Ratings workbook audit/native/soak/ratings-0.4.xlsx, sha256 47b48af7a19035428d517582370fa1782b542980c783edf3dfb20619cf437fba. Local lanes N = cores - 1.

WHY (what DRILL v1, RB-3.27, taught us)
v1 learned whole value tables on neutral 0.70 rosters with an older engine, then REPLACED the hand-set values. Result: attempt share fell 35% -> 19%, shot-conversion fit was worse than the pooled mean, and the Gauge failed (higher rating did not lower true regret). v2 changes four things:
1. Mine on FINAL2 with real rosters (ratings 0.4), the engine we actually ship.
2. Learn CORRECTIONS to the hand-set values, shrunk toward zero, so the hand-set policy stands wherever the evidence is weak. Never replace the hand values.
3. Narrow scope to the two places where hand-set primitives most likely misprice: the carrier near goal, and the Archer's strike-or-hold choice.
4. Run the rollouts on GitHub Actions (20 runners x 4 lanes) with common random numbers, so we can afford enough rollouts per option.

EXISTING CODE TO REUSE
native/oracle/{snapshot.py (capture/restore), harness.py (Force, branch_seed, run), rollout.py (grade, menus), mine.py (reservoir mining, features), fit_v1.py, drill_v1.py}, native/learned_values.py (artifact loader with SHA check; PRISM Menu.valuation hook in native/prism_core.py, currently applied only to stages carrier and finishing). Archer decisions: native/blitz_archery.py choose() -> choose_groups(): menus archery_wait, disruption, suppression, archery; hold value 0; strike values from cognition record options minus cost x shadow price; REFERENCE_PER_POINT = 1.5. Soak runner: audit/native/soak/run.py. Soak workflow: .github/workflows/soak.yml.

PART A — PLUMBING (behind switches; FINAL2 with the switches off must stay bit-identical)
A1 Mining on the real build. Add native/oracle/drill2/mine.py that plays a match from audit/native/soak/run.py's config (FINAL2, real rosters from the soak workbook) and captures compact snapshots at selected decisions, reusing the mine.py reservoir by hash rank. Moments:
  - carrier near goal: stage carrier, goal distance < 40 m. Groups carrier/under20/{open,pressured}, carrier/20to40/{open,pressured} (mine.py features()).
  - Archer strike decisions: role archer, not mid-draw (no pending draw), arrows > 0, at least one legal strike. Groups archery/carrier (a legal carrier strike exists) and archery/offball (only off-ball strikes).
  Quotas per game: carrier under20 open 8, under20 pressured 8, 20to40 open 6, 20to40 pressured 6; archery/carrier 10; archery/offball 10 (48 per game).
  Games: the first 40 pairings of soak/run.py schedule() (in schedule order), seeds 2001-2040 (do not reuse soak seeds). Games 2001-2032 = TRAIN, 2033-2040 = HOLDOUT. Split by game only.
A2 Outcome forcing. Add a Force mode that fixes the decision's final emitted action to entry k of a flattened, deterministically ordered action list for that one turn (carrier: every carrier option; Archer: hold, plus each legal strike target), recording the list with labels, owners and hand values. All later decisions run on the normal policy. Grade every entry; cap at 12 entries per moment (keep the 12 highest hand values, always including the policy's choice and, for the Archer, hold). Record which entries were cut.
A3 Common random numbers. Switch crn: branch seed = sha256('oracle/2/{moment}/{index}') (independent of the option), so every option at a moment gets the same replicate seeds. v1's branch_seed stays as is for the old evidence.
A4 Return. For each rollout: the choosing team's net points through possession end (120 s simulated cap, as v1) PLUS a continuation value C(next owner, next start x in 5 bands of 20 m from the next owner's attack direction, start type restart/turnover) = mean net points of possessions with that start, measured from the 40 mining games' possession logs (TRAIN games only for fitting; report the table). Store both parts separately per rollout.
A5 Archer return horizon: from the Archer team's perspective, through the end of the opponent possession in progress, plus C. The freeze-point budget's future value is NOT in the rollout; it stays in the shadow price (see B3).
A6 Fidelity gate: for 20 mined snapshots, restore and run unforced to possession end; must reproduce the original match's events and hashes over that window exactly. Report.

PART B — FIT (native/oracle/drill2/fit.py; deterministic; artifact native/oracle/artifacts/drill-v2.json, schema oracle-drill-v2/1, SHA-256 pinned in the config like v1)
B1 Target per graded moment and option: relative return r = mean return(option) - mean over the moment's graded options (carrier); for the Archer, r = mean return(strike) - mean return(hold). Hand value h relative in the same way (Archer hold = 0, so h = the strike's value before the shadow price).
B2 Model per stage s in {carrier, archery}: r ~ a_s x h + c_s(cell), weighted by 1/SE^2 of r (SE from the CRN paired replicate differences). a_s is one scale per stage. Cells are belief-only features, few and coarse:
  - carrier: option kind {carry, shoot-2, shoot-3, shoot-4, pass, stretch, other} x distance band {under20, 20to40} x pressured {0,1}.
  - archery: target {carrier, offball} x Archer-to-target range band {<30, 30-60, >60 m} x for offball, believed distance to ball band {<10, 10-25, >25 m}.
  Shrinkage: c_s(cell) = sum(w x resid) / (sum(w) + k_s), toward ZERO. Choose k_s from {5, 10, 20, 40, 80, 160} (in units of median weight) by 4-fold cross-validation over TRAIN games (folds by game); report the curve. No caps, no hand-set values in the fit.
B3 Archer budget price: calibrate V_ref (today REFERENCE_PER_POINT = 1.5) as the TRAIN mean over archery moments of max(0, best strike r) / its point cost. Report it with SE. It is used only in arm D2V below.
B4 Runtime: extend the Menu.valuation hook to stages carrier, disruption and suppression under switch drill_v2: new value = a_s x hand value + c_s(cell) for strike/carrier options; Archer hold stays 0; shadow price term applied after, unchanged (D2) or with calibrated V_ref (D2V, switch drill_v2_vref). Belief-only inputs; extend the firewall/purity test to the new loader. No file I/O during play.
B5 Configs in audit/native/soak/run.py: FINAL2_D2 = FINAL2 + drill_v2; FINAL2_D2V = FINAL2 + drill_v2 + drill_v2_vref. Their Garvian Guardians vs Ala Apex seed-1 references are recorded by the workflow fit stage (Part C) into audit/native/drill2/identities.json, which run.py loads like rb341/identities.json.

PART C — GITHUB ACTIONS WORKFLOW .github/workflows/drill.yml
Triggers: push to branches matching codex/drill-run-** (so it runs from the branch itself, no change to main needed) and workflow_dispatch. Python 3.13, pip install numpy==2.5.3 openpyxl==3.1.5, standard ubuntu-latest runners, timeout per job <= 340 min.
Jobs:
  1 preflight: FINAL2 Garvian-Ala seed 1 must equal 57-117, trace 06cf5d64f966b8f96843b039a9a6bc4b38ba6a0616d3e4620107488122816c13; else stop.
  2 mine (matrix 20 jobs x lanes 2 games each): upload snapshots + mining records as artifacts (7-day retention).
  3 grade (matrix 20 jobs x 4 lanes): deterministic sharding by moment rank (no lock files across runners); each moment graded with 24 CRN replicates per option; resumable: a shard skips moments whose result file exists. Upload grades.
  4 fit + gauge + references (one job): builds C, fits B, runs the Gauge (Part D), writes the artifact, plays the D2 and D2V reference games and writes identities.json, writes RESULTS.md.
  5 collect: commit code tree + artifact + grades (gzipped JSON, no snapshots) + RESULTS.md to branch drill-results/<run_id>, so that commit is a valid engine_ref for the soak workflow.
Report timing per rollout and per stage, and total runner minutes.

PART D — EVIDENCE COMPUTED IN THE FIT JOB (HOLDOUT games 2033-2040 only)
D1 Prediction: per stage, mean squared error of relative-return prediction, hand only (best single scale a_s, no cells) vs hand + cells, paired over holdout moments; difference and SE.
D2 Gauge (no new rollouts; uses holdout graded means): for ratings 0.40, 0.70, 1.00, 20 seeded decision draws per moment through the real Menu error model, choosing among the graded options with (i) hand values, (ii) D2 values. True regret = best graded mean - chosen option's graded mean. Report mean regret per stage x rating x value set, with paired SE over moments, and: regret(1.00) - regret(0.40) for D2; regret_D2(0.70) - regret_hand(0.70).
D3 Descriptives: per cell, n, mean resid, fitted c; a_s; k_s; V_ref; option kinds' choice shares at 0.70 with hand vs D2 on holdout (so we can see any shift like v1's shot collapse).
No league soak in this block. The lead runs FINAL2_D2 / FINAL2_D2V soaks with the existing soak workflow afterwards.

GATES (all must pass before the push that starts the run)
a) pytest -q b1 native, full suite.
b) Legacy hash rows unchanged (six rows).
c) Determinism: same code + roster + seed -> identical hashes; grading the same moment on 1 lane and on 4 lanes gives byte-identical grade files.
d) FINAL2 identity with all new switches off: 57-117, trace 06cf5d64f966...; FINAL2_C6A 97-112 trace 01a2467d15f3...; FINAL2_C6B 41-117 trace 2abb81db2390....
e) Fidelity gate A6 passes on 20 snapshots.
f) Firewall: learned artifact enters only as a versioned file loaded before kickoff; purity test covers drill_v2.
g) Local pilot before launch: mine 1 game (seed 2001), grade 6 moments (3 carrier, 3 archery) with 24 CRN replicates, run fit/gauge end to end on the pilot data (smoke only), report CPU s per rollout and the projected runner hours for the full run.

DELIVERY
1. Push codex/rb-3-42-drill2 with code, tests, gates evidence and audit/native/HP-002_RB342_CHECKPOINT.md.
2. Start the run: push the same commit to codex/drill-run-v2-1. Report the Actions run id. You do not need to wait for it to finish; if your session is still open when it does, add its RESULTS.md numbers to the checkpoint without judging them.
3. Report: OWNER BRIEFING, then gates table, pilot timing, run id, and anything in A-D you could not build exactly as specified, with the reason.
