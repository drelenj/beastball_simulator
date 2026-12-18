# Beastball Rulebook, version 1.1

16 Dec 2026, amended 17 Dec 2026 (arrow speed; clocks and play calls) · owner DreLen · consolidated by the lead (Claude)

This is the single rules source for the sport and for the compiled engine (CX). It starts from **Rulebook Draft 1.0** (14 Nov 2026, ratified in full by DreLen the same day; original PDF at `rulebook_source/Beastball_Rulebook_Draft_1.0.pdf`). Every owner ruling made since, through the pre-build audit answers of 16 Dec 2026, is folded in. Where a later ruling replaced Draft 1.0, only the later rule appears here; the change log at the end lists each change and its source.

**Tags**
| Tag | Meaning |
|---|---|
| CANON | Ruled or ratified by DreLen. Every rule without another tag is CANON |
| PROVISIONAL | Canon in form; the value may be revised from match evidence (scoring values) |
| PENDING | The rule is canon but a number or detail has not been set; the engine's working value is given and must stay configurable |
| OPEN | Not ruled; listed in the Open questions section |

Engine guidance that is not a rule (athlete behaviour such as defender marking distances, coaching defaults, rating models) is out of this book except where a rule depends on it.

---

## 1. The game at a glance
Two teams play on a 100 m by 100 m surface and score by carrying or throwing one ball into a semicircular goal. The team with more points after four 600 s periods wins; a tie goes to overtime.

| Item | Rule |
|---|---|
| Object | Move the ball into the opponent's goal by carrying or throwing it, and stop the opponent doing the same |
| Ball movement | Thrown or carried only. No kicking. No dribbling |
| Periods | Four periods of 600 s of game time |
| Game Clock | 600 s per period; stops on every dead ball |
| Drive Clock | 30 s of live play per possession; stops on every dead ball; expiry is a turnover |
| Snap Clock | 25 s from the whistle to the snap at every scrimmage; coaches radio every player until 10 s are left |
| Period starts | A coin flip decides the first offence; every period and overtime starts with a 40 m scrimmage (section 6.1) |
| Restarts | Scrimmages after tackles, scores, turnovers and period starts; toss-ins after the ball leaves the surface |
| Possession | Three tackles per possession; the third ends it |
| Overtime | If tied after period 4: a first overtime of 300 s that runs the whole period, then sudden death where any score wins |
| Winner | Most points at the end of period 4, otherwise decided in overtime. A tie cannot survive, since sudden death continues until a score |

## 2. Teams, roster and substitutions

### 2.1 On the field
| Item | Rule |
|---|---|
| On the field | 13 per team: **11 field players and 1 Keeper** on the surface, and **1 Archer** on his platform (ruled 25 Nov 2026; Draft 1.0 had 10 field players) |
| Field roster limit | 12 on the surface (Keeper plus 11 field players); the Archer is not counted |
| Keeper and Archer | Fixed roles; field players do not play them except under 2.3. They play the whole game except for injury, exclusion or disqualification |
| Gameday roster | 22 players, including at least two Keepers and two Archers (a designated starter and a designated backup for each role) |
| Too many players | A 13th player on the surface is a minor foul by that team; the extra player leaves at once |

### 2.2 Substitutions and injuries
- Substitutions are made only at a dead ball, within the roster limits. They are unlimited, and a substituted player may return any number of times, except while excluded or after disqualification. The substitute reports to the referee and is on the field before the next restart. A substitution never stops the clock or costs a timeout.
- Gameday names are fixed before the match. Only an injury before the match allows a change.
- **Injury stoppage.** The referee stops play when a player cannot continue. It is a dead ball, the clocks stop, and it costs no timeout. The injured player leaves, and the team may replace him at once, even during an exclusion window. He may not return in that period unless the team has no other legal Keeper or Archer.
- **Head contact.** A player who takes illegal head contact (section 8.3a) leaves for evaluation and cannot return in that period. He may return from the next period. The same applies when a teammate initiates the contact by the same test (no foul; ruled 18 Dec). When the referee makes no call, he plays on.
- **Exclusions.** A player excluded by a foul cannot be replaced until the exclusion ends (section 8). An injury replacement is not subject to this.
- Archers are substituted at any dead ball and are not part of the field roster limit. Only an Archer may replace an Archer, and only a Keeper may replace a Keeper, subject to 2.3.

### 2.3 Specialists (Keeper and Archer)
A field player may take the Keeper or Archer role only once **both** the designated starter and the designated backup for that role have been ruled ineligible to play. No match is forfeited for lack of a specialist (ruled 16 Nov 2026; replaces Draft 1.0's forfeit and reserve wording). A team forfeits only if fewer than 13 of its gameday players are available.

## 3. Field and equipment

### 3.1 Surface and boundaries
| Item | Rule |
|---|---|
| Surface | 100 m by 100 m |
| Out of bounds, players | A player is out when a body part touches the surface on or beyond a side line or end line. A player in the air, or with only part of his body over the line, stays in until a body part touches out |
| Out of bounds, held ball | A ball carrier is in bounds until a part of his body touches out of bounds, wherever the ball in his hand is. A held ball crossing the side-line or end-line plane is not out, and (outside the goal mouth) not a goal (26 Nov 2026) |
| Goal mouth | Inside the goal mouth's width the end line is not a boundary for a ball carrier: his body may cross it, and it is a carry goal if the ball breaks the plane inside the mouth (25 Nov 2026) |
| Out of bounds, thrown or loose ball | Out when it touches the surface on or beyond a line, or when it crosses the end-line plane outside the goal's half-disc. Only the ball decides a goal |

### 3.2 Goal, zones and platforms
| Item | Rule |
|---|---|
| Goal, front view | Semicircle of radius 3 m: 6 m wide at the base, 3 m high at the centre |
| Goal, side view | Quadrant of radius 3 m: 3 m deep, 3 m high |
| Goal plane | At the end line (0 m). A goal counts only if the whole ball crosses the plane inside the semicircle |
| Keeper Zone | The field area closer than 20 m to the goal centre; the arc itself is outside. Same for both teams |
| Archer platform | One per team, centred on the goal plane, 5 m high, 5 m back from the boundary, facing the opposing goal, fixed in place with nothing blocking the Archer's view |
| 40 m lines | Lines parallel to each goal, 40 m from it, used for scrimmages after a score, at period starts and for turnovers |

### 3.3 Ball
- One game ball for the whole match.
- The ball is a fictional material: its air drag, bounce, speed kept per bounce and rolling resistance need not match any real ball. They are stated in the engine configuration with their design basis and applied consistently (21 Nov 2026).
- Its mass and size are whatever fits the best throwing mechanics, set by a throw lab (16 Dec 2026). Until the throw lab reports, the specification is the present engine default (owner, 16 Dec 2026): **diameter 0.215 m (0.213–0.217), mass 0.40 kg (0.39–0.41)**; material: quadratic air drag k = 0.0005 per m, horizontal speed kept per bounce 0.44, vertical restitution 0.6, rolling deceleration 3 m/s².
- The ball's shape affects handling (carry, strip, catch, loose ball), not flight.

### 3.4 Regulation equipment
Protective gear is built into the team uniform, so the kit reads as one piece of sportswear and not as armour. It is the same in every league: pro, collegiate, youth, men's and women's.
- **Head:** compact, fitted padded helmet with a secured clear full-face and eye shield, and a mouthguard. The face stays visible. No oversized football helmets.
- **Body padding:** low-profile pads at the torso, groin, shoulders, elbows, forearms, knees and shins. No bulky shoulder pads.
- **Hands and feet:** flexible athletic gloves and rounded-stud field cleats.
- **Strike panels:** numbered arrow-impact panels on the torso and outer thighs. A hit on a panel registers an arrow strike (the strike band is in section 9.3).
- **Status indicators:** a small red light shows a freeze and a small amber light shows immunity, on the collar and thigh.
- **Fit:** lightweight and anatomically fitted, allowing unrestricted movement, with no exposed unprotected areas.
- **Uniform:** team colours, crest, name and number stay clearly legible. The number appears on the jersey, the shorts and the thigh panel.
- Archers are off the playing field and may wear a lighter, less restrictive version.
- No equipment may be used to strike, grip or hold an opponent.

## 4. Possession and ball handling

### 4.1 Possession
| Item | Rule |
|---|---|
| Offence and defence | The offence is the team in possession; the defence is the other team |
| Direct possession | A player holding the ball uncontested for 500 ms gives his team direct possession |
| Contested | Opposing players touching the ball at the same moment. Body contact alone does not contest it. Touching the ball is not possessing it |
| Passive possession | The last team with direct possession keeps possession while the ball is loose, in the air or touched by the other team. It flips only after the other team has 500 ms of uncontested control. A team keeps control while its pass is in flight |
| Held ball | If neither side has won the ball after 1 s of mutual holding, play stops and the teams take alternate scrimmages |

### 4.2 Handling
- The ball is thrown, handed off or carried. **There is no kicking and no dribbling** (dribbling ruled out of the sport on 16 Dec 2026). Any kick is a minor foul by the kicker's team.
- **Bounce throw:** a throw to a spot on the surface, played off the ball's own bounce, as a skip pass or an angle shot. It is a throw, not a dribble.
- **Handoff:** a hand-to-hand exchange between teammates within reach, in any direction, with no ball flight. It is legal anywhere a pass is legal and is treated exactly like a pass, including a handoff into the giver's own Keeper Zone (20 Nov 2026).
- **Stretch:** near the goal a carrier may stretch the ball out to break the goal plane, at any angle he chooses (low, high or sideways).
- **Carrier moves:** a ball carrier may stiff-arm, truck, juke, spin, hurdle and fend anywhere on the field, under the normal contact rules (no grip on a non-carrier).

### 4.3 Exact ties
- A shot released at the instant the clock expires counts. Only shots keep the in-flight exception.
- A goal and a catch at the same instant: the goal.
- A boundary touch and a secure hold at the same instant: out. A player's position is judged by his last contact with the surface.

## 5. Scoring
Every value below is canon for now and **PROVISIONAL**: match evidence may revise it (ruled 16 Nov 2026; the carry raised to 7 on 25 Nov 2026).

| Method | How it scores | Points |
|---|---|---|
| Carry goal | The ball breaks the goal plane inside the semicircle while in hand (including a stretch), **or** a ball released less than 3 m from the goal scores (20 Nov, 25 Nov, 16 Dec 2026) | 7 |
| Close throw | Thrown goal released less than 10 m from the goal-plane centre (and 3 m or more) | 2 |
| Mid throw | Released from 10 m up to 20 m | 3 |
| Deep throw | Released 20 m or more from the goal | 4 |
| Half goal | Defence commits a minor foul at tackle count 0, in periods 1 to 3 | 1 |
| Full-goal award | The same foul in period 4 and in all overtime | 3 |
| Flagrant award | Illegal head contact (section 8.3a), any period; the fouled team also gets the ball | 3 |
| Own goal | A ball put into a team's own goal by that team scores for the opponent | 2 |

- Release distance is measured from the release point (or the last offensive touch, below) to the centre of the goal plane, per attempt. A bounced throw scores by its release distance.
- **Own goal** needs the defending team to be the holder or the deliberate releaser at the goal (this includes its Keeper). A defender's deflection of a shot into his own goal is credited to the shooter's team as an ordinary goal at the shooter's release value (16 Nov 2026).
- **Touches by the offence (tip-ins):** a teammate may tip or redirect a shot or pass into the goal. The goal is valued from the last offensive player to touch the ball, exactly as if he had released a pass or shot from where he touched it (a touch within 3 m of the goal is therefore a carry goal, 7). Defensive touches never change the value (16 Dec 2026).
- A tossed ball cannot score until another player controls it.
- A Keeper cannot score, except that a Keeper's own goal scores for the opponent.
- The 4-point band keeps its present form (20 m and over), confirmed after the long-shot evidence (16 Dec 2026).

## 6. Game flow

### 6.1 Period starts (replaces the First Hunt)
- A seeded coin flip before the match decides the first offence. The winner starts periods 1 and 4 on offence; the loser starts periods 2 and 3.
- Each period starts with the same scrimmage as after a score: the offence snaps at its own 40 m line, at the field's centre line (y = 50), tackle count 0, fresh 30 s Drive Clock.
- Another coin flip decides the first overtime's offence. Later overtime periods alternate the starting offence.
- Teams exchange ends at the start of periods 2, 3 and 4 and of each overtime period.
- The First Hunt, the centre circle and the Hunt violations of Draft 1.0 are retired (17 Nov 2026).

### 6.2 Tackles and possessions
| Item | Rule |
|---|---|
| Tackle | A legal grounding tackle of the ball carrier. The first and second legal grounding tackles in a possession keep the ball with the offence and start a contact scrimmage at the tackle spot. **The third ends the possession: turnover** (27 Nov 2026) |
| Tackle count | Rises by 1 for each grounding tackle, each offence minor foul, each missed snap and each offence offside. Any increase that brings the count to 3 is a turnover. A defence minor or defence offside lowers it by 1 (not below 0) |
| Drive Clock | 30 s of live play per possession (section 10.1). It carries through tackles; a fresh 30 s starts after a score, a turnover or a period start. Expiry is a turnover, including a possession that runs out after two tackles (28 Nov 2026) |
| Keeper holding the ball | Must play it within the Drive Clock, which keeps running while the ball is live |

### 6.3 Scrimmages
These apply to every scrimmage: after a tackle, after a score, at period starts, after turnovers and on toss-timeout awards. Toss-ins are not scrimmages.
| Item | Rule |
|---|---|
| Ball spot | The spot sets only the line (x). The ball is always placed on the field's centre line (y = 50). The line is held at least 10 m from either end line, including inside a Keeper Zone |
| Snapper | The tackled carrier if he is an eligible field player; otherwise the nearest eligible field player. The snap must come before the Snap Clock expires (section 6.6) |
| Receiver | The snap goes straight back (never forward) to a designated receiver directly behind the snapper: 5 m deep (10 m on the 40 m scrimmage). A team may designate any eligible field player; the default is the teammate nearest the receiver spot |
| Neutral zone | A strip across the field from the ball line toward the defence: 5 m deep, or 20 m on the 40 m scrimmage (each team at its own 40 m line). Nobody may be in it or cross into it before the snap. The tackler lines up directly across from the snapper at the edge of the neutral zone |
| Snap lane | When the snap is initiated, no offensive player other than the snapper and the receiver may be in the lane between them (5 Dec 2026) |
| Snap hold | No player may cross into the neutral zone until the snap has travelled 5 m (5 Dec 2026) |
| Pre-snap motion | Any offensive player not on the line may be in motion at the snap, in any direction, while staying behind the ball line, outside the neutral zone and out of the snap lane |
| Line rule | At the snap at least **4 offensive field players, including the snapper**, are set within about 1.5 m behind the ball line (N = 4, 16 Dec 2026; the owner may revisit between 4 and 6 from evidence). Everyone else is free behind the line. Not yet enforced by the Python engine |
| Eligibility | Every field player is eligible (no ineligible line players) |
| Keeper Zones | Offensive and defensive players may line up inside a Keeper Zone at a scrimmage. No Keeper Zone clock runs until players may legally move after the snap (4 Dec 2026) |
| Frozen players | Every frozen player is unfrozen when the scrimmage formation is set, with no immunity or thaw buffer after this unfreeze |
| Missed snap | Tackle count +1 and the spot moves 5 m back |
| Offside | Offence offside: count +1 and the spot moves 5 m back. Defence offside: count −1 (not below 0) and the spot moves 5 m toward the goal attacked. Offside is a procedural penalty, never a minor foul, so defensive offside at count 0 gives no half goal |
| After a score | 40 m scrimmage for the conceding team at its own 40 m line, count 0, fresh 30 s Drive Clock, everyone at or behind their own 40 m line |

### 6.4 Turnovers
The other team takes the ball by scrimmage at the spot, or at its own 40 m line if that is closer to the goal it attacks, after: a third legal grounding tackle; the Drive Clock expiring; an offence foul, missed snap or offside that brings the count to 3; a toss timeout. Keeper Zone violations restart as in section 7.

### 6.5 Out of play: toss-ins
- Possession stays where it was until the restart awards it.
- The toss-in is taken at the crossing point (slid to the edge of the Keeper Zone on a goal line) by a field player with his feet outside the line. Opponents stand at least 3 m away.
- The ball is ready after 1.5 s and must be thrown within 4 s of ready. A tossed ball cannot score until another player controls it, and the thrower cannot recover it himself.
- **Toss timeout:** the other team is awarded the ball at its own 40 m line or the spot of the ball, whichever is closer to the goal it attacks. This applies to every toss timeout, side or end line (17 Nov 2026; replaces the 5 m goal-line placement).

### 6.6 Play calls, the radio and the Snap Clock (owner rulings 17 Dec 2026)
- **Headsets.** Every player, the Keeper and the Archer included, wears a radio headset. Each team's coach can speak to all of his players at once.
- **Snap Clock.** At every scrimmage (after tackles, scores, turnovers and at period starts) the Snap Clock runs 25 s from the whistle that ended the previous play. The snap must come before it expires; expiry is delay of game (a warning, then a minor). A timeout pauses it; after a timeout it restarts at 25 s. Toss-ins have no Snap Clock and no radio (section 6.5 timings).
- **Radio window.** The radio is live from the whistle until 10 s are left on the Snap Clock (the cutoff), and during timeouts. It is never live while the ball is live. In the window the coach calls the play, makes tactical adjustments and may preload several plays for his players to choose between; every call and adjustment takes time to get across, so what fits in the window is limited.
- **Hurry-up.** The offence may declare a hurry-up at any time during the Snap Clock. From that moment there is no radio for either team, and the offence may snap as soon as the ball is set and its formation is legal. Without a hurry-up, the snap may come only after the radio cutoff, in the last 10 s of the Snap Clock, so each coach has the full window unless the offence declares (owner, 17 Dec 2026).
- **Game Clock in the window.** The Game Clock runs during the last 10 s of the Snap Clock (from the cutoff to the snap), except in the last two minutes of a period (section 10.1).
- **On the field.** After the cutoff (or the hurry-up), adjustments are made only by on-field signals: the snap receiver for the offence, the defence's signal caller for the defence. Opponents can see and hear them.
- **Snap receiver.** The coach names the receiver for each play (rule 6.3). Which player a coach picks is coaching, not a rule.

## 7. The Keeper Zone

### 7.1 Time limits
| Violation | Rule | Penalty |
|---|---|---|
| Attacker residence | A player of the team in possession may spend at most 5 s of live time in the Keeper Zone he attacks | Turnover; the other team scrimmages at its own 20 m line |
| Defender unmarked | A defender may spend at most 5 s of live time in the Keeper Zone he defends without an opposing field player within 5 m of him | Defence minor (zone unmarked) |
| Ball in own zone | The ball may be in the possessing team's own Keeper Zone for at most 5 consecutive seconds, whoever holds it (7–8 Nov 2026) | Turnover; contact scrimmage at the centre line |
| Zone return | A player shall not be the first to touch a ball which he or a teammate caused to go from outside his own Keeper Zone to inside it while his team was in control (7–8 Nov 2026) | Turnover; contact scrimmage at the centre line |

- A field player in the other zone, or a defender in the zone his own team attacks, is not covered by the residence and marking rules.
- **Zone return detail:** bringing the ball in means a carry, a deliberate pass or a handoff. "Inside" is judged where the ball is first touched or lands. "In control" excludes a shot or a loose ball. A carrier crossing in with the ball commits the violation at the crossing. A defender touching the ball first, or deflecting it in, removes the violation.
- **Clock resets:** a zone clock resets when the ball leaves the zone, possession changes, a defender touches the ball, at any restart and at any dead ball (12 Nov 2026). Only live time counts; formation time at a dead ball does not.
- Zone clocks are public information.

### 7.2 The Keeper
- One Keeper per team is on the surface. He is not a field player and Archers cannot target him.
- Inside his own Keeper Zone the Keeper has immunity: attackers may not make contact that endangers him. He may stay in his zone indefinitely. Contact on a Keeper outside his own zone is as for any player.
- On offence the Keeper cannot be contacted, so he may pass freely out of his zone. This protection is the Keeper's alone (7 Nov 2026).
- The Keeper cannot score (a Keeper's own goal still scores for the opponent).
- Contact on an immune Keeper is a major foul.

## 8. Contact, fouls and discipline

### 8.1 Legal contact
- Wrapping, gripping and bringing down the ball carrier from below the neck, at any speed. The defender chooses whether to hold the carrier up or drive him down.
- Hit-sticking the ball carrier: knocking him off balance enough to ground him or dislodge the ball, without a grip.
- Off-ball contact between any players, on offence and defence alike, only **below the neck and above the hip** (shoulders and arms included). Hip jockeying, pushing and stabbing with the hands are legal; pulling and gripping are not (1 Nov 2026). An off-ball push or stab may knock a player down if the physics allow.
- Shouldering, bracing and hand-fighting for a ball in the air or a loose ball.
- Running through or dodging a defender; the carrier moves of 4.2.
- **Blocking:** body contact that impedes an opposing field player who does not have the ball. Legal once the snap hold has ended, like all contact. A block may push and obstruct but may not grab or restrain; restraint is reserved for tackling the ball carrier. No blocking a frozen player or a player inside the thaw buffer (20 Nov 2026).
- A frozen player is an obstacle; contact with him is not a foul (17 Nov 2026).
- Who goes down in a collision is decided by the physics; there is no special rule.

### 8.2 Minor fouls
Effect of any minor foul: an **offence** minor raises the tackle count by 1 (a turnover if it reaches 3); a **defence** minor lowers it by 1. A defence minor at count 0 is a half goal (periods 1 to 3) or a full-goal award (period 4 and all overtime), and the offence keeps the ball. A minor is spotted where it happened.
| Minor foul |
|---|
| Kicking the ball |
| Off-ball contact outside the legal band, or pulling or gripping a player who is not the carrier (a non-carrier hold by a defender is a defence minor, 16 Nov 2026) |
| Holding in a block |
| Defender unmarked in his own Keeper Zone (section 7.1) |
| Too many players on the surface |
| Delay of game, such as slowing a restart (a warning first, then a minor) |
| An illegal arrow (section 9.4) |

### 8.3 Major fouls
- An intentional trip or tackle of a player without the ball (off-ball).
- Striking, or any contact after the whistle.
- Contact with an immune Keeper, or with a player in the thaw buffer (section 9.3).

A major foul gives the fouled team a scrimmage at the spot (held 10 m from the end line, as every scrimmage), and removes the offender: **120 s exclusion** for a first major; a second major in a match is a disqualification (DQ). The team plays shorthanded during an exclusion, and a score by the other side does not end it.

### 8.3a Flagrant foul: illegal head contact (18 Dec 2026)
- **The foul.** No player may initiate contact with an opponent's head or neck, with any part of his body. Contact between teammates is never this foul (ruled 18 Dec). The referee judges what he sees, not intent: if the striking player's own motion brings the contact (he aims at the torso, misses high and hits the head), it is a foul; if the other player's head moves into a hand or body already on its way somewhere legal (he ducks or lunges into it), it is no call and play continues. Contact of any force counts. It applies to every player, on offence and defence.
- **First offence by a player:** the fouled team scores a **flagrant award (3 points)** and has the ball: a scrimmage at the spot of the foul (held 10 m from the end line), tackle count 0, fresh 30 s Drive Clock. The offender serves a **120 s exclusion**. The struck player leaves for evaluation for the rest of the period (section 2.2).
- **Second offence by the same player:** the same award and possession, and the offender is **disqualified**. Head contacts are counted on their own: one illegal head contact and one other major is not a DQ.
- **Whistle.** If the offending team has the ball, the whistle blows at once. If the fouled team has the ball, play runs on until it ends. A score on that play counts as well as the award, and the restart is the normal one after a score. If the play ends any other way, everything after the foul is wiped (tackles, turnovers) and the award and possession apply as above.
- In sudden-death overtime the flagrant award is a score and wins the match.

### 8.4 Accumulated minors
A player's **fourth minor is a 60 s exclusion and the fifth is a DQ**. Minors count per player over the match.

### 8.5 After a DQ
A disqualified player cannot return. The team may bring a substitute on once that player's exclusion window has ended. A DQ costs the team that player for the match, with no other penalty.

## 9. The Archer

### 9.1 Platform and arrow
- One Archer per team, on the platform behind his own goal (section 3.2).
- Arrow speed is a fixed 125 m/s, with no cap (17 Dec 2026, provisional: may be recalibrated; was 250 m/s, halved with the 17 Dec scale standard).
- The Archer may draw, aim and release on his own cycle, and may abort a draw without spending an arrow.

### 9.2 Targets
- **Legal target:** any opposing field player of the team in possession, including passive possession (a pass in flight or a loose ball still counts), who is outside both Keeper Zones and not frozen or immune. Keepers and Archers are never targets. There is no range limit (17 Nov 2026; replaces Draft 1.0's "Archer's own half").
- **Legality is judged at release.** An arrow is illegal only if its target was illegal when the arrow left the bow.
- **Late arrows:** an arrow legal at release whose target is inside a Keeper Zone, frozen or immune on arrival, or whose team's possession changes in flight, is inert: no freeze, no foul, and it is spent.
- **Dead-ball arrows:** an arrow released after the ball is dead, or still in flight when the ball goes dead (including a shot in the air after the clock has expired), is inert, no foul, and **not spent**: the Archer keeps his count.
- **Snap hold:** no arrow may be released until the snap hold is over. An arrow released during the hold is treated as a dead-ball arrow.
- An arrow is blocked before release only by physical impossibility or an already effective stoppage.

### 9.3 Freezes
- **Strike band:** a hit freezes only if it lands between 20% and 80% of the target's body height. A hit above or below the band is off panel: inert, no foul, spent.
- **Freeze:** the player is held in place for 5 s, then has **10 s of immunity** from further freezing (so immunity runs until 15 s after the hit).
- **Thaw buffer:** for 1 s after a player thaws, contact with him is a major foul (immune contact). There is no retreat requirement after a freeze; the thawed player may act at once (18 Nov 2026; the Draft 1.0 recovery condition is withdrawn).
- Freezes are cleared when a scrimmage formation is set (section 6.3).

### 9.4 Budget (28 Nov 2026; replaces Draft 1.0's 15 arrows and 5 freezes per possession)
| Item | Rule |
|---|---|
| Arrows | 5 arrows per team possession; the count resets when possession changes |
| Freeze points | 5 freeze points per period, in a shared pool. A freeze on the ball carrier costs 2 points; a freeze on an off-ball player costs 1 |
| Overtime | 3 freeze points per overtime period (16 Dec 2026) |
| When spent | An arrow is spent the moment it is released and free of the bow, except as in 9.2 |
| Illegal arrow | Nullified at release (no flight, no strike), still spent, and a minor foul |

## 10. Time

### 10.1 The clocks
| Clock | Length | Runs | Stops | Resets |
|---|---|---|---|---|
| Game Clock | 600 s per period; 300 s first overtime | while the ball is live, and also during the last 10 s of each Snap Clock (after the radio cutoff), except in the last two minutes of a period | at every dead ball (score, tackle, out of play, foul, injury, review, timeout, any stoppage) apart from that 10 s run, and at the end of the period | at each period |
| Drive Clock | 30 s per possession | while the ball is live and a team has possession (including passive possession: a pass in flight or a loose ball) | at every dead ball and every timeout | fresh 30 s after a score, a turnover or a period start; carries over, without reset, through tackles, fouls and toss-ins; expiry is a turnover |
| Snap Clock | 25 s at each scrimmage | from the whistle ending the previous play until the snap | paused by a timeout | restarts at 25 s after a timeout; expiry is delay of game |
Every clock restarts on the live ball: the release of a toss-in or the snap of a scrimmage (owner, 17 Dec 2026: the Drive Clock counts live play only). The Game Clock's run in the last 10 s of a Snap Clock begins at the radio cutoff and ends at the snap; a hurry-up snap before the cutoff therefore saves that time, and in the last two minutes of a period the Game Clock stays stopped until the snap (owner, 17 Dec 2026). The Drive Clock never runs at a dead ball.

### 10.2 Breaks
| Break | Length |
|---|---|
| Between periods 1 and 2, and 3 and 4 | 2 min |
| Halftime, between periods 2 and 3 | 10 min |
| Before the first overtime | 3 min |
| Before each sudden-death period | 1 min |

### 10.3 Timeouts
- 2 per team per half, each 45 s; 1 per team in overtime, none in sudden death. Unused timeouts do not carry from the first half to the second.
- Only the team in possession, or either team at a dead ball, may call one. A timeout stops the Game Clock and the Drive Clock, which resume with the same time left, and pauses the Snap Clock, which restarts at 25 s; the radio is live during it.
- **Default coach policy (not a restriction on coaches):** a team with a timeout left calls one at the first dead ball where (1) the opponent has scored twice in a row without a reply, or (2) it is the last 60 s of period 4 or of overtime and the team is trailing or level. At most one timeout per trigger, never in sudden death. A coach may call a timeout for any other reason within these rules.

### 10.4 Overtime
If level after four periods, the first overtime is a whole period of 300 s under regulation rules. If still level, further overtimes are sudden death, and any score wins: a carry or thrown goal, a half goal, a full-goal award or a flagrant award. In period 4 and all overtime a defensive minor at count 0 is a full-goal award.

## 11. Officials and review

### 11.1 The crew
| Official | Job |
|---|---|
| Referee | Chief of the crew. Final call on fouls, exclusions and disqualifications. Controls the clock |
| Goal judges (2) | One at each goal plane; goal or no goal by the whole-ball-inside-the-semicircle test |
| Line judges (2) | Boundary, toss-in crossing point and 5 m marking |
| Zone judge | Keeper Zone: the 5 s limits, marking and Keeper immunity |
| Clock official | Game Clock, Drive Clock, Snap Clock, the radio cutoff, timeouts and breaks |

A whistle stops play. The referee announces the foul, the grade (minor, major or flagrant), the team and the player, then the restart.

### 11.2 Review
- Each team has one review challenge per half, and two in overtime combined, asked for at a dead ball. A review covers only: goal or no goal (including own goals); Keeper immunity contact; a boundary on a scoring play or a major foul. The Archer's budget and freezes are tracked automatically and are not reviewable.
- **Standard:** a call stands unless the recorded tracking shows it was wrong by more than 5 cm (for a goal, how far the whole ball was inside or outside the plane and semicircle; for a boundary, how far the ball or the foot was beyond the line; for Keeper immunity, whether the contact was on an immune Keeper at all). If wrong by that margin, the call is reversed and play restarts from the corrected result. If not, the call stands, the team loses the challenge and loses a timeout of its choice for that half. A team that wins keeps its challenge.

## 12. Violations quick reference
| Violation | Penalty |
|---|---|
| Drive Clock expires | Turnover: scrimmage at the spot or the other team's own 40 m line |
| Snap Clock expires | Delay of game: warning, then minor |
| Third grounding tackle | Turnover, as above |
| Missed snap | Count +1, spot 5 m back |
| Offence offside | Count +1, spot 5 m back (procedural) |
| Defence offside | Count −1, spot 5 m forward; no half goal at 0 (procedural) |
| Offence minor | Count +1 (turnover at 3) |
| Defence minor | Count −1; at 0, half goal (P1–3) or full-goal award (P4, OT) |
| Kicking | Minor |
| Attacker 5 s in the zone he attacks | Turnover at the other team's 20 m line |
| Defender unmarked 5 s in his own zone | Defence minor |
| Ball 5 s in the possessing team's own zone | Turnover, centre-line contact scrimmage |
| Zone return | Turnover, centre-line contact scrimmage |
| Off-ball contact outside the band; non-carrier hold | Minor |
| Delay of game | Warning, then minor |
| Too many players | Minor |
| Illegal arrow | Arrow spent and nullified, minor |
| Off-ball trip or tackle, contact after the whistle, contact on an immune Keeper or in the thaw buffer | Major: 120 s exclusion; second major is DQ |
| Illegal head contact (flagrant) | 3-point award and the fouled team's ball at the spot (count 0, fresh Drive Clock); offender 120 s exclusion; his second is also a DQ |
| Fourth minor by a player | 60 s exclusion |
| Fifth minor by a player | DQ |
| Toss not thrown within 4 s of ready | Toss timeout: ball to the other team at its own 40 m line or the spot, whichever is closer to its attack goal |

## 13. Rule numbers (for the engine's rules file)
Every number the engine uses for a rule comes from this table and nowhere else.
| Rule | Value |
|---|---|
| Surface | 100 m x 100 m |
| Players on the surface per team | 12 (11 field + Keeper), plus 1 Archer on the platform |
| Gameday roster | 22 |
| Periods | 4 x 600 s |
| First overtime | 300 s, whole period |
| Drive Clock | 30 s of live play per possession |
| Snap Clock | 25 s; radio cutoff with 10 s left |
| Tackles per possession | 3 (the third is a turnover) |
| Direct possession | 500 ms uncontested |
| Held ball | 1 s |
| Goal radius / depth | 3 m / 3 m |
| Keeper Zone radius | 20 m |
| Keeper Zone time limits | 5 s (attacker residence, defender unmarked, ball in own zone) |
| Zone marking distance | 5 m |
| Scrimmage line minimum from end line | 10 m |
| Line rule | at least 4 set offensive field players, including the snapper, within 1.5 m behind the ball line |
| Neutral zone depth | 5 m (40 m scrimmage: 20 m) |
| Receiver depth | 5 m (40 m scrimmage: 10 m) |
| Snap hold | until the snap has travelled 5 m |
| Missed snap / offside spot change | 5 m |
| Toss-in clearance / ready / deadline | 3 m / 1.5 s / 4 s after ready |
| Archer platform height / setback | 5 m / 5 m |
| Arrow speed | 125 m/s (provisional) |
| Arrows per possession | 5 |
| Freeze points per period | 5 in regulation, 3 per overtime period (carrier 2, off-ball 1) |
| Strike band | 20–80% of body height |
| Freeze / immunity after thaw / thaw buffer | 5 s / 10 s / 1 s |
| Carry release radius | 3 m (from the release point or last offensive touch) |
| Ball | diameter 0.215 m (0.213–0.217), mass 0.40 kg (0.39–0.41); drag k 0.0005 /m, bounce kept 0.44, restitution 0.6, roll deceleration 3 m/s² |
| Throw bands | under 10 m: 2; 10–20 m: 3; 20 m and over: 4 |
| Carry / half goal / full-goal award / flagrant award / own goal | 7 / 1 / 3 / 3 / 2 |
| Exclusions | major or flagrant 120 s; fourth minor 60 s |
| Disqualification | second major; second flagrant (counted separately); fifth minor |
| Timeouts | 2 per half, 45 s; 1 in overtime; 0 in sudden death |
| Reviews | 1 per half; 2 in overtime combined; tolerance 5 cm |
| Breaks | 2 / 10 / 2 min between periods; 3 min before overtime; 1 min before sudden death |

## 14. Open questions
None. The six questions of 16 Dec 2026 were answered the same day:
1. Teammate tip-ins are legal and valued from the last offensive touch, like a pass (section 5).
2. The 4-point band stays as it is (section 5).
3. Line rule N = 4, including the snapper (section 6.3).
4. 3 freeze points per overtime period (section 9.4).
5. The ball is the present engine default until the throw lab reports (section 3.3).
6. The gameday roster stays 22 (section 2.1).

## 15. Change log from Draft 1.0
| Area | Draft 1.0 | Now | Source |
|---|---|---|---|
| Players per side | 10 field + Keeper + Archer | 11 field + Keeper + Archer | Owner, 25 Nov 2026 |
| Specialist cover and forfeit | Reserve by role; forfeit below 12 available | Field player only after starter and backup are both ineligible; no specialist forfeit | Owner A-4, 16 Nov 2026 |
| Match and period opening | First Hunt | Coin flip; 40 m scrimmage; Hunt and centre circle retired | Owner, 17 Nov 2026 |
| Dribble | One per possession; second is a minor | No dribble | Owner, 16 Dec 2026 |
| Tackles per possession | Second tackle is a turnover | Third tackle is a turnover | Owner, 27 Nov 2026 |
| Play clock with three tackles | — | Unchanged at 30 s; expiry after two tackles is a turnover | Owner, 28 Nov 2026 |
| Carry goal | 5; carried across the plane | 7; in hand (including a stretch) or released within 3 m | Owner, 20 Nov, 25 Nov, 16 Dec 2026 |
| Scoring status | Provisional, flat until the experiment | Banded scale canon for now, provisional | Owner, 16 Nov 2026 |
| Own goal and deflections | Own goal 2 | Deflection by a defender credited to the shooter; own goal needs the defending team to hold or deliberately release | Owner F2, 16 Nov 2026 |
| Boundaries for carriers | Body touch rule | Held ball over a side or end line is not out; carrier may cross the end line inside the mouth | Owner, 25–26 Nov 2026 |
| Scrimmage formation | Tackler opposite or 5 m behind; own side of the line | Ball on y = 50, line clamp 10 m, straight-back snap to a receiver, neutral zone, snap lane, snap hold, motion, eligibility | Owner, 18–19 Nov, 4–5 Dec 2026 |
| Turnover list | Included a zone violation (RST-1) and minors at count 1 | Count reaching 3; Keeper Zone violations listed in section 7 | Follows the three-tackle ruling; owner, 7–8 Nov 2026 |
| Toss timeout | 5 m out on the goal line | Own 40 m or the spot, whichever is closer to the attack goal | Owner, 17 Nov 2026 |
| Keeper Zone rules | Attacker 5 s; Keeper immunity | Attacker residence, defender unmarked, ball in own zone, zone return, clock resets | Owner, 7–8 Nov, 12 Nov, 17–18 Nov 2026 |
| Off-ball contact | Holding or hooking a non-carrier | Contact band below the neck and above the hip; non-carrier hold is a defence minor | Owner, 1 Nov, 16 Nov 2026 |
| Blocking and handoffs | — | Blocking and handoff rules | Owner, 20 Nov 2026 |
| Archer targets | Not frozen or immune; Archer's own half | Any opposing field player of the possessing team outside both zones; no range limit; legality at release; late and dead-ball arrows | Owner, 7 Nov, 17–19 Nov 2026 |
| Archer budget | 15 arrows and 5 freezes per possession | 5 arrows per possession; 5 freeze points per period (carrier 2) | Owner, 27–28 Nov 2026 |
| Freeze recovery | 3 m over 2 s | Withdrawn; 1 s thaw buffer; scrimmage unfreezes | Owner, 18 Nov 2026 |
| Strike detection | Strike panels | Panels plus the 20–80% strike band | Owner, 17 Nov 2026 |
| Contact with frozen players | Major foul | Not a foul (obstacle); thaw buffer major instead | Owner, 17 Nov 2026 |
| Ball | Engine standard | Fictional material; mass and size from the throw lab; shape affects handling only | Owner, 21 Nov, 16 Dec 2026 |
| Major foul spot inside the zone | At the goal line | Spot, held 10 m from the end line like every scrimmage | Follows the 18 Nov 2026 scrimmage ruling |
| Tip-ins and redirects | Not covered | Valued from the last offensive touch, as a pass; defensive touches never change the value | Owner, 16 Dec 2026 |
| Line rule | Not covered | At least 4 set on the line, including the snapper | Owner, 19 Nov, 16 Dec 2026 |
| Overtime freeze points | — | 3 per overtime period | Owner, 16 Dec 2026 |
| Ball specification | Engine standard, unstated | Present engine default stated until the throw lab reports | Owner, 16 Dec 2026 |
| Arrow speed | 250 m/s | 125 m/s, provisional, with the scale standard (top speed 50 mph at rating 1.0, gravity 3.44× Earth) | Owner, 17 Dec 2026 |
| Clocks and play calls | Play clock 30 s; snap within 10 s of the ball being set | Game Clock, Drive Clock (live play only) and Snap Clock (25 s); coach radio to every player until 10 s left; hurry-up; preloaded plays | Owner, 17 Dec 2026 |
