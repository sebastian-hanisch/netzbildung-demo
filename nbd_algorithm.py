"""Kern der Demo (nur numpy): Verbindungsmodell von Jackson und Wolinsky, paarweise Stabilität, Effizienz, verbessernde Pfade.

u_i = sum_{j != i} delta^d(i,j) - c * Grad_i (nicht erreichbare j zählen 0). Paarweise stabil: kein Beteiligter kappt eine Verbindung gern, und für keine fehlende
Verbindung gewinnt einer strikt und der andere mindestens schwach. Effizient: Summe der Nutzen am größten.

Alle Graphen sind Bitmasken über `pairs(n)` (siehe nbd_scenario). Zwei unabhängige Fassungen: die vektorisierte über ALLE beschrifteten Graphen (`stable_mask`, `improving_moves`)
und die Schleifenfassung für EINEN Graphen (`utilities_single`, `violations`), die die App als Prüfer und der Orakeltest als zweiten Rechenweg benutzen."""

from collections import deque

import numpy as np

import nbd_constants as C
from nbd_scenario import classes, distance_profile, graphs, pairs


# --- Nutzen über alle beschrifteten Graphen --------------------------------------------------------------------------------------------

def utilities_connections(n: int, delta: float, c: float) -> np.ndarray:
    """Nutzen aller Betriebe in allen Graphen (G x n): Summe der delta^Abstand über erreichbare andere Betriebe, minus c je Verbindung (über das Abstandsprofil)."""
    _, _, deg = graphs(n)
    return distance_profile(n) @ (delta ** np.arange(1, n)) - c * deg


def utilities_game(n: int, delta_game: float, c: float) -> np.ndarray:
    """Nutzen aus dem Netzwerkspiel von Stück 3 (Komplemente): u_i = x_i^2 / 2 - c Grad_i mit x = (I - delta A)^-1 1 (delta_game * lambda_1 < 1 für n <= 6 und delta_game <= 0,15)."""
    adj, _, deg = graphs(n)
    x = np.linalg.solve(np.eye(n)[None] - delta_game * adj, np.ones((len(adj), n, 1)))[:, :, 0]
    return 0.5 * x ** 2 - c * deg


def _gains(n: int, u: np.ndarray, ids: np.ndarray | None = None):
    """Je Graph (aus `ids`, sonst alle) und Verbindung: ist sie vorhanden, kappt jemand gern, verbindet sich das Paar gern? Gibt drei Bool-Felder der Form (Zahl der Graphen x m) zurück."""
    ids = np.arange(len(u)) if ids is None else np.asarray(ids)
    m = len(pairs(n))
    present = np.zeros((len(ids), m), dtype=bool)
    cut = np.zeros((len(ids), m), dtype=bool)
    add = np.zeros((len(ids), m), dtype=bool)
    own = u[ids]
    for b, (i, j) in enumerate(pairs(n)):
        other = u[ids ^ (1 << b)]
        present[:, b] = ((ids >> b) & 1).astype(bool)
        better_i = other[:, i] > own[:, i] + C.EPS
        better_j = other[:, j] > own[:, j] + C.EPS
        cut[:, b] = better_i | better_j
        add[:, b] = (better_i & (other[:, j] >= own[:, j] - C.EPS)) | (better_j & (other[:, i] >= own[:, i] - C.EPS))
    return present, cut, add


def stable_mask(n: int, u: np.ndarray) -> np.ndarray:
    """Paarweise stabile Graphen (Bool je Graph) bei den Nutzen u (G x n)."""
    present, cut, add = _gains(n, u)
    return ~np.where(present, cut, add).any(axis=1)


def stable_classes(n: int, u: np.ndarray) -> np.ndarray:
    """Paarweise stabile Isomorphieklassen (Bool je Klasse, über die kleinsten Graphnummern der Klassen): dasselbe Ergebnis wie `stable_mask`, nur 156 statt 32 768 Graphen für n = 6."""
    reps = classes(n)[1]
    present, cut, add = _gains(n, u, reps)
    return ~np.where(present, cut, add).any(axis=1)


def improving_moves(n: int, u: np.ndarray) -> np.ndarray:
    """Nachfolger je Graph und Verbindung (G x m): -1, wenn der Wechsel nicht verbessert; sonst die Nummer des Graphen danach (verbessernder Pfad nach Jackson und Watts)."""
    present, cut, add = _gains(n, u)
    ids = np.arange(len(u))
    move = np.where(present, cut, add)
    succ = np.full(move.shape, -1, dtype=np.int64)
    for b in range(move.shape[1]):
        succ[move[:, b], b] = (ids ^ (1 << b))[move[:, b]]
    return succ


def has_cycle(succ: np.ndarray) -> bool:
    """Gibt es im Graphen der verbessernden Wechsel einen Zyklus? Abbau von den Senken (stabile Netze) her; bleibt etwas übrig, gibt es einen."""
    removed = (succ < 0).all(axis=1)
    while True:
        done = np.where(succ < 0, True, removed[np.maximum(succ, 0)]).all(axis=1)
        new = done & ~removed
        if not new.any():
            return not bool(removed.all())
        removed |= new


def random_improving_path(succ: np.ndarray, start: int, rng: np.random.Generator, max_steps: int = C.DYN_MAX_STEPS):
    """Zufälliger verbessernder Pfad ab `start`: je Schritt eine zufällige verbessernde Verbindungsänderung, bis keine mehr lohnt. Gibt (Pfad, am Ende stabil?) zurück."""
    path = [int(start)]
    g = int(start)
    for _ in range(max_steps):
        options = succ[g][succ[g] >= 0]
        if len(options) == 0:
            return path, True
        g = int(rng.choice(options))
        path.append(g)
    return path, False


# --- Prüfer für EINEN Graphen (Schleifen, ohne die Bitmasken-Vektorisierung) -----------------------------------------------------------

def bfs_distances(adj: np.ndarray) -> list:
    """Kürzeste Wege per Breitensuche; Liste je Betrieb von Wörterbüchern {anderer Betrieb: Abstand} (nur erreichbare)."""
    n = len(adj)
    out = []
    for s in range(n):
        d = {s: 0}
        queue = deque([s])
        while queue:
            u = queue.popleft()
            for v in range(n):
                if adj[u, v] > 0 and v not in d:
                    d[v] = d[u] + 1
                    queue.append(v)
        out.append(d)
    return out


def utilities_single(adj: np.ndarray, delta: float, c: float) -> np.ndarray:
    """Nutzen aller Betriebe in EINEM Graphen (Schleifenfassung, Breitensuche)."""
    dists = bfs_distances(adj)
    n = len(adj)
    return np.array([sum(delta ** d for j, d in dists[i].items() if j != i) - c * int(adj[i].sum()) for i in range(n)])


def violations(adj: np.ndarray, delta: float, c: float) -> list:
    """Wer bricht die paarweise Stabilität? Liste von ("kappt", i, j) (i oder j kappt die Verbindung gern) und ("verbindet", i, j) (das Paar würde sich verbinden)."""
    n = len(adj)
    base = utilities_single(adj, delta, c)
    out = []
    for i in range(n):
        for j in range(i + 1, n):
            other = adj.copy()
            other[i, j] = other[j, i] = 1.0 - adj[i, j]
            u = utilities_single(other, delta, c)
            bi, bj = u[i] > base[i] + C.EPS, u[j] > base[j] + C.EPS
            if adj[i, j] > 0 and (bi or bj):
                out.append(("kappt", i, j))
            if adj[i, j] == 0 and ((bi and u[j] >= base[j] - C.EPS) or (bj and u[i] >= base[i] - C.EPS)):
                out.append(("verbindet", i, j))
    return out


# --- Handformeln (Jackson und Wolinsky) ---------------------------------------------------------------------------------------------

def thresholds(n: int, delta: float) -> tuple:
    """Kostenschwellen (delta - delta^2, delta, delta + (n - 2) delta^2 / 2): vollständig bis zur ersten, Stern bis zur dritten effizient; Stern stabil zwischen erster und zweiter."""
    return delta - delta ** 2, delta, delta + (n - 2) * delta ** 2 / 2


def efficient_shape_formula(n: int, delta: float, c: float, tol: float = 1e-9) -> str:
    """Gestalt des effizienten Netzes nach der Handformel: vollständig (c < d - d^2), Stern (bis d + (n-2) d^2/2), leer darüber; genau auf der Schwelle sind Stern und leer gleich gut."""
    low, _, high = thresholds(n, delta)
    if c < low - tol:
        return "vollständig"
    if abs(c - low) <= tol:
        return "vollständig oder Stern"
    if c < high - tol:
        return "Stern"
    if abs(c - high) <= tol:
        return "Stern oder leer"
    return "leer"


def welfare(u: np.ndarray) -> np.ndarray:
    """Wohlfahrt = Summe der Nutzen je Graph (u: G x n) oder eines Graphen (u: n)."""
    return u.sum(axis=-1)
