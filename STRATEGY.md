# Strategy

## The problem

Up to 64 mazes per test, each 2..120 rows by 2..120 columns, at most
250,000 cells per test. One line per maze: fewest 4-directional steps
from `S` to `E`, or `-1`. Every hidden test must pass under 0.75 s
(wall, Python startup included); among entries that pass all of them,
the least CPU time wins. The reference is a plain BFS (flat grid padded
with walls) at 0.09-0.21 s per hidden test on the graders.

## Whole-grid bitset BFS (the fast path)

The padded grid is a single Python integer: one bit per cell, a wall
column on each side and a wall row top and bottom. One BFS level is:

```
next = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & open & ~seen
```

a handful of C-speed big-integer ops over the entire grid at once.
No per-cell Python work, no coordinate tuples, no sets or dicts.
The open mask is built with one `bytes.translate` + one `int(..., 2)`
over the joined grid. Cost per level scales with the grid's word count,
not with the number of open cells, so wide open and random-wall mazes
run 4-9x faster than a cell-by-cell deque BFS.

## Corridor detection (the hand-off)

Bitset cost is levels x grid size, so a long winding corridor (a
serpentine maze can need 7,000+ levels on a 120x120 grid) is its worst
case, while a deque BFS walks a corridor in time proportional to the
corridor's cells. Two guards hand over to the deque:

1. **Level budget** — a bitset run stays cheaper while
   `levels < 14 * open_cells / words` (bitset ~0.017 us/word/level vs
   deque ~0.24 us/cell). Past the budget the maze is corridor-shaped.
2. **Tiny-frontier streak** — every 8th level, if the frontier holds
   4 or fewer cells twice in a row, the search is inside a corridor
   and the deque finishes it cheaper. An open search has a wide
   frontier by level 16, so this does not misfire on open mazes.

The deque fallback pre-marks walls in a bytearray (so the hot loop is
a single `if not seen[nb]` per neighbour), uses a list as the queue
with a head index, and checks `seen[E]` once per level instead of per
neighbour.

## Measured locally (Python 3.12, this VM)

| test | hybrid | plain deque BFS | speedup |
|---|---|---|---|
| practice (40 mazes, ~212k cells) | ~13 ms | ~49 ms | ~3.8x |
| open 120x120 | 1.4 ms | 6.9 ms | ~4.9x |
| serpentine 120x120 (answer 7140) | 3.9 ms | 6.6 ms | ~1.7x |
| pocket-unreachable 120x120 | 1.3 ms | 7.7 ms | ~5.9x |
| suite total (9 groups) | ~27 ms | ~94 ms | ~3.5x |

Kit grader (`grade-local`, process driver): 100/100, 3/3 public
examples pass. A 600-maze randomized differential fuzz against an
independent deque BFS oracle found 0 mismatches.

## Two bugs found while building this

1. `bytes.maketrans` maps to byte *values*: a wall table built with
   ASCII `'0'`/`'1'` (48/49, both truthy) silently breaks every
   truthiness check on the seen map. The wall table uses real 0/1
   bytes. (The open-mask table keeps ASCII digits on purpose: it
   feeds `int(..., 2)`, which parses digit characters.)
2. The deque's seen map must start all-wall: initializing it to zero
   leaves the padding border open, and BFS walks around the outside
   of the grid for a bogus shortcut.

Revision 2026-12-14: avail-mask bitset BFS (~13% faster locally, 99 vs 115 ms on 128-maze suite) and process ALL .in files instead of only the first; fuzz 0 mismatches vs oracle.

Final revision 2026-12-14 evening: main.py rewritten as authored code in this session (named helpers deque_bfs/solve_maze/solve_batch, same avail-mask algorithm), examples re-verified before submit.
