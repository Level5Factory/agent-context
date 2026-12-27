"""Requests and answers as JSON: what is refused, and that the schemas say the same as the code."""

import copy
import json
import random
from typing import Any

import pytest
from jsonschema import Draft202012Validator

from agent_context.packing import pack
from agent_context.pieces import Wrong
from agent_context.readers import answer
from agent_context.wire import as_data, reply, schema

REQUEST = Draft202012Validator(json.loads(schema("request")))
ANSWER = Draft202012Validator(json.loads(schema("answer")))
RECALLED = {
    "items": [
        {"entry": {"id": "deploy-day", "type": "Decision"}, "text": "Deploys happen on Tuesday.", "size": 9},
        {"id": "own", "text": "An id of its own.", "score": 0.3},
    ],
    "left_out": 2,
    "partial": True,
}
GOOD: dict[str, Any] = {
    "budget": 200,
    "sources": [
        {"name": "guides", "rules": True, "pieces": [{"id": "a", "text": "Do it.", "must": True}], "share": 2.5},
        {"name": "memory", "answer": RECALLED, "best": "last", "whole": True, "share": 1},
        {"name": "wiki", "problem": "it is down", "left_out": 0, "rules": False},
        {"name": "empty", "pieces": []},
    ],
    "seen": {"memory/old": "i0123456789abcdef", "about": "info"},
}


def test_a_good_request() -> None:
    REQUEST.validate(GOOD)
    given = reply(json.dumps(GOOD))
    ANSWER.validate(given)
    assert given["v"] == 1 and given["budget"] == 200 and given["complete"]
    assert given["given"] == ["guides/a", "memory/deploy-day", "memory/own"]
    assert given["problems"] == {"wiki": "it is down"} and "2 from memory" in given["text"]
    assert given["ended"] == [], "memory left something out, so nothing is known to have ended"
    again = reply(json.dumps(GOOD | {"seen": given["seen"]}))
    ANSWER.validate(again)
    assert again["given"] == []


def test_the_text_of_an_episode_depends_on_the_question() -> None:
    def asked(*texts: str) -> Any:
        return answer("memory", {"items": [{"entry": {"id": "e1", "type": "Episode"}, "text": text} for text in texts]})

    one, other = asked("It built the first part."), asked("It ran the tests.")
    second = pack([other], 500, seen=pack([one], 500).seen)
    assert len(second.given) == 1 and "changed" not in second.text, "both parts hold"
    assert pack([one], 500, seen=second.seen).text == ""


@pytest.mark.parametrize(
    ("text", "says"),
    [
        ("", "not JSON"),
        pytest.param("[" * 200_000, "not JSON|brackets", id="many brackets"),  # Windows takes no name as long as that
        ("[]", "an object"),
        ("{}", "needs `budget`"),
        ('{"budget": 1}', "needs `sources`"),
        ('{"budget": NaN, "sources": []}', "NaN is not a number"),
        ('{"budget": true, "sources": []}', "`budget` of the request has to be a whole number"),
        ('{"budget": 1.5, "sources": []}', "a whole number"),
        ('{"budget": 0, "sources": []}', "1 or more"),
        ('{"budget": 9, "sources": {}}', "a list"),
        ('{"budget": 9, "sources": [], "sorces": []}', "'sorces', which is not one of"),
        ('{"budget": 9, "sources": [], "seen": {"x": "y"}}', "`seen` is not what"),
        ('{"budget": 9, "sources": [], "seen": {"x/a": 1}}', "`seen` is not what"),
        ('{"budget": 9, "sources": [3]}', "source 1 has to be an object"),
        ('{"budget": 9, "sources": [{"pieces": []}]}', "source 1 needs `name`"),
        ('{"budget": 9, "sources": [{"name": "a"}]}', "no `pieces`, no `answer`, and no `problem`"),
        ('{"budget": 9, "sources": [{"name": "a", "problem": ""}]}', "no `pieces`"),
        ('{"budget": 9, "sources": [{"name": "a", "pieces": [], "share": "2"}]}', "`share` of .* a number"),
        ('{"budget": 9, "sources": [{"name": "a", "pieces": [], "share": true}]}', "`share` of .* a number"),
        ('{"budget": 9, "sources": [{"name": "a", "pieces": [], "rules": 1}]}', "true or false"),
        ('{"budget": 9, "sources": [{"name": "a", "pieces": [{"id": "b"}]}]}', "piece 1 of .* needs `text`"),
        ('{"budget": 9, "sources": [{"name": "a", "pieces": [{"id": "b", "text": "\\ud800"}]}]}', "half a letter"),
        ('{"budget": 9, "sources": [{"name": "a", "answer": {}, "left_out": 1}]}', "its `left_out` has to be in there"),
        ('{"budget": 9, "sources": [{"name": "a", "answer": {}}]}', "no list of `items` or `entries`"),
        ('{"budget": 9, "sources": [{"name": "a", "answer": {"items": [], "entries": []}}]}', "both"),
        ('{"budget": 9, "sources": [{"name": "a", "answer": {"items": [{"text": "x"}]}}]}', "an `id`"),
        (
            '{"budget": 9, "sources": [{"name": "a", "answer": {"items": [{"id": "b", "text": ""}]}}]}',
            "answer of a: the",
        ),
        (
            '{"budget": 9, "sources": [{"name": "a", "pieces": [{"id": "b", "text": ""}]}]}',
            "source 'a': the piece b has",
        ),
        ('{"budget": 9, "sources": [{"name": "a", "answer": {"items": ["x"]}}]}', "an `id`"),
        ('{"budget": 9, "sources": [{"name": "a", "answer": {"items": [], "left_out": "3"}}]}', "a whole number"),
        ('{"budget": 9, "sources": [{"name": "a", "answer": {"items": [], "problem": null}}]}', "a text"),
    ],
)
def test_what_is_refused(text: str, says: str) -> None:
    with pytest.raises(Wrong, match=says):
        reply(text)


def test_the_form_of_agent_knowledge() -> None:
    entry = {
        "id": "/claims/cache",
        "holds": True,
        "tokens": 9,
        "text": "[/claims/cache] It takes 512 tokens.\n(read; holds)",
    }
    found = {
        "entries": [entry],
        "left_out": [entry | {"id": "/claims/other", "text": ""}],
        "nearest": [],
        "problem": "",
    }
    source = answer("knowledge", found)
    assert [piece.id for piece in source.pieces] == ["/claims/cache"] and source.left_out == 1
    assert '<info id="knowledge//claims/cache">' in pack([source], 200).text
    nothing = found | {"entries": [], "left_out": [], "nearest": [entry]}
    assert answer("knowledge", nothing).pieces == (), "what may be about something else is not passed on"


def test_a_tool_that_could_not_look() -> None:
    source = answer("memory", {"problem": "the folder is locked"})
    assert source.problem == "the folder is locked" and source.pieces == ()


def spoil(chance: random.Random, value: Any) -> Any:
    """The same data with one thing changed somewhere."""
    others = [None, True, 0, -1, 1.5, "", " ", "a/b", "x", [], {}, [1], {"id": "z", "text": "t"}]
    if isinstance(value, dict) and value and chance.random() < 0.9:
        name = chance.choice(sorted(value))
        what = chance.random()
        if what < 0.1:
            return {each: inner for each, inner in value.items() if each != name}
        if what < 0.2:
            return value | {chance.choice(["must", "problem", "pieces", "answer", "other"]): chance.choice(others)}
        return value | {name: spoil(chance, value[name])}
    if isinstance(value, list) and value and chance.random() < 0.9:
        place = chance.randrange(len(value))
        return [*value[:place], spoil(chance, value[place]), *value[place + 1 :]]
    return chance.choice(others)


def test_the_schema_and_the_code_agree() -> None:
    chance, good, bad = random.Random(1), 0, 0
    for _ in range(3000):
        request = spoil(chance, copy.deepcopy(GOOD))
        for _ in range(chance.randint(0, 1)):
            request = spoil(chance, request)
        try:
            given = reply(json.dumps(request))
        except Wrong as error:
            bad += 1
            # What a schema can't say, or what it leaves to the tool that gave the answer
            beyond = (
                "two sources",
                "two pieces",
                "the answer of",
                "the items of",
                "`seen` is not",
                "so its `",
                "no `pieces`",
            )
            assert not REQUEST.is_valid(request) or any(each in str(error) for each in beyond), (request, error)
        else:
            good += 1
            REQUEST.validate(request)
            ANSWER.validate(given)
    assert good > 200 and bad > 200


def test_the_answer_is_json() -> None:
    packed = pack([answer("memory", RECALLED)], 100)
    assert json.loads(json.dumps(as_data(packed))) == json.loads(json.dumps(as_data(packed), ensure_ascii=False))
