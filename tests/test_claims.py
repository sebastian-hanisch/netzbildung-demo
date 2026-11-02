"""Jede Zahl der README steht hier und wird über dieselben Funktionen wie in der App nachgerechnet (DEMO-PLAYBOOK §4, §11a).

Die Tabellen der README werden Zeile für Zeile gegen `tools/readme_rows.py` geprüft (dieselbe Rundung wie die App); die einzelnen Sätze der README
haben je einen Test unter der Bedingung, die in der README daneben steht."""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import nbd_algorithm as A  # noqa: E402
import nbd_constants as C  # noqa: E402
import nbd_evaluation as ev  # noqa: E402
import nbd_scenario as S  # noqa: E402
import readme_rows as R  # noqa: E402

README = (ROOT / "README.md").read_text(encoding="utf-8")


def test_the_tables_in_the_readme_are_the_computed_rows():
    for name, rows in (("Tabelle 1", R.landscape_rows()), ("Tabelle 2", R.formula_rows()), ("Tabelle 3", R.example_rows()), ("Tabelle 4", R.dynamics_rows()),
                       ("Tabelle 5", R.fragility_rows()), ("Tabelle 6", R.game_rows())):
        for row in rows:
            assert row in README, (name, row)


def test_gap_claims_of_the_readme():
    summaries = {n: ev.landscape_summary(R.grid_cells(n)) for n in R.NS}
    assert [round(100 * summaries[n]["gap"] / summaries[n]["cells"]) for n in R.NS] == [23, 30, 35]
    assert all(summaries[n]["no_stable"] == 0 for n in R.NS)
    assert (summaries[4]["gap"], summaries[4]["empty_best"], summaries[4]["ratios"]) == (74, 74, 0)
    assert (summaries[6]["empty_best"], summaries[6]["positive"]) == (96, 230)
    for part in ("23 / 30 / 35 % für n = 4 / 5 / 6", "96 von 230", "In jeder Zelle gibt es mindestens ein paarweise stabiles Netz", "Bei n = 4 ist das beste stabile Netz in jeder Lückenzelle das leere"):
        assert part in README, part


def test_formula_claims_of_the_readme():
    for n in R.NS:
        f = R.formula_counts(n)
        assert f["eff_ok"] == f["cells"] == 316 and (f["star_ok"], f["star_total"], f["complete_ok"], f["complete_total"]) == (84, 84, 36, 36)
    assert [R.formula_counts(n)["ties"] for n in R.NS] == [0, 0, 2]
    ties = [(d, c) for d in C.README_DELTAS for c in C.LANDSCAPE_COSTS if A.efficient_shape_formula(6, d, c) in ("vollständig oder Stern", "Stern oder leer")]
    assert ties == [(0.3, 0.48), (0.5, 1.0)]
    for part in ("δ = 0,3, c = 0,48 und δ = 0,5, c = 1,0", "genau dann, wenn $c \\ge \\delta$", "$c \\le \\delta - \\delta^2$"):
        assert part in README, part


def test_no_cycles_in_the_improving_paths_of_the_readme_grid():
    assert R.cycle_count() == (0, 948)
    assert "0 von 948 Zellen" in README


def test_dynamics_claims_of_the_readme():
    efficient, rel_low = [], []
    for d, c in R.DYN_CELLS:
        res = ev.dynamics(6, d, c)
        if c >= d:
            assert res["shapes"] == {"leer": 400} and res["efficient"] == 0.0
        else:
            efficient.append(res["efficient"])
            rel_low.append(res["rel_median"])
        assert res["done"] == 400 and not res["cycle"]
    assert max(efficient) <= 1.0 and 0.835 <= min(rel_low) and max(rel_low) < 0.965         # gerundet 84 bis 96 %
    assert [round(100 * r) for r in rel_low] == [96, 84, 92, 95]
    for part in ("höchstens 1 % der Läufe", "im Median 84 bis 96 % des Optimums", "Bei c ≥ δ endet **jeder** Lauf im leeren Netz"):
        assert part in README, part


def test_fragility_claims_of_the_readme():
    rows = {r["shape"]: r["values"] for r in ev.fragility_table(6)}
    assert rows["Kreis"][-1] == 100.0 and rows["Stern"][-1] < rows["Pfad"][-1] < rows["Kreis"][-1]
    cell = ev.cell_stats(6, 0.5, 0.55)
    assert [C.SHAPES[k] for k in cell["eff_codes"]] == ["Stern"] and [C.SHAPES[k] for k in cell["best_codes"]] == ["Kreis"]
    names = [r["shape"] for r in ev.fragility_table(6)]
    shocks = {r["shape"]: r["values"] for r in ev.fragility_table(6)}
    assert shocks["Kreis"][-1] == shocks["vollständig"][-1] == 100.0 and shocks["Pfad"][0] < shocks["Stern"][0]
    assert all(shocks["Stern"][i] < min(shocks[s][i] for s in names if s != "Stern") for i in (1, 2, 3))
    assert "(der Kreis) ist bei s ≥ 0,6 deutlich anfälliger als das effiziente (der Stern, dort das robusteste)" in README


def test_game_claims_of_the_readme():
    assert sum(ev.game_gap(n, dg)["gaps"] for n in (5, 6) for dg in (0.1, 0.15)) == 0
    assert "in keiner der 476 Zellen" in README and 4 * len(C.GAME_COSTS) == 476


def test_hand_values_named_in_the_readme():
    n, d = 6, 0.5
    u = A.utilities_connections(n, d, 0.55)
    W = A.welfare(u)
    assert W[S.representative(n, "Stern")] == pytest.approx(4.5) and W[S.representative(n, "Kreis")] == pytest.approx(3.15)
    counts = np.bincount(S.shape_codes(6), minlength=7)[:5].tolist()
    assert counts == [1, 1, 6, 60, 360] and [len(S.classes(k)[1]) for k in (2, 3, 4, 5, 6)] == [2, 4, 11, 34, 156]
    for part in ("(1, 1, 6, 60, 360 beschriftete Netze", "(2, 4, 11, 34, 156)"):
        assert part in README, part


def test_the_planned_figure_of_the_first_pre_measurement_is_named_correctly():
    assert "33 %" in README and "116 Zellen" in README
