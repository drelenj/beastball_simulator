# CX-H14 · Footwork: sell it with the shoulders, cut off a foot

Start after CX-H13 is delivered and reviewed. Base: claude/cxh13-final if it exists, otherwise codex/cxh-13. Branch codex/cxh-14.
Source: claude/footwork-lab:audit/native/cx/footwork (footwork.hpp, lab.cpp, README.md, LEAD_NOTES.md). Run sh run.sh there.

OWNER DIRECTION, 25 Dec
Build this into the engine. It is an isolated lab, drawn from game film and made on CX-H12 movement, in which a receiver sells one way with his shoulders, cuts the other way off a planted foot, and the defender pays for reading it.

WHAT I CHECKED
 - The original reproduces byte for byte, 24 of 24. Its rating sweep had a bug: rating never reached trial(), so 216 pairs were 72 repeated. The copy in the repo is fixed. Use its results, not the README table.
 - Corrected: extra gap at 1 s is 0.8 cm if the defender ignores the shoulders, 10.3 cm at 40% weight, 14.9 cm at 80%. By rating 3.2, 9.4 and 12.3 cm at 0.65, 0.85 and 1.0. In 15 of 149 pairs the fake brought the men more than 5 cm closer.
 - In the engine a fake can do nothing today. menu.cpp turns the torso along the heading, and Motion, what one player knows of another, carries no torso.
 - Steps cost little on routes at rating 0.7: slant 2.06 to 2.01 s, out 2.05 to 2.27, dig 2.98 to 3.27, post 2.72 to 2.79, curl 2.78 to 2.82, long cross 2.97 to 3.23. Rounded cuts keep most of their gain.

PART 1 · STEPS IN THE MOTOR
 - Port footwork::Steps as ground intent for every athlete, between the chosen action and cx::move. cx::move itself does not change.
 - A step commits heading and pace. Chest and eyes may move during it. Contact, landing, dives, jumps and the existing evasion moves keep control when active. Never charge a plant twice.
 - The step times (0.155 to 0.230 s) and the 58% inside-foot limit are the lab's assumptions. Give a source or a physical reason, or report results across a range. Do not fit them to outcomes.
 - Put the steps into the CX-H13 route solver, so timetable and motor still agree.

PART 2 · SHOULDERS ARE REAL AND VISIBLE
 - A player can point his torso apart from his travel, at the speed cost the body model already charges.
 - Motion carries the seen torso direction when the upper body is in view, with the usual delay and noise. Unseen means unknown. The same for everyone: defenders, receivers, passers, carriers.

PART 3 · READING IT
 - A defender forecasts his man's next heading from velocity and shoulders. How much the shoulders count comes from how well they predict real movement in training plays, as a variance, not a fixed 80%. Existing mental ratings set how well he reads them.
 - A defender who has been sold a fake trusts that man's shoulders less for the rest of the game, through the existing beliefs about opponents.
 - Read the defender's delay once. The lab's Reader is a test stand-in, do not port it.

PART 4 · CHOOSING TO SELL
 - The fake is an option he prices: time lost and the risk of contact, against the space it may win. No script and no bonus. Existing ratings decide timing and execution.
 - Both receivers at the start of a route and ball carriers in the open may use it.

PART 5 · DRILL
 - RL1: one receiver against one covering defender, contact on, no ball. Start gaps 1, 2.2 and 3.1 m, both sides, both first feet, go and slant. Then the same with CX-H13 cover in PL3.

GATES · unused seeds, paired against the base
 - The ported controller matches the lab's four traces within 1 cm when driven by the lab's scripts
 - Straight sprint and solo runs unchanged; solo 400
 - RL1, fake allowed against not allowed: separation at the window and contact before it, both reported by gap and rating. Pass if the runner is not worse off by his own measure, value per start
 - Fakes are not free: report how often one is chosen, how often it works, and what it costs when it fails
 - A defender who cannot see the shoulders behaves the same whatever they do. A runner's intended cut never reaches the defender before his body shows it
 - CX-H13 route timing still passes with steps on
 - TL1 and TL2S will move. Show by paired control whether carriers got better or defenders got worse
 - PL1, 960 standing, PL2, T2, jogging cards: no loss beyond 3 points, or the cause shown
 - CPU, base and front: at most 1.25x

Film is for the order of actions only. The clips are edited and partly in slow motion. No change to physics, throw error, ball, grip, voice or physical standards. No target separation or success rate. Report misses as they are. If a drill is at fault, say so first. Python behaviour and references stay unchanged.
