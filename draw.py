#!/usr/bin/env python3
"""make.fun news-image entry: Thursday 3 December 2026 (HYBRID).

Layout and all text are drawn in code with PIL. The twelve lead scenes
are photographs generated with an AI image model (FLUX.1 schnell) and
placed full-bleed at the top of each lead card; the footnote says so
honestly. Nothing here is copied from an earlier day's entry: every
line below was composed in this session from the prep report's verified
story list (~/workspace/makefun/news-image-20261203/prep-report.md).

Run:  python3 draw.py
Writes: entry-new.png (1024x1024) and entry-new-300.png (300px check).
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SCENES = os.path.join(HERE, "scenes")

PAGE_W, PAGE_H = 1024, 1024
MX = 12                      # side margin
CW = 244                     # lead card width
CH = 164                     # lead card height
SCENE_H = 74                 # lead scene height inside the card
BAND_H = 311                 # vertical slice taken from each 1024px scene

DEJAVU = "/usr/share/fonts/truetype/dejavu/"
LIB = "/usr/share/fonts/truetype/liberation/"

def font(path, size):
    return ImageFont.truetype(path, size)

# ---- fonts ----
F_MAST = font(LIB + "LiberationSans-Bold.ttf", 15)
F_MAST_R = font(LIB + "LiberationSans-Bold.ttf", 11)
F_DATE = font(DEJAVU + "DejaVuSerif-Bold.ttf", 42)
F_SUB = font(LIB + "LiberationSans-Bold.ttf", 14)
F_NUM = font(DEJAVU + "DejaVuSerif-Bold.ttf", 30)
F_NUMCAP = font(DEJAVU + "DejaVuSans.ttf", 11)
F_CHIP = font(LIB + "LiberationSans-Bold.ttf", 11)
F_TL_LABEL = font(LIB + "LiberationSans-Bold.ttf", 12)
F_TL = font(DEJAVU + "DejaVuSans.ttf", 11)
F_TAG = font(LIB + "LiberationSans-Bold.ttf", 10)
F_TAG_S = font(LIB + "LiberationSans-Bold.ttf", 9)  # fallback for long tags
F_SRC = font(LIB + "LiberationSans-Regular.ttf", 10)
F_BADGE = font(LIB + "LiberationSans-Bold.ttf", 9)
F_HEAD = font(LIB + "LiberationSans-Bold.ttf", 14)
F_SUM = font(DEJAVU + "DejaVuSans.ttf", 11)
F_WHY_L = font(LIB + "LiberationSans-Bold.ttf", 9)
F_WHY = font(LIB + "LiberationSans-Regular.ttf", 9)
F_KICK = font(LIB + "LiberationSans-Bold.ttf", 11)
F_PIN1 = font(LIB + "LiberationSans-Bold.ttf", 12)
F_PIN2 = font(LIB + "LiberationSans-Bold.ttf", 10)
F_PINM1 = font(LIB + "LiberationSans-Bold.ttf", 11)
F_PINM2 = font(LIB + "LiberationSans-Bold.ttf", 9)
F_MAPHEAD = font(LIB + "LiberationSans-Bold.ttf", 14)
F_MAPSUB = font(LIB + "LiberationSans-Regular.ttf", 11)
F_LOC = font(LIB + "LiberationSans-Regular.ttf", 11)
F_LOCN = font(LIB + "LiberationSans-Bold.ttf", 11)
F_BRIEFHEAD = font(LIB + "LiberationSans-Bold.ttf", 13)
F_LEGEND = font(LIB + "LiberationSans-Bold.ttf", 10)
F_BRIEF = font(DEJAVU + "DejaVuSans.ttf", 10)
F_BRIEFN = font(LIB + "LiberationSans-Bold.ttf", 10)
F_DC_LABEL = font(LIB + "LiberationSans-Bold.ttf", 12)
F_DC = font(LIB + "LiberationSans-Regular.ttf", 11)
F_FOOT = font(LIB + "LiberationSans-Regular.ttf", 10)

# ---- colours ----
INK = (18, 18, 18)
RED = (178, 34, 34)
NUM_RED = (160, 30, 30)
GREY = (110, 110, 110)
LIGHT_GREY = (200, 200, 200)
GOLD = (206, 152, 31)
DOT_GREY = (140, 140, 140)
BORDER = (205, 205, 205)
WHITE = (255, 255, 255)

# ---- data (verified stories, prep report) ----
MASTHEAD_RIGHT = "36 DATED STORIES · 9 REGIONS · 19 FIELDS · ALL FROM THURSDAY 3 DECEMBER 2026"
DATE_LINE = "Thursday, 3 December 2026"
SUBHEAD = "KYIV MALL HIT: 4 KILLED — BITCOIN -12%, TWO-YEAR LOW — HUANG GRILLED 3 HOURS IN SENATE"

NUMBERS = [
    ("4", "killed, Kyiv mall strike"),
    ("500", "troops to Gaza in 60 days"),
    ("-12%", "Bitcoin plunge"),
    ("181,000", "jobless claims, 58-yr low"),
    ("+3.6°C", "El Niño above normal"),
    ("63", "pardons signed"),
]

REGIONS = [
    ("EUROPE", 8, (31, 56, 100)),
    ("N. AMERICA", 6, (0, 110, 110)),
    ("E & SE ASIA", 6, (46, 125, 70)),
    ("MID EAST", 5, (176, 92, 40)),
    ("GLOBAL", 5, (105, 105, 105)),
    ("LAT. AM.", 2, (120, 70, 30)),
    ("S. ASIA", 2, (110, 70, 110)),
    ("AFRICA", 1, (62, 105, 150)),
    ("OCEANIA", 1, (214, 158, 32)),
]

TIMELINE = [
    "≈00:00 Nyala drone hit",
    "02:21 M5.3 quake",
    "≈03:00 Rassvet launch",
    "13:30 Jobless claims low",
    "20:14 Clipper flyby",
    "≈21:16 Macron: 8 reactors",
]

# Each lead: tag, headline, summary, source as printed on the card,
# badge, scene file, vertical crop of the 1024px scene, kicker,
# why-it-matters line, map pin (display lon, lat).
# L3's card prints "Reuters" only: the prep report sources it to
# Reuters and AP, but "Reuters, AP" does not fit the tag line, so the
# second source is carried in the prep report and README instead.
LEADS = [
    dict(tag="KYIV, UKRAINE · WAR", head="RUSSIAN STRIKE HITS KYIV MALL; 4 KILLED",
         body="Daytime strike on Obolon mall, third straight day of attacks on the capital.",
         src="Reuters", badge="CONFIRMED", scene="01_kyiv_mall.png", crop_y=340,
         kicker="MALL HIT · 4 KILLED", why="Third day of daytime Kyiv strikes.",
         pin=(30.5, 50.4)),
    dict(tag="GAZA · DIPLOMACY", head="500 TROOPS TO DEPLOY TO GAZA IN 60 DAYS",
         body="US-backed force to secure Rafah; Morocco, Kosovo, Albania to contribute.",
         src="Reuters", badge="OFFICIAL", scene="02_gaza_checkpoint.png", crop_y=340,
         kicker="500 TROOPS · 60 DAYS", why="First foreign troops in Gaza.",
         pin=(26.0, 22.0)),
    dict(tag="WASHINGTON, US · CHIPS", head="HUANG GRILLED 3 HOURS OVER CHINA CHIPS",
         body="Nvidia chief denies lying on smuggled chips; Warren to seek DOJ referral.",
         src="Reuters", badge="CONFIRMED", scene="03_senate_hearing.png", crop_y=340,
         kicker="3-HOUR GRILLING", why="Spy-affair scandal hits the Senate.",
         pin=(-77.0, 42.0)),
    dict(tag="WASHINGTON, US · ENERGY", head="TRUMP SIGNS SWEEPING PERMIT OVERHAUL",
         body="Energy reviews cut to 2 years; NEPA challenges cut from 6 years to 150 days.",
         src="Reuters", badge="CONFIRMED", scene="04_signing_desk.png", crop_y=430,
         kicker="SIGNED INTO LAW", why="Biggest permitting rewrite in years.",
         pin=(-90.0, 31.0)),
    dict(tag="VENEZUELA · POLITICS", head="GONZÁLEZ FLIES HOME AFTER 2 YEARS IN EXILE",
         body="Leaves Madrid for Caracas; due with Machado on Dec 5.",
         src="Reuters", badge="CONFIRMED", scene="05_plane_takeoff.png", crop_y=380,
         kicker="BACK AFTER 2 YEARS", why="Exile ends after Maduro's capture.",
         pin=(-66.9, 10.5)),
    dict(tag="GENEVA · CLIMATE", head="STRONGEST EL NIÑO ON RECORD, UN WARNS",
         body="Pacific +3.6°C above normal; peaks Dec–Jan, lasts well into 2027.",
         src="WMO, UN", badge="OFFICIAL", scene="06_elnino_ocean.png", crop_y=340,
         kicker="+3.6°C · RECORD", why="2027 set to be warmer than 2026.",
         pin=(-150.0, 0.0)),
    dict(tag="ATLANTIC · SPACE", head="EUROPA CLIPPER SLINGSHOTS PAST EARTH",
         body="Closest approach 3,200 km at 20:14 UTC; all 9 instruments on for calibration.",
         src="NASA", badge="OFFICIAL", scene="07_clipper_space.png", crop_y=450,
         kicker="20:14 UTC FLYBY", why="Jupiter arrival set for April 2030.",
         pin=(-30.0, 10.0)),
    dict(tag="CHINA · DEFENCE", head="CHINA UNVEILS HUMANOID MILITARY ROBOT",
         body="Armour-clad robot crawls, plants a dummy charge, signals robotic wolves.",
         src="Reuters", badge="CONFIRMED", scene="08_humanoid_robot.png", crop_y=120,
         kicker="ROBOT SOLDIER", why="Debuts at Zhuhai air show next week.",
         pin=(116.4, 39.9)),
    dict(tag="PARIS · DEFENCE", head="DENMARK JOINS FRENCH NUCLEAR UMBRELLA",
         body="Frederiksen signs deterrence pact with Macron; no nukes on Danish soil.",
         src="Reuters", badge="CONFIRMED", scene="09_paris_dusk.png", crop_y=420,
         kicker="FRENCH UMBRELLA", why="A dozen allies seek Paris's shield.",
         pin=(2.35, 48.85)),
    dict(tag="JERUSALEM · POLITICS", head="EISENKOT BACK IN RACE TO OUST NETANYAHU",
         body="Six Bennett partners break ranks to negotiate with Eisenkot; deadline Dec 6.",
         src="Reuters", badge="CONFIRMED", scene="10_knesset_dusk.png", crop_y=400,
         kicker="DEC 6 DEADLINE", why="Coalition snag turns into a lifeline.",
         pin=(42.0, 36.0)),
    dict(tag="NYALA, SUDAN · WAR", head="DRONE HITS UN GUESTHOUSE IN DARFUR",
         body="Hits CARE compound at ~02:00 local; UN staff inside, none harmed.",
         src="UN News", badge="CONFIRMED", scene="11_darfur_night.png", crop_y=420,
         kicker="UN HOUSE HIT · 02:00", why="Attack on aid workers in Darfur.",
         pin=(20.0, 4.0)),
    dict(tag="GLOBAL · MARKETS", head="BITCOIN CRASHES 12% TO A TWO-YEAR LOW",
         body="AI-encryption fears trigger rout; crypto market value falls below $2 trillion.",
         src="Reuters", badge="CONFIRMED", scene="12_bitcoin_desk.png", crop_y=620,
         kicker="-12% · 2-YEAR LOW", why="NSA warning sparked the sell-off.",
         pin=(-60.0, 48.0)),
]
# Pin display positions are nudged off true lon/lat where neighbouring
# pins would merge on the small map (leads 2, 3, 4, 10, 11, 12); the
# location list below the map names the true place for each number.

BRIEFS = [
    ("Trump signs 63 pardons, incl. 9 Clean Air Act", "AP", "CONFIRMED"),
    ("Le Pen: France can't afford Ukraine aid", "Reuters", "CONFIRMED"),
    ("Jobless claims 181,000, lowest since 1969", "Labor Dept", "OFFICIAL"),
    ("M5.3 quake off Queensland; 1,000 felt it", "Geoscience AU", "OFFICIAL"),
    ("Russia launches 3rd Rassvet satellite batch", "Russian MoD", "CONFIRMED"),
    ("Rapidus delays 2nm chips to FY2029", "Reuters", "CONFIRMED"),
    ("Japan mulls ¥300bn rare-earth plan", "Kyodo", "REPORTED"),
    ("DeepSeek limits open-source releases", "Reuters", "CONFIRMED"),
    ("Anthropic AI lab in India early 2027", "Reuters", "CONFIRMED"),
    ("Japan–South Korea summit set for January", "Kyodo", "REPORTED"),
    ("Macron to announce 8 new reactors", "Reuters", "CONFIRMED"),
    ("Lebanon clashes; 2 ministers walk out", "AP", "REPORTED"),
    ("Gaza: 1 killed Thursday; 1,735 since truce", "Anadolu", "REPORTED"),
    ("Houthi missile debris wounds 4 in Riyadh", "AFP", "REPORTED"),
    ("Ukraine hryvnia to switch reference to euro", "Reuters", "CONFIRMED"),
    ("Russia summons UK, French envoys", "Reuters", "CONFIRMED"),
    ("Mexico: citizens recruited to fight in Ukraine", "Reuters", "REPORTED"),
    ("Govts push post-quantum encryption plans", "Reuters", "CONFIRMED"),
    ("Chiefs beat Rams 33–23 on Thursday night", "USA Today", "CONFIRMED"),
    ("Tottenham 1–1 Fulham in only PL match", "Sportradar", "CONFIRMED"),
    ("S&P +0.1%, Nasdaq +0.3%, Dow -0.2%", "Markets", "CONFIRMED"),
    ("India court refuses to ban Ramayana film", "Times Now", "CONFIRMED"),
    ("China moves US scholar Min Zin to detention", "Reuters", "REPORTED"),
    ("Delta IT glitch delays flights", "The Hill", "REPORTED"),
]

LOCATIONS = [
    "Kyiv", "Rafah", "Washington", "Washington", "Caracas", "Pacific",
    "Atlantic", "Beijing", "Paris", "Jerusalem", "Nyala", "New York",
]

LEFT_OUT = [
    "Kyiv attacks, 21 killed (Dec 2)",
    "Epstein Act II passed Senate (Dec 2)",
    "Buffett + Michael Caine died (Dec 1)",
    "Kuaizhou-11 launch, 4 mice (Dec 2)",
    "Kim–Xi talks (Dec 1)",
    "NSA encryption advisory (Dec 2)",
    "Spotify Wrapped (Dec 2)",
    "Texas plane crash, 2 killed (Dec 2)",
]

STILL_TO_COME = [
    "US Nov jobs report (Fri Dec 4)",
    "González appears with Machado (Sat Dec 5)",
    "Hasan execution set (Sat Dec 5)",
    "NZ–India 2nd Test begins (Fri Dec 4)",
]

FOOTNOTE = ("Scenes generated with an AI image model; layout and text drawn in code. "
            "Every story here happened, or was first reported, on Thursday 3 December 2026 "
            "(local time where it happened).")

# Dotted world map: land cells as (first col, last col) per row of a
# 64 x 24 grid (lon -180..180, lat 78..-58). Hand-drawn from the shape
# of the continents; the map is a stylised guide, the numbered pins
# and the location list carry the geography.
LAND = {
    0: [(12, 16), (24, 28)],
    1: [(2, 28), (39, 63)],
    2: [(2, 22), (25, 27), (29, 29), (33, 36), (37, 63)],
    3: [(5, 22), (31, 32), (33, 37), (37, 63)],
    4: [(7, 22), (30, 38), (39, 60)],
    5: [(10, 20), (30, 38), (40, 58)],
    6: [(10, 21), (30, 39), (40, 57)],
    7: [(11, 21), (29, 36), (38, 42), (43, 56)],
    8: [(12, 21), (29, 41), (40, 43), (44, 47), (49, 56)],
    9: [(13, 17), (29, 41), (40, 43), (45, 48), (49, 53)],
    10: [(15, 18), (29, 41), (46, 48), (49, 53)],
    11: [(16, 19), (30, 42), (50, 53)],
    12: [(18, 22), (31, 40), (49, 55)],
    13: [(18, 23), (31, 39), (50, 56)],
    14: [(18, 24), (32, 39), (51, 57)],
    15: [(18, 24), (32, 38), (52, 57)],
    16: [(19, 25), (33, 38), (52, 58)],
    17: [(19, 24), (41, 42), (52, 58)],
    18: [(19, 23), (34, 37), (53, 58), (62, 62)],
    19: [(19, 22), (62, 62)],
    20: [(19, 21), (62, 63)],
    21: [(19, 20)],
    22: [(19, 20)],
    23: [(19, 19)],
}


def wrap(text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            while fnt.getlength(cur) > max_w:  # overlong word: hard split
                cut = len(cur)
                while cut > 1 and fnt.getlength(cur[:cut]) > max_w:
                    cut -= 1
                lines.append(cur[:cut])
                cur = cur[cut:]
    if cur:
        lines.append(cur)
    return lines


def prep_scene(lead):
    """Crop one horizontal band from the generated scene and size it
    to the card. Scene 11 gets its drone composited into the band:
    the drone sits high in the generated frame, above the courtyard,
    so the patch is pasted over black sky where no seam can show."""
    img = Image.open(os.path.join(SCENES, lead["scene"])).convert("RGB")
    y0 = lead["crop_y"]
    band = img.crop((0, y0, 1024, y0 + BAND_H))
    if lead["scene"] == "11_darfur_night.png":
        drone = img.crop((400, 200, 580, 300))
        band.paste(drone, (430, 10))
    return band.resize((CW, SCENE_H), Image.LANCZOS)


def draw_page():
    page = Image.new("RGB", (PAGE_W, PAGE_H), WHITE)
    d = ImageDraw.Draw(page)
    right = PAGE_W - MX

    # ---------- masthead ----------
    d.text((MX, 6), "THE WORLD IN ONE DAY", font=F_MAST, fill=INK)
    rw = F_MAST_R.getlength(MASTHEAD_RIGHT)
    d.text((right - rw, 9), MASTHEAD_RIGHT, font=F_MAST_R, fill=GREY)
    d.line([(MX, 26), (right, 26)], fill=INK, width=2)

    # ---------- date + sub-headline ----------
    d.text((MX, 30), DATE_LINE, font=F_DATE, fill=INK)
    d.text((MX, 78), SUBHEAD, font=F_SUB, fill=RED)
    d.line([(MX, 96), (right, 96)], fill=INK, width=1)

    # ---------- the day in numbers ----------
    col_w = (right - MX) / 6
    for i, (big, cap) in enumerate(NUMBERS):
        cx = MX + i * col_w
        d.text((cx + 4, 102), big, font=F_NUM, fill=NUM_RED)
        d.text((cx + 4, 136), cap, font=F_NUMCAP, fill=GREY)
        if i:
            d.line([(cx, 104), (cx, 148)], fill=LIGHT_GREY, width=1)
    d.line([(MX, 154), (right, 154)], fill=INK, width=1)

    # ---------- region chips ----------
    x = MX
    y = 160
    for name, count, color in REGIONS:
        label = f"{name} {count}"
        w = F_CHIP.getlength(label) + 16
        d.rounded_rectangle([x, y, x + w, y + 18], radius=9, fill=color)
        d.text((x + 8, y + 3), label, font=F_CHIP, fill=WHITE)
        x += w + 6
    d.line([(MX, 186), (right, 186)], fill=INK, width=1)

    # ---------- the day in utc ----------
    d.rectangle([MX, 192, right, 214], fill=INK)
    tx = MX + 8
    d.text((tx, 197), "THE DAY IN UTC", font=F_TL_LABEL, fill=GOLD)
    tx += F_TL_LABEL.getlength("THE DAY IN UTC") + 14
    for i, item in enumerate(TIMELINE):
        if i:
            d.text((tx, 198), "·", font=F_TL, fill=GREY)
            tx += F_TL.getlength("·") + 8
        d.text((tx, 198), item, font=F_TL, fill=WHITE)
        tx += F_TL.getlength(item) + 8
    assert tx <= right, f"timeline overflows by {tx - right:.0f}px"

    # ---------- lead grid ----------
    grid_y = [222, 390, 558]
    grid_x = [MX, MX + CW + 8, MX + 2 * (CW + 8), MX + 3 * (CW + 8)]
    for idx, lead in enumerate(LEADS):
        cx = grid_x[idx % 4]
        cy = grid_y[idx // 4]
        scene = prep_scene(lead)
        page.paste(scene, (cx, cy))
        d.rectangle([cx, cy, cx + CW - 1, cy + CH - 1], outline=BORDER, width=1)
        # pin number
        px, py = cx + 15, cy + 15
        d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=WHITE, outline=RED, width=1)
        pin_font = F_PIN1 if idx + 1 < 10 else F_PIN2
        num = str(idx + 1)
        nw = pin_font.getlength(num)
        d.text((px - nw / 2, py - 8 if idx + 1 < 10 else py - 7), num,
               font=pin_font, fill=INK)
        # kicker bar, top right of the scene
        kw = F_KICK.getlength(lead["kicker"]) + 14
        d.rectangle([cx + CW - kw, cy + 5, cx + CW - 1, cy + 22], fill=RED)
        d.text((cx + CW - kw + 7, cy + 8), lead["kicker"], font=F_KICK, fill=WHITE)
        # tag line: tag + source + badge. The two Washington tags are
        # long; they step down one point so the source and badge still fit.
        ty = cy + SCENE_H + 6
        tag_font = F_TAG
        tag_w = tag_font.getlength(lead["tag"])
        src_w = F_SRC.getlength(lead["src"]) if lead["src"] else 0
        bw = F_BADGE.getlength(lead["badge"]) + 10
        if 4 + tag_w + 4 + src_w + 6 + bw + 4 > CW:
            tag_font = F_TAG_S
            tag_w = tag_font.getlength(lead["tag"])
        d.text((cx + 4, ty), lead["tag"], font=tag_font, fill=RED)
        sx = cx + 4 + tag_w + 4
        if lead["src"]:
            d.text((sx, ty), lead["src"], font=F_SRC, fill=GREY)
            sx += src_w + 6
        d.rectangle([cx + CW - 4 - bw, ty - 1, cx + CW - 4, ty + 12], fill=INK)
        d.text((cx + CW - 4 - bw + 5, ty + 1), lead["badge"], font=F_BADGE, fill=WHITE)
        assert sx <= cx + CW - 4 - bw, f"lead {idx+1} tag line overflows"
        # headline (<=2 lines)
        hy = cy + SCENE_H + 20
        head_lines = wrap(lead["head"], F_HEAD, CW - 8)
        assert len(head_lines) <= 2, f"lead {idx+1} headline {len(head_lines)} lines"
        for j, line in enumerate(head_lines):
            d.text((cx + 4, hy + j * 16), line, font=F_HEAD, fill=INK)
        # summary (<=2 lines)
        sy = hy + 34
        sum_lines = wrap(lead["body"], F_SUM, CW - 8)
        assert len(sum_lines) <= 2, f"lead {idx+1} summary {len(sum_lines)} lines"
        for j, line in enumerate(sum_lines):
            d.text((cx + 4, sy + j * 12), line, font=F_SUM, fill=INK)
        # why it matters (one line)
        wy = sy + 24
        label = "WHY IT MATTERS "
        lw = F_WHY_L.getlength(label)
        d.text((cx + 4, wy), label, font=F_WHY_L, fill=RED)
        why_w = F_WHY.getlength(lead["why"])
        assert lw + why_w <= CW - 8, f"lead {idx+1} why overflows by {lw + why_w - (CW - 8):.0f}px"
        d.text((cx + 4 + lw, wy), lead["why"], font=F_WHY, fill=INK)

    grid_end = grid_y[2] + CH

    # ---------- bottom: map + briefs ----------
    by = grid_end + 8
    d.text((MX, by), "WHERE IT HAPPENED", font=F_MAPHEAD, fill=INK)
    sub = "numbers match pictures 1–12"
    d.text((MX + F_MAPHEAD.getlength("WHERE IT HAPPENED") + 8, by + 2),
           sub, font=F_MAPSUB, fill=GREY)
    map_x0, map_y0 = MX, by + 22
    map_w, map_h = 320, 100
    dx, dy = map_w / 64, map_h / 24
    for r, spans in LAND.items():
        for c0, c1 in spans:
            for c in range(c0, c1 + 1):
                cx = map_x0 + c * dx + dx / 2
                cy = map_y0 + r * dy + dy / 2
                d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=DOT_GREY)
    for i, lead in enumerate(LEADS):
        lon, lat = lead["pin"]
        px = map_x0 + (lon + 180) / 360 * map_w
        py = map_y0 + (78 - lat) / 136 * map_h
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=WHITE)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED)
        pf = F_PINM1 if i + 1 < 10 else F_PINM2
        num = str(i + 1)
        nw = pf.getlength(num)
        d.text((px - nw / 2, py - 7 if i + 1 < 10 else py - 6), num, font=pf, fill=WHITE)
    # location list, two columns
    ly = map_y0 + map_h + 6
    for col in range(2):
        lx = MX + col * 170
        for row in range(6):
            n = col * 6 + row
            yy = ly + row * 11
            d.text((lx, yy), f"{n + 1}", font=F_LOCN, fill=RED)
            d.text((lx + 18, yy), LOCATIONS[n], font=F_LOC, fill=INK)
    map_end = ly + 6 * 11

    # briefs panel
    bx = 348
    d.text((bx, by), "ALSO ON THURSDAY 3 DECEMBER — 24 MORE",
           font=F_BRIEFHEAD, fill=INK)
    legend = "CONFIRMED 23 · OFFICIAL 5 · REPORTED 8 · CLAIM 0"
    lw = F_LEGEND.getlength(legend)
    d.text((right - lw, by + 2), legend, font=F_LEGEND, fill=GREY)
    col_w = (right - bx - 2 * 12) / 3
    for col in range(3):
        cx = bx + col * (col_w + 12)
        for row in range(8):
            n = col * 8 + row
            text, src, badge = BRIEFS[n]
            yy = by + 24 + row * 22
            num = f"{n + 13}. "
            nw = F_BRIEFN.getlength(num)
            d.text((cx, yy), num, font=F_BRIEFN, fill=RED)
            line = f"{text} — {src} — {badge}"
            blines = wrap(line, F_BRIEF, col_w - nw)
            assert len(blines) <= 2, f"brief {n + 13} wraps to {len(blines)} lines"
            for j, ln in enumerate(blines):
                d.text((cx + nw, yy + j * 11), ln, font=F_BRIEF, fill=INK)
    briefs_end = by + 24 + 8 * 22

    bottom_end = max(map_end, briefs_end)

    # ---------- date check footer ----------
    fy = bottom_end + 8
    d.rectangle([MX, fy, right, fy + 60], fill=RED)
    d.text((MX + 8, fy + 4), "DATE CHECK — LEFT OUT AS EARLIER DAYS' NEWS:",
           font=F_DC_LABEL, fill=WHITE)
    body = " · ".join(LEFT_OUT)
    body_lines = wrap(body, F_DC, right - MX - 16)
    assert len(body_lines) <= 2, f"date check body {len(body_lines)} lines"
    for j, ln in enumerate(body_lines):
        d.text((MX + 8, fy + 20 + j * 13), ln, font=F_DC, fill=WHITE)
    still = "STILL TO COME: " + " · ".join(STILL_TO_COME)
    still_lines = wrap(still, F_DC, right - MX - 16)
    assert len(still_lines) <= 1, f"still-to-come {len(still_lines)} lines"
    d.text((MX + 8, fy + 20 + len(body_lines) * 13 + 2), still_lines[0],
           font=F_DC, fill=WHITE)

    # ---------- footnote ----------
    foot_y = fy + 60 + 5
    d.text((MX, foot_y), FOOTNOTE, font=F_FOOT, fill=GREY)
    assert F_FOOT.getlength(FOOTNOTE) <= right - MX, "footnote overflows"
    page_end = foot_y + 11
    assert page_end <= 1020, f"page ends at {page_end}"
    assert sum(c for _, c, _ in REGIONS) == 36, "region chips must sum to 36"
    assert len(LEADS) == 12 and len(BRIEFS) == 24
    return page, page_end


if __name__ == "__main__":
    img, page_end = draw_page()
    img.save(os.path.join(HERE, "entry-new.png"))
    img.resize((300, 300), Image.LANCZOS).save(os.path.join(HERE, "entry-new-300.png"))
    size = os.path.getsize(os.path.join(HERE, "entry-new.png"))
    print(f"rendered entry-new.png 1024x1024 {size} bytes, page ends at {page_end}")
    assert size <= 1024 * 1024, "image over 1 MiB"
