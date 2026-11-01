"""Gemeinsame Fixtures: die Mini-Netze, an denen jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def adjacency(n, edges):
    a = np.zeros((n, n))
    for i, j in edges:
        a[i, j] = a[j, i] = 1.0
    return a


@pytest.fixture
def star3():
    """Weg 0 - 1 - 2 (auf drei Betrieben der Stern um Betrieb 1): u = (delta + delta^2 - c, 2 delta - 2 c, delta + delta^2 - c)."""
    return adjacency(3, [(0, 1), (1, 2)])


@pytest.fixture
def triangle():
    """Dreieck: jeder Betrieb hat 2 Nachbarn im Abstand 1: u = 2 delta - 2 c."""
    return adjacency(3, [(0, 1), (1, 2), (0, 2)])


@pytest.fixture
def star6():
    return adjacency(6, [(0, j) for j in range(1, 6)])


@pytest.fixture
def cycle6():
    return adjacency(6, [(i, (i + 1) % 6) for i in range(6)])
