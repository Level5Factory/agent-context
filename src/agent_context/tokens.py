"""How many tokens a text takes, before any model has read it.

Each vendor cuts a text in its own way, and not all of them say how.  So this counts what most of them cut apart, and
rather too much than too little.  How far it is off is measured in docs/EVIDENCE.md.
"""

import re

_LETTERS = 3  # a word takes one token, and one more for each three letters after the first
_SPACES = 16  # a row of spaces takes one token for so many
_WORD = re.compile(r"[A-Z]?[a-z]+|[A-Z]+")
_SINGLE = re.compile(r"[\x00-\x08\x0b-\x1f!-@\[-`{-\x7f]")  # digits and signs, each a token by itself
_BREAKS = re.compile(r"\n+")
_GAPS = re.compile(r" {2,}|\t{2,}|(?<=[ \t])[ \t]")  # a row of one kind, or a change from one to the other
_OTHERS = (
    (re.compile("[\x80-\u07ff]"), 1),
    (re.compile("[\u0800-\uffff]"), 2),
    (re.compile("[\U00010000-\U0010ffff]"), 3),
)


def estimate(text: str) -> int:
    """About how many tokens a text takes at most.  A vendor's own count is better, where there is one."""
    count = sum(1 + (len(word) - 1) // _LETTERS for word in _WORD.findall(text))
    count += len(_SINGLE.findall(text)) + len(_BREAKS.findall(text))
    count += sum(1 + len(gap) // _SPACES for gap in _GAPS.findall(text))
    return count + sum(weight * len(letters.findall(text)) for letters, weight in _OTHERS)
