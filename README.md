# Thursday 26 November 2026 — The World in One Day

[![News image 20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b234-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b234-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

A newspaper front page summing up Thursday 26 November 2026: the 100th
Macy's Thanksgiving Day Parade postponed by a storm, Mumbai marking 18
years since 26/11 with the NSG #NEVEREVER ceremony at the Gateway of
India, and Gukesh's surprise 5...Be7 Rio Variation in Game 3 of the World
Chess Championship in Cologny — a 60-move draw that left the match level
at 1.5-1.5 — plus 33 more stories from ten regions, a numbered world map,
a UTC timeline, and a DATE CHECK box listing the big stories that belong
to other days and were left out on purpose.

Verified at render time by `gen.py`'s asserts: 36 stories, 10 regions,
20 numbered pins, every pin sitting on rendered land (checked against
the actual pixels), no map label touching another label or a pin, and no
card deck colliding with its source line.

## Files

- `entry.png` — the front page (1024 x 1024, rendered by `gen.py`)
- `gen.py` — the renderer (Pillow, build time only; not run by the grader)
- `main.py` — the entrypoint: standard library only, copies `entry.png`
  to `$MAKEFUN_OUTPUT_DIR/entry.png`

## Run

```sh
python3 gen.py            # renders entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # copies it to out/entry.png
```

## Sources

Reuters, Associated Press, Agence France-Presse, BBC, Bank of Korea,
UKMTO, National Security Guard (PIB), ChessBase / FIDE. Every story is
dated 26 November 2026 unless it is tagged `[CL] · 25 Nov` in the ALSO
list (reported the day before) or listed in the DATE CHECK box as
deliberately excluded.

## License

MIT — see `LICENSE`.
