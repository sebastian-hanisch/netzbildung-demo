"""Kennzahlen, Verdikt-Logik und Sweeps (Komposition der Regeln aus `nbd_algorithm.py`; Verdikte sind reine Funktionen)."""

from collections import Counter
from dataclasses import dataclass

import numpy as np

import nbd_algorithm as A
import nbd_constants as C
import nbd_payments as P
import nbd_scenario as S


@dataclass(frozen=True)
class Settings:
    n: int = C.DEFAULT_N
    delta: float = C.DEFAULT_DELTA
    c: float = C.DEFAULT_COST
    pick: str = C.DEFAULT_PICK
    seed: int = C.DEFAULT_SEED


@dataclass(frozen=True, eq=False)
class Analysis:
    n: int
    g: int                       # Nummer des angezeigten Graphen
    adj: np.ndarray
    u: np.ndarray                # Nutzen je Betrieb
    w: float                     # Wohlfahrt des angezeigten Netzes
    w_eff: float                 # größte Wohlfahrt über alle Netze
    w_best_stable: float | None  # größte Wohlfahrt über alle paarweise stabilen Netze
    stable: bool                 # ist das angezeigte Netz paarweise stabil? (Prüfer in Schleifen)
    stable_vectorized: bool      # dasselbe Urteil der vektorisierten Fassung (zur Kontrolle)
    violations: list             # ("kappt", i, j) / ("verbindet", i, j)
    shape: str
    eff_shapes: tuple
    best_stable_shapes: tuple
    n_stable_classes: int
    path: list | None            # Pfad der Zufallsdynamik (Graphnummern), nur bei pick == "dynamik"
    path_ended_stable: bool | None


def _eff_and_stable(settings: Settings):
    n = settings.n
    u = A.utilities_connections(n, settings.delta, settings.c)
    W = A.welfare(u)
    st = A.stable_mask(n, u)
    return u, W, st


def _tidy(n: int, candidates: np.ndarray) -> int:
    """Aus den gleich guten Graphen den mit der kleinsten Nummer; hat dieser eine Standardgestalt (Stern, Kreis, Pfad, vollständig), den Vertreter dieser Gestalt, falls er unter den Kandidaten ist
    (damit der Kreis auf dem Kreis-Layout als Kreis erscheint und nicht als verdrehter Sechser)."""
    g = int(candidates[0])
    name = S.shape_name(n, g)
    if name in ("Stern", "Kreis", "Pfad", "vollständig"):
        rep = S.representative(n, name)
        if rep in set(candidates.tolist()):
            return rep
    return g


def pick_graph(settings: Settings, W: np.ndarray, st: np.ndarray, u: np.ndarray):
    """Nummer des angezeigten Graphen (und bei der Dynamik der Pfad): Standardgestalt, effizientestes (kleinste Nummer bei Gleichstand), bestes stabiles oder das Ende eines zufälligen verbessernden Pfads."""
    n = settings.n
    if settings.pick in ("leer", "stern", "kreis", "pfad", "vollstaendig"):
        name = {"leer": "leer", "stern": "Stern", "kreis": "Kreis", "pfad": "Pfad", "vollstaendig": "vollständig"}[settings.pick]
        return S.representative(n, name), None, None
    if settings.pick == "effizient":
        return _tidy(n, np.flatnonzero(W >= W.max() - 1e-9)), None, None
    if settings.pick == "stabil":
        best = W[st].max()
        return _tidy(n, np.flatnonzero(st & (W >= best - 1e-9))), None, None
    if settings.pick == "dynamik":
        succ = A.improving_moves(n, u)
        path, ended = A.random_improving_path(succ, 0, np.random.default_rng(settings.seed))
        return path[-1], path, ended
    raise ValueError(f"unbekannte Wahl {settings.pick!r}")


def analyse(settings: Settings) -> Analysis:
    n = settings.n
    u, W, st = _eff_and_stable(settings)
    g, path, ended = pick_graph(settings, W, st, u)
    adj, _, _ = S.graphs(n)
    codes = S.shape_codes(n)
    viol = A.violations(adj[g], settings.delta, settings.c)
    eff_idx = np.flatnonzero(W >= W.max() - 1e-9)
    best_stable = float(W[st].max()) if st.any() else None
    bs_idx = np.flatnonzero(st & (W >= best_stable - 1e-9)) if best_stable is not None else np.array([], dtype=int)
    cls, _ = S.classes(n)
    return Analysis(
        n, g, adj[g], u[g], float(W[g]), float(W.max()), best_stable, len(viol) == 0, bool(st[g]), viol, S.shape_name(n, g),
        tuple(sorted({C.SHAPES[int(k)] for k in codes[eff_idx]})), tuple(sorted({C.SHAPES[int(k)] for k in codes[bs_idx]})),
        int(len(np.unique(cls[st]))), path, ended)


# --- Verdikte als reine Funktionen -------------------------------------------------------------------------------------------------------

def _num(v: float, d: int = 2) -> str:
    return f"{v:.{d}f}".replace(".", ",")


def _name(i: int) -> str:
    return f"Betrieb {i + 1}"


def verdict_network(stable: bool, w: float, w_eff: float, violations: list, shape: str = "") -> tuple[str, str]:
    """Urteil über das angezeigte Netz: stabil und effizient, stabil aber nicht effizient, oder nicht stabil (mit dem ersten Verstoß)."""
    if not stable:
        kind, i, j = violations[0]
        reason = (f"{_name(i)} oder {_name(j)} kappt die Verbindung gern" if kind == "kappt"
                  else f"{_name(i)} und {_name(j)} würden sich verbinden (einer gewinnt, der andere verliert nichts)")
        return "warning", f"Das Netz ist **nicht paarweise stabil**: {reason}. Es gibt {len(violations)} solche Stellen."
    if w >= w_eff - 1e-9:
        return "success", f"Das Netz ist **paarweise stabil und effizient** (Wohlfahrt {_num(w)})."
    return "info", f"Das Netz ist **paarweise stabil, aber nicht effizient**: Wohlfahrt {_num(w)} statt {_num(w_eff)}."


def verdict_gap(w_eff: float, w_best_stable: float | None, eff_shapes: tuple, best_shapes: tuple, delta: float, c: float) -> tuple[str, str]:
    """Kernfrage: Entsteht von selbst das gemeinsam beste Netz? Vergleich des effizienten mit dem besten stabilen Netz in dieser (delta, c)-Zelle."""
    eff = " oder ".join(eff_shapes)
    if w_best_stable is None:
        return "warning", "Es gibt hier kein paarweise stabiles Netz."
    best = " oder ".join(best_shapes)
    if w_best_stable >= w_eff - 1e-9:
        return "success", f"Das effiziente Netz ({eff}, Wohlfahrt {_num(w_eff)}) ist auch stabil: Es entsteht von selbst."
    if w_best_stable <= 1e-9:
        return "warning", (f"Das effiziente Netz ({eff}, Wohlfahrt {_num(w_eff)}) ist **nicht stabil**, und das beste stabile Netz ist das **leere** (Wohlfahrt {_num(w_best_stable)}): "
                           f"Bei c = {_num(c)} lohnt sich für kein Paar eine Verbindung allein, obwohl das Netz gemeinsam nützt.")
    return "info", (f"Das effiziente Netz ({eff}, Wohlfahrt {_num(w_eff)}) ist **nicht stabil**; das beste stabile ({best}) erreicht {_num(w_best_stable)}, "
                    f"der **Preis der Stabilität** ist {_num(w_eff / w_best_stable)}.")


# --- Landschaft und Statistik --------------------------------------------------------------------------------------------------------------

def cell_stats(n: int, delta: float, c: float) -> dict:
    """Eine (delta, c)-Zelle: größte Wohlfahrt, größte Wohlfahrt der stabilen Netze, Zahl stabiler Klassen, Gestalten des effizienten und besten stabilen Netzes."""
    u = A.utilities_connections(n, delta, c)
    W = A.welfare(u)
    sc = A.stable_classes(n, u)
    cls_id, reps = S.classes(n)
    codes = S.shape_codes(n)
    w_eff = float(W.max())
    eff_codes = sorted({int(k) for k in codes[np.flatnonzero(W >= w_eff - 1e-9)]})
    if sc.any():
        stable_reps = reps[sc]
        w_best = float(W[stable_reps].max())
        best_classes = np.flatnonzero(sc)[W[stable_reps] >= w_best - 1e-9]
        best_codes = sorted({int(codes[reps[k]]) for k in best_classes})
    else:
        w_best, best_codes = None, []
    return {"delta": delta, "c": c, "w_eff": w_eff, "w_best": w_best, "n_stable": int(sc.sum()), "eff_codes": eff_codes, "best_codes": best_codes}


def landscape(n: int, deltas=C.LANDSCAPE_DELTAS, costs=C.LANDSCAPE_COSTS) -> list[dict]:
    """Alle Zellen des Rasters (delta x c) in fester Reihenfolge (erst delta, dann c)."""
    return [cell_stats(n, d, c) for d in deltas for c in costs]


def landscape_summary(cells: list[dict]) -> dict:
    """Kennzahlen eines Rasters: Zellen, Zellen ohne stabiles Netz, Lücke (bestes stabiles nicht effizient), Zellen mit positivem Optimum, davon das beste stabile Netz das leere,
    Preis der Stabilität (Median, Maximum) über Zellen, in denen das beste stabile Netz positiven Wert hat."""
    gap = [x for x in cells if x["w_best"] is not None and x["w_best"] < x["w_eff"] - 1e-9]
    positive = [x for x in cells if x["w_eff"] > 1e-9]
    empty_best = [x for x in positive if x["w_best"] is not None and x["w_best"] <= 1e-9]
    ratios = [x["w_eff"] / x["w_best"] for x in gap if x["w_best"] > 1e-9]
    return {"cells": len(cells), "no_stable": sum(x["w_best"] is None for x in cells), "gap": len(gap), "positive": len(positive), "empty_best": len(empty_best),
            "ratios": len(ratios), "ratio_median": float(np.median(ratios)) if ratios else None, "ratio_max": float(max(ratios)) if ratios else None}


def verdict_landscape(summary: dict, n: int) -> tuple[str, str]:
    """Landschaft: Anteil der Lückenzellen und der Zellen, in denen das Netz gar nicht entsteht."""
    share = 100.0 * summary["gap"] / summary["cells"]
    empty_share = 100.0 * summary["empty_best"] / max(summary["positive"], 1)
    return "info", (f"Bei n = {n} ist das beste stabile Netz in **{_num(share, 0)} %** der {summary['cells']} Zellen nicht effizient. "
                    f"In {_num(empty_share, 0)} % der Zellen mit positivem Optimum ({summary['empty_best']} von {summary['positive']}) ist das beste stabile Netz das leere: das Netz entsteht gar nicht.")


# --- Zufallsdynamik -------------------------------------------------------------------------------------------------------------------------

def dynamics(n: int, delta: float, c: float, runs: int = C.DYN_RUNS, seed: int = C.DEFAULT_SEED) -> dict:
    """Zufallsdynamik ab dem leeren Netz: `runs` verbessernde Pfade bis zu einem stabilen Netz. Anteile, Gestalten und Wohlfahrt relativ zum Optimum."""
    u = A.utilities_connections(n, delta, c)
    W = A.welfare(u)
    succ = A.improving_moves(n, u)
    st = A.stable_mask(n, u)
    rng = np.random.default_rng(seed)
    codes = S.shape_codes(n)
    eff = 0
    stuck = 0
    rel = []
    shapes: Counter = Counter()
    for _ in range(runs):
        path, ended = A.random_improving_path(succ, 0, rng)
        if not ended:
            stuck += 1
            continue
        g = path[-1]
        assert st[g]
        eff += bool(W[g] >= W.max() - 1e-9)
        rel.append(float(W[g] / W.max()) if W.max() > 1e-9 else 1.0)
        shapes[C.SHAPES[int(codes[g])]] += 1
    done = runs - stuck
    return {"runs": runs, "done": done, "stuck": stuck, "efficient": 100.0 * eff / max(done, 1), "rel_median": float(np.median(rel)) if rel else 0.0,
            "shapes": dict(shapes.most_common()), "cycle": A.has_cycle(succ)}


def verdict_dynamics(res: dict, w_eff: float) -> tuple[str, str]:
    """Dynamik: Anteil effizient, häufigste Gestalt, Wohlfahrt relativ zum Optimum, Zyklen."""
    top = next(iter(res["shapes"]), "–")
    tail = " Der Graph der verbessernden Wechsel hat hier einen Zyklus." if res["cycle"] else ""
    if w_eff <= 1e-9:
        return "info", f"Das Optimum ist das leere Netz: Alle {res['done']} Läufe enden dort." + tail
    return "info", (f"Von {res['done']} Läufen enden **{_num(res['efficient'], 1)} %** im effizienten Netz; am häufigsten entsteht: {top}. "
                    f"Die Wohlfahrt liegt im Median bei {_num(100 * res['rel_median'], 0)} % des Optimums." + tail)


# --- Brücken --------------------------------------------------------------------------------------------------------------------------------

def fragility_table(n: int, b: float = C.PAY_BUFFER, shocks=C.PAY_SHOCKS) -> list[dict]:
    """Ausfallanteil (in %) der Standardgestalten als Zahlungsnetz (Stück 6) bei einem Schock auf eine Firma, Mittel über alle Positionen."""
    adj, _, _ = S.graphs(n)
    rows = []
    for name in ("Stern", "Pfad", "Kreis", "vollständig"):
        g = S.representative(n, name)
        rows.append({"shape": name, "values": [100.0 * P.failure_share(adj[g], s, b) for s in shocks]})
    return rows


def game_gap(n: int, delta_game: float = C.GAME_DELTA, costs=C.GAME_COSTS) -> dict:
    """Netzwerkspiel-Nutzen (Stück 3): in wie vielen Zellen ist das beste stabile Netz nicht effizient? Gibt Zellen, Lücken und die Gestalten des Effizienten an den Rändern zurück."""
    gaps = 0
    codes = S.shape_codes(n)
    first, last = None, None
    for c in costs:
        u = A.utilities_game(n, delta_game, c)
        W = A.welfare(u)
        st = A.stable_mask(n, u)
        if not st.any() or W[st].max() < W.max() - 1e-9:
            gaps += 1
        shapes = sorted({C.SHAPES[int(k)] for k in codes[np.flatnonzero(W >= W.max() - 1e-9)]})
        first = first or (c, shapes)
        last = (c, shapes)
    return {"cells": len(costs), "gaps": gaps, "first": first, "last": last}


def verdict_game(res: dict, n: int) -> tuple[str, str]:
    if res["gaps"] == 0:
        return "info", (f"Mit dem Nutzen des Netzwerkspiels (Komplemente, δ = {_num(C.GAME_DELTA)}) ist das beste stabile Netz bei n = {n} in **allen {res['cells']} Zellen** effizient: "
                        "Bei hohen Kosten ist das leere Netz stabil und effizient, wo Verbindungen lohnen, verstärken Nachbarn einander, und stabil und effizient fallen ebenfalls zusammen.")
    return "warning", f"Mit dem Nutzen des Netzwerkspiels ist das beste stabile Netz bei n = {n} in {res['gaps']} von {res['cells']} Zellen nicht effizient."


def verdict_fragility(rows: list[dict], best_stable_shapes: tuple, eff_shapes: tuple) -> tuple[str, str]:
    """Welche Gestalt ist am robustesten, welche am anfälligsten (bei dem größten Schock), und wo stehen das effiziente und das beste stabile Netz?"""
    last = {r["shape"]: r["values"][-1] for r in rows}
    robust = min(last, key=last.get)
    fragile = max(last, key=last.get)
    mentions = []
    for label, shapes in (("effiziente", eff_shapes), ("beste stabile", best_stable_shapes)):
        known = [s for s in shapes if s in last]
        if known:
            mentions.append(f"das {label} Netz ({known[0]}) {_num(last[known[0]], 1)} %")
    tail = ("; " + " und ".join(mentions)) if mentions else ""
    return "info", f"Bei dem größten Schock fallen im {robust} {_num(last[robust], 1)} % der Firmen aus, im {fragile} {_num(last[fragile], 1)} %{tail}."
