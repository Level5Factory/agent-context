"""Pieces from what other tools print, so that nobody has to write them down by hand.

What is read is a list of `items` or `entries`, each with a `text` and an `id`.  An id can also stand in the item's own
`entry`.  Beside the list, `left_out` says how many more there were, or lists them, and `problem` why the tool could not
look, or not everywhere.  Nothing else is read, so a piece that must come has to be made by hand.  The recall of
agent-memory and `find --json` of agent-knowledge have this form.
"""

import hashlib
from collections.abc import Mapping
from typing import Any

from agent_context.pieces import Piece, Source, Wrong


def answer(name: str, given: Mapping[str, Any]) -> Source:
    """A source from the answer of a tool.  What the tool itself left out and could not do is kept."""
    problem, left_out = given.get("problem", ""), given.get("left_out", 0)
    if isinstance(left_out, list):
        left_out = len(left_out)
    if not isinstance(problem, str) or not isinstance(left_out, int) or isinstance(left_out, bool):
        raise Wrong(f"in the answer of {name}, `problem` has to be a text, and `left_out` a whole number or a list")
    if "items" in given and "entries" in given:
        raise Wrong(f"the answer of {name} has both `items` and `entries`, and only one of them would be read")
    items = given.get("items", given.get("entries", [] if problem else None))
    if not isinstance(items, list):
        raise Wrong(f"the answer of {name} has no list of `items` or `entries`, and no `problem` that says why")
    pieces = tuple(_piece(name, item) for item in items)
    return Source(name=name, pieces=pieces, problem=problem, left_out=left_out)


def _piece(name: str, item: Any) -> Piece:
    entry = item.get("entry") if isinstance(item, Mapping) else None
    entry = entry if isinstance(entry, Mapping) else {}
    text, id = (item.get("text"), item.get("id", entry.get("id"))) if isinstance(item, Mapping) else (None, None)
    if not isinstance(text, str) or not isinstance(id, str):
        raise Wrong(f"each of the items of {name} needs a `text`, and an `id` in it or in its `entry`")
    if entry.get("type") == "Episode":
        # It shows only the events that fit the question.  So another text is another part of it, not a newer state.
        id += "#" + hashlib.sha256(text.encode("utf-8", "replace")).hexdigest()[:8]
    try:
        return Piece(id=id, text=text)
    except Wrong as error:
        raise Wrong(f"in the answer of {name}: {error}") from None
