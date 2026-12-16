"""Reproduce the numerical ledger against the installed source and matched patched bodies."""

from .results import source, D, table, write
import ast, re

SCOPES = {
    "Keeper": {
        "native/cognition.py": "810-826",
        "native/cognition_rb3.py": "1021-1041",
        "native/prism_core.py": "644-697",
        "native/prism_registry.py": "forecast_factor",
        "native/prism_motion.py": "reflex_gain",
        "native/reaction_clock.py": "set_speed keeper_set_speed",
        "native/port.py": "keeper_motor",
        "b1/emergence_intents.py": "_goal_crossing plan_keeper_motor",
        "core_src/match.py": "c4c_reach c4c_launch c4c_keeper_hand",
    },
    "Trajectory, aim and technique": {
        "native/cognition.py": "374-451 828-858",
        "native/cognition_v3.py": "1-170",
        "native/cognition_rb3.py": "shot_speed shot_plan finish_options 1048-1105",
        "native/contact_layer.py": "archer_response",
        "native/attack_options.py": "1-9999",
        "native/prism_core.py": "177-231",
        "native/prism_registry.py": "pass_delivery",
        "native/play_options.py": "jet_exchange_option quick_pass_option",
        "native/ladder.py": "pass_target catch_capacity",
        "native/throw_search.py": "1-200",
        "native/throw_speed.py": "1-40",
        "native/rulebook/ball_material.py": "launch_for",
        "native/port.py": "567-606 698-759",
        "native/rulebook/port.py": "archer_motor",
    },
    "Contact": {
        "native/contact_layer.py": "1-999",
        "native/rulebook/handoff_block.py": "1-1000",
        "native/rulebook/carrier_moves.py": "1-300",
        "native/prism_motion.py": "1-600",
        "core_src/match.py": "c3_contact_kick c3_holds_kick c3_rho c3_rate c3_settle c3_descend c3_desired",
        "native/rules.py": "contact_legal tackle",
    },
}


def main():
    out = [
        "# Numerical cross-check",
        "",
        "Companion to DETAILS. Exact source lines with constants, comparisons and parameter selections in the decision and resolution paths. Read identifiers in their enclosing source. Legacy alternatives appear alongside active branches, so check ACTIVE_PATH and configuration before interpreting them. Kernel paths refer exclusively to patched_core_FINAL5.",
        "",
    ]
    for group, files in SCOPES.items():
        out += ["## " + group, ""]
        rows = []
        for filename, subjects in files.items():
            text = source(filename).read_text()
            selected = set()
            for node in ast.walk(ast.parse(text)):
                if isinstance(node, ast.FunctionDef) and node.name in subjects.split():
                    selected.update(range(node.lineno, node.end_lineno + 1))
            for lo, hi in re.findall(r"(\d+)-(\d+)", subjects):
                selected.update(range(int(lo), int(hi) + 1))
            for i, line in enumerate(text.splitlines(), 1):
                code = line.strip().split("#")[0].strip()
                if not code or len(code) > 500:
                    continue
                if i in selected or re.match(r"^[A-Z][A-Z0-9_ ,]+\s*=", line):
                    if re.search(
                        r"(?<![\w])\d|[<>]|\b[A-Z_]{3,}|assume\[|height|speed|\.aim|launch_for|velocity|angle|technique",
                        code,
                    ):
                        rows.append([filename, i, "`" + code + "`"])
        out += table(["File", "Line", "Expression"], rows)
    write("NUMBERS", out)


if __name__ == "__main__":
    main()
