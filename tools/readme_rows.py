"""Zeilen der README-Tabellen, gerechnet über dieselben Funktionen wie in der App (nbd_evaluation) und in der Rundung der App.

`tests/test_claims.py` prüft jede dieser Zeilen gegen die README; `python tools/readme_rows.py` druckt sie zum Einfügen.
Alles ist deterministisch (alle Netze werden aufgezählt; die Zufallsdynamik hat feste Seeds)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np  # noqa: E402

import nbd_algorithm as A  # noqa: E402
import nbd_constants as C  # noqa: E402
import nbd_evaluation as ev  # noqa: E402
import nbd_scenario as S  # noqa: E402

NS = (4, 5, 6)
EXAMPLES = ((0.5, 0.2), (0.5, 0.3), (0.5, 0.55), (0.5, 0.62), (0.5, 0.8), (0.7, 0.4), (0.9, 0.95))
DYN_CELLS = ((0.5, 0.3), (0.5, 0.45), (0.5, 0.55), (0.7, 0.4), (0.7, 0.7), (0.9, 0.5), (0.9, 0.95))


def c(v: float, d: int = 2) -> str:
    return f"{round(v, d) + 0.0:.{d}f}".replace(".", ",")


def p(v: float, d: int = 0) -> str:
    return c(v, d) + " %"


def grid_cells(n: int) -> list[dict]:
    return ev.landscape(n, C.README_DELTAS, C.LANDSCAPE_COSTS)


def landscape_rows() -> list[str]:
    rows = []
    for n in NS:
        s = ev.landscape_summary(grid_cells(n))
        ratio = "–" if s["ratios"] == 0 else f"{s['ratios']} / {c(s['ratio_median'])} / {c(s['ratio_max'])}"
        rows.append(f"| {n} | {s['cells']} | {s['cells'] - s['no_stable']} | {s['gap']} ({p(100 * s['gap'] / s['cells'])}) | {s['positive']} | {s['empty_best']} ({p(100 * s['empty_best'] / s['positive'])}) | {ratio} |")
    return rows


def formula_counts(n: int) -> dict:
    """Handformeln von Jackson und Wolinsky gegen das README-Raster: Zellen mit passendem Effizienten (mit Gleichstand auf der Schwelle), Stern stabil im Bereich, vollständiges Netz einziges stabiles."""
    eff_ok = ties = star_ok = star_total = complete_ok = complete_total = 0
    expected_sets = {"vollständig": {"vollständig"}, "Stern": {"Stern"}, "leer": {"leer"}, "vollständig oder Stern": {"vollständig", "Stern"}, "Stern oder leer": {"Stern", "leer"}}
    codes = S.shape_codes(n)
    for d in C.README_DELTAS:
        for cost in C.LANDSCAPE_COSTS:
            u = A.utilities_connections(n, d, cost)
            W = A.welfare(u)
            st = A.stable_mask(n, u)
            eff = {C.SHAPES[int(k)] for k in codes[np.flatnonzero(W >= W.max() - 1e-9)]}
            formula = A.efficient_shape_formula(n, d, cost)
            eff_ok += eff == expected_sets[formula]
            ties += formula in ("vollständig oder Stern", "Stern oder leer")
            shapes = {C.SHAPES[int(k)] for k in codes[np.flatnonzero(st)]}
            low, mid, _ = A.thresholds(n, d)
            if low - 1e-9 <= cost <= mid + 1e-9:
                star_total += 1
                star_ok += "Stern" in shapes
            if cost < low - 1e-9:
                complete_total += 1
                complete_ok += shapes == {"vollständig"}
    return {"cells": len(C.README_DELTAS) * len(C.LANDSCAPE_COSTS), "eff_ok": eff_ok, "ties": ties, "star_ok": star_ok, "star_total": star_total, "complete_ok": complete_ok, "complete_total": complete_total}


def formula_rows() -> list[str]:
    rows = []
    for n in NS:
        f = formula_counts(n)
        rows.append(f"| {n} | {f['eff_ok']} von {f['cells']} (Gleichstand auf der Schwelle: {f['ties']}) | {f['star_ok']} von {f['star_total']} | {f['complete_ok']} von {f['complete_total']} |")
    return rows


def example_rows() -> list[str]:
    rows = []
    codes = S.shape_codes(6)
    for d, cost in EXAMPLES:
        cell = ev.cell_stats(6, d, cost)
        eff = " oder ".join(C.SHAPES[k] for k in cell["eff_codes"])
        best = " oder ".join(C.SHAPES[k] for k in cell["best_codes"])
        rows.append(f"| {c(d, 1)} | {c(cost)} | {eff} | {c(cell['w_eff'])} | {best} | {c(cell['w_best'])} | {cell['n_stable']} |")
    return rows


def dynamics_rows() -> list[str]:
    rows = []
    for d, cost in DYN_CELLS:
        res = ev.dynamics(6, d, cost)
        top = next(iter(res["shapes"]))
        rows.append(f"| {c(d, 1)} | {c(cost)} | {p(res['efficient'], 1)} | {p(100 * res['rel_median'])} | {top} ({res['shapes'][top]} von {res['done']}) |")
    return rows


def cycle_count() -> tuple[int, int]:
    """Zellen des README-Rasters (4 δ x 79 c, je n = 4, 5, 6), in denen der Graph der verbessernden Wechsel einen Zyklus hat: (mit Zyklus, Zellen insgesamt)."""
    cycles = total = 0
    for n in NS:
        for d in C.README_DELTAS:
            for cost in C.LANDSCAPE_COSTS:
                total += 1
                cycles += A.has_cycle(A.improving_moves(n, A.utilities_connections(n, d, cost)))
    return cycles, total


def fragility_rows() -> list[str]:
    return [f"| {r['shape']} | " + " | ".join(p(v, 1) for v in r["values"]) + " |" for r in ev.fragility_table(6)]


def game_rows() -> list[str]:
    rows = []
    for n in (5, 6):
        for dg in (0.1, 0.15):
            res = ev.game_gap(n, dg)
            rows.append(f"| {n} | {c(dg)} | {res['cells']} | {res['gaps']} |")
    return rows


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for title, rows in (("LANDSCAPE", landscape_rows()), ("FORMULAS", formula_rows()), ("EXAMPLES", example_rows()), ("DYNAMICS", dynamics_rows()), ("FRAGILITY", fragility_rows()), ("GAME", game_rows())):
        print(f"--- {title}")
        print("\n".join(rows))
    print("--- CYCLES", cycle_count())
