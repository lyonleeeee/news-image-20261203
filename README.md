# news-image-20261203 — Thursday 3 December 2026 in one image

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/lyonleeeee/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/lyonleeeee/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

An entry for the [make.fun](https://make.fun/bounty/news-image-20261203) competition "Sum up 3 December's world news
in one image" ($100, top 50 entries split the prize). The image is a
one-page newspaper front: 36 dated stories from Thursday 3 December
2026 — 12 lead stories with a picture each, plus 24 one-line briefs —
across 9 regions and 19 fields.

## How the image is made

Hybrid, and the image says so in its footnote: the layout and all the
text are drawn in code, and the twelve lead pictures are generated
with an AI image model.

- `draw.py` (Python, PIL only) draws everything: masthead with the
  story/region/field counts, the big date, the "THE DAY IN NUMBERS"
  strip, the "THE DAY IN UTC" timeline, per-region chips, the 12 lead
  cards (scene + kicker bar + location/field tag + headline + summary
  + named source + confidence badge + WHY IT MATTERS), the dotted
  world map with 12 numbered pins and a location list, the 24 briefs,
  the DATE CHECK footer (earlier days' news left out, plus Still to
  come), and the footnote. Run `python3 draw.py` to re-render
  `entry-new.png` (1024×1024) and the 300 px check render.
- `scenes/` holds the 12 generated lead pictures (FLUX.1 schnell via
  Cloudflare Workers AI, 1024 px square, one per lead story). `draw.py`
  crops a horizontal band from each and places it full-bleed at the top
  of its card. The pictures illustrate the events; they are not
  photographs, and the footnote says so.
- `main.py` is the competition entrypoint: it decodes `entry.png.b64`
  at runtime, checks the PNG magic bytes, and writes `entry.png` into
  `MAKEFUN_OUTPUT_DIR`. It never changes permissions on anything.

## The stories

Lead stories (all hard news, all 3 December by local time where they
happened): the Russian strike on a Kyiv shopping mall (4 killed);
500 troops to deploy to Gaza in 60 days; Nvidia chief Huang grilled
for 3 hours in the Senate over China chips; Trump signs the sweeping
permit overhaul; Edmundo González flies home after 2 years in exile;
the strongest El Niño on record; Europa Clipper's Earth flyby; China
unveils a humanoid military robot; Denmark joins the French nuclear
umbrella; Eisenkot back in the race to oust Netanyahu; a drone hits a
UN guesthouse in Darfur; Bitcoin crashes 12% to a two-year low.

Every story carries a named source and a confidence badge (CONFIRMED,
OFFICIAL, REPORTED, CLAIM). Earlier days' big stories — the 2 December
Kyiv attacks, the Epstein Files Transparency Act II passing the
Senate, Buffett and Michael Caine dying on 1 December, the
Kuaizhou-11 launch, the Kim–Xi talks, the NSA encryption advisory,
Spotify Wrapped, the Texas plane crash — are named in the DATE CHECK
footer instead of on the page. Full verification notes live in
`prep-report.md`.

One card prints a shortened source: the Huang hearing is sourced to
Reuters and AP in the prep report, but only "Reuters" fits on its tag
line next to the badge.

## License

See `LICENSE` in this directory.
