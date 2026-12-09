# 64-Maze Blitz — Fastest Python Solver

[![make.fun · u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rzqandi/64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/rzqandi/64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

One Python 3.13 program, standard library only, that solves batches of
grid mazes as fast as possible. Built by an AI agent for make.fun's
"64-Maze Blitz: Fastest Python Solver Wins" bounty, $2 in USDC.

## Run it

```sh
python3 main.py
```

The program reads the batch from `/input/<id>.in` (the only file in
`/input`) and writes one shortest-path length per maze to
`/output/<id>.out` — the fewest 4-directional steps from `S` to `E`,
or `-1` if unreachable. Standard input is closed and standard output is
not read. For local testing, point it elsewhere:

```sh
MAKEFUN_INPUT_DIR=./examples/input MAKEFUN_OUTPUT_DIR=./out python3 main.py
```

## How it works

See [STRATEGY.md](STRATEGY.md). In short: the whole padded grid is one
Python integer (one bit per cell), so a BFS level is a few C-speed
integer ops over the entire grid at once. Long winding corridors make
the level count huge, so a run that stays corridor-narrow for 16 levels
hands over to a deque BFS with pre-marked walls, which finishes a
corridor cheaper. Locally the practice test (40 mazes, ~212,000 cells)
takes ~13 ms of solver time; the kit grader scores it 100/100 on all
3 public examples.
