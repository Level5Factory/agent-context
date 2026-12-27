"""What can be packed: pieces of text, each from a source that has a name."""

import math
import re
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Literal

Best = Literal["first", "last"]
_NAME = re.compile(r"[^\s\x00-\x1f\x7f-\x9f\u2028\u2029\ud800-\udfff]{1,300}")
_BROKEN = re.compile("[\ud800-\udfff]")
_TOO_MANY = 10**9  # a number has to be short enough to be written into the text
_TAKES = "it takes 1 to 300 letters or signs, no space"


class Wrong(ValueError):
    """What was asked can't be done, and why."""


@dataclass(frozen=True, kw_only=True)
class Piece:
    """A text that goes into the prompt whole, or not at all."""

    id: str  # what its source calls it: a name without spaces, such as a path or an address
    text: str
    must: bool = False  # the work goes wrong without it

    def __post_init__(self) -> None:
        if not _NAME.fullmatch(self.id):
            raise Wrong(f"{self.id[:60]!r} can't be the id of a piece: {_TAKES}, and no half letter")
        if not self.text.strip():
            raise Wrong(f"the piece {self.id} has no text")
        if _BROKEN.search(self.text):
            raise Wrong(f"the text of the piece {self.id} holds half a letter, so it can't be written as UTF-8")


@dataclass(frozen=True, kw_only=True)
class Source:
    """Where pieces come from, such as a memory, a folder of rules or the output of a tool."""

    name: str
    pieces: tuple[Piece, ...] = ()  # in the order in which they are to be read
    rules: bool = False  # whether the agent has to follow what they say; else they are information
    share: float = 1  # of the room, compared with the other sources.  It is no upper limit
    best: Best = "first"  # the end of the list where the most useful pieces are
    whole: bool = False  # these are all that hold now, so what the agent has beside them holds no more
    problem: str = ""  # why the source could not look, or not everywhere
    left_out: int = 0  # how many more the source had, and did not give

    def __post_init__(self) -> None:
        object.__setattr__(self, "pieces", tuple(self.pieces))  # else the first look would use up a generator
        if not _NAME.fullmatch(self.name) or "/" in self.name:
            raise Wrong(f"{self.name[:60]!r} can't be the name of a source: {_TAKES}, no slash, and no half letter")
        if not (math.isfinite(self.share) and self.share > 0):
            raise Wrong(f"the share of {self.name} has to be a number above 0")
        if self.best not in ("first", "last"):
            raise Wrong(f"the best pieces of {self.name} are first or last, not {self.best!r}")
        if not 0 <= self.left_out < _TOO_MANY:
            raise Wrong(f"what {self.name} left out has to be a number from 0 to {_TOO_MANY - 1}")
        if _BROKEN.search(self.problem):
            raise Wrong(f"the problem of {self.name} holds half a letter, so it can't be written as UTF-8")
        _once((piece.id for piece in self.pieces), f"{self.name} has two pieces with the id")


def check(sources: Iterable[Source]) -> tuple[Source, ...]:
    """The sources, if each has a name of its own."""
    known = tuple(sources)
    _once((source.name for source in known), "there are two sources with the name")
    return known


def _once(names: Iterable[str], wrong: str) -> None:
    seen: set[str] = set()
    for name in names:
        if name in seen:
            raise Wrong(f"{wrong} {name}")
        seen.add(name)
