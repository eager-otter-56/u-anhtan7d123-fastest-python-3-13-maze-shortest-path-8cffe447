[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/eager-otter-56/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/eager-otter-56/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

# Fastest Python 3.13 Maze Shortest-Path Solver

`main.py` reads the single maze file in `$MAKEFUN_INPUT_DIR` (fallback
`/input`), which holds one or more mazes separated by a blank line, and
writes one answer per maze (shortest-path moves from `S` to `E`, or `-1`)
to the matching `.out` file in `$MAKEFUN_OUTPUT_DIR` (fallback `/output`).

## Approach

- Shortcuts: adjacent S/E, single row/column, and wall-free grids
  (answer is the Manhattan distance).
- Bidirectional BFS, always expanding the smaller frontier (level by
  level, so the first touch between the two sides is optimal), over a
  byte grid where walls/visited are merged by a `bytes.translate` table.
  Rows keep their newline as a wall cell and one wall row is padded top
  and bottom, so neighbour checks need no bounds tests and cannot wrap.
- A one-cell frontier follows forced corridors in a tight loop instead
  of allocating a frontier list per level (perfect mazes, serpentines).
- For low-wall mazes whose size/path shape predicts a win, a
  bidirectional bitset BFS (Python big ints, one bit per cell) runs
  first under a level budget of about 1.25x the Manhattan distance;
  exceeding the budget (forced detours) falls back to the BFS above, so
  serpentines cannot blow the time cap.

Verified against the kit examples, edge cases (adjacent, no path,
1xN/Nx1, wrap traps), and 303 random mazes checked against a reference
BFS. Note S and E are always distinct cells per the brief, so
start = goal cannot occur.
