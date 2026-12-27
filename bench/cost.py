"""What one use costs on this machine: time and memory, for the command and for a call from Python.

    python bench/cost.py [COMMAND]

COMMAND is the installed `agent-context`.  Without it, the package is started as `python -m agent_context`.
"""

import json
import subprocess
import sys
import time
from collections.abc import Callable, Sequence
from statistics import median
from typing import Any

from agent_context.wire import reply


def request(pieces: int, budget: int, letters: int = 530, must: bool = False) -> str:
    text = "some words about it. " * (letters // 21)
    sources = [
        {
            "name": name,
            "pieces": [{"id": f"p{at}", "text": f"{name} {at} {text}", "must": must} for at in range(pieces // 2)],
        }
        for name in ("one", "other")
    ]
    return json.dumps({"budget": budget, "sources": sources})


def timed(work: Callable[[], Any], times: int) -> str:
    """The median, in milliseconds."""
    took = []
    for _ in range(times):
        started = time.perf_counter()
        work()
        took.append(time.perf_counter() - started)
    return f"{1000 * median(took):7.1f} ms"


def main(command: Sequence[str], times: int = 15) -> None:
    print("Python alone            ", timed(lambda: subprocess.run([sys.executable, "-c", ""], check=True), times))
    for pieces, budget in ((10, 4000), (50, 4000), (500, 4000)):
        given = request(pieces, budget)

        def start(given: str = given) -> None:
            subprocess.run([*command, "pack"], input=given, stdout=subprocess.DEVNULL, text=True, check=True)

        print(f"{pieces:3} pieces, the command  ", timed(start, times))
        print(f"{pieces:3} pieces, from Python  ", timed(lambda given=given: reply(given), times))  # type: ignore[misc]
    print("200 pieces of 700 letters", timed(lambda: reply(request(200, 20_000, 700)), times), "from Python")
    half = reply(request(1000, 10**9))["size"] // 2
    print("1000 that must come, half", timed(lambda: reply(request(1000, half, must=True)), times), "from Python")
    if sys.platform == "linux":  # others have no such count, or count in other units
        import resource

        print(f"at most {resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024} MB for the command")


if __name__ == "__main__":
    main(sys.argv[1:] or [sys.executable, "-m", "agent_context"])
