"""Verrechnung von Zahlungsketten (nur numpy), aus `zahlungsketten-demo` (zkt_algorithm.py) übernommen und gekürzt: ohne Insolvenzkosten, ohne Handformeln.

Firma i schuldet Firma j den Betrag W[i, j]; L_i = Summe der Schulden von i; Pi = W / L. Verrechnungsvektor p_i = min(L_i, max(e_i + sum_j Pi_ji p_j, 0)) als größter
Fixpunkt (Iteration von p = L aus). Hier nur für die Brücke zu Stück 6 gebraucht: dieselben Netzgestalten als Zahlungsnetz, ein Schock auf eine Firma."""

import numpy as np

MAX_ITER, FIX_TOL, FAIL_TOL = 200000, 1e-13, 1e-9


def relative_liabilities(w: np.ndarray):
    """Gesamtschuld L und relative Schuld Pi = W / L (Firmen ohne Schulden haben eine Nullzeile)."""
    L = w.sum(axis=1)
    pi = np.divide(w, L[:, None], out=np.zeros_like(w), where=L[:, None] > 0)
    return L, pi


def external_assets(w: np.ndarray, b: float) -> np.ndarray:
    """Externe Mittel so, dass ohne Schock niemand ausfällt: max(1 - Forderungen, 0) + Puffer b (jede Firma mit Schulden schuldet insgesamt 1)."""
    return np.maximum(1.0 - w.sum(axis=0), 0.0) + b


def clear(w: np.ndarray, e: np.ndarray):
    """Verrechnungsvektor (größter Fixpunkt). Gibt (p, L) zurück."""
    L, pi = relative_liabilities(w)
    p = L.copy()
    for _ in range(MAX_ITER):
        nxt = np.minimum(L, np.maximum(e + pi.T @ p, 0.0))
        if np.abs(nxt - p).max() < FIX_TOL:
            return nxt, L
        p = nxt
    return p, L


def payment_network(adj: np.ndarray) -> np.ndarray:
    """Dasselbe Netz als Zahlungsnetz: Jede Firma mit Nachbarn schuldet jedem Nachbarn gleich viel (Summe 1); Firmen ohne Nachbarn schulden nichts."""
    deg = adj.sum(axis=1)
    return np.divide(adj, deg[:, None], out=np.zeros_like(adj), where=deg[:, None] > 0)


def failure_share(adj: np.ndarray, s: float, b: float) -> float:
    """Mittlerer Ausfallanteil, wenn je eine Firma (alle Positionen nacheinander) s ihrer externen Mittel verliert; Firmen ohne Schulden zählen nie als ausgefallen."""
    w = payment_network(adj)
    n = len(adj)
    shares = []
    for i in range(n):
        e = external_assets(w, b)
        e[i] -= s
        p, L = clear(w, e)
        shares.append(float((p < L - FAIL_TOL).mean()))
    return float(np.mean(shares))
