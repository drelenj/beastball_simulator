# Beastball ideal specification, part 3c: decisions (CX-6, CX-6B)

Lead: Claude · 18 Dec 2026 · status: DESIGN COMPLETE (lead defaults where marked; Archer ratings ruled 18 Dec, section 14; v1.1 18 Dec after CX-6 review: calibration split into conditional and marginal, section 2 and D3; v1.2 18 Dec after CX-6B review: unintended collisions priced and avoided, section 7.1; v1.3 18 Dec: chained and suspended plans, section 7.2).
Builds on parts 1, 2, 3a and 3b (v1.2) and `BEASTBALL_RULEBOOK.md` (amended 18 Dec). Registers addressed: the autonomy audit's 54 findings (`audit/native/atlas/designer_audit_v1/Reviewed-findings.csv`, cited as #01–#54), FN-11, KA-02, KA-03, KA-08, KA-14, AT items that touch players, and the decision halves of parts 3a and 3b.
Scale (canon 17 Dec): λL 1.370, λt 0.631. Every number is canon, a human anchor scaled, or a lead default (marked) in the standards file.

Parts 1–3b say what an athlete can perceive and what his body can do. This part says how he chooses. It is PRISM I (CORE) from belief to intent, plus the decision side of MESH.

## 0. Canon this part rests on
- **The athlete owns his decisions (IA-001, Nov 6–7).** He decides from his own view only (part 3a, 6): his tracks, beliefs, plan, signals, public officiating and himself. No hidden truth, no shared ranking computed from truth, no externally prescribed assignment beyond the coach's play call (formation-free, Nov 7).
- **Decision ratings measure quality, not bias (KA-03).** A weaker decision rating makes worse choices by noisier valuation, never by a lean toward a particular action.
- **The agent structure (owner, Nov 23).** Playmaking owns all offensive decisions up to an action, then a sub-agent takes over: Passing (passes), Finishing (shots), Evasion (the carrier in a duel; the five moves are techniques with their own ratings). Defending owns defensive decisions, including committing to a takedown; Zone Coverage owns zonal responsibilities; Takedown owns every decision once a takedown is committed. In-Air Ball Pursuit and Live Ball Pursuit own contests for a ball in the air and a loose ball. Goalkeeping owns the Keeper's decisions. Archery is the Archer's top agent, with Disruption (carrier targets) and Suppression (off-ball targets) (Nov 27).
- **Open menus (owner, Dec 9; autonomy audit).** Carriers take available space, advance and avoid defenders rather than pass automatically; passes need a purpose; off-ball players seek advantageous space. Only rules and physics exclude an option; everything else is priced.
- **Handoffs (Dec 10, 12):** a read-option-like exchange, never a pressure escape; three kinds must exist: planned from scrimmage, freelance coordinated (signalled), opportunity (independent reads).
- **Contact choices (Oct 28, Nov 1, 3b):** the carrier chooses dodge, run through or brace; a defender chooses contain or drive; strips and hit sticks are chosen.
- **Acceptance (Nov 13):** good decisions cannot be defined in advance, so labs test that the functions function (boundaries, ownership, determinism, calibration, rating monotonicity), not that behaviour is "better".
- **Tendencies (Dec 16):** built as plumbing now, all flat (zero) until the last stage.
- **Every ability applies to all athletes (Nov 26):** Keepers and Archers decide with the same machinery as field players; only rules differ.

## 1. The decision loop
- **When:** each athlete decides on his own cadence (part 1: 189 ms × (1 + 0.4(0.7 − Reaction))), with his own phase. An **event** inside his view (a new sighting of the ball, a catch, a contact, a received signal, a whistle) brings his next decision forward to his reaction time (part 1: 107 ms × the same factor) after the event is perceived. Nothing else wakes him.
- **What a decision is:** choosing an **intent** from a menu: an action with its parameters (for a pass: receiver or spot, technique, speed, arc, spin, release time) or a movement plan (a path and speed profile), each valued in one currency (section 2). The motor layer (parts 1–3b) executes the intent until the next decision.
- **Commitments are physical, not decisions:** once a wind-up passes release, a jump has left the ground, or a plant is set, the body is committed by parts 1–2. Decisions never add locks of their own (#04, #19, #20).
- **Sub-agents:** Playmaking chooses among action families with each family's best option valued by its sub-agent (Passing for passes, Finishing for shots, Evasion for duel moves). The sub-agent's own rating sets the quality of its option values; the parent's rating sets the quality of the comparison between families. Same pattern for Defending → Zone Coverage, Takedown.

## 2. The currency: expected points
- **State value:** V(s) = expected points for the athlete's team from state s to the end of the current possession sequence, minus the opponents' expected points from the possession that follows (net expected points, EP). States are bucketed by attacking x (5 m), lateral band, tackle count (0–2), Drive Clock band, phase (live, scrimmage, snap-40, toss-in), and possession (own, opponent, loose). Lead default; the table is versioned with the engine build.
- **Option value:** Σ over outcomes of believed probability × V(resulting state) + immediate points (scores, awards). Outcomes per family:
  - **Pass:** caught by the target; intercepted; loose or dropped; out of bounds; caught and then tackled at once. A bounce pass carries its bounce and spin through to the second leg (#07).
  - **Shot:** goal (banded points, release distance); saved, blocked or missed, each with its resulting state (Keeper control, rebound, restart).
  - **Carry:** the believed reachable point before contact, then the believed contact outcomes (tackle with the count advancing, strip, break free), with boundary risk on the path.
  - **Handoff:** the receiver's resulting state, transfer failure, and the contact that follows.
  - **Hold, protect or reset:** the present state with clocks and pressure advanced.
  - **Fouls are outcomes:** an action whose believed contact can land outside the legal band carries the believed probability of the foul times its cost (minor, major, or the flagrant illegal head contact: 3 points, the ball and an exclusion). Athletes therefore aim legally because it pays, not because a rule forbids the swing.
- **Probabilities come only from the view (#03, #06, #30):** interception from believed ball arrival against believed defender arrival, with the width set by his own track and forecast uncertainty (3a), never a fixed constant; catch and drop from the catch law (part 2) with the receiver's believed catch capacity; miss and boundary from his own exact throw error (part 2, SELF-1); contact outcomes from believed strengths and masses through the contact laws (3b), using a fast surrogate fitted to the 3b lab grids (ENGINEERING; its error is reported against the full physics).
- **Forecasts factor into two parts (v1.1):** what the other athletes will do (action and position priors: will the defender rip or drive, where will the rival be, when are the receiver's hands ready) and what the physics then gives (conditional outcomes: given a rip at this force, given hands here at this time, does the ball come loose or get caught). Each part is built and checked separately and combined only in the option value.
- **Calibration is a gate, part by part (v1.1):** conditional physics forecasts are checked in controlled fixtures that hand the forecaster the same conditions the fixture imposes (the actual action, timing and hand target), against the full physics; the gate is within 2 standard errors per outcome type. Action and position priors can only be checked against a world whose athletes choose by their own policy, so marginal calibration (the combined forecast) is reported in CX-6 and gated in live play once defence decides (CX-6B). A controlled fixture that prescribes an action the forecaster treats as uncertain is not a calibration test (CX-6 lesson: lane and wrap misses). Systematic miscalibration is a bug, because ratings may add noise but never bias.
- **The table is learned per build:** CX-6 starts from the Python seed (`audit/native/atlas51/epv.json` on `codex/rb-3-51`, 210 games, mapped to CX buckets). Once whole matches run (CX-7), V is refitted from CX self-play and iterated to a fixed point (refit, replay, refit until the table moves less than its standard error). Every build reports which table it used.
- **End of game (lead default):** EP is the currency throughout for now. A win-probability currency for the end of close games is a later addition through the same interface.

## 3. Decision quality (ratings)
- Every option value an athlete computes is perturbed: V′ = V + ε, ε ~ N(0, σ_d²), **σ_d = 0.5 × (1 − r) EP**, r = the rating that owns that comparison (section 1). That is 0.30 EP at 0.4, 0.15 at 0.7 and 0 at 1.0 (lead default; calibrated in part 4).
- **Errors persist briefly:** ε for an option family follows an AR(1) process with a correlation time of two decision cadences, so a misread lasts long enough to be acted on and does not flicker. Unbiased: mean zero for every option.
- Perception, memory and forecasting errors (3a) already flow into V; σ_d is the valuation error on top. A rating-1.0 decider still errs where his beliefs are wrong.

## 4. Open menus (the autonomy audit)
- **Generate, then price.** Menus contain every legal, physically reachable option the athlete believes exists. Rules (legality, eligibility, clocks, budgets) and physics (reach, capacity, timing) are the only exclusions; everything else (distance windows, speed ceilings, headcount permission, first-feasible slots, lockouts, failure bans, fixed aim points) is removed and re-enters, where it stood for something real, as a probability or a state value. Each of #01–#54 is answered in the CX-6 checkpoint as removed, priced or kept as a rule or physical limit (with the rule or the physics cited). (#54, the dribble, is closed by canon: the dribble is out of the sport, 16 Dec.)
- **Continuous options, sampled and refined:** passes to every tracked teammate and every credible run or space (stationary, led, space), each over techniques (part 2), arc families (line drive, lofted, bounce), speeds from the lowest useful to current capacity (never maximum by default, #05), spin for bounce deliveries, and release now or after a believed better moment (#07). Shots to every aperture (#16) over the same families. Carries over a continuous fan of run lines with speed profiles (#17, #28). Evasion moves and contact choices when engaged. Handoffs of all three kinds. Hold, protect and reset.
- **Search (ENGINEERING):** a coarse sample of each family, then refinement around the best few by local search, with branch and bound on an optimistic value so the budget goes where value is. Trajectories are solved with the same stepping as play (#48). Failure of one attempt is remembered specifically (that receiver, that arc, that reason) and never suppresses unrelated options (#13).
- **Budgets bound compute, not tactics:** each decision has a compute budget (section 13); when it is spent, the best option found so far is taken. A missed option is a performance gap to fix, never a rule.

## 5. Forecasting with intent
- **Teammates:** the called play (3a, 5.2) and any received signal set the prior on where they go (narrow uncertainty: the whole coordination benefit of a scripted play, #18); without either, a freelancing teammate is forecast as an intent mixture (below), wider.
- **Opponents (and freelancing teammates):** forecast as a weighted mixture of intent hypotheses: pursue the believed ball or carrier; hold a believed mark; hold a believed zone; go for a loose or airborne ball; continue current motion. Weights update each sighting by how well each hypothesis predicted the observed motion, at a rate scaled by Instinct (inference, 16 Dec); spread within each hypothesis grows by Anticipation (3a, 3). Unbiased.
- **Races** (who gets there first) use the same motion law (part 1) for self, teammate and rival, with believed abilities and their uncertainty carried into the arrival margins (#30).

## 6. Where to look (gaze)
- Gaze is chosen at each decision: the direction that most reduces the uncertainty that matters, i.e. the expected change in the best option's value from refreshing each track (its uncertainty × how much the top options' values depend on it), summed over the tracks the cone would cover, minus the cost of turning (gaze rate 950°/s, part 1). The ball and the athlete's own immediate threats are always candidates.
- Quality: the value estimates behind the gaze choice carry the owning rating's σ_d (Playmaking on offence, Defending on defence, Goalkeeping, Archery); Vision and Awareness keep their canon roles (cone and radar).
- A gaze held on one target while others go stale is a visible trade-off, not a rule.

## 7. Plans: follow, adjust, abandon
- **A plan** is the current intent with its target and timing (from the play call, a signal, or the athlete's own choice).
- **Switching:** each decision re-values the menu, the current plan included. The athlete switches when the best alternative beats the current plan by more than the real cost of changing (lost speed, extra time, a broken team expectation priced as teammates' forecast error) plus a small hysteresis, 0.03 EP (lead default). No other lock.
- **Called plays are not orders:** a called route gets the coordination benefit through teammates' narrow forecasts (section 5) and the passer's narrow belief of it; deviating is allowed whenever it pays more. A coach's discipline preference is a tendency (flat now).
- **Abandon:** a plan whose believed value collapses (target covered, lane closed, partner frozen) is dropped at the next decision; the specific failure is remembered (section 4).

### 7.1 Unintended contact (v1.2, 18 Dec)
CX-6B's live plays had athletes running into each other, teammates included, tens of times per play (528 of 893 head-contact verdicts were between teammates). Athletes do not plan to collide unless contact is the point:
- **Paths are priced with collision risk:** every movement option carries the believed chance of meeting another body (teammates' believed paths from plans and forecasts, opponents' from intent mixtures) times its cost (time and speed lost, fall risk from 3b, and foul risk where contact would be illegal).
- **Motor-level avoidance:** between decisions the motor layer steers around bodies on a collision course within the next 0.3 s (lead default, about 1.5 decision cadences) inside part 1's limits, unless the athlete's intent is contact with that body (block, takedown, strip, stiff arm, truck, hit stick, contested ball). Avoidance is limited by his own perception: he avoids what he has seen.

### 7.2 Chained and suspended plans (v1.3, 18 Dec; owner question)
Until v1.2 a plan held one intent; after a catch or an evasion move the athlete started again from a blank menu at his next decision, with no memory of where he was going. Athletes think one step ahead:
- **Chains:** a plan may hold the current intent and a follow-up (catch then shoot at that aperture; catch then carry to that spot; evade this defender then resume the carry to the spot). The option is valued as the whole chain (follow-up value through the catch or move outcome), so a receiver can choose a catch because of the shot it sets up. While the ball is in the air the receiver keeps deciding, so the follow-up is chosen and refreshed before the catch.
- **Firing the follow-up:** when the first intent completes, the follow-up starts at once through PRISM 0's schedule (part 3d), after a validity check against current beliefs (the target still reachable, the lane not closed) rather than a full decision. If the check fails, the next decision comes at reaction time after the completion event (section 1).
- **Catching into the next action:** the catch ends in the carry pose the follow-up needs (Loaded for a shot or pass, Tucked or Braced for a carry), with part 2's transition time counted from first contact.
- **Suspended plans:** an interruption the athlete chooses or suffers (an evasion move, a stiff arm, a stumble, a brief engagement) suspends the current plan rather than erasing it. When the interruption ends, the suspended plan resumes if it still passes the validity check and still beats the alternatives by the switching rule (section 7); otherwise it is dropped with the reason remembered.
- **Depth:** one follow-up and one suspended plan per athlete (lead default). Deeper chains are ORACLE's to discover later.
- **Quality:** follow-up values carry the owning rating's valuation error like any option (section 3).

## 8. The ball carrier (Playmaking; Passing, Finishing, Evasion)
- **Family choice:** carry, pass, shoot, handoff, hold or protect, compared in EP (section 2). No family is forced by pressure (#09); pressure changes the believed outcomes.
- **Carry pose** is part of every plan: the pose's believed strip risk (3b, 6) against its readiness to throw (part 2 transition times) is priced, so a carrier tucks or braces in traffic and loads when a throw is near, by value.
- **Throw mode and spin (Passing, Finishing):** technique (overhand, sidearm, extended touch pass, underhand), standing, planted or on the run (part 2), speed and spin are parameters of the option and priced by the athlete's exact own error laws. Execution is Touch and Throw Accuracy (part 2).
- **Contact choices (Evasion):** when a defender's believed arrival is near, dodge (a move: Juke, Spin, Hurdle, Stiff Arm, Truck, with the canon pose rules), run through, brace, or go down under control; each valued through the believed contact outcomes. Escape effort once held is physical (3b; Strength and Balance, not Evasion, 16 Dec).
- **Hand-fight as a ball carrier's blocker** is off-ball offence (section 9).

## 9. Off-ball offence (Playmaking)
- **Positioning and runs (#29):** candidate destinations and paths valued by the EP of being an option (believed pass probability from the carrier × the value after the catch), plus the value created for teammates (defenders drawn away, lanes opened), using current velocity and a reachable stop. Calls for the ball are signals (3a, 5.3).
- **Blocking:** whom to block and when, valued by the believed carrier gain from removing that defender; release by believed carrier progress (#39). Hand actions (set, rip, swim, re-fit) are chosen each decision by their believed effect on the engagement (3b, 5); the noise in execution is 3b's.

## 10. Handoffs (three kinds)
- **Planned:** in the called play: both know the meeting point and timing; the read (keep or give) is the carrier's live comparison up to his physical commitment (#27).
- **Freelance coordinated:** the carrier or the runner signals (3a, 5.3); the other may accept by signal or by his approach. Opponents perceive the signal and learn its meaning (3a).
- **Opportunity:** no signal; the carrier values giving to a teammate whose believed path meets his; the runner values approaching. It happens only when both choose compatible actions.
- All kinds: standing, lateral, slower and reversing exchanges are allowed wherever reach and control permit (#24); in-stride is a value, not a requirement. Transfer success follows the exchange physics with its timing error (#25).

## 11. Defence
- **Defending:** for each defender, from his own view: pursue the carrier, contain, help, hold a mark, or take a zone (Zone Coverage owns the zone choice), each valued by the believed change in the opponents' EP. No headcount permission and no shared ranking (#31, #34, #35); duplication is avoided by valuing teammates' believed intents, sharpened by communication (section 12). Committing to a takedown is a Defending decision.
- **Takedown (once committed):** approach angle and timing; technique (wrap at a location, hit stick, ankle, drag); contain or drive; strip attempts (punch or rip) and their timing; each valued through believed contact outcomes and foul risk (section 2).
- **Shedding blocks:** hand actions chosen as in section 9, valued by believed carrier threat.
- **Zone Coverage:** the area's believed threat (passes into it, runs through it) against leaving it; enforced zone clocks are rules (#32), the risk of a late exit is priced.

## 12. Communication (MESH, on-field)
Signals use 3a, 5.3 (delivery, range, opponents learning meanings). What players choose to send:
- **Offence:** call for the ball, the pass signal, the handoff signal, audibles (the snap receiver: switch to a preloaded play or change one assignment), hurry-up.
- **Defence:** "I've got him" (pursuit claim), switch, help, the signal caller's coverage change.
- **Value of sending:** the believed improvement in teammates' choices (their forecast of the sender narrows) minus what the opponents can learn and the 0.19 s it takes. Received claims enter the receiver's forecast of the sender as a strong intent prior.

## 13. Air, loose ball, Keeper and Archer
- **In-Air Ball Pursuit:** go or not; where to meet the ball; when to jump (takeoff time and spot so that hand contact comes first in the airborne contest, part 2), catch or swat; valued by believed contest outcomes.
- **Live Ball Pursuit:** go or not, approach and pick-up, valued by believed arrival races and contest outcomes.
- **Keeper (Goalkeeping):** positioning is a decision: the spot (inside the zone and outside it, with immunity lost on leaving, rulebook) that minimises believed expected goals against over the believed shot and pass threats, against the cost of being caught out (#45). Claims, interceptions and saves from reachable ball states with real reaction, reach, launch and landing (part 2). Distribution and carrying use the ordinary carrier machinery, restricted only by the Keeper's rules (no scoring except own goals; immunity in his zone) (#46).
- **Archer (Archery; Disruption, Suppression):** draw, hold, aim, release or abort on his own cycle; targets only legal ones (rulebook 9.2: a field player of the possessing team outside both zones, not frozen or immune, legality at release). Each candidate target is valued by the believed change in the opponents' EP from a 5 s freeze (Disruption for the carrier, Suppression off the ball), × his believed hit probability in the 20–80% strike band (his exact Bow Accuracy error and the believed target motion over the 125 m/s flight), minus the **shadow price** of what it spends: an arrow (5 per possession) and freeze points (2 carrier, 1 off-ball, from 5 per period). The shadow price is the believed value of keeping that budget for the rest of the possession and period (lead default: estimated from the remaining time and the believed rate of better targets; refitted with the EP table). Priorities are values, never exclusions (#47).

## 14. Archer ratings (owner ruling 18 Dec)
Archery is the Archer's top decision rating, with Disruption (carrier targets) and Suppression (off-ball targets) under it; the technique rating is Bow Accuracy. Roster `audit/rosters/ratings-0.6-k10.xlsx` (tool `audit/native/cx/tools/add_archery.py`): Archery = the old Disruption value, Disruption kept, Suppression = the old Disruption value, "Archery Accuracy" renamed Bow Accuracy. Filled for all 65 Archers, the only athletes with a Disruption value; non-Archers carry no Archer ratings, as non-Keepers carry no Goalkeeping (a stand-in specialist's ratings are a later question).

## 15. Compute budgets (ENGINEERING; the 25 s match gate)
Per decision, median on one core (lead defaults, reported each block): ball carrier 150 µs; players within 15 m of the ball 30 µs; others 10 µs; Keeper 30 µs; Archer 25 µs; gaze inside these. With one carrier, about six players near the ball, eighteen others, two Keepers and two Archers deciding every 189 ms, that is about 3.3 µs per millisecond of live play, roughly 2 µs per elapsed millisecond if live play is about 60% of a match: a third of the 6.3 µs the 25 s gate allows for the whole engine. Over budget means a faster search, never a smaller menu by rule.

## 16. Labs and their acceptance
CX-6 builds sections 1–10 and 12 (offence, plans, gaze, handoffs, offensive signals), with defenders on a stub that reads only its view (pursue the believed carrier or hold the nearest believed mark). CX-6B builds sections 11–13 (defence, communication, air and loose ball, Keeper, Archer) and replaces the stub. Plays end on a minimal play judge (tackle, goal, boundary, change of possession) until the rules engine (CX-7).

| Lab | Content | Pass |
|---|---|---|
| D1 open menus | The 54 audit probes rebuilt as CX scenes (pass windows at 2.99/3/30/30.01 m, speed ceilings, flat lanes, quick-only, emergency outlets, one blocked Keeper lane, breakaway beyond 20 m, standing handoffs…) | every option legal and reachable in the scene is generated and priced; exclusions only by cited rule or physics; a table answering #01–#54 |
| D2 boundary | Every D scene with a changed hidden truth the athlete has not observed (ratings, real routes, unseen players) | view, menu, values and choice unchanged |
| D3 calibration | Conditional: controlled fixtures with the imposed action, timing and hand targets given to the forecaster (catch, interception, drop, boundary, first touch, strip, tackle, fall, escape). Marginal: D10 and later live plays | conditional mean within 2 standard errors per type, worst bins reported; marginal reported in CX-6, gated in CX-6B live play |
| D4 quality | Same scenes, decision ratings 0.4–1.0 | value error σ matches section 3; mean zero; share of choices equal to the rating-1.0 choice rises with rating; error persistence as AR(1) |
| D5 plans | Called routes with lanes closing, partners frozen, better options appearing | switches exactly when the margin is beaten; no flicker inside the hysteresis; abandonment within one decision after collapse; specific failure memory |
| D6 gaze | Carriers with receivers on both sides; defenders with threats behind | gaze follows the value-weighted uncertainty; turning rate respected; stale tracks show the trade-off |
| D7 forecasting | Called routes, signalled intents, freelancing and opponents pursuing or marking | forecast error lower with a known plan than freelancing; intent weights converge faster with Instinct; unbiased |
| D8 handoffs | The three kinds from scrimmage and in open play, incl. standing and reversing exchanges | each kind occurs when set up; read keep/give compared live until commitment; signals perceived by opponents |
| D9 carrier contact choices | Carriers meeting defenders at speeds and angles, pose rules | dodge, run through, brace and go down all chosen somewhere in the grid; pose transitions priced; illegal pose moves never chosen |
| D10 scenario plays | The Dec 4 tactics-lab scrimmages (snap-40; own 40, 50, attacking 40/30/20/10 m; bunch 5/4 mirrors; verticals, all-block, freelance) with stub defence (CX-6) then full defence (CX-6B) | every play runs to its end without a hang; play outcome tables reported (no value gate) |
| D11 defence (6B) | Pursuit, contain, mark, zone, takedown choices, strips, block sheds; communication on and off | no headcount or rank rule; claims reduce duplicate pursuit; foul risk priced (head-level swings rarer when the risk is believed high) |
| D12 air, Keeper, Archer (6B) | Contested balls with jump timing; Keeper threats from many spots; Archer targets with budgets at different times | jump timing within the contest physics; Keeper positions respond to believed threats with legality kept; Archer fires only at legal targets, values the budget's shadow price, never excludes a legal target by rule |
| D13 cost | All decisions in D10 scenes | per-decision medians against section 15 |
