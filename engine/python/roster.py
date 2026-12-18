"""Explicit Native K10 adapter. Never copy an OVR, alias a missing ability or insert a neutral placeholder."""

from _cx import Rating

NAMES = {
    "BowAccuracy": "archery_accuracy",
    "LiveBallPursuit": "live_ball_pursuit",
    "InAirPursuit": "in_air_ball_pursuit",
}


def key(name):
    return NAMES.get(
        name,
        "".join(
            ("_" if i and c.isupper() else "") + c.lower() for i, c in enumerate(name)
        ),
    )


def import_k10(match, teams):
    expected = []
    for team, roster in teams.items():
        for person in roster.athletes:
            values = dict(person.values)
            origin = dict(person.sources)
            ratings = {}
            for name, code in Rating.__members__.items():
                field = key(name)
                if field not in values or field in person.defaults:
                    continue
                source = origin.get(field, "")
                if "fallback" in source or source == "neutral":
                    continue
                if "ovr" in source.lower():
                    raise ValueError(source)
                ratings[code] = values[field]
            for required in (
                Rating.Speed,
                Rating.Agility,
                Rating.Acceleration,
                Rating.ThrowPower,
                Rating.ThrowAccuracy,
                Rating.Catching,
                Rating.Vision,
            ):
                if required not in ratings:
                    raise ValueError((person.source_id, required))
            match.add(
                team + ":" + person.source_id,
                team,
                person.role,
                ratings,
                values["height_m"],
                values["reach_m"],
                values["standing_reach_m"],
                values["mass_kg"],
            )
            expected.append(ratings)
    match.index()
    return expected


def import_v05(match, book):
    return _workbook(match, book, False)


def import_v06(match, book):
    return _workbook(match, book, True)


def _workbook(match, book, archer):
    """Workbook already provides SI. Do not re-round or derive any skills."""
    import openpyxl

    wb = openpyxl.load_workbook(book, read_only=True, data_only=True)
    try:
        rows = wb["All 712 Players"].values
        fields = next(rows)
        aliases = {
            "Jump": "Jumping",
            "BowAccuracy": "Bow Accuracy" if archer else "Archery Accuracy",
            "InAirPursuit": "In Air Ball Pursuit",
            "StiffArm": "Stiff Arm",
        }
        cols = {
            name.replace(" ", ""): i
            for i, value in enumerate(fields)
            if value.endswith(" (rating)")
            for name in [value.split(" (")[0]]
        }
        names = {
            code: cols[aliases.get(name, name).replace(" ", "")]
            for name, code in Rating.__members__.items()
            if name != "Injury" and (archer or name not in ("Archery", "Suppression"))
        }
        for row in rows:

            def get(name):
                return row[fields.index(name)]

            values = {
                code: row[i] / 100 for code, i in names.items() if row[i] is not None
            }
            team = get("Franchise")
            uid = team + ":" + get("Player ID")
            match.add(
                uid,
                team,
                get("Position"),
                values,
                get("Height (m)"),
                get("Arm span (m)") / 2,
                get("Standing reach (m)"),
                get("Mass (kg)"),
            )
            yield uid, row, values
    finally:
        wb.close()
