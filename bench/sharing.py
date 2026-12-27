"""Which way of sharing a budget brings in the most of what is needed?

    python bench/sharing.py PROMPT_ENGINEERING AGENT_MEMORY [FIRST LAST]

The two are clones of these repositories.  Each step has a message that needs certain sections of a guide, as labelled
by hand there, and a question that needs certain memories, from invented histories.  Each tool ranks its own finds, and
both share one budget.  A way does well if both needs are met.  No model takes part, and memory is a stand-in that finds
by words.
"""

import json
import random
import sys
from collections.abc import Callable, Sequence
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import zip_longest
from pathlib import Path
from typing import Any

from agent_context.sharing import fair

BUDGETS = (250, 500, 1000, 2000, 4000)
Lists = Sequence[Sequence[int]]
Taken = list[tuple[int, int]]


def marks(sizes: Lists) -> list[list[tuple[int, int]]]:
    """No two of these pieces have the same text."""
    return [[(source, place) for place in range(len(each))] for source, each in enumerate(sizes)]


def nothing(sizes: Lists) -> list[list[int]]:
    """No piece costs more than its size."""
    return [[0] * len(each) for each in sizes]


def as_they_come(sizes: Lists, order: Sequence[tuple[int, int]], room: int) -> Taken:
    taken = []
    for source, place in order:
        if sizes[source][place] <= room:
            taken.append((source, place))
            room -= sizes[source][place]
    return taken


def one_by_one(sizes: Lists, room: int, *, first: int) -> Taken:
    return as_they_come(sizes, [(each, n) for each in (first, 1 - first) for n in range(len(sizes[each]))], room)


def next_counted(sizes: Lists, room: int) -> Taken:
    """By turns, but the next piece counts as well, so a long one waits until the others have had as much."""
    ends = [(sum(each[: at + 1]), source, at) for source, each in enumerate(sizes) for at in range(len(each))]
    return as_they_come(sizes, [(source, at) for _, source, at in sorted(ends)], room)


def in_turn(sizes: Lists, room: int) -> Taken:
    turns = zip_longest(*([(source, place) for place in range(len(each))] for source, each in enumerate(sizes)))
    return as_they_come(sizes, [each for turn in turns for each in turn if each], room)


def by_rank_and_size(sizes: Lists, room: int) -> Taken:
    every = [(source, place) for source, each in enumerate(sizes) for place in range(len(each))]
    return as_they_come(sizes, sorted(every, key=lambda at: (at[1] + 1) * sizes[at[0]][at[1]]), room)


def equal(sizes: Lists, room: int, *, pass_on: bool) -> Taken:
    taken: Taken = []
    for source, each in enumerate(sizes):
        taken += as_they_come(sizes, [(source, place) for place in range(len(each))], room // len(sizes))
    if pass_on:
        left = room - sum(sizes[source][place] for source, place in taken)
        every = [(source, place) for source, each in enumerate(sizes) for place in range(len(each))]
        taken += as_they_come(sizes, [at for at in every if at not in taken], left)
    return taken


WAYS: dict[str, Callable[[Lists, int], Taken]] = {
    "fair queue": lambda sizes, room: fair(
        sizes, [1] * len(sizes), [0] * len(sizes), room, marks(sizes), nothing(sizes)
    ),
    "fair queue, next one counted": next_counted,
    "guides, then memory": partial(one_by_one, first=0),
    "memory, then guides": partial(one_by_one, first=1),
    "equal shares": partial(equal, pass_on=False),
    "equal shares, rest passed on": partial(equal, pass_on=True),
    "in turn": in_turn,
    "by rank and size": by_rank_and_size,
}


def steps(prompts: Path, memory: Path, seed: int) -> list[tuple[int, str, bool]]:
    """For each budget and way, whether both needs of each step were met."""
    sys.path[:0] = [str(prompts / "src"), str(memory / "src"), str(memory)]
    from agent_memory.api import HERE, size
    from agent_memory.standin import InMemory
    from prompteng.choose import choose
    from prompteng.split import split_text

    from bench import histories, run, ways  # type: ignore[attr-defined]

    labelled, name = prompts / "tests" / "choosing", ("lockers", "library")[seed % 2]
    guide = split_text((labelled / f"{name}.md").read_text("utf-8"), name, f"{name}.md")
    rows = [row for row in json.loads((labelled / f"{name}.json").read_text("utf-8")) if row["needs"]]
    history = histories.make(100 + seed)
    store = ways.Store(InMemory)
    store.learn(history)
    questions, chance = list(history.questions), random.Random(seed)
    chance.shuffle(questions)
    chance.shuffle(rows)
    found: list[tuple[int, str, bool]] = []
    for row, question in zip(rows, questions, strict=False):
        parts = [each.prompt for each in choose(guide, row["message"], budget=10**7, limit=20).used]
        items = store._memory.recall(question.text, 6000, HERE).items
        sizes = [[size(part.body) for part in parts], [item.size for item in items]]
        for budget in BUDGETS:
            for way, share in WAYS.items():
                taken = share(sizes, budget)
                assert sum(sizes[source][place] for source, place in taken) <= budget
                have = {title for source, place in taken if source == 0 for title in sections(parts[place])}
                text = "\n".join(items[place].text for source, place in sorted(taken) if source == 1)
                answered = run.right(run.careful(history, question, text), question)
                found.append((budget, way, set(row["needs"]) <= have and answered))
    return found


def sections(part: Any) -> set[str]:
    return {line[4:] for line in part.body.splitlines() if line.startswith("### ")} or {part.topic}


def main(prompts: str, memory: str, first: str = "10", last: str = "26") -> None:
    with ProcessPoolExecutor() as pool:
        parts = list(pool.map(partial(steps, Path(prompts), Path(memory)), range(int(first), int(last))))
    every = [each for part in parts for each in part]
    print(f"{len(every) // len(WAYS) // len(BUDGETS)} steps; both needs met, by budget in tokens")
    print(f"{'':30}" + "".join(f"{budget:>8}" for budget in BUDGETS))
    met = {(b, way): [ok for budget, name, ok in every if (budget, name) == (b, way)] for b in BUDGETS for way in WAYS}
    for way in WAYS:
        print(f"{way:30}" + "".join(f"{sum(met[b, way]) / len(met[b, way]):>8.1%}" for b in BUDGETS))
    # The steps of one seed share a guide and a history, so whole seeds are drawn, and not single steps.
    print("\nfair queue compared with the others, in points, with the middle 95% of 1000 draws of whole seeds")
    chance = random.Random(1)
    for way in list(WAYS)[1:]:
        said = []
        for budget in BUDGETS:
            seeds = [
                [ok * ((name == "fair queue") - (name == way)) for b, name, ok in part if b == budget] for part in parts
            ]
            draws = sorted(sum(map(sum, chance.choices(seeds, k=len(seeds)))) for _ in range(1000))
            points = 100 / len(met[budget, way])  # each seed has as many steps
            said.append(f"{points * sum(map(sum, seeds)):+.1f} [{points * draws[25]:+.1f}, {points * draws[975]:+.1f}]")
        print(f"{way:30}" + "".join(f"{each:>22}" for each in said))


if __name__ == "__main__":
    main(*sys.argv[1:])
