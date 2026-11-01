"""Szenario: alle beschrifteten Graphen auf n <= 6 Betrieben (nur numpy), Gestalten und Kreis-Layout.

Ein Graph ist eine Bitmaske über die n(n-1)/2 möglichen Verbindungen (Bit b gehört zum Paar `pairs(n)[b]`); der Graph mit der Nummer g hat genau die Verbindungen
der gesetzten Bits. Keine Zufallszahlen, keine Daten echter Betriebe."""

import itertools
from functools import lru_cache

import numpy as np

import nbd_constants as C


@lru_cache(maxsize=None)
def pairs(n: int) -> tuple:
    """Alle Paare i < j in fester Reihenfolge; Bit b einer Graphnummer gehört zu pairs(n)[b]."""
    return tuple(itertools.combinations(range(n), 2))


@lru_cache(maxsize=None)
def graphs(n: int):
    """Adjazenzmatrizen aller 2^m beschrifteten Graphen (G x n x n), Abstandsmatrizen (unendlich = nicht erreichbar, Floyd-Warshall gebündelt) und Grade (G x n)."""
    if not 2 <= n <= 6:
        raise ValueError(f"n = {n}: nur 2 bis 6 Betriebe")
    prs = pairs(n)
    masks = np.arange(1 << len(prs))
    adj = np.zeros((len(masks), n, n))
    for b, (i, j) in enumerate(prs):
        bit = ((masks >> b) & 1).astype(float)
        adj[:, i, j] = bit
        adj[:, j, i] = bit
    dist = np.where(adj > 0, 1.0, np.inf)
    idx = np.arange(n)
    dist[:, idx, idx] = 0.0
    for k in range(n):
        dist = np.minimum(dist, dist[:, :, k:k + 1] + dist[:, k:k + 1, :])
    return adj, dist, adj.sum(axis=2)


@lru_cache(maxsize=None)
def shape_codes(n: int) -> np.ndarray:
    """Gestalt jedes Graphen als Index in C.SHAPES: leer, vollständig, Stern, Kreis, Pfad, sonstige (zusammenhängend oder getrennt)."""
    _, dist, deg = graphs(n)
    m = (deg.sum(axis=1) // 2).astype(int)
    d = np.sort(deg, axis=1)[:, ::-1]
    connected = np.isfinite(dist).all(axis=(1, 2))
    code = np.where(connected, 5, 6)                                   # sonstige zusammenhängend / getrennt
    code = np.where(connected & (m == n - 1) & (d[:, 0] <= 2), 4, code)    # Pfad
    code = np.where(connected & (m == n) & (d[:, 0] == 2) & (d[:, -1] == 2), 3, code)     # Kreis
    code = np.where(connected & (d[:, 0] == n - 1) & (d[:, 1] == 1), 2, code)   # Stern (hat Vorrang vor Pfad bei n = 3)
    code = np.where(m == n * (n - 1) // 2, 1, code)                    # vollständig
    code = np.where(m == 0, 0, code)                                   # leer
    return code.astype(np.int8)


def shape_name(n: int, g: int) -> str:
    return C.SHAPES[int(shape_codes(n)[g])]


def graph_number(n: int, edges) -> int:
    """Nummer des Graphen mit den gegebenen Verbindungen (Paare i < j)."""
    index = {p: b for b, p in enumerate(pairs(n))}
    return sum(1 << index[(min(i, j), max(i, j))] for i, j in edges)


def representative(n: int, name: str) -> int:
    """Nummer des Graphen der Gestalt `name` mit den kleinsten Betriebsnummern: Stern um Betrieb 0, Kreis 0-1-...-(n-1)-0, Pfad 0-1-...-(n-1)."""
    if name == "leer":
        return 0
    if name == "vollständig":
        return (1 << len(pairs(n))) - 1
    if name == "Stern":
        return graph_number(n, [(0, j) for j in range(1, n)])
    if name == "Kreis":
        return graph_number(n, [(i, (i + 1) % n) for i in range(n)])
    if name == "Pfad":
        return graph_number(n, [(i, i + 1) for i in range(n - 1)])
    raise ValueError(f"keine Standardgestalt {name!r}")


def circle_layout(n: int) -> np.ndarray:
    """Betriebe gleichmäßig auf dem Kreis, Betrieb 0 oben, im Uhrzeigersinn; für die Darstellung, ohne Zufall."""
    angle = np.pi / 2 - 2 * np.pi * np.arange(n) / max(n, 1)
    return np.column_stack([np.cos(angle), np.sin(angle)])

@lru_cache(maxsize=None)
def distance_profile(n: int) -> np.ndarray:
    """Zahl der Betriebe im Abstand d = 1, ..., n-1 von jedem Betrieb jedes Graphen (G x n x (n-1)): Nutzen = Profil @ delta^d minus Kosten, ohne Potenzieren je Zelle."""
    _, dist, _ = graphs(n)
    return np.stack([(dist == d).sum(axis=2) for d in range(1, n)], axis=2).astype(float)


@lru_cache(maxsize=None)
def classes(n: int):
    """Isomorphieklassen der beschrifteten Graphen: (Klassennummer je Graph, kleinste Graphnummer je Klasse). Kanonisch = kleinste Maske über alle n! Umbenennungen der Betriebe."""
    prs = pairs(n)
    index = {p: b for b, p in enumerate(prs)}
    masks = np.arange(1 << len(prs))
    canon = masks.copy()
    for perm in itertools.permutations(range(n)):
        image = np.zeros_like(masks)
        for b, (i, j) in enumerate(prs):
            a, c = perm[i], perm[j]
            image |= ((masks >> b) & 1) << index[(min(a, c), max(a, c))]
        canon = np.minimum(canon, image)
    reps, class_id = np.unique(canon, return_inverse=True)
    return class_id.astype(np.int32), reps.astype(np.int64)

