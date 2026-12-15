# OWNER BRIEFING

1. **Accomplished.** Replayed four PC6 games and joined all 641 attack-card decisions to actual movement. Checked the written reads on all 22 cards. Built prior v6 from 210 games and pinned both EB6 and PC7.
2. **What Native can do now.** PC7 requires positive evidence for named defender movements and uses the written release-time pressure test. EB6 learns from the original PC6 domain. Both run through the existing athlete menus. The default remains FINAL4_K10.
3. **Unproven.** The samples do not establish a league effect. Some reads had no live examples, including Relay's second handler. Nineteen first-branch pass candidates have no single rejection reason identified by the observer.
4. **Blocking.** No engineering gate is open. The designer still needs to specify ambiguous movement, coverage and timing boundaries.
5. **Recommended action.** Review the quoted conditions and the distributions for the open questions before changing any thresholds. No keep decision is made here.

## Evidence and gates

Base efb2be2c4ca619cd22891ccf445f51886272bc18. Source manual on claude/hp002-audit at 40439623ea224bb5f38171b7df2327f41f03ccec, page 2 and the written attack halves only. CPython 3.13.5, K10 workbook SHA-256 6b68219a33627e9bf9944b99d2d73b29f9826cac7f4b2104fa39a4fdc5e46ed5.

|Gate|Result|Evidence|
|---|---|---|
|a Full suite|PASS|[1,411 tests and 23 subtests](atlas50c/suite.txt) in 3,378.21 s|
|b Previous references|PASS|[Six legacy hashes](atlas50c/legacy.txt) byte-identical. [16 live preflights](atlas50c/preflight.txt) and four PC6 observer replays matched. All 20 old pins preserved. FINAL3_K10_RH shares FINAL4_K10 switches. Archived FINAL2_K10_CL and FINAL2_K10_RB345 preserved without replay.|
|c Fidelity fixes|PASS|[44 regression cases](../../native/rulebook/test_atlas50c.py), including 22 paired restart tests covering all cards, N scrim and M snap-40.|
|d Diagnosis and samples|PASS|[Decision audit](atlas50c/AUDIT.md), [card text and code](atlas50c/CARDS.md), [pass filtering](atlas50c/FUNNEL.md), [sample tables](atlas50c/TABLES.md).|
|e Determinism|PASS|All six compressed records byte-identical across one and four lanes, including decisions, named boxes, traces and states.|
|f Completion|PASS|All sample runs and replays final with invariants passed. PC7 zero fallbacks. EB6 seed 1 had 13 unavailable-slot restarts, affecting both sides for 26 fallback entries.|

|Block|Status|Commit|
|---|---|---|
|Prior and observer|DESIGN COMPLETE / IMPLEMENTED / TESTED|4a7b2e9|
|PC7 corrections and EB6 domain|IMPLEMENTED / TESTED|170f789|
|Diagnostic evidence and pins|TESTED|c415306 and 672c7db|
|Sample records and tables|TESTED|b651fd8185cdfc0cbfa4483c4c5f7f2b5872fd6e|

## Where first reads stop

The audit uses the same Garvian–Ala seeds 1–4 for PC6 and PC7. The [observer](atlas50c/probe.py) verifies the score, config digest, trace, state and full play-call log against the original PC6 games. It captures the handler's local inputs at selection and separately records true positions and velocities. The truth join never goes into athlete views or coaching history.

- **Different denominators.** PC6 had 718 plays, 106 calls on the new cards and 641 handler decisions, comprising 582 by R, 54 by S and 5 by F. First, counter and exit labels occurred 212, 78 and 351 times. Of the 212 first labels, 48 were scans. The last branch on a call was first 31 times, counter 15, exit 59 and absent once. PC6 ended 59 scripts on release, 33 at timeout, 10 at a dead ball, three loose and one on loss.
- **Cue absent.** Dagger's D condition was true on 0 of 7 R decisions. Seam's D condition was true on 0 of 47. [False-cue rows](atlas50c/AUDIT.md) separate missing tracks from actual movement and give position, velocity and signed margins for each referenced number.
- **Cue present.** Of 228 true first-branch pass predicates, 27 target labels were selected. Under the [ordered classification](atlas50c/FUNNEL.md), 64 coincided with lateness, 23 more with pressure, 27 more lacked the target track, 68 more exceeded the existing 30 m pass limit, and 19 remained in the combined earlier-choice, clearance, zone or menu group. Multiple predicates can fire together. These counts are descriptive. Glance J was true 61 times, with 46 late, eight unseen and seven out of range. Leak J was true six times, five unseen and one out of range.
- **Timing.** Finite TTC P10/P50/P90 was 0.08/1.94/10.21 s, with eight non-finite cases. Release time was 0.23/0.25/0.26 s. Strict TTC below release occurred 79 times. Adding an interval when no candidate existed produced six additional flags. PC6 had 85 pressure flags, 77 late flags and 17 overlaps, hence 145 forced-exit decisions. PC7 removes the additional interval.
- **Landmarks.** At 397 decisions at least one route or motion target had been covered by that player's body disk. This includes outlets. The audit reports hits per issued slot and distance to the target. An intermediate stem through a cut can change aim without reaching its original far target. No unissued target is counted as a miss.

[Per-decision evidence](atlas50c/decisions.json.gz) includes candidate truth values, ordered actions, projected read inputs, target distances and the separate physical marks. The [side-by-side card register](atlas50c/CARDS.md) quotes every First read and Counter & exit, gives the original order and fallbacks, and lists each correction and remaining proxy. PC7 alone enables playbook22_attacks_v2. There was no general mirror reversal. No reach, speed, capability, decision error or pass-distance threshold was tuned. Directional language uses movement toward the named player or axis. These are explicit implementation assumptions pending designer review.

## Prior v6

[Source reader](atlas50c/prior.py) on soak-results/FINAL4_K10_PC6-49444219309 at ce77103de56f5061159a50c6709c3dc568febc1b. Run 49444219309 supplied 210 games, 39,514 snaps and 27,586 joint cells. [Table SHA-256](atlas50c/prior-v6.json) `3b13e70a0b601d277a805942b1ac4480c089c2c32b6d2acc6d9ab720102cfa84`. Play variance 2.326989.

|Side|Groups ≥30|Between|Sampling|Raw difference|N0 used|
|---|---:|---:|---:|---:|---:|
|Offence|8|0.033663|0.060618|−0.026955|2429.183239|
|Defence|364|0.029443|0.024019|0.005424|429.033029|

The offence estimate floors to zero. Its largest finite previous weight came from v4, with 1487.804633 in v3 and infinity in v5. EB6 uses the PC6 switch set with both adaptive coaches. The revised PC7 rules are excluded from that prior.

## EB5 READ staging and resolution

| Seed | All calls | Requested | Staging | Meets | Give | Keep | Other | No decision | Started | Completed | Other reasons | True relative % P10 P50 P90 | ≥25% | All completions |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 200 | 49 | staged 49 | 49 | 0 | 0 | 49 | 0 | 0 | 0 | forward 3, passing_speed 41, reach_in_window 4, unseen 1 | 0.00 / 0.02 / 3.08 | 0 | coordinated 4, opportunity 14 |
| 2 | 207 | 42 | cancelled 1, staged 41 | 41 | 1 | 0 | 40 | 1 | 1 | 0 | forward 7, passing_speed 30, reach_in_window 3 | 0.00 / 0.84 / 2.55 | 0 | coordinated 1, opportunity 8 |

Other reasons across games forward 10, passing_speed 71, reach_in_window 7, unseen 1

The only give (seed 2, 3,822,580 ms) started and was rejected out of reach 65 ms later. The 27 completions in four team-games came from 22 opportunity and five coordinated exchanges. The 7.9 league figure is not the two-game completion rate. Under sheet staging, jet_ready tests arrival at the staging target without a minimum approach speed. Actual speed at the meet is separate from the carrier’s perceived eligibility.

No READ handoff completed. Of 91 requests, 90 staged. One gave, zero kept, 89 returned other, and the cancelled call had no decision. The give was rejected out of reach. The recorded relative speed was below the 25% stride threshold at all 90 meets. The carrier's decision uses its own beliefs. Staging is unchanged in this block.

## Sample and replay

The [complete tables](atlas50c/TABLES.md) include both requested and executed EB6 shares, score and step counts, and PC6 versus PC7 first-read shares by card. EB6 executed 428 calls including 75 READ, 74 QUICK and 64 LANE_OW. Defence executed FREE on 263 and MAN on 64. The 18 manual attacks comprised ten Dagger and eight Glance.

PC7 had 761 plays and 111 card calls. Last branches were 28 first, 17 counter, 65 exit and one absent. First share was 29.2% in PC6 and 25.2% in PC7. Equal-weight paired game difference was −4.73 percentage points, SE 4.72. Individual plays are not paired. PC7 had one last-branch scan, PC6 none.

Run the modules under `audit.native.atlas50c` from the repository root using Python 3.13. The prior module requires the source git object. The probe module takes seed numbers 1 2 3 4. Offline modules diagnose, cards, questions, funnel, eb5 and report reproduce AUDIT.md, CARDS.md, QUESTIONS.md, FUNNEL.md, READ.md and TABLES.md respectively. The [sample script](atlas50c/sample.sh) runs the lane comparison. The diagnostic modules need no new simulations when using the committed files.

## Open designer questions

[All 22 questions with measured distributions](atlas50c/QUESTIONS.md) cover the meaning of trailing, sitting, closing, turning and following, plus scan latency, crossing and opening time. No numerical answers are proposed. No defensive answer cards or new calls were added.

## Seed-1 identities

### FINAL4_K10_ATLAS_EB6 · 54–79

- trace_hash `25f405df4d4082a1c3f4d6acc7a650d02b24f7cb3af3854f680d34d26a82fe15`
- state_hash `95fa525f2e23403efdf84d3cc1b76ec33da7009f5f2f36fee36724b4e918cd38`
- config_digest `aa2d168e44f0a9937c457a52c8b4d1ef900fd0c7b16a4ff355b5222147c4088d`

### FINAL4_K10_PC7 · 83–106

- trace_hash `3e25b44f94b39a7923040605134e3069730b74e58ccf4daab86d89ed835c33ef`
- state_hash `1a4a0b2a37a2933f8d3e5402f89b8337ec8dacbe924c422d0bfb7aac358a1486`
- config_digest `830167c4e3ad434526178f456688ad865c6e5df58064419ec3fcca41341f598e`
