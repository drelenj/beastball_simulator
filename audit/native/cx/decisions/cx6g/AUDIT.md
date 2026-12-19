# OWNER BRIEFING

1. I traced the 18 motor skills from intent through actuation in the CX-6F checkout.
2. The existing engine provides body mechanics, physical clocks and delivered views.
3. A working physical law does not prove that a live athlete uses it correctly.
4. Several intents had no feedback path from a fresh frame to the scheduled action.
5. Review each column separately. An isolated mechanics test cannot certify all nine.

## CX-6F inventory

Each row is ordered goal, form, limits, precision, inputs, timing choice, correction, commitment, schedule. P means present, H partial and M missing. Exact techniques count as present when no error is specified. Continuous controls require a tick, not an artificial lock. Paths are relative to engine/src.

|Skill|G|F|L|P|I|T|R|C|S|Evidence and gap|
|---|---|---|---|---|---|---|---|---|---|---|
|Run, cut, brake, turn|P|H|P|P|P|P|H|P|P|motion.cpp move, navigation.cpp steer, specialists.cpp execute. Several held commands lack a fresh destination.|
|Backpedal, shuffle|P|H|P|P|P|H|H|P|P|motion.cpp move. Modes mainly used by fixtures.|
|Lunge|M|M|M|M|M|M|M|M|M|contact.cpp balance supplies only the support envelope.|
|Jump|P|H|P|P|P|P|H|P|P|specialists.cpp contest and execute. Fixed launch and apex.|
|Dive|P|H|P|H|P|P|H|P|P|contest.cpp dive, specialists.cpp contest. Chosen by height.|
|Catch|P|H|P|M|P|P|P|P|P|menu.cpp accept, specialists.cpp track, contest.cpp place. No placement scatter.|
|Swat, tip|P|H|P|P|P|P|P|P|P|contest.cpp resolve. Contact hand tracks, selected swing direction needs routing.|
|Throw, shot|P|H|P|P|P|P|H|P|P|delivery.cpp throws, throw.cpp Windup. Held target before release.|
|Carry pose|P|H|P|P|P|P|H|H|H|throw.cpp load. Live fixture sets pose directly outside windup.|
|Tackle|P|H|P|M|P|P|M|P|P|defence.cpp defence, specialists.cpp execute. Fixed strike plane.|
|Strip|P|H|P|M|P|P|M|P|P|engagement.cpp lose. Strike targets generic torso.|
|Block, hand fight|P|H|P|H|P|P|M|P|P|menu.cpp support, contact.cpp HandMotor. Height priced without arm placement.|
|Evasion|P|P|P|P|P|P|H|P|P|contact.cpp begin_move, advance_move. No suspended route.|
|Escape|P|P|P|P|P|P|P|P|P|engagement.cpp step, continuous grip load and drive.|
|Controlled descent|P|P|P|P|P|P|P|P|P|contact.cpp and engagement.cpp support, fall and grounding.|
|Archer|P|H|P|P|P|P|H|P|P|specialists.cpp motor_bow and release_arrow. Aim refreshed at choice.|
|Gaze and torso|P|H|P|P|P|P|H|P|P|menu.cpp rank, motion.cpp move. Held bearing.|
|Signal|P|P|P|P|P|P|P|P|P|mesh.cpp and perception.cpp signal, plays.cpp queued warning. Spoken message immutable.|

## CX-6G implementation

The columns retain the same order. H identifies a limitation of the implementation or of the optimum proof, even when the named functional case passes. This inventory covers the athlete contract. The contact and flight laws themselves remain the CX-3 and CX-5 laws. Fixture paths below are under engine/tests/decision.

|Skill|G|F|L|P|I|T|R|C|S|Implementation and coverage|
|---|---|---|---|---|---|---|---|---|---|---|
|Run, cut, brake, turn|P|H|P|P|P|P|P|P|P|motion.cpp move, navigation.cpp steer, specialists.cpp execute and track. M1 recurrence, brake and turn bound. Continuous pursuit uses a local stopping solution.|
|Backpedal, shuffle|P|H|P|P|P|H|P|P|P|motion.cpp move. M1 maximum straight speed with mode supplied. The live body uses hip mismatch, without a separate footwork selector.|
|Lunge|P|P|P|P|P|P|P|P|P|prism0.cpp step_length, reach_plan, stride. specialists.cpp execute plants once. defence.cpp finish uses the same step for wraps. M1 integral and M4 timing on both sides.|
|Jump|P|H|P|P|P|P|P|P|P|specialists.cpp contest, execute, track and motion.cpp move. D12 stepped hand contact and M5 apex. The path search samples frame times and refines near passage.|
|Dive|P|H|P|P|P|P|P|P|P|prism0.cpp reach_plan, specialists.cpp execute, contest.cpp dive. M5 and T8. The solver works on the sampled fall and meeting times.|
|Catch|P|H|P|P|P|P|P|P|P|menu.cpp accept and assign_set, specialists.cpp track and place, contest.cpp Handling. M1 four arms condition on the shoulder path. M2, M3 and M4 exercise scatter, late delivery and start tick.|
|Swat, tip|P|H|P|P|P|P|P|P|P|specialists.cpp attempt uses the corrected palm direction, contest.cpp contact and resolve use measured hand motion and Ball Handling. T5 first touch. No global optimum over all outbound directions demonstrated.|
|Throw, shot|P|H|P|P|P|P|H|P|P|delivery.cpp launch search, specialists.cpp track, throw.cpp Windup. T1–T3 and T9–10. Pending pass bearing follows a fresh target. No global re-optimisation of launch family after selection.|
|Carry pose|P|P|P|P|P|P|P|P|P|menu.cpp accept schedules Reset, specialists.cpp execute checks load_due, throw.cpp load and Windup. M1 three pose durations. Part 2 specifies timed transitions into Loaded only. Extended retracts to Exposed first.|
|Tackle|P|H|P|P|P|P|P|P|P|defence.cpp finish, specialists.cpp track and execute, engagement.cpp. The chosen contact and lead are corrected on delivered positions. M2, M6, C2–C6. No exhaustive intercept proof.|
|Strip|P|H|P|P|P|P|P|P|P|Same strike servo with ball height and Tackling error. engagement.cpp lose tests physical security. C6 and the extended drives. The hand targets the delivered ball height on the carrier.|
|Block, hand fight|P|H|P|P|P|P|P|P|P|menu.cpp support, defence.cpp, specialists.cpp track and execute. contact.cpp HandMotor retains force and start jitter. M2, M6, C7. No search over finger placements.|
|Evasion|P|P|P|P|P|P|P|P|P|contact.cpp begin_move, advance_move, plans.cpp interrupt and resume, plays.cpp. Existing phase paths. M7 tests the route after a Juke.|
|Escape|P|P|P|P|P|P|P|P|P|engagement.cpp step under continued drive, grip overload and tearing. C4–C5. No independent escape roll.|
|Controlled descent|P|P|P|P|P|P|P|P|P|contact.cpp and engagement.cpp integrate support and grounding. C2 and C8.|
|Archer|P|H|P|P|P|P|P|P|P|specialists.cpp motor_bow, track, release_arrow. The active aim follows a delivered body and estimated build. D11 exercises legality, draw and interception. Constant-velocity target solve.|
|Gaze and torso|P|P|P|P|P|P|P|P|P|menu.cpp rank, specialists.cpp track, motion.cpp move. M1 rate limits and L5.|
|Signal|P|P|P|P|P|P|P|P|P|mesh.cpp, perception.cpp signal and plays.cpp queued warning. P7–8 and D11. No change to a spoken signal.|

### Scope of the oracle

M1 has independent checks of fixed-path palm reach, the discrete speed recurrence, acceleration modes, braking, turning, the reach-step displacement and terminal speed, and three authored load times. Existing T, C, P and D fixtures test the physical and timing contracts for other skills. They do not establish equality with a global optimum for each of the 18 skills. In particular, the target-time search remains finite and the flight, tackle and traffic solutions use local forecasts. M1 in that stronger sense is open. The audit does not count an angle or a law in isolation as a proof of an optimal live sequence.

### M1 scenario coverage

[Motion checks](motor.csv), [isolated optima](forms.csv) and the [four-arm catch experiment](decisions/M1.csv) together cover the 18 rows. The form fixture uses perfect evidence, maximum ratings and the centre of each error distribution. The measured M2 scatter at 1.0 is nonzero. A zero-scatter optimum is a different check from the repeated noisy trials. Each equation is evaluated in the lab without a second call to the motor that produced the measured output.

| Skill | Objective and independent reference in the supplied scene |
|---|---|
| Run, cut, brake, turn | Maximum progress from rest in 500 ticks from the geometric sum of the velocity recurrence, then maximum one-tick brake and heading change |
| Backpedal, shuffle | Same recurrence at the respective reduced ceilings |
| Lunge | Longest full step plus integrated decelerating translation, residual speed and both sides |
| Jump | Maximum apex by remaining vertical energy after launch |
| Dive | Farthest horizontal launch towards a distant ball at the allowed fraction of leap speed |
| Catch | Smallest joint reach and slew shortfall along the recorded shoulders for the two-palm task |
| Swat, tip | Maximum reversal for a head-on ball from two-mass impact with the given restitution |
| Throw, shot | Maximum legal overhead arm speed along the requested ray from rest, with zero cross-track error |
| Pose | Earliest legal re-load from each of three start poses |
| Tackle | Maximum reach to a shoulder-height point on the arm sphere |
| Strip | Zero placement error at a lower carrying-arm point on that sphere |
| Block and hand fight | Block and shed at each of the two heights |
| Evasion | Highest retained entry speed for each of the five choices at full technique |
| Escape | Maximum balanced drive at rest equals the lesser of traction and rated force |
| Controlled descent | Unopposed downward acceleration when held, no voluntary fall without a hold |
| Archer | Earliest allowed draw and settled aim for a selected target at full strength and bow precision |
| Gaze and torso | Maximum one-tick angular displacements |
| Signal | Earliest reception of a spoken message within guaranteed range |

Only the objective stated for each fixture was tested. These are representative optima and physical bounds. For example, the chest contact probe establishes reach of the selected point, while choosing the best interception path or grip in a crowd is outside that proof. No omniscient target enters the live decision layer.
