"""One independently reviewable disposition per lead item. The register number is a source permalink within the frozen audit."""

from .results import D, write, table
import re, csv
from collections import Counter

# In the order of the numbered findings in each register.
decisions = {
    "BM": """
R port.capture centres on travel. RB-3.52 found 308/364 untouched long goals lacked a timely belief. Separate gaze.
R port.perform can release to the rear without turning. Require a torso-relative release envelope.
R launch_for supplies world velocity without adding thrower velocity. Account for frame and plant.
R match.catch_contacts uses a sphere. Torso orientation and limb readiness must constrain it.
N Travel facing precludes deliberate lateral or reverse travel. Add transitions.
R roster 44.704r speed vs 12.5r acceleration. Independent braking and turning per ruling 1. See MEASUREMENTS.
N Hurdle and specialist launch are insufficient for a shared aerial contest.
R plan_keeper_motor arms only Keeper. Universal launches and landings.
N Brace flag cannot encode exposed, tucked, loaded or extended transitions.
R No limb hit location in c3_region. Reconstruct segments and posture from anatomy.
R Unused standards have no game witness. Exclude their code, rebuild loaded gait. See DETAILS.
R contact_legal uses movement as facing. Use actual torso for rear approach.
R Patched match aligns on movement above .3 m/s instantly. Rate-limit body headings.
R Mapped jump = 1.3r m. Validate scaling in the same launch and landing lab as catches.
N port 701 uses held point or hand height. Offer anatomically attainable releases.
""",
    "RT": """
R Reject OVR substitution. Preserve authored explicit values, check the roster adapter in PARITY.
R The six constant aliases in the loading audit have no independent signal. Retire their slots.
R * c3_holds_kick consumes flat resistance. Strength, Balance and actual load govern release. CN-03 supersedes the early slot account.
R reaction_clock and observed windows in MEASUREMENTS. Retime independently with speed.
R port position noise is independent of range. Use view-dependent uncertainty.
R Registry maps late action and inference imperfectly. Reflex for late motor, Instinct for inference.
R Signed registry offsets in CONSUMERS move utility even at equal evidence. Keep only rating-scaled choice error.
R Kernel passing is Throw Accuracy. Separate error execution and pass judgment.
K Keep the Catching input for everyone, including Keepers, per native_catch_capacity. Rebuild the response curve under FN-03.
N Durability and injury have no endogenous consequences yet. Retain data, defer effects.
""",
    "FN": """
K Capture installed bodies through interpreter call events. The original line map is invalid.
R sense, latency and cadence remain human-time intervals. Windows measured in MEASUREMENTS.
R Absolute 2500 N grips and 0.8 traction conflict with mass-normalized pushes. See DETAILS.
R Eighth-power catch cutoff and steep capacity require scaled validation. Shared model.
R Material patch overrides defaults. Use section 13 as data until the throw lab.
R Sensor, hold and throw constants lack mechanism validation. No inherited limits.
R Keeper load and reach geometry are embedded only in specialist planning. Universal motor.
R Discard dead assumptions and replaced guards. Function and branch evidence in CONSUMERS.
R Embedded historical arrays have no active decision consumers. Omit them.
R Chest, eye, stance and reach fractions are proxies. Derive from segments.
K Keep matching quantities only under the authority of section 13. Differences in RULES_MAP.
R PC8 exposed scale mismatch. Revalue outcomes without hand bonuses.
""",
    "PM": """
R Gap differences are secants. MEASUREMENTS compares with velocity at capture.
R .72 height sight point is below eyes. Derive from head.
R Visibility probe sees a tall head but misses the tracked foot behind a shorter athlete.
R Hard age and count eviction in core_tracks understates uncertainty before expiry.
R Projection fractions cannot represent inference and anticipatory uncertainty.
N No learned ability distributions. Replace team_catching and team_spans lookup with estimates for each other player.
R Shared 200 ms delay in FINAL5. Retime with perception and body scale.
R Platform geometry allows a clear view under 3.2. Global exact observation does not follow.
K * Preserve delivered signal isolation. Null M2 coexists with pass, run and switch messages.
K Preserve own body, public rules and delivered evidence interface. Remove PM-06 leakage.
""",
    "BT": """
N Low launch solver lacks deliberate trajectory family. Add choices of release, speed, elevation and bounce point.
R Cap and true teammate hands in ladder. Estimate competing outcomes from beliefs.
R shot_speed and half-speed proxy restrict the arm. Place and drive attempts compete.
R Independent Touch and yaw draws do not account for moving body or release mechanics.
R Reflex deadline detached from delivered sight in catch readiness. Start from known cues.
R .62H sphere cannot model an oriented two-hand catch, swat or stretch. Shared airborne contest.
R One encounter test is useful but reach, choice and deflection have to change together.
R * Live bounce scores, finishing flight terminates. See cases.py. Own shot redirects differ from updated section 5.
R Fixed two-thirds bounce proxy leaves deliberate surface target out.
R Remove legacy second-dribble and replay exception under section 4.2.
K Preserve air-drag law and public material convention. CX proof uses a separate integrator under SPEC, no step parity claim.
""",
    "CN": """
R Declared upper/lower plus torso-only test loses the actual contact point.
R Keep N/kg convention of sustained push. Rebuild grip and traction together.
R Grip resist uses .70 flat slot in c3_holds_kick even with C3.
R Hazard draw during hold lacks applied ball force and carrier pose.
R Hit-stick firing and subsequent contact are distinct events. See CN-05 join.
R Keep reciprocal momentum law. Rebuild shock thresholds, support and impulse geometry.
R c3_rho uses fixed base and recovery without foot or COM dynamics.
R Preserve lawful control and descent order. Resolve via real load and hands.
R TackleWitness counts committed drives. Spot and majority proxies differ from first grounding witness.
R contact_legal separates legality, but requires torso heading and actual striking segment.
R Off-ball impulses use legal push scale but fixed ranges. No landing geometry.
R Moves in prism_motion lack pose prerequisites and independently rated transitions.
R Omit unreachable player_contacts tail. Rebuild only live collision responsibilities.
R Eliminate stale constants behind installed replacements. No parallel legacy engine.
""",
    "KA": """
R RB-3.52 no-belief goals and sighting error call for general gaze and tracking.
R * Position has one biased landmark, but prism_core also offers set and save. Rebuild valuation.
R Anticipation changes lateral and vertical estimates in one direction. Use predictive uncertainty.
R Specialist-only launch heuristics in plan_keeper_motor cannot define physical ability.
R Preserve Catching, distinguish actual secure and parry interactions with hands.
K Keep verified Keeper scoring and targeting restrictions. Check scope of protection separately in RULES_MAP.
K Preserve explicit K10 records for comparison. Owner must verify outlier before calibration.
R * Final rulebook port adds Bow Accuracy yaw as well as timing. Re-evaluate actual miss process.
R Fixed origin and aiming fraction ignore drawn pose and vertical choice.
K Preserve verified budget debits and resets. Decision pricing and draw kinematics require separate validation.
K Preserve release legality, late inert and dead-ball refund paths. Include passive possession.
K * Freeze and immunity match section 9.3. No thaw retreat. Loose recovery is a different guard.
R Identical registry inputs for Archery children are an initialization convention, not three independent measured effects.
R Clear platform is canon. Visual uncertainty still applies to an Archer.
""",
    "RR": """
K Use the supplied consolidated 1.1 as sole authority. Section 13 checked against engine data.
R Merge patch layers into one adjudicator per event, no runtime override chain.
K Constructed impact at 12345. SPEC verifies durations and Python agrees.
R Dead config durations and competing quotas removed. See RULES_MAP.
R Dribble still reachable in rule API. Eliminate it.
K Release within three metres and valid carried crossing use carry value.
N Line count and last attacking touch rule are absent. Keep configurable pending source reconciliation.
R Declared head intent is insufficient to detect accidental head contact.
K Preserve verified clocks, scoring and discipline subrules as listed in RULES_MAP.
R Reconcile remaining composites individually. Do not import a whole restart or possession implementation as an oracle.
""",
    "AT": """
R Default F1 has no calls. A public coach must be available even when choosing freelance.
N No implemented Offence or Defence quality degradation. Keep flat plumbing.
R bucket omits score, personnel, time and resources accessible through PublicState.
R Prior v6 belongs to an older policy. Regenerate in CX after sport calibration.
R Preserve in-game-only posterior principle. Expand evidence beyond bucket counts.
R Present snap-only legal_calls policy excludes tosses. Keep scope configurable.
R First-legal fallback biases order. Separate legality, decision and public reason.
R Timeout triggers are policy, challenges have no active decision maker. NEW review strategy.
R Fixed reserve thresholds and planned minutes need coach choices over public personnel.
R Formation landmarks can describe a call. Revalidate timing and feasible roles in CX.
R Retire version forks and training dependencies. Keep source call identities for comparison.
K Public-state isolation and deterministic stream assignment. No coach access to views or ratings of players.
""",
}


def main():
    out = [
        "# Classification register",
        "",
        "## Evidence and scope",
        "",
        "The IDs address the frozen nine audits alongside this file. Each row states my evidence or the applicable rule. MEASUREMENTS, CONSUMERS, DETAILS, RULES_MAP and PROFILE give the independent checks. A star marks a correction or qualification to the underlying finding. Where the lead gave a record without a class, the disposition is mine. An unstarred row concurs with the proposed direction where supplied.",
        "",
        "## Proposed transfer contract",
        "",
        "KEEP is a parity obligation for the specified operation only. REBUILD uses the ideal specification, including retirement of stale or prohibited behavior. NEW needs an independent scenario. Unreached bodies do not transfer. Size counts findings, not lines to translate. The autonomy register is a separate overlapping audit.",
        "",
    ]
    decisions_by_group = {}
    for file in sorted(D.glob("*_AUDIT.md")):
        heads = re.findall(r"^##+ ([A-Z]{2}-\d\d[b]?) (.*)", file.read_text(), re.M)
        subsystem = heads[0][0][:2]
        rows = []
        for (k, head), line in zip(
            heads, decisions[subsystem].strip().splitlines(), strict=True
        ):
            kind = {"R": "REBUILD", "N": "NEW", "K": "KEEP"}[line[0]]
            rows.append([k, head.split(" (")[0], kind, line[2:]])
        decisions_by_group[subsystem] = rows
    rows = []
    for r in csv.DictReader(
        (D.parent / "atlas/designer_audit_v1/Reviewed-findings.csv").open(
            encoding="utf-8-sig"
        )
    ):
        num = r["ID"]
        why = r["Behavior"] + " " + r["Resolution"]
        if num == "54":
            why = "Section 4.2 supersedes the recommendation. No dribble state, rule or menu."
        if num == "53":
            why = (
                "Lead false positive. Preserve the validated mechanism only, no added exclusion. "
                + r["Behavior"]
            )
        rows.append([num, r["Finding"], "KEEP" if num == "53" else "REBUILD", why])
    decisions_by_group["Autonomy"] = rows
    stats = []
    for key, rows in decisions_by_group.items():
        counts = Counter(x[2] for x in rows)
        stats.append([key, len(rows), counts["KEEP"], counts["REBUILD"], counts["NEW"]])
    out += table(["Area", "Items", "KEEP", "REBUILD", "NEW"], stats)
    out += [
        "Additional subsystem boundaries follow. Geometry zone membership and front aperture, MT streams, canonical reference hashing and the 0.75 × (1 − r) error width have KEEP contracts. Aerial competition across catches, blocks, jump balls and swats, career-neutral tendency tables and per-observer ability learning are NEW. Rebuild fatigue and recovery coupling, release, exchange, readiness, balance, decision menus, legality scheduling, coach action values and match orchestration. The Python patcher, version dispatch, historical soak policy flags and shadowed controllers are research infrastructure with no native counterpart. Stats, box and replay export need NEW adapters. Preserve public event meanings where they agree with canon.",
        "",
        "Coach decision splits are REBUILD for play calling, timeouts, rotations, substitutions and in-game scouting. NEW for challenge choice, Archer plans beyond default, opening plan, half-time adjustments and degraded quality. Offence and Defence do not set preferences.",
        "",
    ]
    for k, rows in decisions_by_group.items():
        out += ["## " + k, ""] + table(
            ["ID", "Mechanism", "Class", "Finding and disposition"], rows
        )
    write("CLASSIFY", out)


if __name__ == "__main__":
    main()
