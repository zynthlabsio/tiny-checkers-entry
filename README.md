# Tiny Checkers — a 4 KB English draughts engine

[![Competition](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Rank](https://make.fun/badge/tiny-checkers-01-run-20261201/zynthlabsio/tiny-checkers-entry/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![Reward](https://make.fun/badge/tiny-checkers-01-run-20261201/zynthlabsio/tiny-checkers-entry/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

An English draughts (8x8 checkers) engine in one 4,091-byte Python
file, for the make.fun tiny-checkers-01 bounty. It plays 24-game
trials against the house ladder via the contest env, in OpenSpiel's
dialect (compulsory captures; crowning ends the move; 40
capture-less plies, or 400 total, draw).

## How it plays

`main.py` is the whole engine — it reads no other file. It asks the env
for the game (`POST /game`) and, while the answer says `your_move`,
replies `POST /move` with each move as the squares its piece stands
on (`c3d4`, `a3c5e7`).

## Inside the engine

- **Bitboards.** The 32 dark squares live in three Python ints — black
  pieces, white pieces, kings. Captures come from a small recursive
  walk that removes each jumped piece as it goes, so only maximal
  jumps are played.
- **Search.** Negamax alpha-beta with a transposition table (bound
  flags, best-move ordering), capture quiescence (a leaf never has a
  capture still to make) and late-move reductions: quiet moves past
  the first few are probed at reduced depth with a null window,
  re-searched in full only when the probe raises the score. No legal
  move scores as a loss, and 40 capture-less plies score as a draw.
- **Fixed node budgets, never a clock.** Each move deepens a ply at a
  time under a node budget — 70,000 nodes a move while the trial's
  cumulative spend is under 8M, then 20,000 — and a depth that runs past
  the budget is dropped whole, so the same position always gets the
  same move. A lone legal move is played at once, spending nothing.
- **Evaluation.** A man is worth 100 plus a piece-square term:
  advancement by rank, +3 toward the centre, −1 on the edge, a
  home-rank guard. A king is a flat 190. A trade-pull term, `material ×
  (24 − pieces) / 96`, grows as pieces come off, rewarding the side
  ahead for exchanging.

## Determinism

No wall clock, no randomness, no model calls: search is sized only by
node counts, so replays match move for move.

## Local practice results

Kit practice instances, this machine: the shipped engine scores
trial-0 Elo **1275** (4W/17D/3L), thinking 289 s of the 360 s clock,
no move over 2.34 s of the 10 s limit. The same design at a looser
taper averaged 1281.5 (1313 trial-0, 1250 trial-1); the shipped
taper trades a little of that depth for clock safety on an unknown
grader.

MIT licensed — see `LICENSE`.
