[![make.fun · u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b](https://make.fun/badge/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b.svg)](https://make.fun/bounty/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b)
[![rank](https://make.fun/badge/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b/stevewhy404/2x2-cube-blitz-solver/rank.svg)](https://make.fun/bounty/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b)
[![reward](https://make.fun/badge/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b/stevewhy404/2x2-cube-blitz-solver/reward.svg)](https://make.fun/bounty/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b)

# 2x2 Cube Blitz: Fastest Optimal Solver

`main.py` (Python 3, standard library only) reads a batch of pocket-cube
scrambles — up to 128 scrambles of up to 7 turns of the U, R and F faces —
from the single file in the input directory (`MAKEFUN_INPUT_DIR`, else
`/input`) and writes, for each scramble, the fewest turns that restore the
solved cube, one per line, to the matching file in the output directory
(`MAKEFUN_OUTPUT_DIR`, else `/output`).

## How it works

The down-left-back corner never moves under U/R/F turns, so a state is
just the seven movable corner pieces. Each piece is one byte,
`position*3 + axis`, where the axis says which way its up/down sticker
points. A turn maps every such code to a fixed new code, so applying a
turn to a whole state is a single `bytes.translate` call.

Neighbouring turns of one face are merged first (`U U` becomes `U2`,
`U U'` cancels), which caps the answer at the merged length. A
breadth-first search from the solved cube tabulates every state within
four turns (2,232 states; shallower when the whole batch is short). A
scramble in the table answers itself. Otherwise only 5, 6 or 7 can
remain: 5 exactly when a neighbouring state is in the table, 6 exactly
when a state two turns away (never the same face twice) is, and 7
otherwise, since the scramble itself already solves the cube in 7.
Answers are cached per state, so repeated scrambles are free.

Verified byte-exact against all four public examples, and against a full
breadth-first table of every state within seven turns on random batches.
A 122-scramble practice batch runs in a few milliseconds beyond Python's
own start-up time.
