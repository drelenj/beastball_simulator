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
