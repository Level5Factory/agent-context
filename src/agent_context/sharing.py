"""Shares the room of a prompt among several sources.

The scores of two sources can't be compared, because each counts in its own way.  So none are asked for: each source
says only which of its pieces are the most useful, and gets room in turn.  The next piece always comes from the source
that has had the least for its share, and of two that have had the same, from the one with the larger share.  Networks
share a line in the same way, where it is called fair queueing.  A share is no upper limit: how long the next piece is
makes no difference, so one long piece can take more than the share of its source.
"""

from collections.abc import Hashable, Sequence


def fair(
    sizes: Sequence[Sequence[int]],
    shares: Sequence[float],
    had: Sequence[int],
    room: int,
    texts: Sequence[Sequence[Hashable]],
    first: Sequence[Sequence[int]],
) -> list[tuple[int, int]]:
    """Which pieces to take, each as the number of its source and its place there, in the order of taking.

    `sizes` holds the sizes of the pieces of each source, the most useful first, and `had` what each has got already.
    A piece that doesn't fit is passed over, and the smaller ones after it still get their chance.  `texts` says which
    pieces are the same, and only the first of them that gets its turn is taken.  `first` holds what a piece takes
    beside its size, as long as no other with such a cost has been taken.  It counts for the room, not for the share.
    """
    got, at = list(had), [0] * len(sizes)
    taken: list[tuple[int, int]] = []
    known: set[Hashable] = set()
    paid = False

    def cost(source: int) -> int:
        return sizes[source][at[source]] + (0 if paid else first[source][at[source]])

    while True:
        waiting = []
        for source, each in enumerate(sizes):
            while at[source] < len(each) and (cost(source) > room or texts[source][at[source]] in known):
                at[source] += 1  # there is never more room later on
            if at[source] < len(each):
                waiting.append((got[source] / shares[source], -shares[source], source))
        if not waiting:
            return taken
        source = min(waiting)[2]
        taken.append((source, at[source]))
        known.add(texts[source][at[source]])
        got[source] += sizes[source][at[source]]
        room -= cost(source)
        paid = paid or first[source][at[source]] > 0
        at[source] += 1
