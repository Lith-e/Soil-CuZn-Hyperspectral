#!/usr/bin/env python
"""A4 (tag prereg-v1-a4): unit test of the exact Shapley formula on synthetic games. No data, no model, no label.

    python hv2bench/tests/test_a4_shapley.py

1. additive game: v(S) = sum of the members' own terms -> each player gets its own term.
2. null player: a player that changes no coalition's value gets 0.
3. symmetry: two interchangeable players get equal values.
4. efficiency: the values sum to v(N) - v(empty) for a random game; leading axes are handled.
5. a hand-computed 2-player and a 3-player (majority) game.
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from analysis_v08_a4 import NC, NG, shapley  # noqa: E402


def members(mask, n):
    return [i for i in range(n) if (mask >> i) & 1]


def test_additive():
    a = np.array([0.3, -0.1, 0.0, 2.5, 0.07, -1.2])
    v = np.array([a[members(m, 6)].sum() for m in range(64)])
    assert np.allclose(shapley(v), a, atol=1e-12)


def test_null_player():
    rng = np.random.default_rng(1)
    base = rng.normal(size=32)                      # a game on players 0..4
    v = np.array([base[m & 31] for m in range(64)])  # player 5 never changes the value
    phi = shapley(v)
    assert abs(phi[5]) < 1e-12 and np.allclose(phi[:5], shapley(base), atol=1e-12)


def test_symmetry():
    rng = np.random.default_rng(2)
    f = rng.normal(size=(5, 3))                      # value depends on the others and on HOW MANY of players 0, 1 are in
    v = np.empty(64)
    for m in range(64):
        k = (m & 1) + ((m >> 1) & 1)
        v[m] = sum(f[i - 2 + 1, k] for i in members(m >> 2 << 2, 6)) + f[0, k] * (k > 0)
    phi = shapley(v)
    assert abs(phi[0] - phi[1]) < 1e-12


def test_efficiency_and_axes():
    rng = np.random.default_rng(3)
    v = rng.normal(size=(4, 2, 64))
    v[..., 0] = 0.0
    phi = shapley(v)
    assert phi.shape == (4, 2, 6)
    assert np.allclose(phi.sum(-1), v[..., 63], atol=1e-12)
    assert np.allclose(phi[2, 1], shapley(v[2, 1]), atol=1e-14)
    lin = shapley(0.25 * v[0, 0] + 0.75 * v[1, 0])   # linearity: the value of an averaged game
    assert np.allclose(lin, 0.25 * phi[0, 0] + 0.75 * phi[1, 0], atol=1e-12)


def test_hand_games():
    # 2 players: v(1) = 1, v(2) = 3, v(12) = 10 -> phi = (1 + (10 - 3)) / 2, (3 + (10 - 1)) / 2
    assert np.allclose(shapley(np.array([0.0, 1.0, 3.0, 10.0])), [4.0, 6.0])
    # 3-player majority game: v = 1 if at least two players -> 1/3 each
    v = np.array([1.0 if bin(m).count("1") >= 2 else 0.0 for m in range(8)])
    assert np.allclose(shapley(v), [1 / 3] * 3)
    # 3 players, hand value: v(1)=v(2)=v(3)=0, v(12)=6, v(13)=v(23)=0, v(123)=6 -> player 3 is null, 1 and 2 get 3
    v = np.zeros(8)
    v[0b011] = v[0b111] = 6.0
    assert np.allclose(shapley(v), [3.0, 3.0, 0.0])


def main():
    assert NG == 6 and NC == 64
    for fn in (test_additive, test_null_player, test_symmetry, test_efficiency_and_axes, test_hand_games):
        fn()
        print("PASS", fn.__name__)
    print("all tests passed")


if __name__ == "__main__":
    main()
