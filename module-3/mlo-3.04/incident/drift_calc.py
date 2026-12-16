"""The course's drift method (MLO 3.01), applied by the game-day
detection path to the trailing monitoring window."""
import math

EPS = 1e-6


def tvd(ref, cur):
    return 0.5 * sum(abs(c - r) for r, c in zip(ref, cur))


def psi(ref, cur):
    total = 0.0
    for r, c in zip(ref, cur):
        total += (max(c, EPS) - max(r, EPS)) * math.log(max(c, EPS) / max(r, EPS))
    return total


def mean(shares, midpoints):
    return sum(s * m for s, m in zip(shares, midpoints))
