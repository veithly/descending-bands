# descending-bands

Choose batches of distinct integer values from an ordered stream of rows.
Supply the requested batch sizes in order. Select at most one batch per row,
skip any rows, and keep every later batch strictly below every earlier one.

A scheduler can use this to reserve decreasing priority bands while skipping
unsuitable time slots. Taking the first eligible slot can leave no room for the
next batch, even when a valid schedule exists.

Python 3.10 or later. Standard library only. Place `descending_bands.py` next
to your code.

```pycon
>>> from descending_bands import descending_bands
>>> descending_bands([[0, 1], [10, 8], [7, 6]], [2, 2])
(Band(row=1, values=(8, 10)), Band(row=2, values=(6, 7)))
>>> descending_bands([[4], [4]], [1, 1]) is None
True
>>> descending_bands([], [])
()

```

The result uses zero-based row indices and sorted tuples of selected values.
Duplicates in one row count only once. Sizes must be strictly positive
integers. Values may be negative; booleans are not accepted as integers.
The function stops at the first feasible ending row. Any unread rows are
left untouched. A result of `None` means there was no valid selection.

For each number of completed batches, only the greatest attainable minimum
of the last batch matters: it leaves every option available to a smaller
minimum. For a given upper bound, the largest legal values in a row attain
the best minimum. Updating these states from high to low lets each row
participate at most once. Predecessor links retain the witness.

For R rows with up to W entries and B batches, the algorithm sorts each row
and performs at most R × B binary searches. Accepted updates also copy the
selected values. It stores a current row and at most B paths of length B,
rather than retaining every row.

Run `python -m unittest -v` and `python -m doctest README.md`. The tests include
2,560 exhaustive small cases and 2,500 seeded comparisons to brute force.

MIT license.
