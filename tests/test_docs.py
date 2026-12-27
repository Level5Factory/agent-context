"""What the documents show is what happens."""

import json
import re
import subprocess
import sys
from pathlib import Path

from agent_context.packing import pack
from agent_context.wire import reply, schema
from tests.test_sessions import FAULTS, explore

ROOT = Path(__file__).parent.parent
README = (ROOT / "README.md").read_text("utf-8")
PLAN = (ROOT / "docs" / "PLAN.md").read_text("utf-8")


def block(kind: str) -> str:
    return README.partition(f"```{kind}\n")[2].partition("\n```")[0]


def test_the_example() -> None:
    answer = reply(json.dumps(json.loads(block("json"))))
    assert answer["text"] == block("text") and answer["complete"]


def test_the_example_in_python() -> None:
    subprocess.run([sys.executable, "-c", block("python")], check=True)


def test_every_word_of_the_table_is_in_the_schema() -> None:
    named = set(re.findall(r"`(\w+)`", README.partition("| What you can say")[2].partition("\n\n")[0]))
    source = json.loads(schema("request"))["$defs"]["source"]["properties"]
    assert set(source) - {"name"} <= named


def test_the_numbers_of_the_plan() -> None:
    states, steps = explore(pack)
    assert f"{states} states, {steps:,} steps, 0 faults" in PLAN and f"| {len(FAULTS)} found |" in PLAN
    assert f"{states} states and {steps:,} steps" in (ROOT / "docs" / "EVIDENCE.md").read_text("utf-8")


def test_links_between_the_files() -> None:
    for path in (ROOT / "README.md", ROOT / "AGENTS.md", *(ROOT / "docs").glob("*.md")):
        for file, heading in re.findall(r"\]\((?!http)([^)#]*)#?([^)]*)\)", path.read_text("utf-8")):
            target = (path.parent / file) if file else path
            assert target.exists(), f"{path.name} points to {file}"
            if heading:
                lines = re.findall(r"^#+ (.+)$", target.read_text("utf-8"), re.MULTILINE)
                assert heading in {re.sub(r"[^\w -]", "", line).lower().replace(" ", "-") for line in lines}, heading
