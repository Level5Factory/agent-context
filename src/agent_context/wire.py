"""Requests and answers as JSON, for programs that don't use Python.  Their form is in the folder `schemas`."""

import json
from collections.abc import Mapping
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any, NoReturn

from agent_context.packing import ABOUT, LESS, Packed, pack
from agent_context.pieces import Piece, Source, Wrong
from agent_context.readers import answer

VERSION = 1  # of the form of an answer.  It goes up when a program that reads the old form would go wrong
SCHEMAS = ("request", "answer")
_REQUEST = {"budget": int, "sources": list, "seen": dict}
_OPTIONS = {"rules": bool, "share": (int, float), "best": str, "whole": bool}
_SOURCE = {"name": str, "pieces": list, "answer": dict, "problem": str, "left_out": int, **_OPTIONS}
_PIECE = {"id": str, "text": str, "must": bool}
_KINDS = {int: "a whole number", str: "a text", bool: "true or false", list: "a list", dict: "an object"}


def reply(text: str) -> dict[str, Any]:
    """The answer to a request, both as JSON.  Raises Wrong if the request can't be understood."""
    request = _fields(_loads(text), _REQUEST, "the request", needs=("budget", "sources"))
    sources = [_source(each, f"source {number}") for number, each in enumerate(request["sources"], 1)]
    seen = request.get("seen", {})
    for name, mark in seen.items():
        if not isinstance(mark, str) or not ("/" in name or name in (ABOUT, LESS)):
            raise Wrong("`seen` is not what an earlier answer gave back")
    return {"v": VERSION, "budget": request["budget"], **as_data(pack(sources, request["budget"], seen=seen))}


def as_data(packed: Packed) -> dict[str, Any]:
    data = asdict(replace(packed, problems=dict(packed.problems), seen=dict(packed.seen)))
    return {name: list(value) if isinstance(value, tuple) else value for name, value in data.items()}


def schema(name: str) -> str:
    """The JSON Schema of a request or of an answer."""
    return (Path(__file__).parent / "schemas" / f"{name}.json").read_text("utf-8")


def _source(given: Any, where: str) -> Source:
    source = _fields(given, _SOURCE, where, needs=("name",))
    where = f"the source {source['name'][:60]!r}"
    options = {name: source[name] for name in _OPTIONS if name in source}
    if "answer" in source:
        if beside := source.keys() & {"pieces", "problem", "left_out"}:
            raise Wrong(f"{where} has an `answer`, so its `{min(beside)}` has to be in there")
        return replace(answer(source["name"], source["answer"]), **options)
    if "pieces" not in source and not source.get("problem"):
        raise Wrong(f"{where} has no `pieces`, no `answer`, and no `problem` that says why")
    pieces = [_piece(each, f"piece {number} of {where}") for number, each in enumerate(source.get("pieces", []), 1)]
    return Source(
        name=source["name"],
        pieces=tuple(pieces),
        problem=source.get("problem", ""),
        left_out=source.get("left_out", 0),
        **options,
    )


def _piece(given: Any, where: str) -> Piece:
    fields = _fields(given, _PIECE, where, needs=("id", "text"))
    try:
        return Piece(**fields)
    except Wrong as error:
        raise Wrong(f"{where}: {error}") from None


def _fields(given: Any, known: Mapping[str, Any], where: str, needs: tuple[str, ...]) -> dict[str, Any]:
    """An object, if it has what it needs and nothing that would be passed over in silence."""
    if not isinstance(given, dict):
        raise Wrong(f"{where} has to be an object")
    if unknown := [name for name in given if name not in known]:
        raise Wrong(f"{where} has {unknown[0][:60]!r}, which is not one of {', '.join(known)}")
    if missing := [name for name in needs if name not in given]:
        raise Wrong(f"{where} needs `{missing[0]}`")
    for name, value in given.items():
        kind = known[name]
        if not isinstance(value, kind) or (isinstance(value, bool) and kind is not bool):
            raise Wrong(f"`{name}` of {where} has to be {_KINDS.get(kind, 'a number')}")
    return given


def _loads(text: str) -> Any:
    try:
        return json.loads(text, parse_constant=_no_number)
    except RecursionError:
        raise Wrong("the request has too many brackets within each other") from None
    except ValueError as error:
        raise Wrong(f"the request is not JSON: {error}") from None


def _no_number(name: str) -> NoReturn:
    raise ValueError(f"{name} is not a number")
