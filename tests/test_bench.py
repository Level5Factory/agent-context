"""The experiments compare what they say they compare.  They run without what they need from elsewhere up to here."""

import random
import sys

import pytest

from bench import cost
from bench.sharing import WAYS
from bench.tokens import ESTIMATES, cut, made_up, off


@pytest.mark.parametrize("way", WAYS)
def test_no_way_takes_more_than_there_is(way: str) -> None:
    chance = random.Random(1)
    for _ in range(300):
        sizes = [[chance.randint(1, 50) for _ in range(chance.randint(0, 8))] for _ in range(2)]
        room = chance.randint(0, 200)
        taken = WAYS[way](sizes, room)
        assert len(set(taken)) == len(taken) and sum(sizes[source][place] for source, place in taken) <= room


def test_what_the_ways_take() -> None:
    sizes = [[10, 10, 10], [10, 20]]
    assert {way: sorted(share(sizes, 30)) for way, share in WAYS.items()} == {
        "fair queue": [(0, 0), (0, 1), (1, 0)],
        "fair queue, next one counted": [(0, 0), (0, 1), (1, 0)],
        "guides, then memory": [(0, 0), (0, 1), (0, 2)],
        "memory, then guides": [(1, 0), (1, 1)],
        "equal shares": [(0, 0), (1, 0)],
        "equal shares, rest passed on": [(0, 0), (0, 1), (1, 0)],
        "in turn": [(0, 0), (0, 1), (1, 0)],
        "by rank and size": [(0, 0), (0, 1), (1, 0)],
    }


def test_the_estimates() -> None:
    kinds = made_up(random.Random(1), 3)
    assert {len(texts) for texts in kinds.values()} == {3}
    assert all(guess("a few words") > 0 for guess in ESTIMATES.values())
    assert all(64 <= len(part) <= 4096 for part in cut(random.Random(1), ["word " * 2000], 50))
    assert off({"one": [1, 2, 4], "other": [2, 2, 2]}, [2, 2, 2]) == (1.0, 1.0, "one")


def test_the_cost(capsys: pytest.CaptureFixture[str]) -> None:
    cost.main([sys.executable, "-m", "agent_context"], times=1)
    assert capsys.readouterr().out.count(" ms") == 8
