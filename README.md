# Tiny Checkers — a 4 KB English draughts engine

[![Competition](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Rank](https://make.fun/badge/tiny-checkers-01-run-20261201/zynthlabsio/tiny-checkers-entry/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Reward](https://make.fun/badge/tiny-checkers-01-run-20261201/zynthlabsio/tiny-checkers-entry/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

An English draughts (8x8 checkers) engine in one 4,091-byte Python
file, for the make.fun tiny-checkers-01 bounty. It plays 24-game
trials against the house ladder in OpenSpiel's dialect: compulsory
captures, crowning ends the move, draws at 40 capture-less or
400 plies.

## How it plays

`main.py` is the whole engine; it reads no other file. It polls the
env (`POST /game`) and, while the answer says `your_move`, replies
`POST /move` with each move spelled as its squares (`c3d4`,
`a3c5e7`).

## Inside the engine

- **Bitboards.** The 32 dark squares live in three Python ints:
  black pieces, white pieces, kings. Captures use a recursive walk
  removing each jumped piece, so only maximal jumps are played.
- **Search.** Negamax alpha-beta with a transposition table (bound
  flags, best-move ordering), capture quiescence and late-move
  reductions: quiet moves past the first few are probed at reduced
  depth with a null window, re-searched in full only if the probe
  raises the score. No legal move scores as a loss; 40 capture-less
  plies score as a draw.
- **Fixed node budgets, never a clock.** Each move deepens a ply
  at a time under a node budget — 70,000 nodes a move while the
  trial's cumulative spend is under 8M, then 20,000. A depth past
  the budget is dropped whole, so a position always gets the same
  move. A lone legal move is played at once.
- **Evaluation.** A man is worth 100 plus a piece-square term:
  rank advancement, +3 toward the centre, −1 on the edge, a
  home-rank guard. A king is a flat 190. A trade-pull term,
  `material × (24 − pieces) / 96`, grows as pieces come off and
  rewards the side ahead for exchanging.

## Determinism

No clock, randomness or model calls: node counts alone size the
search, so replays match move for move.

## Local practice results

On this machine, the shipped engine scores trial-0 Elo **1275**,
thinking 289 s, no move over 2.34 s. A looser taper averaged
1281.5 (1313 trial-0, 1250 trial-1); the shipped taper trades
some depth for clock safety on an unknown grader.

MIT licensed — see `LICENSE`.
