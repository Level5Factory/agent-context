"""What this package itself costs, in tokens and in calls.  See limits.toml."""

import time
import tomllib
from itertools import product
from pathlib import Path

from agent_context.packing import pack
from agent_context.pieces import Piece, Source
from agent_context.tokens import estimate

LIMITS = tomllib.loads((Path(__file__).parent / "limits.toml").read_text("utf-8"))


def notes(first: int, last: int, must: bool = False) -> Source:
    pieces = tuple(Piece(id=f"n{at}", text=f"text {at}", must=must) for at in range(first, last))
    return Source(name="notes", pieces=pieces)


def test_tokens() -> None:
    text = estimate("text 1\n")
    one, two = pack([notes(1, 2)], 1000), pack([notes(1, 3)], 1000)
    piece = two.size - one.size - text
    later = pack([notes(1, 3)], 1000, seen=one.seen)
    assert LIMITS["tokens"] == {
        "a piece": piece,
        "the first block": one.size - piece - text,
        "a later block": later.size - piece - text,
        "nothing new": pack([notes(1, 3)], 1000, seen=later.seen).size,
    }


def test_calls() -> None:
    for number, must in product((10, 1000), (False, True)):
        calls = 0

        def count(text: str) -> int:
            nonlocal calls
            calls += 1
            return estimate(text)

        packed = pack([notes(0, number, must=must)], number * 15, count=count)
        assert 0 < len(packed.given) < number
        assert calls <= LIMITS["calls"]["counts for each piece"] * number + LIMITS["calls"]["counts beside"]


def test_no_text_makes_it_slow() -> None:
    started = time.monotonic()
    for text in ("<" + " " * 200_000 + "x", "< " * 100_000, "</" * 100_000, "a" * 200_000, "\t " * 100_000 + "x"):
        source = Source(name="web", pieces=(Piece(id="page", text=text),), problem=text)
        assert pack([source], 1000).given == ()
    assert time.monotonic() - started < 20  # it takes less than one, and hours if it grows with the square
