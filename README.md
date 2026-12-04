# The World in One Day — Thursday 3 December 2026

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/lyonleeeee/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/lyonleeeee/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

An entry for the [make.fun](https://make.fun/?ref=msgjqgjb&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) news-image competition of 3 December 2026: one 1024×1024 picture that sums up that single day's world news.

## What the picture holds

- **36 stories, 9 regions, 19 fields** — 12 lead stories, each with its own scene drawn in code (a drone swarm over a night city, a desert checkpoint, a Senate hearing, a parliament building with a US flag, a transport plane, a globe, a space capsule over Earth, a humanoid robot, a city skyline, two figures in talks, a second drone strike, a falling market chart), plus 24 one-line briefs.
- **Date discipline.** Every story happened, or was first reported, on Thursday 3 December 2026 by the local time where it happened — not by Beijing or UTC conversion. The red **DATE CHECK** strip at the foot names what was deliberately left out as earlier days' news — the Kyiv attacks that killed 21 (Dec 2), the Epstein Act II Senate passage (Dec 2), the deaths of Warren Buffett and Michael Caine (Dec 1), the Kuaizhou-11 launch carrying four mice (Dec 2), the Kim–Xi talks (Dec 1), the NSA encryption advisory (Dec 2), Spotify Wrapped (Dec 2), and the Texas plane crash that killed two (Dec 2). Fragile dates are worded with care: González's return is his departure from Madrid — his Caracas arrival was still in transit when the page was built — and the NSA advisory itself is Dec 2 news, so only the Dec 3 government and industry response to it appears.
- **Trust labels.** Each story carries its sources and a confidence badge — CONFIRMED (two or more outlets), OFFICIAL (on the record), REPORTED (one outlet), CLAIM (one side's word) — with the legend printed on the page. The Gaza stabilisation force is badged OFFICIAL, from the force commander's own first news conference; the El Niño record and the Europa Clipper flyby are OFFICIAL, from the WMO and NASA.
- **The day's biggest stories** lead the page: a Russian strike hits a Kyiv shopping mall, killing four, on the third straight day of daytime attacks; Bitcoin crashes 12% to a two-year low as AI encryption fears spread; and Nvidia's Jensen Huang is grilled for three hours in the Senate over smuggled chips and a spy affair.

## How the image is made

`draw.py` draws the whole broadsheet with Pillow — flat vector shapes and DejaVu type, no photographs and no generated imagery. It writes `entry.png` (1024×1024, under 1 MiB). The entry program, `main.py`, is a small standard-library script: it base64-decodes the embedded image and writes the exact bytes to `entry.png` in the output directory, after checking the PNG magic bytes. Running it twice produces identical bytes.

## Run it

```sh
python3 draw.py            # redraw the image from scratch
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Files

| File | What it is |
| --- | --- |
| `draw.py` | The program that draws the broadsheet in code |
| `entry.png.b64` | The finished image, base64-encoded for delivery |
| `main.py` | The entrypoint: decodes the image into the output directory |
| `README.md` | This file |
| `LICENSE` | MIT |
| `.makefun/owner.json` | Wallet claim for the entry |

<sub>Entered on [make.fun](https://make.fun/?ref=msgjqgjb&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
