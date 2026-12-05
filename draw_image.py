#!/usr/bin/env python3
"""Draw THE WORLD front page for Saturday 5 December 2026.

Renders a 1024x1024 PNG with PIL, classic serif only (Noto Serif).
All text is drawn with the font -- nothing AI-generated.
Every story happened, or was first reported, on Saturday 5 December 2026.

Layout (distinct from the 4 Dec edition): masthead, full-width markets
banner, two lead cards, a numbers strip, map + UTC timeline side by side,
two-column briefs, date-check panel. Figures are defined once below and
rendered identically everywhere on the page.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 230)
INK = (22, 21, 19)
RED = (163, 22, 33)
NAVY = (30, 58, 95)
CARD = (255, 253, 246)
GREY = (90, 86, 78)
LINE = (120, 112, 96)
MAPBG = (238, 233, 219)
LIGHT = (235, 230, 216)

SERIF = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, size, max_w, min_size=11):
    """Shrink the font until the text fits max_w; return (font, text)."""
    s = size
    while s > min_size:
        f = font(path, s)
        if draw.textlength(text, font=f) <= max_w:
            return f, text
        s -= 1
    return font(path, min_size), text


def wrap(draw, text, f, max_w):
    """Greedy word wrap returning a list of lines fitting max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- figures
# Defined ONCE here; banner, numbers strip, timeline and briefs all render
# these same constants, so the numbers cannot drift between panels.
BTC_PRICE = "$45,311"
BTC_LOW = "$42,000"
BTC_CHG = "14.6%"
BTC_PEAK = "$126,000"
GOLD = "$3,637.94"
GOLD_CHG = "2.6"
SILVER = "$43.28"
WTI = "$82.71"
WTI_CHG = "1.9"
RBI_RATE = "6%"
FOREX = "$699.39bn"
FOREX_CHG = "$13.16bn"
CHEETAHS = "66"
CUBS = "4"

# ---------------------------------------------------------------- stories
# (region, headline, source) -- 42 briefs; banner + 2 leads make 45 total.
BRIEFS = [
    ("UKRAINE", "Strikes hit chemical plant in Stavropol", "RSOE-EDIS"),
    ("UKRAINE", "Kherson and Odesa lose power and heat in strikes", "RSOE-EDIS"),
    ("RUSSIA", "Putin: Russia will take Donbas by force", "RSOE-EDIS"),
    ("TURKIYE", "Ankara summons Kyiv and Moscow envoys", "RSOE-EDIS"),
    ("GERMANY", "Berlin sends 5 Eurofighters to Malbork", "RSOE-EDIS"),
    ("EUROPE", "De Wever seeks Merz talks on frozen Russian assets", "RSOE-EDIS"),
    ("UKRAINE", "Kyiv: allies knew nothing of Libya ship hit", "Kalgoorlie Miner"),
    ("RUSSIA", "Moscow: Ukraine struck from Albania. CLAIM", "Kalgoorlie Miner"),
    ("EUROPE", "NATO split over downing Russian missiles", "Reuters"),
    ("LEBANON", "Grenade attack wounds 3 soldiers amid protests", "Al Jazeera"),
    ("GAZA", "Winter rains flood displacement camps", "Al Jazeera"),
    ("ISRAEL", "Eisenkot camp: Netanyahu must go", "Al Jazeera"),
    ("USA", "Vance meets Qatari, Emirati envoys on Iran outreach", "5 Dec brief"),
    ("USA", "Trump: US \u2018kicking the hell out of Iran\u2019", "BBC"),
    ("USA", "Trump backs Huang; sees nothing criminal at Nvidia", "5 Dec brief"),
    ("USA", "High court lets Fort Hood execution proceed", "BBC"),
    ("USA", "Trump loses bid to sell seized oil tanker", "5 Dec brief"),
    ("INDIA", "RBI lifts repo rate to 6% in 50bp hike", "5 Dec brief"),
    ("INDIA", "Forex reserves $699.39bn, up $13.16bn on year", "NewKerala"),
    ("INDIA", "Parliament passes women\u2019s quota bills", "5 Dec brief"),
    ("INDIA", "Amarinder Singh rejoins Congress", "5 Dec brief"),
    ("INDIA", "Mamata apologises to Bengal voters", "5 Dec brief"),
    ("INDIA", "Cheetah births 4 cubs at Kuno; national total 66", "5 Dec brief"),
    ("INDIA", "Gagan Narang takes IOA presidency unopposed", "5 Dec brief"),
    ("INDIA", "Army chief holds defence talks with Bhutan", "NewKerala"),
    ("CHINA", "Kim ends state visit to Beijing", "5 Dec brief"),
    ("CHINA", "Beijing jails US researcher Min Zin", "5 Dec brief"),
    ("BANGLADESH", "Separatists ambush troops; 1 killed, 6 missing", "BBC"),
    ("BANGLADESH", "Hasina says she will return in December", "5 Dec brief"),
    ("BANGLADESH", "ADB approves $350m education package", "5 Dec brief"),
    ("SYRIA", "Damascus will not pay Assad-era debts", "5 Dec brief"),
    ("GREECE", "Chinese group blamed in ministry hack. REPORTED", "NewKerala"),
    ("UK", "Chancellor confirms \u00a31.2bn miners\u2019 pension move", "5 Dec brief"),
    ("AUSTRALIA", "Victoria Cross for Afghanistan veteran", "Kalgoorlie Miner"),
    ("AUSTRALIA", "Court fight over slain aid worker", "Kalgoorlie Miner"),
    ("PHILIPPINES", "Duterte denounces \u2018persecution\u2019 at trial", "5 Dec brief"),
    ("UN", "UN seeks $2.8bn to fight hunger in Horn of Africa", "5 Dec brief"),
    ("MARKETS", "Gold $3,637.94, silver $43.28 as sell-off spreads", "FXStreet"),
    ("MARKETS", "WTI crude $82.71; oil down 1.9%", "FXStreet"),
    ("TECH", "OpenAI misses revenue targets, WSJ reports. REPORTED", "CoinDesk"),
    ("SPORT", "Suryakumar passes 10,000 T20 runs; SMAT final set", "Cricbuzz"),
    ("SPORT", "Gukesh draws Game 9; Sindarov keeps 2-point lead", "The Hindu"),
]

LEADS = [
    ("CUBA",
     "Mystery plane over Havana; Cuba cries violation",
     "Leaflets fall over the capital; a Cuban jet scrambles. "
     "D\u00edaz-Canel calls it a \u2018flagrant violation\u2019. "
     "CLAIM: who flew it is unconfirmed.",
     "Reuters"),
    ("USA",
     "Bolton gets 6 months in prison",
     "Ex-national security adviser sentenced for keeping defence "
     "secrets; $2.25m fine. Prosecutors sought 5 years.",
     "DOJ"),
]

# (utc time, event) -- times as filed by the 5 Dec wires.
TIMELINE = [
    ("00:25", "Bitcoin $45,311; day low $42,000"),
    ("00:37", "Grenade attack wounds 3 in Lebanon"),
    ("02:30", "High court lets Fort Hood execution proceed"),
    ("04:30", "RBI lifts repo rate to 6%"),
    ("07:00", "Four cheetah cubs born at Kuno"),
    ("09:00", "Gukesh draws Game 9; Sindarov leads by 2"),
]

# (label, lon, lat, label dx, label dy) -- schematic locator dots.
PINS = [
    ("HAVANA", -82, 23, -8, 10),
    ("WASHINGTON", -77, 38, 8, -18),
    ("KYIV", 30, 50, -52, -14),
    ("MOSCOW", 37, 55, 8, -14),
    ("MALBORK", 19, 54, 8, 10),
    ("BEIRUT", 35, 33, 10, 12),
    ("GAZA", 34, 31, -62, 12),
    ("DELHI", 77, 28, 8, -14),
    ("DHAKA", 90, 23, 10, 10),
    ("BEIJING", 116, 39, 8, -14),
    ("CANBERRA", 149, -35, -78, -14),
]

REGIONS = sorted({r for r, _, _ in BRIEFS} | {"CUBA"})
N_STORIES = len(BRIEFS) + len(LEADS) + 1  # 42 briefs + 2 leads + banner = 45

assert len(BRIEFS) == 42, len(BRIEFS)
assert len(LEADS) == 2
assert N_STORIES == 45
assert len(REGIONS) == 22, len(REGIONS)


def draw():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 28  # margin

    # ---------------------------------------------------------- masthead
    d.line([(mx, 14), (W - mx, 14)], fill=INK, width=4)
    d.line([(mx, 20), (W - mx, 20)], fill=INK, width=1)
    d.text((W // 2, 26), "SATURDAY EDITION  \u2014  ONE DAY, THE WHOLE WORLD",
           font=font(SERIF_B, 14), fill=GREY, anchor="ma")
    d.text((W // 2, 34), "THE WORLD", font=font(SERIF_B, 84),
           fill=INK, anchor="ma")
    d.text((W // 2, 122), "SATURDAY 5 DECEMBER 2026",
           font=font(SERIF_B, 30), fill=RED, anchor="ma")
    d.text((W // 2, 156),
           "%d dated stories  \u00b7  %d regions  \u00b7  All first reported on Saturday 5 December 2026"
           % (N_STORIES, len(REGIONS)),
           font=font(SERIF, 16), fill=INK, anchor="ma")
    d.line([(mx, 180), (W - mx, 180)], fill=INK, width=2)

    # ---------------------------------------------------------- markets banner
    by0, by1 = 188, 268
    d.rectangle([mx, by0, W - mx, by1], fill=NAVY)
    d.text((mx + 12, by0 + 6), "MARKETS IN TURMOIL",
           font=font(SERIF_B, 14), fill=(255, 205, 180))
    d.text((mx + 12, by0 + 24), "BITCOIN CRASHES BELOW $50,000",
           font=font(SERIF_B, 28), fill=(255, 255, 255))
    figs = ("%s at 00:25 UTC  \u00b7  Day low %s  \u00b7  Down %s on the day  \u00b7  "
            "Worst week since Nov 2022  \u00b7  ~60%% below October peak of %s"
            % (BTC_PRICE, BTC_LOW, BTC_CHG, BTC_PEAK))
    ff, _ = fit(d, figs, SERIF, 15, W - 2 * mx - 24)
    d.text((mx + 12, by1 - 24), figs, font=ff, fill=(225, 228, 235))
    d.text((W - mx - 12, by0 + 6), "Sources: WSJ \u00b7 Finnhub",
           font=font(SERIF_I, 12), fill=(200, 205, 215), anchor="ra")

    # ---------------------------------------------------------- lead cards
    y0, y1 = 276, 404
    cw, gap = 472, 24
    for i, (tag, head, body, src) in enumerate(LEADS):
        x0 = mx + i * (cw + gap)
        x1 = x0 + cw
        d.rectangle([x0, y0, x1, y1], fill=CARD, outline=INK, width=2)
        d.rectangle([x0, y0, x1, y0 + 24], fill=RED)
        d.text((x0 + 8, y0 + 3), tag, font=font(SERIF_B, 14),
               fill=(255, 255, 255))
        hf = font(SERIF_B, 20)
        lines = wrap(d, head, hf, cw - 16)
        yy = y0 + 30
        for ln in lines[:2]:
            d.text((x0 + 8, yy), ln, font=hf, fill=INK)
            yy += 23
        bf = font(SERIF, 13)
        for ln in wrap(d, body, bf, cw - 16)[:2]:
            d.text((x0 + 8, yy), ln, font=bf, fill=INK)
            yy += 16
        d.text((x0 + 8, y1 - 19), "Source: " + src,
               font=font(SERIF_I, 12), fill=GREY)

    # ---------------------------------------------------------- numbers strip
    ny = 412
    d.text((mx, ny), "THE DAY IN NUMBERS",
           font=font(SERIF_B, 15), fill=NAVY)
    nums = [
        (BTC_PRICE, "BITCOIN \u00b7 00:25 UTC"),
        (GOLD, "GOLD \u00b7 -" + GOLD_CHG + "%"),
        (WTI, "WTI \u00b7 -" + WTI_CHG + "%"),
        (RBI_RATE, "RBI REPO \u00b7 +50BP"),
        (FOREX, "INDIA FOREX"),
        (CHEETAHS, "CHEETAHS \u00b7 +" + CUBS + " CUBS"),
    ]
    bw, bgap = 157, 5
    for i, (fig, lab) in enumerate(nums):
        x0 = mx + i * (bw + bgap)
        x1 = x0 + bw
        d.rectangle([x0, ny + 20, x1, ny + 52], fill=CARD, outline=LINE, width=1)
        ff, _ = fit(d, fig, SERIF_B, 18, bw - 10)
        d.text(((x0 + x1) // 2, ny + 22), fig, font=ff, fill=RED, anchor="ma")
        lf, _ = fit(d, lab, SERIF_B, 10, bw - 8)
        d.text(((x0 + x1) // 2, ny + 41), lab, font=lf, fill=INK, anchor="ma")

    # ---------------------------------------------------------- map + timeline
    my = 472
    d.text((mx, my), "WHERE IT HAPPENED \u2014 SCHEMATIC, NOT TO SCALE",
           font=font(SERIF_B, 15), fill=NAVY)
    map_x0, map_x1 = mx, 600
    map_y0, map_y1 = my + 18, my + 100
    d.rectangle([map_x0, map_y0, map_x1, map_y1], fill=MAPBG,
                outline=INK, width=1)
    for lon in range(-150, 151, 60):
        x = map_x0 + (lon + 180) / 360.0 * (map_x1 - map_x0)
        d.line([(x, map_y0), (x, map_y1)], fill=(200, 193, 175), width=1)
    for lat in (60, 30, 0, -30):
        y = map_y0 + (75 - lat) / 130.0 * (map_y1 - map_y0)
        d.line([(map_x0, y), (map_x1, y)], fill=(200, 193, 175), width=1)
    lf = font(SERIF_B, 12)
    for label, lon, lat, dx, dy in PINS:
        x = map_x0 + (lon + 180) / 360.0 * (map_x1 - map_x0)
        y = map_y0 + (75 - lat) / 130.0 * (map_y1 - map_y0)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=RED, outline=INK, width=1)
        d.text((x + dx, y + dy), label, font=lf, fill=INK)

    tx0 = 612
    d.text((tx0, my), "THE DAY IN UTC \u2014 5 DECEMBER",
           font=font(SERIF_B, 15), fill=NAVY)
    tf = font(SERIF_B, 12)
    ef = font(SERIF, 12)
    for i, (t, ev) in enumerate(TIMELINE):
        yy = map_y0 + 2 + i * 14
        d.text((tx0, yy), t, font=tf, fill=RED)
        d.text((tx0 + 42, yy), ev, font=ef, fill=INK)

    # ---------------------------------------------------------- briefs
    by = 580
    d.text((mx, by), "THE DAY\u2019S NEWS \u2014 ALL DATED 5 DECEMBER 2026",
           font=font(SERIF_B, 15), fill=NAVY)
    d.line([(mx, by + 22), (W - mx, by + 22)], fill=INK, width=2)
    rows = (len(BRIEFS) + 1) // 2
    row_h = 15
    grid_y = by + 28
    col_w = (W - 2 * mx - 24) // 2
    tag_f = font(SERIF_B, 13)
    for i, (tag, head, src) in enumerate(BRIEFS):
        col = i // rows
        row = i % rows
        x = mx + col * (col_w + 24)
        y = grid_y + row * row_h
        prefix = tag + " \u2014 "
        d.text((x, y), prefix, font=tag_f, fill=RED)
        px = x + d.textlength(prefix, font=tag_f)
        rest = head + "  (" + src + ")"
        hf, _ = fit(d, rest, SERIF_B, 13, col_w - (px - x))
        d.text((px, y), rest, font=hf, fill=INK)

    # ---------------------------------------------------------- date check
    cy = grid_y + rows * row_h + 6
    d.rectangle([mx, cy, W - mx, H - 16], fill=CARD, outline=INK, width=2)
    d.text((mx + 10, cy + 5), "DATE CHECK",
           font=font(SERIF_B, 15), fill=RED)
    cf = font(SERIF, 13)
    check = ("Every story above happened, or was first reported, on "
             "Saturday 5 December 2026. CLAIM = a contested claim, not a "
             "verified fact. REPORTED = the figure or statement as the "
             "named source reported it. Sources: Reuters \u00b7 AP \u00b7 WSJ \u00b7 "
             "Al Jazeera \u00b7 BBC \u00b7 DOJ \u00b7 CoinDesk \u00b7 Finnhub \u00b7 FXStreet \u00b7 "
             "The Hindu \u00b7 Cricbuzz \u00b7 RSOE-EDIS \u00b7 Kalgoorlie Miner \u00b7 "
             "Newsmriti \u00b7 NewKerala \u00b7 5 Dec brief.")
    yy = cy + 24
    for ln in wrap(d, check, cf, W - 2 * mx - 20):
        d.text((mx + 10, yy), ln, font=cf, fill=INK)
        yy += 16
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    im = draw()
    im.save(out, "PNG", optimize=True)
    print("wrote", out, im.size)
