"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Zahl im Text und jede Schwelle der Art steht hier."""

import nbd_evaluation as ev


def test_network_verdict_three_branches():
    kind, text = ev.verdict_network(True, 4.5, 4.5, [])
    assert kind == "success" and "paarweise stabil und effizient" in text and "4,50" in text
    kind, text = ev.verdict_network(True, 3.15, 4.5, [])
    assert kind == "info" and "stabil, aber nicht effizient" in text and "3,15 statt 4,50" in text
    kind, text = ev.verdict_network(False, 4.5, 4.5, [("kappt", 0, 1), ("verbindet", 2, 3)])
    assert kind == "warning" and "nicht paarweise stabil" in text and "Betrieb 1 oder Betrieb 2 kappt" in text and "2 solche Stellen" in text
    kind, text = ev.verdict_network(False, 1.0, 2.0, [("verbindet", 1, 4)])
    assert "Betrieb 2 und Betrieb 5 würden sich verbinden" in text and "1 solche Stellen" in text


def test_network_verdict_treats_the_efficient_welfare_up_to_rounding_noise():
    assert ev.verdict_network(True, 4.5 - 1e-12, 4.5, [])[0] == "success"
    assert ev.verdict_network(True, 4.4, 4.5, [])[0] == "info"


def test_gap_verdict_four_branches():
    assert ev.verdict_gap(4.5, None, ("Stern",), (), 0.5, 0.55)[0] == "warning"
    kind, text = ev.verdict_gap(4.5, 4.5, ("Stern",), ("Stern",), 0.5, 0.3)
    assert kind == "success" and "Stern, Wohlfahrt 4,50" in text and "entsteht von selbst" in text
    kind, text = ev.verdict_gap(4.5, 0.0, ("Stern",), ("leer",), 0.5, 0.8)
    assert kind == "warning" and "**leere**" in text and "c = 0,80" in text and "Wohlfahrt 0,00" in text
    kind, text = ev.verdict_gap(4.5, 3.15, ("Stern",), ("Kreis",), 0.5, 0.55)
    assert kind == "info" and "Preis der Stabilität** ist 1,43" in text and "(Kreis) erreicht 3,15" in text
    assert "Stern oder leer, Wohlfahrt" in ev.verdict_gap(4.5, 4.5, ("Stern", "leer"), ("Stern",), 0.5, 1.0)[1]


def test_landscape_verdict_names_every_number():
    summary = {"cells": 553, "gap": 199, "positive": 409, "empty_best": 172, "no_stable": 0, "ratios": 27, "ratio_median": 1.45, "ratio_max": 2.31}
    kind, text = ev.verdict_landscape(summary, 6)
    assert kind == "info" and "n = 6" in text and "**36 %**" in text and "553 Zellen" in text and "42 %" in text and "172 von 409" in text


def test_landscape_summary_counts_the_categories():
    cells = [{"w_eff": 5.0, "w_best": 5.0}, {"w_eff": 4.5, "w_best": 3.0}, {"w_eff": 4.0, "w_best": 0.0}, {"w_eff": 0.0, "w_best": 0.0}, {"w_eff": 2.0, "w_best": None}]
    s = ev.landscape_summary(cells)
    assert (s["cells"], s["gap"], s["positive"], s["empty_best"], s["no_stable"], s["ratios"]) == (5, 2, 4, 1, 1, 1)
    assert s["ratio_median"] == 1.5 and s["ratio_max"] == 1.5
    empty = ev.landscape_summary([{"w_eff": 0.0, "w_best": 0.0}])
    assert empty["ratio_median"] is None and empty["gap"] == 0


def test_dynamics_verdict():
    res = {"done": 400, "efficient": 0.75, "rel_median": 0.924, "shapes": {"sonstige zusammenhängend": 372, "Kreis": 25}, "cycle": False}
    kind, text = ev.verdict_dynamics(res, 4.5)
    assert kind == "info" and "400 Läufen" in text and "**0,8 %**" in text
    assert "sonstige zusammenhängend" in text and "92 %" in text and "Zyklus" not in text
    assert "einen Zyklus" in ev.verdict_dynamics({**res, "cycle": True}, 4.5)[1]
    assert "Alle 400 Läufe enden dort" in ev.verdict_dynamics(res, 0.0)[1]


def test_game_verdict_both_branches():
    kind, text = ev.verdict_game({"cells": 119, "gaps": 0}, 6)
    assert kind == "info" and "n = 6" in text and "allen 119 Zellen" in text and "δ = 0,15" in text
    kind, text = ev.verdict_game({"cells": 119, "gaps": 7}, 5)
    assert kind == "warning" and "7 von 119" in text and "n = 5" in text


def test_fragility_verdict_names_robust_fragile_and_both_networks():
    rows = [{"shape": "Stern", "values": [13.9, 13.9, 13.9, 13.9]}, {"shape": "Pfad", "values": [11.1, 16.7, 50.0, 50.0]},
            {"shape": "Kreis", "values": [16.7, 83.3, 100.0, 100.0]}, {"shape": "vollständig", "values": [16.7, 16.7, 100.0, 100.0]}]
    kind, text = ev.verdict_fragility(rows, ("Kreis",), ("Stern",))
    assert kind == "info" and "im Stern 13,9 %" in text and "im Kreis 100,0 %" in text
    assert "das effiziente Netz (Stern) 13,9 %" in text and "das beste stabile Netz (Kreis) 100,0 %" in text
    assert "das effiziente" not in ev.verdict_fragility(rows, (), ("sonstige",))[1]
