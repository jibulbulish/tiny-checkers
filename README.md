# Tiny Checkers Engine

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/jibulbulish/tiny-checkers/rank.svg)](https://make.fun)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/jibulbulish/tiny-checkers/reward.svg)](https://make.fun)

Deterministic checkers engine for the make.fun bounty
`tiny-checkers-01-run-20261201` ($250). One file, `main.py` (4,050 bytes),
Python 3.13 standard library only, no clock, no randomness, no network
except the env itself.

## How it works

- 8x8 English draughts as OpenSpiel plays it: men step and capture
  forward only, kings move one square on any diagonal, captures are
  compulsory, multi-jumps must finish with the same piece, crowning
  ends the move.
- Negamax alpha-beta with iterative deepening (depths 2, 4, 6, 8, 10),
  capture-only quiescence search, and a fixed node budget of 30,000
  nodes per move — so the same position always gets the same move.
  A depth commits only once it completes, so a node-budget timeout
  never leaves a half-evaluated move.
- Evaluation: man 100, king 300, advancement and centrality
  piece-square terms, back-rank bonus.

Practice result (local env server, kit practice trial-0): **Elo 914**
(5 won, 11 drawn, 8 lost over 24 games vs the house ladder), beating
the random, depth-1 and depth-2 levels and drawing the depth-4/6
levels; total thinking 254 s of the 360 s trial clock.

## Run

```sh
MAKEFUN_ENV_URL=http://127.0.0.1:8080 python3 main.py
```

The program loops `POST /game {}` then `POST /move {"game": n,
"move": "c3d4"}` until the env answers `{"status": "done"}`.

## License

MIT — see [LICENSE](LICENSE).
