"""The command, as another program starts it."""

import json
import subprocess
import sys
from pathlib import Path

from agent_context import __version__

REQUEST = {
    "budget": 300,
    "sources": [{"name": "notes", "pieces": [{"id": "größe", "text": "Schöne Grüße 数据 🙂\r\nfertig"}]}],
}

HUGE = b'{"budget": 9, "sources": [{"name": "a", %s, "pieces": [{"id": "b", "text": "One, two, three."}]}]}'


def run(*arguments: str, given: bytes = b"") -> tuple[int, str, str]:
    done = subprocess.run([sys.executable, "-m", "agent_context", *arguments], input=given, capture_output=True)
    return done.returncode, done.stdout.decode("utf-8"), done.stderr.decode("utf-8", "replace")


def test_pack(tmp_path: Path) -> None:
    file = tmp_path / "request.json"
    file.write_bytes(json.dumps(REQUEST, ensure_ascii=False).encode())
    code, out, err = run("pack", str(file))
    assert (code, err) == (0, "")
    answer = json.loads(out)
    assert "Schöne Grüße 数据 🙂\r\nfertig" in answer["text"] and out.count("\n") == 1
    assert run("pack", given=file.read_bytes()) == (code, out, err)
    assert run("pack", "-", given=b"\xef\xbb\xbf" + file.read_bytes()) == (code, out, err)
    assert run("pack", "--text", str(file)) == (0, answer["text"] + "\n", "")


def test_nothing_new_prints_nothing() -> None:
    assert run("pack", "--text", given=b'{"budget": 9, "sources": []}') == (0, "", "")


def test_what_must_come_and_does_not(tmp_path: Path) -> None:
    piece = {"id": "a", "text": "word " * 99, "must": True}
    code, out, err = run(
        "pack", given=json.dumps({"budget": 50, "sources": [{"name": "b", "pieces": [piece]}]}).encode()
    )
    assert (code, err) == (1, "") and json.loads(out)["complete"] is False


def test_what_is_wrong(tmp_path: Path) -> None:
    for arguments, given, says in (
        (["pack"], b"{", "the request is not JSON"),
        (["pack"], b"\xff", "utf-8"),
        (["pack"], HUGE % b'"left_out": 1000000000', "from 0 to 999999999"),
        (["pack"], HUGE % (b'"left_out": ' + b"9" * 4301), "limit"),
        (["pack"], HUGE % (b'"share": ' + b"9" * 400), "too large"),
        (["pack"], b'{"budget": 9, "sources": [], "seen": {"a/\\ud800": "x"}}', "surrogates"),
        (["pack", str(tmp_path / "none.json")], b"", "none.json"),
        (["pack", str(tmp_path)], b"", ""),
        (["schema", "other"], b"", "invalid choice"),
        ([], b"", "required"),
    ):
        code, out, err = run(*arguments, given=given)
        assert (code, out) == (2, "") and says in err and "Traceback" not in err


def test_the_other_commands() -> None:
    assert run("size", given=b"Two words.") == (0, "4\n", "")
    assert json.loads(run("schema", "request")[1])["required"] == ["budget", "sources"]
    assert json.loads(run("schema", "answer")[1])["properties"]["v"] == {
        "const": 1,
        "description": "The version of this form.",
    }
    assert run("--version")[1].strip() == __version__
