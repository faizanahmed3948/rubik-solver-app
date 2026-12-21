"""Run with:  pip install -r requirements.txt pytest && pytest"""
import random

import pytest

from app import FACE_ORDER, SOLVED_STRING, app

client = app.test_client()

# --- a tiny cube simulator, so we can check that a solution really solves it ---
NORMAL = {"U": (0, 1, 0), "D": (0, -1, 0), "F": (0, 0, 1), "B": (0, 0, -1), "R": (1, 0, 0), "L": (-1, 0, 0)}
POSITION = {
    "U": lambda r, c: (c - 1, 1, r - 1), "D": lambda r, c: (c - 1, -1, 1 - r),
    "F": lambda r, c: (c - 1, 1 - r, 1), "B": lambda r, c: (1 - c, 1 - r, -1),
    "R": lambda r, c: (1, 1 - r, 1 - c), "L": lambda r, c: (-1, 1 - r, c - 1),
}
STICKERS = [(POSITION[f](r, c), NORMAL[f]) for f in FACE_ORDER for r in range(3) for c in range(3)]
INDEX = {s: i for i, s in enumerate(STICKERS)}


def _turn(v, n):
    """Rotate v a quarter turn clockwise, seen from outside the face with normal n."""
    dot = sum(a * b for a, b in zip(v, n))
    cross = (n[1] * v[2] - n[2] * v[1], n[2] * v[0] - n[0] * v[2], n[0] * v[1] - n[1] * v[0])
    return tuple(dot * n[i] - cross[i] for i in range(3))


def apply(state, moves):
    for move in moves:
        n = NORMAL[move[0]]
        for _ in range({"": 1, "2": 2, "'": 3}[move[1:]]):
            new = list(state)
            for i, (pos, normal) in enumerate(STICKERS):
                if sum(a * b for a, b in zip(pos, n)) == 1:
                    new[INDEX[(_turn(pos, n), _turn(normal, n))]] = state[i]
            state = "".join(new)
    return state


def solve(facelets):
    return client.post("/api/solve", json={"facelets": facelets})


@pytest.mark.parametrize("seed", range(25))
def test_solution_really_solves_the_cube(seed):
    rng = random.Random(seed)
    scramble = [rng.choice("URFDLB") + rng.choice(["", "2", "'"]) for _ in range(25)]
    state = apply(SOLVED_STRING, scramble)
    res = solve(state)
    assert res.status_code == 200
    assert apply(state, res.get_json()["solution"]) == SOLVED_STRING


def test_solved_cube():
    assert solve(SOLVED_STRING).get_json() == {"solution": [], "alreadySolved": True}


@pytest.mark.parametrize("bad", ["", "U" * 54, "X" * 54, None, 5, SOLVED_STRING[:-1]])
def test_bad_scans_are_rejected(bad):
    assert solve(bad).status_code == 400


def test_impossible_cube_is_rejected():
    s = list(SOLVED_STRING)
    s[7], s[19] = s[19], s[7]  # flip a single edge: right colours, impossible cube
    res = solve("".join(s))
    assert res.status_code == 400 and "real cube" in res.get_json()["error"]


def test_page_loads():
    assert client.get("/").status_code == 200
