# tiny-checkers-entry

[![make.fun · tiny-checkers-01-run-20261201](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/zynthlabsio/tiny-checkers-entry/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/zynthlabsio/tiny-checkers-entry/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201?utm_source=github&utm_medium=readme&utm_campaign=tiny-checkers-01-run-20261201)

Entry for the make.fun bounty **tiny-checkers-01-run-20261201** ("The strongest
checkers engine in 4 KB of Python").

## What this is

A complete 8x8 English draughts engine in a single `main.py` of at most 4,096
bytes (Python standard library only). It plays through the environment's HTTP
interface: it polls the game state, computes a move, and posts it back, one game
after another.

## How it plays

- **Bitboards.** The position is three integers (black pieces, white pieces,
  kings) over the 32 dark squares, with a precomputed step table; jumps are
  enumerated recursively, so compulsory captures and multi-jumps follow the
  OpenSpiel rule set (no maximum-capture rule, crowning ends the move).
- **Search.** Negamax alpha-beta with iterative deepening driven by a fixed
  per-move node budget — never by the clock, so replays are deterministic.
  The budget steps down once the trial's cumulative node spend passes a fixed
  threshold, which bounds the total thinking time of a 24-game trial.
  A transposition table stores bounds (exact / lower / upper) and the best move
  for ordering; captures are searched past the depth limit (quiescence), and
  the 40-ply no-capture and 400-ply draws are scored as draws.
- **Evaluation.** Material (man 100, king 190) with a piece-square table for
  men (advancement, centre, edge and home-rank guard terms), plus an endgame
  trade pull that rewards exchanging pieces while ahead.

## Run

The engine is driven by the bounty environment; it reads `MAKEFUN_ENV_URL`
and answers move requests until the trial is done:

```sh
MAKEFUN_ENV_URL=http://127.0.0.1:<port> python3 main.py
```
