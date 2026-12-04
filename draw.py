#!/usr/bin/env python3
"""draw.py v2 — make.fun news-image template (PIL, flat vector art).

Implements the winners' presentation package found by the 2026-11-30
improvement research (improvement-points-2026-11-30.md, point 1), on top
of the v1 winners' format (36 stories, 12 code-drawn leads, DATE CHECK,
badges + sources):

  (a) "THE DAY IN NUMBERS" strip of 6 big figures under the masthead
  (b) "THE DAY IN UTC" timeline strip with timed events
  (c) dotted world map with numbered pins matching the lead stories
  (d) per-region counts as coloured chips, not just a total
  (e) a kicker/stat bar on every lead scene (biggest number or label)

Plus: rich full-bleed scenes (point 3) from a reusable scene library,
"Still to come" in the DATE CHECK footer (point 5), CLAIM badging for
contested/single-source numbers (point 6), fine-grained field labels
(point 9), and a "WHY IT MATTERS" line on every lead (winner pattern).

Layout (1024x1024, black ink on white, one red accent):
  masthead line | big serif date | red sub-headline (top 3 stories)
  | numbers strip | region chips | UTC timeline bar
  | lead grid 4 cols x 3 rows (scene + kicker + tag + headline + body
    + why-it-matters) | map panel (left) + 24 briefs (right)
  | HOW SURE legend | red DATE CHECK box (excluded + still to come)
  | one-line date footnote.

USAGE for a new entry: copy this file into the entry directory and
replace the DATA section below with the new day's verified stories
(12 leads + 24 briefs, figures and fragile-date wording from
stories.md). Then run `python3 draw.py`; it writes entry.png (1024x1024,
<=1 MiB) and prints layout measurements. Every headline must fit 2
lines, every summary 2 lines, every brief 2 lines — the code asserts
this and fails loudly instead of overflowing.

DATA RULES (from the skill):
- Hard-news leads only (point 2): deaths, decisions, disasters,
  discoveries. Market roundups, sports scores, soft tech go to briefs.
  After the 36 are verified, score the 12 lead candidates on
  consequence and swap out any lead that loses to a brief on that test.
- Continuing stories lead with the day's NEW development (point 4).
- Contested/single-source numbers get CLAIM, never CONFIRMED (point 6).
- Timeline times: use verified times; mark scheduled/approximate times
  with the approx sign (~). Never invent a precise time.
- Dates by LOCAL time where the event happened, never Beijing/UTC.
"""
import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 12
OUTFILE = "entry.png"

SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

INK = (18, 18, 18)
PAPER = (255, 255, 255)
RED = (178, 34, 34)
DARKRED = (140, 20, 20)
GREY = (105, 105, 105)
PALE = (232, 232, 230)
BAND = (238, 238, 238)
NAVY = (31, 56, 100)
OCEAN = (62, 105, 150)
AMBER = (214, 158, 32)
LEAF = (46, 125, 70)
BROWN = (120, 70, 30)
TEAL = (0, 110, 110)
RUST = (176, 92, 40)
OLIVE = (110, 110, 40)
PLUM = (110, 70, 110)
SKY = (178, 205, 225)
SAND = (232, 214, 170)
NIGHT = (16, 28, 52)
CREAM = (248, 244, 232)


def bold(size):
    return ImageFont.truetype(SANS_B, size)


def plain(size):
    return ImageFont.truetype(SANS, size)


def serif_b(size):
    return ImageFont.truetype(SERIF_B, size)


def serif(size):
    return ImageFont.truetype(SERIF, size)


def fit_words(draw, text, font, width):
    """Greedy wrap: split on spaces, measure with the real font."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def shrink_text(draw, text, font_path, size, max_w, min_size=8):
    """Largest font size (down to min_size) at which text fits max_w."""
    while size > min_size:
        fnt = ImageFont.truetype(font_path, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 1
    return ImageFont.truetype(font_path, min_size)


BADGE_COLOURS = {
    "CONFIRMED": INK,
    "OFFICIAL": NAVY,
    "REPORTED": GREY,
    "CLAIM": RED,
}


def badge_chip(draw, right_edge, top, label):
    """Paint a small right-aligned badge; return its left edge."""
    fnt = bold(9)
    chip_w = int(draw.textlength(label, font=fnt)) + 10
    left = right_edge - chip_w
    draw.rectangle([left, top, right_edge, top + 13],
                   fill=BADGE_COLOURS[label])
    draw.text((left + 5, top + 2), label, font=fnt, fill=PAPER)
    return left


# ================================================================== DATA
# Thursday 3 December 2026 — verified Dec 4 morning CST from Reuters,
# AP, NASA, WMO/UN, Geoscience Australia and official releases.
# Date rule: local time where each event happened. See prep-report.md
# for the full story list, sources, badges and date-verification notes.

PAGE = dict(
    title="THE WORLD IN ONE DAY",
    weekday="THURSDAY",
    date_long="Thursday, 3 December 2026",
    date_short="THURSDAY 3 DECEMBER 2026",
    fields=19,  # distinct fine-grained field labels across all 36 stories
    subhead=("KYIV MALL HIT: 4 KILLED   \u2014   BITCOIN -12%, TWO-YEAR LOW"
             "   \u2014   HUANG GRILLED 3 HOURS IN SENATE"),
)

# (a) THE DAY IN NUMBERS — 6 big figures, each from a verified story.
NUMBERS = [
    ("4", "killed, Kyiv mall strike"),
    ("500", "troops to Gaza in 60 days"),
    ("-12%", "Bitcoin plunge"),
    ("181,000", "jobless claims, 58-yr low"),
    ("+3.6\u00b0C", "El Ni\u00f1o above normal"),
    ("63", "pardons signed"),
]

# (d) Region chips — coarse regions, counts across all 36 stories.
REGIONS = [
    ("EUROPE", 8, NAVY),
    ("N. AMERICA", 6, TEAL),
    ("E & SE ASIA", 6, LEAF),
    ("MID EAST", 5, RUST),
    ("GLOBAL", 5, GREY),
    ("LAT. AM.", 2, BROWN),
    ("S. ASIA", 2, PLUM),
    ("AFRICA", 1, OCEAN),
    ("OCEANIA", 1, AMBER),
]

# (b) THE DAY IN UTC — verified times only; "~" marks scheduled/approx.
TIMELINE = [
    ("\u224800:00", "Nyala drone hit"),
    ("02:21", "M5.3 quake"),
    ("\u224803:00", "Rassvet launch"),
    ("13:30", "Jobless claims low"),
    ("20:14", "Clipper flyby"),
    ("\u224821:16", "Macron: 8 reactors"),
]

# Leads: n, tag (place + fine field), head, body, src, badge, scene key,
# kicker (stat bar on the scene), why (one line), pin (lon, lat).
LEADS = [
    dict(n=1, tag="KYIV, UKRAINE \u00b7 WAR",
         head="RUSSIAN STRIKE HITS KYIV MALL; 4 KILLED",
         body="Daytime strike on Obolon mall, third straight day of attacks "
              "on the capital.",
         src="Reuters", badge="CONFIRMED", scene="drones",
         kicker="MALL HIT \u00b7 4 KILLED",
         why="Third day of daytime Kyiv strikes.",
         pin=(30.5, 50.4)),
    dict(n=2, tag="GAZA \u00b7 DIPLOMACY",
         head="500 TROOPS TO DEPLOY TO GAZA IN 60 DAYS",
         body="US-backed force to secure Rafah; Morocco, Kosovo, Albania to "
              "contribute.",
         src="Reuters", badge="OFFICIAL", scene="checkpoint",
         kicker="500 TROOPS \u00b7 60 DAYS",
         why="First foreign troops in Gaza.",
         pin=(20.0, 25.0)),  # map offset: Gaza pin moved SW of Jerusalem
    dict(n=3, tag="WASHINGTON, US \u00b7 CHIPS",
         head="HUANG GRILLED 3 HOURS OVER CHINA CHIPS",
         body="Nvidia chief denies lying on smuggled chips; Warren to seek "
              "DOJ referral.",
         src="Reuters, AP", badge="CONFIRMED", scene="hearing",
         kicker="3-HOUR GRILLING",
         why="Spy-affair scandal hits the Senate.",
         pin=(-77.0, 38.9)),
    dict(n=4, tag="WASHINGTON, US \u00b7 ENERGY",
         head="TRUMP SIGNS SWEEPING PERMIT OVERHAUL",
         body="Energy reviews cut to 2 years; NEPA challenges cut from 6 "
              "years to 150 days.",
         src="Reuters", badge="CONFIRMED", scene="ballot",
         kicker="SIGNED INTO LAW",
         why="Biggest permitting rewrite in years.",
         pin=(-88.0, 37.0)),  # map offset: DC pins spread for readability
    dict(n=5, tag="VENEZUELA \u00b7 POLITICS",
         head="GONZ\u00c1LEZ FLIES HOME AFTER 2 YEARS IN EXILE",
         body="Leaves Madrid for Caracas; due with Machado on Dec 5.",
         src="Reuters", badge="CONFIRMED", scene="airlift",
         kicker="BACK AFTER 2 YEARS",
         why="Exile ends after Maduro\u2019s capture.",
         pin=(-66.9, 10.5)),
    dict(n=6, tag="GENEVA \u00b7 CLIMATE",
         head="STRONGEST EL NI\u00d1O ON RECORD, UN WARNS",
         body="Pacific +3.6\u00b0C above normal; peaks Dec\u2013Jan, lasts "
              "well into 2027.",
         src="WMO, UN", badge="OFFICIAL", scene="globe",
         kicker="+3.6\u00b0C \u00b7 RECORD",
         why="2027 set to be warmer than 2026.",
         pin=(-150.0, 0.0)),
    dict(n=7, tag="ATLANTIC \u00b7 SPACE",
         head="EUROPA CLIPPER SLINGSHOTS PAST EARTH",
         body="Closest approach 3,200 km at 20:14 UTC; all 9 instruments on "
              "for calibration.",
         src="NASA", badge="OFFICIAL", scene="capsule",
         kicker="20:14 UTC FLYBY",
         why="Jupiter arrival set for April 2030.",
         pin=(-30.0, 12.0)),
    dict(n=8, tag="CHINA \u00b7 DEFENCE",
         head="CHINA UNVEILS HUMANOID MILITARY ROBOT",
         body="Armour-clad robot crawls, plants a dummy charge, signals "
              "robotic wolves.",
         src="Reuters", badge="CONFIRMED", scene="robot",
         kicker="ROBOT SOLDIER",
         why="Debuts at Zhuhai air show next week.",
         pin=(116.4, 39.9)),
    dict(n=9, tag="PARIS \u00b7 DEFENCE",
         head="DENMARK JOINS FRENCH NUCLEAR UMBRELLA",
         body="Frederiksen signs deterrence pact with Macron; no nukes on "
              "Danish soil.",
         src="Reuters", badge="CONFIRMED", scene="city",
         kicker="FRENCH UMBRELLA",
         why="A dozen allies seek Paris\u2019s shield.",
         pin=(2.3, 48.9)),
    dict(n=10, tag="JERUSALEM \u00b7 POLITICS",
         head="EISENKOT BACK IN RACE TO OUST NETANYAHU",
         body="Six Bennett partners break ranks to negotiate with Eisenkot; "
              "deadline Dec 6.",
         src="Reuters", badge="CONFIRMED", scene="talks",
         kicker="DEC 6 DEADLINE",
         why="Coalition snag turns into a lifeline.",
         pin=(37.0, 34.0)),
    dict(n=11, tag="NYALA, SUDAN \u00b7 WAR",
         head="DRONE HITS UN GUESTHOUSE IN DARFUR",
         body="Hits CARE compound at ~02:00 local; UN staff inside, none "
              "killed.",
         src="UN News", badge="CONFIRMED", scene="drones",
         kicker="UN HOUSE HIT \u00b7 02:00",
         why="Attack on aid workers in Darfur.",
         pin=(24.9, 12.0)),
    dict(n=12, tag="GLOBAL \u00b7 MARKETS",
         head="BITCOIN CRASHES 12% TO A TWO-YEAR LOW",
         body="AI encryption fears trigger rout; crypto market value falls "
              "below $2 trillion.",
         src="Reuters", badge="CONFIRMED", scene="chart",
         kicker="-12% \u00b7 2-YEAR LOW",
         why="NSA warning sparked the sell-off.",
         pin=(-68.0, 43.0)),  # map offset: New York pin moved NE of DC
]

BRIEFS = [
    ("Trump signs 63 pardons, incl. 9 Clean Air Act", "AP", "CONFIRMED"),
    ("Le Pen: France can't afford Ukraine aid", "Reuters", "CONFIRMED"),
    ("Jobless claims 181,000, lowest since 1969", "Labor Dept",
     "OFFICIAL"),
    ("M5.3 quake off Queensland; 1,000 felt it", "Geoscience AU",
     "OFFICIAL"),
    ("Russia launches 3rd Rassvet satellite batch", "Russian MoD",
     "CONFIRMED"),
    ("Rapidus delays 2nm chips to FY2029", "Reuters", "CONFIRMED"),
    ("Japan mulls \u00a5300bn rare-earth plan", "Kyodo", "REPORTED"),
    ("DeepSeek limits open-source releases", "Reuters", "CONFIRMED"),
    ("Anthropic AI lab in India early 2027", "Reuters", "CONFIRMED"),
    ("Japan\u2013South Korea summit set for January", "Kyodo", "REPORTED"),
    ("Macron to announce 8 new reactors", "Reuters", "CONFIRMED"),
    ("Lebanon clashes; 2 ministers walk out", "AP", "REPORTED"),
    ("Gaza: 1 killed Thursday; 1,735 since truce", "Anadolu", "REPORTED"),
    ("Houthi missile debris wounds 4 in Riyadh", "AFP", "REPORTED"),
    ("Ukraine hryvnia to switch reference to euro", "Reuters",
     "CONFIRMED"),
    ("Russia summons UK, French envoys", "Reuters", "CONFIRMED"),
    ("Mexico: citizens recruited to fight in Ukraine", "Reuters",
     "REPORTED"),
    ("Govts push post-quantum encryption plans", "Reuters", "CONFIRMED"),
    ("Chiefs beat Rams 33\u201323 on Thursday night", "USA Today",
     "CONFIRMED"),
    ("Tottenham 1\u20131 Fulham in only PL match", "Sportradar",
     "CONFIRMED"),
    ("S&P +0.1%, Nasdaq +0.3%, Dow -0.2%", "Markets", "CONFIRMED"),
    ("India court refuses to ban Ramayana film", "Times Now", "CONFIRMED"),
    ("China moves US scholar Min Zin to detention", "Reuters", "REPORTED"),
    ("Delta IT glitch delays flights", "The Hill", "REPORTED"),
]

LEFT_OUT = (
    "Kyiv attacks, 21 killed (Dec 2) \u00b7 Epstein Act II passed Senate "
    "(Dec 2) \u00b7 Buffett + Michael Caine died (Dec 1) \u00b7 Kuaizhou-11 "
    "launch, 4 mice (Dec 2) \u00b7 Kim\u2013Xi talks (Dec 1) \u00b7 NSA "
    "encryption advisory (Dec 2) \u00b7 Spotify Wrapped (Dec 2) \u00b7 Texas "
    "plane crash, 2 killed (Dec 2)"
)

# (point 5) Still to come: scheduled events of the next 1-3 days that a
# careless page might include as the day's news.
STILL_TO_COME = (
    "US Nov jobs report (Fri Dec 4) \u00b7 Gonz\u00e1lez appears with Machado "
    "(Sat Dec 5) \u00b7 Hasan execution set (Sat Dec 5) \u00b7 NZ\u2013India 2nd "
    "Test begins (Fri Dec 4)"
)

FOOTNOTE = ("Every story here happened, or was first reported, on Thursday "
            "3 December 2026 (local time where it happened). Pictures "
            "drawn in code, not photos.")

LEGEND = ("HOW SURE:  OFFICIAL = authority's own record  \u00b7  CONFIRMED = "
          "2+ outlets  \u00b7  REPORTED = one outlet  \u00b7  CLAIM = one "
          "side, unverified")

# ================================================================== SCENES
# Every scene paints the FULL scene rect (x, y, w, h) — sky band, ground
# band, and a recognisable subject, not a small icon in white space.
# Shapes are chunky on purpose: at 300 px page width a scene is ~72 px
# wide, so scene + kicker alone must say what the story is about.
# Reusable builders first, then one function per story type; the
# registry at the end maps a lead's "scene" key to its painter.
# A lead with no dedicated scene uses "city" or "globe".

def _sky(d, x, y, w, h, color):
    d.rectangle([x, y, x + w, y + int(h * 0.62)], fill=color)


def _ground(d, x, y, w, h, color):
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=color)


def _stars(d, x, y, w, h, pts):
    for px, py, r in pts:
        d.ellipse([x + px, y + py, x + px + r, y + py + r], fill=PAPER)


def _building(d, x, y, w, h, color, win=AMBER):
    d.rectangle([x, y, x + w, y + h], fill=color)
    for wy in range(y + 5, y + h - 4, 9):
        for wx in range(x + 4, x + w - 4, 10):
            d.rectangle([wx, wy, wx + 4, wy + 5], fill=win)


def _flagpole(d, x, y, h):
    d.line([x, y, x, y + h], fill=INK, width=2)


def _drone(d, cx, cy):
    d.rectangle([cx - 8, cy - 2, cx + 8, cy + 2], fill=INK)
    d.rectangle([cx - 2, cy - 6, cx + 2, cy + 6], fill=INK)
    d.line([cx - 13, cy - 8, cx + 13, cy - 8], fill=INK, width=2)
    d.line([cx - 13, cy + 8, cx + 13, cy + 8], fill=INK, width=2)
    d.ellipse([cx - 2, cy + 8, cx + 2, cy + 12], fill=RED)


def scene_ballot(d, x, y, w, h):
    # parliament building + ballot box with red tick
    _sky(d, x, y, w, h, SKY)
    _ground(d, x, y, w, h, SAND)
    bx, bw, bh = x + 12, 96, 44
    d.polygon([(bx, y + 6), (bx + bw // 2, y - 2), (bx + bw, y + 6)],
              fill=NAVY)
    d.rectangle([bx, y + 6, bx + bw, y + 6 + bh], fill=PALE, outline=NAVY,
                width=2)
    for cx in range(bx + 8, bx + bw - 6, 20):
        d.rectangle([cx, y + 12, cx + 8, y + 6 + bh - 4], fill=NAVY)
    kx = x + w - 74
    d.rectangle([kx, y + 22, kx + 46, y + h - 6], fill=PAPER,
                outline=INK, width=2)
    d.rectangle([kx + 14, y + 18, kx + 32, y + 22], fill=INK)
    d.line([kx + 8, y + 36, kx + 18, y + 44, kx + 38, y + 26], fill=RED,
           width=3)
    fx = x + 118
    # US flag: red/white stripes + blue canton
    for i, col in enumerate((RED, PAPER, RED, PAPER)):
        d.rectangle([fx, y + 30 + i * 3, fx + 26, y + 33 + i * 3], fill=col)
    d.rectangle([fx, y + 30, fx + 11, y + 36], fill=NAVY)


def scene_rugby(d, x, y, w, h):
    # stadium stands + goalposts + ball on green pitch
    d.rectangle([x, y, x + w, y + int(h * 0.55)], fill=NAVY)
    for ry in range(y + 6, y + int(h * 0.55) - 4, 9):
        for rx in range(x + 6, x + w - 6, 12):
            d.ellipse([rx, ry, rx + 4, ry + 4],
                      fill=PALE if (rx // 12 + ry) % 3 else AMBER)
    d.rectangle([x, y + int(h * 0.55), x + w, y + h], fill=LEAF)
    d.line([x, y + int(h * 0.55), x + w, y + int(h * 0.55)], fill=PAPER,
           width=2)
    gx = x + w // 2 - 34
    d.line([gx, y + 8, gx, y + int(h * 0.55)], fill=PAPER, width=3)
    d.line([gx + 68, y + 8, gx + 68, y + int(h * 0.55)], fill=PAPER,
           width=3)
    d.line([gx, y + 14, gx + 68, y + 14], fill=PAPER, width=3)
    cx, cy = x + w - 42, y + h - 13
    d.ellipse([cx - 24, cy - 8, cx + 24, cy + 8], fill=BROWN)
    d.line([cx - 11, cy, cx + 11, cy], fill=PAPER, width=2)


def scene_drones(d, x, y, w, h):
    # night sky, city skyline, drones, orange burst
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    _stars(d, x, y, w, h, [(14, 6, 2), (60, 4, 2), (120, 8, 2),
                           (180, 5, 2), (210, 10, 2), (90, 14, 2)])
    base = y + h
    for bx, bw, bh in ((x + 6, 34, 26), (x + 44, 26, 36), (x + 74, 30, 22),
                       (x + 108, 24, 32), (x + 136, 30, 24),
                       (x + 170, 26, 34), (x + 200, 30, 26)):
        _building(d, bx, base - bh, bw, bh, (8, 16, 34), win=AMBER)
    _drone(d, x + 52, y + 16)
    _drone(d, x + 128, y + 10)
    _drone(d, x + 196, y + 18)
    bx, by = x + w - 26, y + 30
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        reach = 16 if ang % 90 == 0 else 9
        d.line([bx, by, bx + reach * math.cos(a),
                by + reach * math.sin(a)], fill=AMBER, width=3)
    d.ellipse([bx - 6, by - 6, bx + 6, by + 6], fill=RED)


def scene_checkpoint(d, x, y, w, h):
    # desert, checkpoint wall + gate, two flags, shield
    _sky(d, x, y, w, h, SAND)
    _ground(d, x, y, w, h, (198, 168, 120))
    wx = x + 14
    d.rectangle([wx, y + 12, wx + w - 28, y + h - 8], fill=PALE,
                outline=INK, width=2)
    for gx in range(wx + 8, wx + w - 36, 22):
        d.line([gx, y + 16, gx, y + h - 12], fill=INK, width=2)
    d.rectangle([wx + w // 2 - 22, y + 26, wx + w // 2 + 22, y + h - 8],
                fill=NAVY)
    d.line([wx + w // 2 - 12, y + 36, wx + w // 2 - 4, y + 44,
            wx + w // 2 + 12, y + 30], fill=PAPER, width=3)
    for fx, top, bot in ((x + 30, OCEAN, PAPER),
                         (x + 58, PAPER, OCEAN)):
        _flagpole(d, fx, y + 4, 22)
        d.rectangle([fx, y + 4, fx + 22, y + 12], fill=top)
        d.rectangle([fx, y + 12, fx + 22, y + 20], fill=bot)


def scene_greatwall(d, x, y, w, h):
    # hills, snaking wall with battlements, red flag
    _sky(d, x, y, w, h, SKY)
    d.polygon([(x, y + h), (x, y + 34), (x + w // 3, y + 22),
               (x + 2 * w // 3, y + 30), (x + w, y + 20), (x + w, y + h)],
              fill=LEAF)
    d.polygon([(x, y + h), (x, y + 46), (x + w // 2, y + 36),
               (x + w, y + 44), (x + w, y + h)], fill=(60, 100, 60))
    wy = y + 32
    d.line([x + 8, wy + 6, x + w - 8, wy - 2], fill=BROWN, width=9)
    for tx in range(x + 20, x + w - 20, 40):
        d.rectangle([tx, wy - 12, tx + 18, wy + 2], fill=BROWN)
        d.rectangle([tx + 4, wy - 16, tx + 14, wy - 12], fill=BROWN)
    tx = x + w // 2 - 14
    d.rectangle([tx, wy - 24, tx + 28, wy + 2], fill=BROWN)
    d.rectangle([tx - 3, wy - 28, tx + 31, wy - 24], fill=BROWN)
    for cx in range(tx + 1, tx + 28, 8):
        d.rectangle([cx, wy - 32, cx + 4, wy - 28], fill=BROWN)
    fx = x + w - 52
    _flagpole(d, fx, y + 2, 24)
    d.rectangle([fx, y + 2, fx + 28, y + 14], fill=RED)
    d.ellipse([fx + 5, y + 5, fx + 9, y + 9], fill=AMBER)


def scene_airlift(d, x, y, w, h):
    # transport plane over desert, two flags below
    _sky(d, x, y, w, h, SKY)
    _ground(d, x, y, w, h, SAND)
    cx, cy = x + w // 2, y + 18
    d.line([cx - 104, cy + 3, cx - 82, cy + 1], fill=PAPER, width=2)
    d.polygon([(cx - 86, cy), (cx - 66, cy - 6), (cx + 44, cy - 6),
               (cx + 86, cy), (cx + 44, cy + 6), (cx - 66, cy + 6)],
              fill=INK)
    d.polygon([(cx + 44, cy - 6), (cx + 68, cy - 18), (cx + 76, cy - 6)],
              fill=INK)
    d.polygon([(cx - 44, cy + 6), (cx - 24, cy + 18), (cx - 8, cy + 6)],
              fill=INK)
    for wx in range(cx - 50, cx + 40, 14):
        d.ellipse([wx, cy - 3, wx + 4, cy + 1], fill=PAPER)
    for fx, col in ((x + 30, LEAF), (x + 90, LEAF)):
        _flagpole(d, fx, y + h - 26, 24)
        d.rectangle([fx, y + h - 26, fx + 34, y + h - 12], fill=col)
    d.line([x + 130, y + h - 20, x + 164, y + h - 20], fill=PAPER, width=2)
    d.line([x + 130, y + h - 14, x + 164, y + h - 14], fill=PAPER, width=2)


def scene_protest(d, x, y, w, h):
    # one placard held high above the crowd; badge/kicker stay clear
    _sky(d, x, y, w, h, (150, 170, 195))
    _ground(d, x, y, w, h, GREY)
    px = x + 78
    d.line([px + 38, y + 40, px + 38, y + 52], fill=INK, width=2)
    d.rectangle([px, y + 26, px + 76, y + 40], fill=PAPER, outline=RED,
                width=2)
    d.text((px + 6, y + 29), "RAMA OUT", font=bold(10), fill=RED)
    for i, cx in enumerate(range(x + 24, x + w - 16, 24)):
        d.ellipse([cx - 7, y + 44, cx + 7, y + 56],
                  fill=INK if i % 2 == 0 else NAVY)
        d.rectangle([cx - 10, y + 57, cx + 10, y + h - 2], fill=PALE,
                    outline=INK, width=1)


def scene_oil(d, x, y, w, h):
    # derrick, barrels, falling chart, red down arrow
    _sky(d, x, y, w, h, SKY)
    _ground(d, x, y, w, h, SAND)
    dx = x + 24
    d.line([dx, y + h - 6, dx + 16, y + 2, dx + 32, y + h - 6], fill=NAVY,
           width=4)
    d.line([dx + 6, y + 34, dx + 26, y + 34], fill=NAVY, width=2)
    d.line([dx + 9, y + 22, dx + 23, y + 22], fill=NAVY, width=2)
    for bx in (x + 84, x + 116):
        d.rectangle([bx, y + h - 32, bx + 28, y + h - 4], fill=INK)
        d.rectangle([bx, y + h - 25, bx + 28, y + h - 21], fill=RED)
    ax = x + w - 40
    d.line([ax, y + 8, ax, y + 30], fill=RED, width=4)
    d.polygon([(ax - 8, y + 24), (ax + 8, y + 24), (ax, y + 38)], fill=RED)
    for i, bh in enumerate((10, 16, 12, 20)):
        bx = x + 158 + i * 12
        d.rectangle([bx, y + 40 - bh, bx + 8, y + 40], fill=TEAL)


def scene_capsule(d, x, y, w, h):
    # night sky, stars, Earth curve, capsule on orbit arc
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    _stars(d, x, y, w, h, [(12, 8, 2), (44, 4, 2), (90, 10, 2),
                           (150, 6, 2), (196, 12, 2), (220, 5, 2),
                           (70, 20, 2), (170, 22, 2)])
    d.ellipse([x - 40, y + h - 22, x + w + 40, y + h + 60], fill=OCEAN)
    d.ellipse([x + 30, y + h - 14, x + 90, y + h + 30], fill=LEAF)
    d.arc([x + 20, y - 14, x + w - 20, y + h + 6], start=195, end=345,
          fill=PAPER, width=2)
    cx, cy = x + w // 2, y + 22
    d.rounded_rectangle([cx - 26, cy - 9, cx + 26, cy + 11], radius=9,
                        fill=PAPER, outline=INK, width=2)
    d.ellipse([cx - 6, cy - 5, cx + 6, cy + 7], fill=OCEAN)
    d.rectangle([cx - 30, cy + 2, cx - 26, cy + 8], fill=AMBER)
    d.rectangle([cx + 26, cy + 2, cx + 30, cy + 8], fill=AMBER)


def scene_talks(d, x, y, w, h):
    # two figures at a table, speech bubbles: ? vs X
    _sky(d, x, y, w, h, CREAM)
    _ground(d, x, y, w, h, (210, 190, 160))
    ty = y + h - 16
    d.rectangle([x + 20, ty, x + w - 20, ty + 6], fill=BROWN)
    for cx, col in ((x + 62, NAVY), (x + w - 62, INK)):
        d.ellipse([cx - 9, ty - 26, cx + 9, ty - 12], fill=col)
        d.rectangle([cx - 13, ty - 11, cx + 13, ty], fill=col)
    d.rounded_rectangle([x + 12, y + 6, x + 76, y + 24], radius=6,
                        fill=PAPER, outline=NAVY, width=2)
    d.text((x + 26, y + 9), "UNITY?", font=bold(11), fill=NAVY)
    xx = x + 104
    d.line([xx, y + 14, xx + 6, y + 20, xx + 16, y + 8], fill=LEAF, width=4)


def scene_stadium(d, x, y, w, h):
    # floodlit stadium: stands, pitch, goal, ball
    d.rectangle([x, y, x + w, y + int(h * 0.5)], fill=NAVY)
    for ry in range(y + 5, y + int(h * 0.5) - 3, 8):
        for rx in range(x + 5, x + w - 5, 11):
            d.ellipse([rx, ry, rx + 3, ry + 3],
                      fill=PALE if (rx // 11 + ry) % 4 else AMBER)
    for fx in (x + 22, x + w - 22):
        d.line([fx, y + 4, fx, y + 14], fill=PAPER, width=2)
        d.ellipse([fx - 4, y + 2, fx + 4, y + 10], fill=AMBER)
    d.rectangle([x, y + int(h * 0.5), x + w, y + h], fill=LEAF)
    d.line([x, y + int(h * 0.5), x + w, y + int(h * 0.5)], fill=PAPER,
           width=2)
    gx = x + w // 2 - 26
    d.line([gx, y + int(h * 0.5) + 4, gx, y + h - 6], fill=PAPER, width=3)
    d.line([gx + 52, y + int(h * 0.5) + 4, gx + 52, y + h - 6], fill=PAPER,
           width=3)
    d.line([gx, y + int(h * 0.5) + 4, gx + 52, y + int(h * 0.5) + 4],
           fill=PAPER, width=3)
    cx, cy = x + w // 2, y + h - 12
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=PAPER, outline=INK,
              width=2)
    d.polygon([(cx, cy - 4), (cx + 4, cy - 1), (cx + 2, cy + 4),
               (cx - 2, cy + 4), (cx - 4, cy - 1)], fill=INK)


def scene_cricket(d, x, y, w, h):
    # pitch, stumps, bat, red ball
    _sky(d, x, y, w, h, SKY)
    _ground(d, x, y, w, h, LEAF)
    d.rectangle([x + w // 2 - 26, y + int(h * 0.62), x + w // 2 + 26,
                 y + h], fill=SAND)
    for sx in (x + w // 2 - 12, x + w // 2, x + w // 2 + 12):
        d.line([sx, y + 14, sx, y + 34], fill=AMBER, width=3)
    d.line([x + w // 2 - 14, y + 14, x + w // 2 + 14, y + 14], fill=AMBER,
           width=2)
    bx = x + 34
    d.polygon([(bx, y + 8), (bx + 9, y + 8), (bx + 9, y + 22),
               (bx + 20, y + 32), (bx + 13, y + 32), (bx + 2, y + 22)],
              fill=BROWN, outline=INK, width=1)
    d.ellipse([x + w - 52, y + 16, x + w - 38, y + 30], fill=RED)


def scene_city(d, x, y, w, h):
    # generic skyline — fallback for leads with no dedicated scene
    _sky(d, x, y, w, h, SKY)
    base = y + h
    for bx, bw, bh in ((x + 8, 40, 30), (x + 52, 30, 44), (x + 86, 36, 26),
                       (x + 126, 28, 38), (x + 158, 34, 30),
                       (x + 196, 30, 42)):
        _building(d, bx, base - bh, bw, bh, NAVY, win=AMBER)
    d.ellipse([x + w - 34, y + 6, x + w - 14, y + 26], fill=AMBER)


def scene_globe(d, x, y, w, h):
    # generic globe — fallback for global stories
    _sky(d, x, y, w, h, SKY)
    cx, cy = x + w // 2, y + h // 2 + 2
    d.ellipse([cx - 26, cy - 24, cx + 26, cy + 24], fill=OCEAN,
              outline=NAVY, width=2)
    d.ellipse([cx - 16, cy - 12, cx - 2, cy - 2], fill=LEAF)
    d.ellipse([cx + 2, cy + 4, cx + 18, cy + 16], fill=LEAF)
    d.ellipse([cx - 26, cy - 24, cx + 26, cy + 24], outline=NAVY, width=2)
    d.line([cx - 26, cy, cx + 26, cy], fill=NAVY, width=1)
    d.arc([cx - 26, cy - 24, cx + 26, cy + 24], start=270, end=90,
          fill=NAVY, width=1)



def scene_robot(d, x, y, w, h):
    # humanoid military robot on a dark range, robot wolf beside it
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    _stars(d, x, y, w, h, [(10, 6, 2), (200, 8, 2), (120, 5, 2)])
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(40, 40, 50))
    cx = x + w // 2
    d.line([cx, y + 6, cx, y + 1], fill=PAPER, width=2)
    d.rectangle([cx - 13, y + 6, cx + 13, y + 20], fill=PAPER,
                outline=INK, width=2)
    d.rectangle([cx - 8, y + 11, cx + 8, y + 15], fill=RED)
    d.rectangle([cx - 20, y + 22, cx + 20, y + 46], fill=(130, 130, 140),
                outline=INK, width=2)
    d.rectangle([cx - 7, y + 28, cx + 7, y + 36], fill=AMBER)
    d.rectangle([cx - 30, y + 24, cx - 20, y + 44], fill=(100, 100, 110))
    d.rectangle([cx + 20, y + 24, cx + 30, y + 44], fill=(100, 100, 110))
    d.rectangle([cx - 14, y + 46, cx - 3, y + h - 10],
                fill=(100, 100, 110))
    d.rectangle([cx + 3, y + 46, cx + 14, y + h - 10],
                fill=(100, 100, 110))
    d.rectangle([x + 10, y + h - 18, x + 34, y + h - 10],
                fill=(100, 100, 110))
    d.rectangle([x + 34, y + h - 16, x + 42, y + h - 11],
                fill=(100, 100, 110))
    d.rectangle([x + 14, y + h - 24, x + 20, y + h - 18],
                fill=(100, 100, 110))

def scene_hearing(d, x, y, w, h):
    # Senate hearing: senators behind a long desk, lone witness below
    _sky(d, x, y, w, h, CREAM)
    _ground(d, x, y, w, h, (210, 190, 160))
    d.rectangle([x + 8, y + 24, x + w - 8, y + 34], fill=BROWN)
    for cx in range(x + 28, x + w - 16, 42):
        d.ellipse([cx - 8, y + 6, cx + 8, y + 18], fill=INK)
        d.rectangle([cx - 10, y + 18, cx + 10, y + 24], fill=INK)
    cx = x + w // 2
    d.rectangle([cx - 46, y + h - 12, cx + 46, y + h - 4], fill=BROWN)
    d.ellipse([cx - 9, y + h - 30, cx + 9, y + h - 18], fill=NAVY)
    d.rectangle([cx - 12, y + h - 17, cx + 12, y + h - 4], fill=NAVY)
    d.line([cx + 18, y + h - 12, cx + 18, y + h - 20], fill=RED, width=2)
    d.ellipse([cx + 16, y + h - 22, cx + 20, y + h - 18], fill=RED)


def scene_chart(d, x, y, w, h):
    # market crash: white board, grid, steep red falling line + arrow
    d.rectangle([x, y, x + w, y + h], fill=PAPER)
    for gx in range(x + 16, x + w - 8, 28):
        d.line([gx, y + 4, gx, y + h - 4], fill=PALE, width=1)
    for gy in range(y + 8, y + h - 4, 14):
        d.line([x + 8, gy, x + w - 8, gy], fill=PALE, width=1)
    d.line([x + 14, y + 10, x + w - 30, y + h - 16], fill=RED, width=5)
    ax, ay = x + w - 30, y + h - 16
    d.polygon([(ax - 10, ay - 2), (ax + 6, ay - 12), (ax + 10, ay + 2)],
              fill=RED)
    for i, bh in enumerate((18, 14, 10, 6)):
        bx = x + 20 + i * 18
        d.rectangle([bx, y + h - 8 - bh, bx + 10, y + h - 8], fill=TEAL)


SCENES = {
    "ballot": scene_ballot,
    "rugby": scene_rugby,
    "drones": scene_drones,
    "checkpoint": scene_checkpoint,
    "greatwall": scene_greatwall,
    "airlift": scene_airlift,
    "protest": scene_protest,
    "oil": scene_oil,
    "capsule": scene_capsule,
    "talks": scene_talks,
    "stadium": scene_stadium,
    "cricket": scene_cricket,
    "city": scene_city,
    "globe": scene_globe,
    "robot": scene_robot,
    "hearing": scene_hearing,
    "chart": scene_chart,
}

# ================================================================== MAP
# Dotted world map, equirectangular, 64 cols x 32 rows. '#' = land.
# Winners render the same dotted look; pins are numbered to match the
# lead cards. Row 0 is lat ~87N; each row ~5.6 deg; Antarctica omitted.
LAND = [
    "................................................................",
    ".................####.######....................................",
    "..###############...#######.....................................",
    ".##################..#####..............#######################.",
    "..###################...........####..##########################",
    "...#################...........#.###.###########################",
    "....###############...........##################################",
    ".....###############...........#############################....",
    "......###############..........######...##################......",
    ".......##############..........##########################.......",
    "........############.........##############.####..#####.........",
    "..........#######.............###########...###..#######........",
    ".............####.............###########...##...#####..........",
    "...............###.............##########........######.........",
    "..................#####.........########..........#####.........",
    "..................#######.......########........#########.......",
    "..................########......########..........#######.......",
    "...................#######.......######...........#####.........",
    "...................#######.......######...........#########.....",
    "...................######........#####............#########.....",
    "...................######.........####.............#######......",
    "....................####..........###..............######.......",
    "....................####.....................................##.",
    "....................###......................................##.",
    "....................###.........................................",
    ".....................##.........................................",
    "................................................................",
    "................................................................",
    "................................................................",
    "................................................................",
    "................................................................",
    "................................................................",
]
for _row in LAND:
    assert len(_row) == 64, "map row wrong length: " + _row

PIN_NAMES = ["Kyiv", "Rafah", "Washington", "Washington", "Caracas",
             "Pacific", "Atlantic", "Beijing", "Paris", "Jerusalem",
             "Nyala", "New York"]


def lonlat_to_xy(lon, lat, mx, my, mw, mh):
    px = mx + (lon + 180.0) / 360.0 * mw
    py = my + (90.0 - lat) / 180.0 * mh
    return px, py


def paint_map(d, x, y, w, h, pins):
    """Dotted continents + numbered red pins (number = lead card)."""
    cols, rows = 64, 32
    pitch_x, pitch_y = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            if LAND[r][c] == "#":
                d.ellipse([x + c * pitch_x, y + r * pitch_y,
                           x + c * pitch_x + 3, y + r * pitch_y + 3],
                          fill=(140, 140, 140))
    for n, (lon, lat) in pins:
        px, py = lonlat_to_xy(lon, lat, x, y, w, h)
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=PAPER, width=1)
        fnt = bold(8)
        tw = d.textlength(str(n), font=fnt)
        d.text((px - tw / 2, py - 4), str(n), font=fnt, fill=PAPER)


# ================================================================== PAINTERS

def paint_masthead(d):
    """Top line + big serif date + red sub-headline."""
    y = 6
    d.text((MARGIN, y), PAGE["title"], font=bold(13), fill=INK)
    counts = (f"{len(LEADS) + len(BRIEFS)} DATED STORIES \u00b7 "
              f"{len(REGIONS)} REGIONS \u00b7 {PAGE['fields']} FIELDS \u00b7 ALL FROM "
              f"{PAGE['date_short']}")
    cw = d.textlength(counts, font=bold(10))
    d.text((W - MARGIN - cw, y + 2), counts, font=bold(10), fill=GREY)
    d.rectangle([MARGIN, 22, W - MARGIN, 23], fill=INK)

    fnt = shrink_text(d, PAGE["date_long"], SERIF_B, 48, W - 2 * MARGIN)
    d.text((MARGIN, 28), PAGE["date_long"], font=fnt, fill=INK)
    sub = shrink_text(d, PAGE["subhead"], SANS_B, 13, W - 2 * MARGIN - 8)
    d.text((MARGIN, 80), PAGE["subhead"], font=sub, fill=RED)
    return 98


def paint_numbers(d, top):
    """(a) THE DAY IN NUMBERS strip: 6 big figures + labels."""
    d.rectangle([MARGIN, top, W - MARGIN, top + 1], fill=INK)
    cell_w = (W - 2 * MARGIN) / len(NUMBERS)
    for i, (num, label) in enumerate(NUMBERS):
        cx = MARGIN + i * cell_w
        if i:
            d.line([cx, top + 6, cx, top + 34], fill=PALE, width=1)
        d.text((cx + 8, top + 4), num, font=bold(20), fill=DARKRED)
        d.text((cx + 8, top + 28), label, font=plain(9), fill=GREY)
    d.rectangle([MARGIN, top + 40, W - MARGIN, top + 41], fill=INK)
    return top + 41


def paint_region_chips(d, top):
    """(d) Per-region counts as coloured chips."""
    x = MARGIN
    y = top + 4
    fnt = bold(10)
    for name, count, color in REGIONS:
        label = f"{name} {count}"
        chip_w = int(d.textlength(label, font=fnt)) + 14
        d.rounded_rectangle([x, y, x + chip_w, y + 17], radius=8,
                            fill=color)
        d.text((x + 7, y + 3), label, font=fnt, fill=PAPER)
        x += chip_w + 5
    return top + 25


def paint_utc_bar(d, top):
    """(b) THE DAY IN UTC timeline strip."""
    d.rectangle([MARGIN, top, W - MARGIN, top + 20], fill=INK)
    label = "THE DAY IN UTC"
    d.text((MARGIN + 8, top + 4), label, font=bold(11), fill=AMBER)
    items = "   \u00b7   ".join(f"{t}  {ev}" for t, ev in TIMELINE)
    fnt = shrink_text(d, items, SANS, 11, W - 2 * MARGIN - 130)
    d.text((MARGIN + 118, top + 4), items, font=fnt, fill=PAPER)
    return top + 20


def measure_leads(d, inner_w):
    """Wrap every lead; headline/summary 2 lines, why-it-matters 1 line."""
    tag_f, head_f, body_f, why_f = bold(9), bold(14), plain(11), plain(9)
    measured = []
    for lead in LEADS:
        head_lines = fit_words(d, lead["head"], head_f, inner_w)
        body_lines = fit_words(d, lead["body"], body_f, inner_w)
        why_text = "WHY IT MATTERS  " + lead["why"]
        why_lines = fit_words(d, why_text, plain(8), inner_w)
        assert len(head_lines) <= 2, "headline too long: " + lead["head"]
        assert len(body_lines) <= 2, "summary too long: " + lead["body"]
        assert len(why_lines) <= 1, "why too long: " + lead["why"]
        measured.append((lead, head_lines, body_lines, why_lines))
    return measured


SCENE_H = 72
CARD_H = 163


def paint_lead_card(d, img, x, y, col_w, card):
    """One lead card: full-bleed scene + kicker + tag + headline + body
    + WHY IT MATTERS. Number badge + kicker bar sit ON the scene.
    The scene is rendered to a temp image first so no shape can bleed
    outside the scene band (a scene that overflowed once covered the
    tag line below it)."""
    lead, head_lines, body_lines, why_lines = card
    pad = 8
    inner = col_w - 2 * pad
    d.rectangle([x, y, x + col_w, y + CARD_H],
                outline=(150, 150, 150), width=1)
    # (e) scene fills the card width; kicker bar + number badge on it
    scene_img = Image.new("RGB", (col_w - 2, SCENE_H), PAPER)
    sd = ImageDraw.Draw(scene_img)
    SCENES[lead["scene"]](sd, 0, 0, col_w - 2, SCENE_H)
    img.paste(scene_img, (x + 1, y + 1))
    d.ellipse([x + 6, y + 6, x + 24, y + 24], fill=PAPER, outline=INK,
              width=1)
    n = str(lead["n"])
    fnt = bold(11)
    tw = d.textlength(n, font=fnt)
    d.text((x + 15 - tw / 2, y + 8), n, font=fnt, fill=INK)
    kfnt = bold(10)
    kw = int(d.textlength(lead["kicker"], font=kfnt)) + 12
    kx = x + col_w - 1 - kw
    d.rectangle([kx, y + 6, x + col_w - 1, y + 20], fill=RED)
    d.text((kx + 6, y + 8), lead["kicker"], font=kfnt, fill=PAPER)

    tag_y = y + SCENE_H + 6
    d.text((x + pad, tag_y), lead["tag"], font=bold(9), fill=RED)
    chip_left = badge_chip(d, x + col_w - pad, tag_y - 1, lead["badge"])
    shown = lead["src"]
    while shown:
        src_w = d.textlength(shown, font=plain(9))
        tag_w = d.textlength(lead["tag"], font=bold(9))
        if pad + tag_w + 8 + src_w + 6 <= chip_left - x:
            break
        if "," in shown:
            shown = shown.split(",")[0]
        else:
            shown = ""
    if shown:
        d.text((chip_left - 6 - d.textlength(shown, font=plain(9)),
                tag_y + 1), shown, font=plain(9), fill=GREY)

    hy = tag_y + 14
    for j, line in enumerate(head_lines):
        d.text((x + pad, hy + j * 15), line, font=bold(14), fill=INK)
    by = hy + len(head_lines) * 15 + 2
    for j, line in enumerate(body_lines):
        d.text((x + pad, by + j * 12), line, font=plain(11), fill=INK)
    wy = by + len(body_lines) * 12 + 3
    d.text((x + pad, wy), "WHY IT MATTERS  ", font=bold(8), fill=RED)
    pre_w = d.textlength("WHY IT MATTERS  ", font=bold(8))
    d.text((x + pad + pre_w, wy), lead["why"], font=plain(8), fill=INK)


def paint_lead_grid(d, img, top):
    """4 columns x 3 rows of lead cards."""
    gap = 6
    col_w = (W - 2 * MARGIN - 3 * gap) // 4
    pad = 8
    inner = col_w - 2 * pad
    measured = measure_leads(d, inner)
    y = top
    for r in range(3):
        x = MARGIN
        for c in range(4):
            paint_lead_card(d, img, x, y, col_w, measured[r * 4 + c])
            x += col_w + gap
        y += CARD_H + gap
    print("grid ends at", y - gap)
    return y - gap

def paint_map_panel(d, top):
    """(c) WHERE IT HAPPENED: dotted map + numbered pins + pin list."""
    x, w = MARGIN, 320
    d.text((x, top), "WHERE IT HAPPENED", font=bold(12), fill=INK)
    hw = d.textlength("WHERE IT HAPPENED", font=bold(12))
    d.text((x + hw + 8, top + 2), "numbers match pictures 1\u201312",
           font=plain(9), fill=GREY)
    map_y = top + 18
    map_h = 140
    paint_map(d, x, map_y, w, map_h,
              [(lead["n"], lead["pin"]) for lead in LEADS])
    ly = map_y + map_h + 6
    for i, name in enumerate(PIN_NAMES):
        col, row = divmod(i, 6)
        bx = x + col * 160
        ty = ly + row * 11
        d.text((bx, ty), f"{i + 1} {name}", font=plain(10), fill=INK)
    return ly + 6 * 11


def paint_briefs(d, top, left, width):
    """24 briefs in 3 columns x 8 rows, numbered, source + badge inline.
    Briefs are winner-short: story + source + badge fits 2 lines."""
    d.text((left, top), "ALSO ON THURSDAY 3 DECEMBER \u2014 24 MORE",
           font=bold(13), fill=INK)
    legend = ("CONFIRMED 2+ \u00b7 OFFICIAL \u00b7 REPORTED 1 "
              "\u00b7 CLAIM 1")
    lw = d.textlength(legend, font=bold(9))
    hw = d.textlength("ALSO ON THURSDAY 3 DECEMBER \u2014 24 MORE",
                      font=bold(13))
    assert hw + lw + 12 <= width, "briefs header collides with legend"
    d.text((left + width - lw, top + 3), legend, font=bold(9), fill=GREY)
    y = top + 20
    d.rectangle([left, y, left + width, y + 1], fill=INK)
    y += 6
    gap = 12
    col_w = (width - 2 * gap) // 3
    wrapped = []
    for text, src, badge in BRIEFS:
        full = text + "  \u2014 " + src + " \u00b7 " + badge
        lines = fit_words(d, full, plain(10), col_w - 18)
        assert len(lines) <= 2, "brief too long: " + full
        wrapped.append(lines)
    for idx, lines in enumerate(wrapped):
        col, row = divmod(idx, 8)
        bx = left + col * (col_w + gap)
        ty = y + row * 24
        d.text((bx, ty), str(idx + 13) + ".", font=bold(10), fill=RED)
        for j, line in enumerate(lines):
            d.text((bx + 22, ty + j * 11), line, font=plain(10), fill=INK)
    end_y = y + 8 * 24
    print("briefs end at", end_y)
    return end_y


def paint_footer(d, top):
    """Red DATE CHECK box (excluded + still to come), then footnote."""
    y = top + 6
    excl = fit_words(d, LEFT_OUT, plain(11), W - 2 * MARGIN - 20)
    still = fit_words(d, STILL_TO_COME, plain(11), W - 2 * MARGIN - 20)
    box_h = 18 + len(excl) * 12 + len(still) * 12 + 8
    print("footer lines:", len(excl), "+", len(still),
          "footer ends at", y + box_h)
    d.rectangle([MARGIN, y, W - MARGIN, y + box_h], fill=RED)
    d.text((MARGIN + 10, y + 3),
           "DATE CHECK \u2014 LEFT OUT AS EARLIER DAYS' NEWS:",
           font=bold(11), fill=PAPER)
    ly = y + 17
    for j, line in enumerate(excl):
        d.text((MARGIN + 10, ly + j * 12), line, font=plain(11),
               fill=PAPER)
    sy = ly + len(excl) * 12 + 1
    d.text((MARGIN + 10, sy), "STILL TO COME:  ", font=bold(11),
           fill=PAPER)
    pre_w = d.textlength("STILL TO COME:  ", font=bold(11))
    for j, line in enumerate(still):
        d.text((MARGIN + 10 + (pre_w if j == 0 else 0), sy + j * 12),
               line, font=plain(11), fill=PAPER)
    fy = y + box_h + 5
    foot = fit_words(d, FOOTNOTE, plain(10), W - 2 * MARGIN)
    for j, line in enumerate(foot):
        d.text((MARGIN, fy + j * 12), line, font=plain(10), fill=INK)
    print("page ends at", fy + len(foot) * 12)
    assert fy + len(foot) * 12 <= H - 4, "page overflow"


def build():
    assert sum(c for _, c, _ in REGIONS) == len(LEADS) + len(BRIEFS), \
        "region chips must sum to the story total"
    assert len(NUMBERS) in (5, 6), "numbers strip needs 5-6 figures"
    assert len(TIMELINE) in (5, 6), "UTC timeline needs 5-6 events"
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    top = paint_masthead(d)
    top = paint_numbers(d, top)
    top = paint_region_chips(d, top)
    top = paint_utc_bar(d, top)
    grid_end = paint_lead_grid(d, img, top + 6)
    lower = grid_end + 6
    map_end = paint_map_panel(d, lower)
    briefs_end = paint_briefs(d, lower, MARGIN + 332, W - 2 * MARGIN - 332)
    print("map ends at", map_end, "| briefs end at", briefs_end)
    paint_footer(d, max(map_end, briefs_end))
    img.save(OUTFILE, optimize=True)
    print("saved", OUTFILE)


if __name__ == "__main__":
    build()
