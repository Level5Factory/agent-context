"""Sharing by turns keeps its promises for every small case."""

from itertools import permutations, product

from agent_context.sharing import fair

LISTS = [sizes for length in range(4) for sizes in product((1, 2, 4), repeat=length)]


def test_every_small_case() -> None:
    cases = 0
    texts = [[(source, place) for place in range(3)] for source in (0, 1)]
    for sizes in product(LISTS, repeat=2):
        for shares, had, room in product(((1, 1), (2, 1), (1, 2)), ((0, 0), (0, 3)), (0, 1, 3, 5, 7, 20)):
            cases += 1
            taken = fair(sizes, shares, had, room, texts, [[0] * 3] * 2)
            assert len(set(taken)) == len(taken)
            for source in (0, 1):
                places = [place for each, place in taken if each == source]
                assert places == sorted(places), "the most useful first"
            left, got, at = room, list(had), [0, 0]
            for source, place in taken:
                size = sizes[source][place]
                assert all(each > left for each in sizes[source][at[source] : place]), "only what doesn't fit is passed"
                other = 1 - source
                if any(each <= left for each in sizes[other][at[other] :]):
                    mine, others = got[source] / shares[source], got[other] / shares[other]
                    assert mine <= others, "the one that had less is next"
                    assert mine < others or shares[source] >= shares[other], "or the one with the larger share"
                left -= size
                got[source] += size
                at[source] = place + 1
            assert left >= 0
            rest = [size for source in (0, 1) for size in sizes[source][at[source] :]]
            assert all(size > left for size in rest), "no room is lost while something fits"
    assert cases > 30_000


def test_a_text_that_two_sources_have_is_taken_once() -> None:
    cases = 0
    for sizes in product((1, 2), repeat=3):  # of the texts a, b and c
        for left, right in product((x for n in range(4) for x in permutations("abc", n)), repeat=2):
            for room, had in product((0, 2, 4, 20), ((0, 0), (0, 3))):
                cases += 1
                lists = [left, right]
                lengths = [[sizes["abc".index(text)] for text in each] for each in lists]
                taken = [
                    lists[source][place] for source, place in fair(lengths, [1, 1], had, room, lists, [[0] * 3] * 2)
                ]
                assert len(set(taken)) == len(taken)
                used = sum(sizes["abc".index(text)] for text in taken)
                assert used <= room
                assert all(used + sizes["abc".index(text)] > room for text in {*left, *right} - {*taken})
    assert cases > 10_000


def test_what_the_first_piece_of_a_kind_costs_is_paid_once() -> None:
    def taken(room: int) -> list[tuple[int, int]]:
        return fair([[2, 2], [4, 4]], [1, 1], [0, 0], room, [["a", "b"], ["c", "d"]], [[3, 3], [0, 0]])

    assert taken(4) == [(1, 0)], "a piece without that cost still fits"
    assert taken(5) == [(0, 0)]
    assert taken(10) == [(0, 0), (1, 0)] and taken(11) == [(0, 0), (1, 0), (0, 1)]
    assert taken(15) == [(0, 0), (1, 0), (0, 1), (1, 1)], "it doesn't count for the share"
