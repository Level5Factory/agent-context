"""How far estimates of tokens are off, against real tokenizers.

    python bench/tokens.py TOKENIZERS [TEXTS]

TOKENIZERS is a folder with files as Hugging Face has them, each `tokenizer.json` under a name of its own.  TEXTS is a
folder with a folder for each kind of text, such as a language.  Kinds that can be made up here come in any case.
Needs `pip install "tokenizers<1"`.

For the table in docs/EVIDENCE.md, the tokenizers were these on Hugging Face, with the start of the SHA-256 of the file:
Qwen/Qwen3-8B aeb13307a71a, deepseek-ai/DeepSeek-V3 621ac2e32d0d, zai-org/GLM-4.6 934066501641,
openai/gpt-oss-20b 0614fe83cada, mistralai/Mistral-Nemo-Instruct-2407 e11c71726323 and
Xenova/claude-tokenizer c241737df24b.  TEXTS had four folders with files of the `udhr2` data of NLTK:
english: eng.  latin: ces dan deu_1901 fin fra hun ind ita nld pol por_BR ron spa swe swh tur vie.
other: arb ben cmn_hans cmn_hant ell_monotonic heb hin jpn kor pes_1 rus tam tha ukr urd.  rare: 355 of the others.
Python was 3.13.18.  Another version has another standard library, and so gives slightly other numbers.
"""

import base64
import hashlib
import json
import random
import sys
import sysconfig
import uuid
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path

from agent_context.tokens import estimate

ESTIMATES: dict[str, Callable[[str], float]] = {
    "this package": estimate,
    "bytes / 3": lambda text: len(text.encode()) / 3,
    "characters / 4": lambda text: len(text) / 4,
}


def made_up(chance: random.Random, number: int) -> dict[str, list[str]]:
    """Kinds of text that tools print."""
    kinds: dict[str, list[str]] = {name: [] for name in ("json", "log lines", "hashes and ids", "base64", "numbers")}
    for _ in range(number):
        rows = [
            {
                "id": chance.randrange(10**6),
                "name": chance.choice(["pump", "valve", "gate", "relay"]) + str(chance.randrange(99)),
                "ok": chance.random() < 0.5,
                "load": round(chance.random() * 100, 3),
                "at": f"2026-12-{chance.randrange(1, 29):02}T{chance.randrange(24):02}:{chance.randrange(60):02}:07Z",
            }
            for _ in range(chance.randrange(3, 40))
        ]
        kinds["json"].append(json.dumps(rows, indent=chance.choice([None, 2])))
        kinds["log lines"].append("\n".join(f"{row['at']} app[{row['id']}]: took {row['load']} ms" for row in rows))
        ids = [hashlib.sha256(str(row).encode()).hexdigest() for row in rows]
        kinds["hashes and ids"].append("\n".join([*ids, str(uuid.UUID(int=chance.getrandbits(128)))]))
        kinds["base64"].append(base64.b64encode(chance.randbytes(chance.randrange(80, 2500))).decode())
        kinds["numbers"].append("\n".join(f"{chance.gauss(0, 1000):.4f},{chance.gauss(0, 9):.4f}" for _ in rows))
    return kinds


def cut(chance: random.Random, texts: Sequence[str], number: int) -> list[str]:
    """Parts of 64 to 4096 characters."""
    parts = []
    for text in chance.choices([text for text in texts if text.strip()], k=number):
        size = int(2 ** chance.uniform(6, 12))
        start = chance.randrange(max(1, len(text) - size))
        parts.append(text[start : start + size])
    return [part for part in parts if part.strip()]


def off(real: Mapping[str, Sequence[int]], guessed: Sequence[float]) -> tuple[float, float, str]:
    """Real tokens for each estimated one: the median, and the 99th percentile of the worst tokenizer, with its name."""
    ratios = {name: sorted(a / max(b, 1) for a, b in zip(each, guessed, strict=True)) for name, each in real.items()}
    high = {name: each[int(0.99 * (len(each) - 1))] for name, each in ratios.items()}
    worst = max(high, key=lambda name: high[name])
    every = sorted(ratio for each in ratios.values() for ratio in each)
    return every[len(every) // 2], high[worst], worst


def main(tokenizers: str, texts: str = "") -> None:
    from tokenizers import Tokenizer

    chance = random.Random(20261227)
    kinds = made_up(chance, 150)
    code = [path.read_text("utf-8", "replace") for path in sorted(Path(sysconfig.get_path("stdlib")).glob("*.py"))]
    kinds["python"] = cut(chance, code, 300)
    for folder in sorted(Path(texts).iterdir()) if texts else []:
        files = [path.read_text("utf-8", "replace") for path in sorted(folder.iterdir()) if path.is_file()]
        kinds[folder.name] = cut(chance, files, 300)
    known = {path.stem: Tokenizer.from_file(str(path)) for path in sorted(Path(tokenizers).glob("*.json"))}
    for kind, parts in kinds.items():
        real = {
            name: [len(one.encode(part, add_special_tokens=False).ids) for part in parts] for name, one in known.items()
        }
        for name, guess in ESTIMATES.items():
            middle, high, worst = off(real, [guess(part) for part in parts])
            print(f"{kind:24} {name:16} median {middle:5.2f}   99th percentile {high:5.2f} ({worst})")


if __name__ == "__main__":
    main(*sys.argv[1:])
