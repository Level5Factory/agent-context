"""The command `agent-context`, for programs in any language."""

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from agent_context import __version__, wire
from agent_context.tokens import estimate

DONE, MISSING, WRONG = 0, 1, 2
_ABOUT = "Packs pieces from several sources into one text for a model, within a budget, and says what became of each."
_CODES = (
    f"The exit code is {DONE} if all went in that the agent must have, {MISSING} if some of it did not (the answer is "
    f"still printed), and {WRONG} if the request is wrong."
)


def main(arguments: Sequence[str] | None = None) -> int:
    given = _parser().parse_args(arguments)
    try:
        return int(given.run(given))
    except (ValueError, OverflowError, OSError) as error:  # Wrong is a ValueError
        print(f"agent-context: {error}", file=sys.stderr)
        return WRONG


def _pack(given: argparse.Namespace) -> int:
    answer = wire.reply(_read(given.file))
    if given.text:
        _write(answer["text"] + "\n" if answer["text"] else "")
    else:
        _write(json.dumps(answer, ensure_ascii=False) + "\n")
    return DONE if answer["complete"] else MISSING


def _size(given: argparse.Namespace) -> int:
    _write(f"{estimate(_read(given.file))}\n")
    return DONE


def _schema(given: argparse.Namespace) -> int:
    _write(wire.schema(given.name))
    return DONE


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agent-context", description=_ABOUT, epilog=_CODES)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(required=True, metavar="COMMAND")

    command = commands.add_parser("pack", help="pack what a request holds, and print the answer", epilog=_CODES)
    command.add_argument("file", nargs="?", default="-", help="the request, as JSON; standard input if left out")
    command.add_argument("--text", action="store_true", help="print only the text for the model, not the whole answer")
    command.set_defaults(run=_pack)

    command = commands.add_parser("size", help="print about how many tokens a text takes")
    command.add_argument("file", nargs="?", default="-", help="the text; standard input if left out")
    command.set_defaults(run=_size)

    command = commands.add_parser("schema", help="print the JSON Schema of a request or of an answer")
    command.add_argument("name", choices=wire.SCHEMAS)
    command.set_defaults(run=_schema)
    return parser


def _read(file: str) -> str:
    """The text of a file as UTF-8, whatever the system would take."""
    return (sys.stdin.buffer.read() if file == "-" else Path(file).read_bytes()).decode("utf-8-sig")


def _write(text: str) -> None:
    sys.stdout.buffer.write(text.encode("utf-8"))
    sys.stdout.buffer.flush()
