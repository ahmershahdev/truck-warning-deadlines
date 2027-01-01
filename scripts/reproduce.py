"""Check the released aggregate tables and print a Markdown comparison."""

import csv
import math
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
BUDGETS = (0, 1, 3, 6, 12, 24, 48)
POLICIES = ("hold4", "hold1", "paired")
LEADS = (6, 12)
STRICT = [f"{p}_{b}" for b in BUDGETS for p in POLICIES]
SETTINGS = {
    "base", "base_lag1", "base_lag3", "ignore_repair", "hold4_lag1", "hold4_lag3",
    *STRICT, *(f"{s}_revision" for s in STRICT), *(f"{p}_expiry" for p in POLICIES),
}
SCENARIO = """
    setting mean worst below10 zeros affected new_zero resolved_zero rescued new
    worse better mean_loss worst_loss veto missed_early missed_late mean_change_pp
    mean_sign prevalence_change_pp retained neither retained_zero neither_zero tied
    any_loss loss_despite_gain worst_gain worst_tie minimum_change_pp material_up
    material_down overdue_early overdue_late overdue overdue_pct intact_losses
    timely_false_positive timely_false_negative
"""
GAP = "budget gap_exceeds forced_cells forced_vehicles"
WARNING = "setting lead eligible base timely gained lost timely_pct"
Row = dict[str, int | float]


def check(ok: bool, where: str, reason: str) -> None:
    if not ok:
        raise ValueError(f"{where}: {reason}")


def close(actual: float, expected: float) -> bool:
    return math.isclose(actual, expected, abs_tol=1e-10, rel_tol=0)


def read_table(path: Path, schema: str, keys: tuple[str, ...]) -> dict[tuple, Row]:
    result = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        check(reader.fieldnames == schema.split(), path.name, "unexpected columns")
        for raw in reader:
            where = f"{path.name} line {reader.line_num}"
            check(None not in raw and None not in raw.values(), where, "wrong row width")
            key = tuple(raw[k] for k in keys)
            check(key not in result, where, "duplicate row")
            row = {}
            for name, value in raw.items():
                if name in keys:
                    continue
                try:
                    if name in ("mean", "worst") or name.endswith(("_pp", "_pct")):
                        number = float(value)
                        low = -100 if name.endswith("_pp") else 0
                        if not low <= number <= 100:
                            raise ValueError
                    else:
                        number = int(value)
                        if number < 0 and not (name == "mean_sign" and number == -1):
                            raise ValueError
                except ValueError:
                    raise ValueError(f"{where}: invalid {name}") from None
                row[name] = number
            result[key] = row
    return result


def load(data: Path):
    scenarios = read_table(data / "scenarios.csv", SCENARIO, ("setting",))
    gaps = read_table(data / "gaps.csv", GAP, ("budget",))
    warnings = read_table(data / "warnings.csv", WARNING, ("setting", "lead"))
    check(set(scenarios) == {(s,) for s in SETTINGS}, "scenarios.csv", "unexpected settings")
    check(set(gaps) == {(str(b),) for b in BUDGETS}, "gaps.csv", "unexpected budgets")
    expected = {(s, str(lead)) for s in STRICT for lead in LEADS}
    check(set(warnings) == expected, "warnings.csv", "unexpected settings or leads")
    return (
        {s: row for (s,), row in scenarios.items()},
        {int(b): row for (b,), row in gaps.items()},
        {(s, int(lead)): row for (s, lead), row in warnings.items()},
    )


def check_scenario(s: str, r: Row, ref: Row, vehicles: int, cells: int, decisions: int):
    for current, retained, added, removed, neither, total in (
        ("affected", "retained", "new", "rescued", "neither", vehicles),
        ("zeros", "retained_zero", "new_zero", "resolved_zero", "neither_zero", cells),
    ):
        check(r[retained] + r[added] == r[current], s, f"{current} transitions")
        check(r[retained] + r[removed] == ref[current], s, f"baseline {current}")
        check(r[current] + r[removed] + r[neither] == total, s, f"{current} partition")

    delta = r["mean"] - ref["mean"]
    check(close(r["mean_change_pp"], delta), s, "mean recall change")
    check(r["mean_sign"] == (delta > 0) - (delta < 0), s, "mean sign")
    prevalence = 100 * (r["affected"] - ref["affected"]) / vehicles
    check(close(r["prevalence_change_pp"], prevalence), s, "prevalence change")
    check(r["affected"] <= r["zeros"] <= r["below10"] <= cells, s, "failure counts")
    check(r["worst"] <= r["mean"] and (r["worst"] == 0) == (r["zeros"] > 0), s, "minimum")
    check(r["better"] + r["worse"] + r["tied"] == cells, s, "cell changes")
    check(r["worst_gain"] + r["worst_loss"] + r["worst_tie"] == vehicles, s, "minimum changes")
    check(r["material_up"] <= r["worst_gain"] and r["material_down"] <= r["worst_loss"],
          s, "material changes")
    check(r["mean_loss"] + r["loss_despite_gain"] <= r["any_loss"] <= min(vehicles, r["worse"]),
          s, "vehicles with a cell loss")
    reasons = [r[k] for k in ("affected", "mean_loss", "worst_loss", "intact_losses")]
    check(max(reasons) <= r["veto"] <= min(vehicles, sum(reasons)), s, "veto bounds")

    check(r["missed_early"] == r["timely_false_positive"] + r["overdue_early"], s, "early misses")
    check(r["missed_late"] == r["timely_false_negative"] + r["overdue_late"], s, "late misses")
    check(r["missed_early"] + r["missed_late"] <= decisions, s, "total misses")
    check(r["overdue"] == r["overdue_early"] + r["overdue_late"], s, "overdue total")
    check(close(r["overdue_pct"], 100 * r["overdue"] / decisions), s, "overdue percentage")
    if s.endswith("_revision") or s == "ignore_repair":
        check(r["overdue"] == 0, s, "scored overdue decisions")


def validate(scenarios, gaps, warnings):
    base = scenarios["base"]
    vehicles = base["affected"] + base["neither"]
    cells = base["tied"]
    check(vehicles > 0 and cells == 360 * vehicles, "base", "expected 360 cells per vehicle")

    # The scheduled total is absent. Check for one common denominator across rows.
    primary = scenarios["hold4_6"]
    check(primary["overdue_pct"] > 0 and primary["overdue"] > 0, "hold4_6", "missing overdue data")
    decisions = round(100 * primary["overdue"] / primary["overdue_pct"])
    check(decisions >= cells and decisions % 360 == 0, "hold4_6", "scheduled total")
    for s, row in scenarios.items():
        ref = "base_" + s.split("_")[1] if "_lag" in s else "base"
        check_scenario(s, row, scenarios[ref], vehicles, cells, decisions)

    previous = gaps[0]
    check(previous["gap_exceeds"] == vehicles and previous["forced_cells"] == base["zeros"]
          and previous["forced_vehicles"] == base["affected"], "budget 0", "baseline gaps")
    for b in BUDGETS:
        gap = gaps[b]
        check(all(gap[k] <= previous[k] for k in gap), f"budget {b}", "increasing gap count")
        check(gap["forced_vehicles"] <= min(gap["forced_cells"], gap["gap_exceeds"]),
              f"budget {b}", "forced vehicles")
        previous = gap
        for p in POLICIES:
            s = f"{p}_{b}"
            r = scenarios[s]
            check(r["retained_zero"] >= gap["forced_cells"] and r["retained"] >= gap["forced_vehicles"],
                  s, "forced failures exceed retained failures")
            if b == 0:
                check(r == base and scenarios[s + "_revision"] == base, s, "zero-budget baseline")
            for lead in LEADS:
                w = warnings[s, lead]
                where = f"{s} lead {lead}"
                check(w["eligible"] == cells and w["base"] == warnings["hold4_0", lead]["base"],
                      where, "warning baseline or eligibility")
                check(w["lost"] <= w["base"] <= cells - w["gained"], where, "warning bounds")
                check(w["timely"] == w["base"] + w["gained"] - w["lost"], where, "warning changes")
                check(close(w["timely_pct"], 100 * w["timely"] / cells), where, "warning percentage")
                if b == 0:
                    check(w["gained"] == w["lost"] == 0, where, "zero-budget warnings")
            check(warnings[s, 12]["timely"] <= warnings[s, 6]["timely"], s, "lead ordering")


def report(scenarios, gaps, warnings):
    base, primary = scenarios["base"], scenarios["hold4_6"]
    print("## Six-step budget, four-reading buffer\n")
    print("| Measure | Immediate | Buffer | Change |")
    print("|---|---:|---:|---:|")
    for label, key in (("Affected vehicles", "affected"), ("Zero-hit cells", "zeros"),
                       ("Overdue decisions", "overdue")):
        a, b = base[key], primary[key]
        print(f"| {label} | {a} | {b} | {b - a:+} |")
    a, b = base["mean"], primary["mean"]
    print(f"| Mean balanced recall | {a:.2f}% | {b:.2f}% | {b - a:+.2f} pp |")
    print("\n## Timely warnings by required lead\n")
    print("| Lead | Immediate | Gained | Lost | Buffer | Net |")
    print("|---:|---:|---:|---:|---:|---:|")
    for lead in LEADS:
        w = warnings["hold4_6", lead]
        net = w["gained"] - w["lost"]
        print(f"| {lead} | {w['base']} | {w['gained']} | {w['lost']} | {w['base'] + net} | {net:+} |")
    print("\n## Strict policies by budget\n")
    print("| Setting | Forced cells | Zero-hit cells | Affected vehicles | Recall | Vetoes |")
    print("|---|---:|---:|---:|---:|---:|")
    for b in BUDGETS:
        for p in POLICIES:
            s = f"{p}_{b}"
            r = scenarios[s]
            print(f"| {s} | {gaps[b]['forced_cells']} | {r['zeros']} | {r['affected']} "
                  f"| {r['mean']:.2f}% | {r['veto']} |")


if __name__ == "__main__":
    try:
        tables = load(DATA)
        validate(*tables)
        report(*tables)
    except (OSError, csv.Error, ValueError, OverflowError) as error:
        sys.exit(f"Aggregate check failed: {error}")
