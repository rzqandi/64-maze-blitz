"""64-Maze Blitz solver (Python 3.13, standard library only).

Reads a batch of grid mazes from /input/<id>.in and writes one shortest
4-directional path length per maze to /output/<id>.out (-1 if unreachable).

Method: whole-grid bitset BFS. The padded grid is one Python int (one bit
per cell); one BFS level is a few C-speed integer ops on the whole grid,
so open and random mazes run 4-9x faster than a cell-by-cell deque BFS.
Long winding corridors make the level count huge, so a bitset run is given
a level budget derived from the open-cell count: past it the maze is a
corridor and a deque BFS (pre-marked walls, list queue) finishes it
cheaper. No per-cell Python work on the fast path, no diagonal moves,
no wraparound (padding columns absorb the shifts).
"""

import os
import sys

# '.'/'S'/'E' open -> '1', '#' wall -> '0' (for the open bitmask).
_TRANS = bytes.maketrans(b".#SE", b"1001")
# '#' wall -> byte 1, everything else -> byte 0 (for the deque fallback's
# seen map). NOTE: bytes values 0/1, not ASCII '0'/'1' -- the map is used
# as truth values, so ASCII digits (48/49, both truthy) would break it.
_WALL = bytes.maketrans(b".#SE", bytes([0, 1, 0, 0]))

# Bitset cost ~0.017us per 64-bit word per level; deque ~0.24us per cell
# visited. A bitset run stays cheaper while levels < 14 * open / words.
_BUDGET_FACTOR = 14


def _deque(rows, R, C, sr, sc, er, ec):
    """Plain BFS fallback for long corridors. Walls pre-marked in `seen`."""
    W = C + 2
    # Start all-wall (borders included), then write the row interiors.
    seen = bytearray(b"\x01" * (W * (R + 2)))
    for i, row in enumerate(rows):
        seen[(i + 1) * W + 1:(i + 1) * W + 1 + C] = row.translate(_WALL)
    s = (sr + 1) * W + sc + 1
    e = (er + 1) * W + ec + 1
    seen[s] = 1
    q = [s]
    head = 0
    d = 0
    while head < len(q):
        d += 1
        end = len(q)
        while head < end:
            x = q[head]
            head += 1
            nb = x - 1
            if not seen[nb]:
                seen[nb] = 1
                q.append(nb)
            nb = x + 1
            if not seen[nb]:
                seen[nb] = 1
                q.append(nb)
            nb = x - W
            if not seen[nb]:
                seen[nb] = 1
                q.append(nb)
            nb = x + W
            if not seen[nb]:
                seen[nb] = 1
                q.append(nb)
        if seen[e]:
            return d
    return -1


def solve_maze(rows, R, C, sr, sc, er, ec):
    """Shortest S->E steps in one maze, or -1. rows: list of bytes, len R."""
    W = C + 2
    # One padded grid: '#' + row + '#' per row, all-'#' top/bottom rows.
    # int(..., 2) puts the first char at the highest bit, so cell (r, c)
    # sits at bit N-1-((r+1)*W+1+c); the four shifts below are symmetric,
    # so the same expansion formula works in either bit order.
    grid = b"".join([b"#" * W] + [b"#" + row + b"#" for row in rows]
                    + [b"#" * W])
    openmask = int(grid.translate(_TRANS), 2)
    nbits = (R + 2) * W
    s = 1 << (nbits - 1 - ((sr + 1) * W + 1 + sc))
    e = 1 << (nbits - 1 - ((er + 1) * W + 1 + ec))
    n_open = openmask.bit_count()
    words = (nbits + 63) // 64
    budget = (_BUDGET_FACTOR * n_open) // words
    if budget < 1:
        budget = 1
    seen = s
    f = s
    d = 0
    tiny = 0  # consecutive 8-level blocks with a tiny frontier
    while f and d < budget:
        d += 1
        f = ((f << 1) | (f >> 1) | (f << W) | (f >> W)) & openmask & ~seen
        if f & e:
            return d
        seen |= f
        if d & 7 == 0:
            # A corridor keeps a 1-2 cell frontier for level after level;
            # an open search has a wide frontier by now. Two tiny blocks
            # in a row means corridor: the deque finishes it cheaper.
            if f.bit_count() <= 4:
                tiny += 1
                if tiny >= 2:
                    return _deque(rows, R, C, sr, sc, er, ec)
            else:
                tiny = 0
    if f:
        # Budget spent and the frontier is still alive: long corridor.
        return _deque(rows, R, C, sr, sc, er, ec)
    return -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if not names:
        return 0
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        lines = fh.read().split(b"\n")
    t = int(lines[0])
    idx = 1
    answers = []
    for _ in range(t):
        r, c = map(int, lines[idx].split())
        idx += 1
        rows = lines[idx:idx + r]
        idx += r
        sr = sc = er = ec = -1
        for i, row in enumerate(rows):
            j = row.find(b"S")
            if j >= 0:
                sr, sc = i, j
            j = row.find(b"E")
            if j >= 0:
                er, ec = i, j
            if sr >= 0 and er >= 0:
                break
        answers.append(str(solve_maze(rows, r, c, sr, sc, er, ec)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(answers))
        if answers:
            fh.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
