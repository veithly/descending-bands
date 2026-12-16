"""Find exactly sized, strictly separated selections from ordered rows."""
from bisect import bisect_left
from typing import Iterable, NamedTuple, Optional


class Band(NamedTuple):
    """A zero-based source row and its selected, increasing values."""

    row: int
    values: tuple[int, ...]


class _Path(NamedTuple):
    band: Band
    previous: Optional["_Path"]


def _integer(x: int) -> int:
    if not isinstance(x, int) or isinstance(x, bool):
        raise TypeError("expected an integer, not a boolean or non-integer")
    return x


def descending_bands(
    rows: Iterable[Iterable[int]], sizes: Iterable[int]
) -> Optional[tuple[Band, ...]]:
    """Choose one later row per size, with each band below its predecessor.

    Values in a row are interpreted as a set, not as a multiset. Rows can
    be skipped but never reused. Return None iff selection is impossible.
    Stop reading rows as soon as a solution has been obtained.
    """
    wanted = tuple(_integer(size) for size in sizes)
    if any(size <= 0 for size in wanted):
        raise ValueError("band sizes must be positive")
    count = len(wanted)
    if not count:
        return ()
    paths: list[Optional[_Path]] = [None] * (count + 1)
    for row_index, source in enumerate(rows):
        row = sorted({_integer(x) for x in source})
        # Descending iteration prevents reuse of the current row.
        for j in range(min(row_index, count - 1), -1, -1):
            prior = paths[j]
            if j and prior is None:
                continue
            stop = len(row) if prior is None else bisect_left(row, prior.band.values[0])
            start = stop - wanted[j]
            if start < 0:
                continue
            old = paths[j + 1]
            if old is not None and old.band.values[0] >= row[start]:
                continue
            link = _Path(Band(row_index, tuple(row[start:stop])), prior)
            paths[j + 1] = link
            if j + 1 == count:
                answer = []
                while link is not None:
                    answer.append(link.band)
                    link = link.previous
                return tuple(reversed(answer))
    return None
