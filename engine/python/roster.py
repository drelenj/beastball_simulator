"""Read the measured SI roster without alias ratings or imputed skills."""

from pathlib import Path
from openpyxl import load_workbook
from _cx import Rating

BOOK = Path(__file__).resolve().parents[2] / "audit/rosters/human-men-0.1.xlsx"


def players(path=BOOK):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = iter(book["Players"].values)
        header = next(rows)
        names = {name.lower(): code for name, code in Rating.__members__.items()}
        names.update(jumping=Rating.Jump, inairballpursuit=Rating.InAirPursuit)
        keys = [
            names[k.removesuffix(" (rating)").replace(" ", "").lower()]
            for k in header[9:]
        ]
        if len(set(keys)) != len(keys):
            raise ValueError("duplicate skill column")
        seen = set()
        for row in rows:
            team, number, _, position, _, height, mass, span, standing = row[:9]
            uid = f"{team}:{number}"
            if uid in seen or team is None or number is None:
                raise ValueError("missing or repeated player identity")
            seen.add(uid)
            ratings = {k: v / 100 for k, v in zip(keys, row[9:]) if v is not None}
            if any(not 0 <= r <= 1 for r in ratings.values()):
                raise ValueError(uid)
            yield uid, team, (
                "Keeper" if position == "KPR" else "field"
            ), ratings, height, span / 2, standing, mass
    finally:
        book.close()


def import_men(match, path=BOOK, teams=None):
    for player in players(path):
        if teams is None or player[1] in teams:
            match.add(*player)
            yield player
