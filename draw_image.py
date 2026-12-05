#!/usr/bin/env python3
"""Draw the Saturday 5 December 2026 front page of THE WORLD.

A fresh rendering of the day's news as a classic broadsheet front page:
masthead, lead banner, two top stories, the day in numbers, a schematic
map with a UTC timeline, the full dated story list, and a date check.

Run: python3 draw_image.py  ->  writes entry.png next to this file.
Only Pillow is needed at build time; the graded entrypoint (main.py)
just copies the finished image, so the grader needs nothing but the
standard library.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BG = (247, 242, 230)
INK = (22, 21, 19)
RED = (163, 22, 33)
NAVY = (30, 58, 95)
GOLD = (219, 182, 158)
GRAY = (96, 93, 86)
GRID = (226, 220, 206)
WHITE = (250, 248, 242)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SERIF_BI = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
MASTHEAD = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"

_cache = {}


def font(size, bold=False, italic=False):
    key = (round(size, 1), bold, italic)
    if key not in _cache:
        if bold and italic:
            path = SERIF_BI
        elif bold:
            path = SERIF_BOLD
        elif italic:
            path = SERIF_ITALIC
        else:
            path = SERIF
        _cache[key] = ImageFont.truetype(path, int(round(size)))
    return _cache[key]


def centred(draw, y, text, fnt, fill, cx=512):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text,
              font=fnt, fill=fill)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_size(draw, text, size, max_w, floor=10.0):
    while size > floor and draw.textlength(text, font=font(size)) > max_w:
        size -= 0.5
    return size


# --- The day's stories: (region, headline, source) -----------------------
# Left column, top to bottom, as printed.
LEFT_STORIES = [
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
]

# Right column, top to bottom, as printed.
RIGHT_STORIES = [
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
    ("TECH", "OpenAI misses revenue targets; WSJ reports. REPORTED", "CoinDesk"),
    ("SPORT", "Suryakumar passes 10,000 T20 runs; SMAT final set", "Cricbuzz"),
    ("SPORT", "Gukesh draws Game 9; Sindarov keeps 2-point lead", "The Hindu"),
]

# The six number boxes: (big figure, small label).
NUMBERS = [
    ("$45,311", "BITCOIN \u00b7 00:25 UTC"),
    ("$3,637.94", "GOLD \u00b7 -2.6%"),
    ("$82.71", "WTI \u00b7 -1.9%"),
    ("6%", "RBI REPO \u00b7 +50 BP"),
    ("$699.39bn", "INDIA FOREX"),
    ("66", "CHEETAHS \u00b7 +4 CUBS"),
]

# The UTC timeline, right of the map: (time, event).
TIMELINE = [
    ("00:25", "Bitcoin $45,311; day low $42,000"),
    ("00:37", "Grenade attack wounds 3 in Lebanon"),
    ("02:30", "High court lets Fort Hood execution proceed"),
    ("04:30", "RBI lifts repo rate to 6%"),
    ("07:00", "Four cheetah cubs born at Kuno"),
    ("09:00", "Gukesh draws Game 9; Sindarov leads by 2"),
]

# Schematic map: (label, dot_x, dot_y, label_x, label_y).
CITIES = [
    ("WASHINGTON", 198, 498, 208, 491),
    ("KYIV", 362, 487, 372, 480),
    ("MOSCOW", 440, 488, 450, 481),
    ("BEIJING", 540, 488, 550, 481),
    ("MALBORK", 405, 508, 415, 501),
    ("DELHI", 488, 508, 498, 501),
    ("HAVANA", 208, 520, 218, 513),
    ("GAZA", 368, 528, 378, 521),
    ("BEIRUT", 428, 528, 438, 521),
    ("DHAKA", 500, 540, 510, 533),
    ("CANBERRA", 538, 553, 548, 546),
]

# The two top stories: (headline, body, source line).
CUBA = (
    "Mystery plane over Havana; Cuba cries violation",
    "Leaflets fall over the capital; a Cuban jet scrambles. D\u00edaz-Canel "
    "calls it a \u2018flagrant violation\u2019. CLAIM: who flew it is unconfirmed.",
    "Source: Reuters",
)
USA = (
    "Bolton gets 6 months in prison",
    "Ex-national security adviser sentenced for keeping defence secrets; "
    "$2.25m fine. Prosecutors sought 5 years.",
    "Source: DOJ",
)

DATE_CHECK_BODY = (
    "Every story above happened, or was first reported, on Saturday 5 December 2026. "
    "CLAIM = a contested claim, not a verified fact. REPORTED = the figure or statement "
    "as the named source reported it. Sources: Reuters \u00b7 AP \u00b7 WSJ \u00b7 Al Jazeera \u00b7 "
    "BBC \u00b7 DOJ \u00b7 CoinDesk \u00b7 Finnhub \u00b7 FXStreet \u00b7 The Hindu \u00b7 Cricbuzz \u00b7 "
    "RSOE-EDIS \u00b7 Kalgoorlie Miner \u00b7 Newsmriti \u00b7 NewKerala \u00b7 5 Dec brief."
)


def draw_header(d):
    d.rectangle([28, 13, 996, 16], fill=INK)
    d.rectangle([28, 20, 996, 20], fill=INK)
    centred(d, 29, "SATURDAY EDITION \u2014 ONE DAY, THE WHOLE WORLD",
            font(15), (74, 72, 66))
    mfont = ImageFont.truetype(MASTHEAD, 78)
    d.text((512 - d.textlength("THE WORLD", font=mfont) / 2, 37),
           "THE WORLD", font=mfont, fill=INK)
    centred(d, 127, "SATURDAY 5 DECEMBER 2026", font(30, bold=True), RED)
    centred(d, 161,
            "45 dated stories \u00b7 22 regions \u00b7 All first reported "
            "on Saturday 5 December 2026",
            font(19), INK)
    d.rectangle([28, 180, 996, 181], fill=INK)


def draw_banner(d):
    d.rectangle([28, 188, 996, 268], fill=NAVY)
    d.text((40, 196), "MARKETS IN TURMOIL", font=font(15, bold=True), fill=GOLD)
    d.text((40, 212), "BITCOIN CRASHES BELOW $50,000",
           font=font(35, bold=True), fill=WHITE)
    sub = ("$45,311 at 00:25 UTC \u00b7 Day low $42,000 \u00b7 Down 14.6% on the day "
           "\u00b7 Worst week since Nov 2022 \u00b7 ~60% below October peak of $126,000")
    size = fit_size(d, sub, 15, 944)
    d.text((40, 250), sub, font=font(size), fill=WHITE)
    src = "Sources: WSJ \u00b7 Finnhub"
    fnt = font(13, italic=True)
    d.text((956 - d.textlength(src, font=fnt), 196), src, font=fnt, fill=WHITE)


def draw_top_story(d, x0, x1, tag, headline, body, source):
    d.rectangle([x0, 276, x1, 404], outline=INK, width=2)
    d.rectangle([x0, 276, x1, 300], fill=RED)
    d.text((x0 + 8, 281), tag, font=font(16, bold=True), fill=WHITE)
    inner = x1 - x0 - 16
    size = 22
    while size > 18:
        lines = wrap(d, headline, font(size, bold=True), inner)
        if len(lines) <= 2 and all(
                d.textlength(ln, font=font(size, bold=True)) <= inner
                for ln in lines):
            break
        size -= 1
    lines = wrap(d, headline, font(size, bold=True), inner)
    y = 309
    for ln in lines:
        d.text((x0 + 8, y), ln, font=font(size, bold=True), fill=INK)
        y += 25
    blines = wrap(d, body, font(15), inner)
    y = 359 - (2 - len(lines)) * 8
    for ln in blines:
        d.text((x0 + 8, y), ln, font=font(15), fill=INK)
        y += 16
    d.text((x0 + 8, 388), source, font=font(13, italic=True), fill=GRAY)


def draw_numbers(d):
    d.text((28, 412), "THE DAY IN NUMBERS", font=font(17, bold=True), fill=NAVY)
    box_w, gap = 158, 4
    for i, (big, small) in enumerate(NUMBERS):
        x0 = 28 + i * (box_w + gap)
        x1 = x0 + box_w
        d.rectangle([x0, 432, x1, 464], outline=INK, width=2)
        size = fit_size(d, big, 22, box_w - 8)
        fnt = font(size, bold=True)
        d.text(((x0 + x1) / 2 - d.textlength(big, font=fnt) / 2, 436),
               big, font=fnt, fill=RED)
        fnt2 = font(11)
        d.text(((x0 + x1) / 2 - d.textlength(small, font=fnt2) / 2, 454),
               small, font=fnt2, fill=INK)


def draw_map(d):
    d.text((28, 472), "WHERE IT HAPPENED \u2014 SCHEMATIC, NOT TO SCALE",
           font=font(16, bold=True), fill=NAVY)
    d.text((690, 472), "THE DAY IN UTC \u2014 5 DECEMBER",
           font=font(16, bold=True), fill=NAVY)
    d.rectangle([28, 490, 682, 572], outline=INK, width=2)
    for gx in range(28, 683, 55):
        d.line([(gx, 491), (gx, 571)], fill=GRID, width=1)
    for gy in range(490, 573, 14):
        d.line([(29, gy), (681, gy)], fill=GRID, width=1)
    for label, dx, dy, lx, ly in CITIES:
        d.ellipse([dx - 4, dy - 4, dx + 4, dy + 4], fill=RED, outline=INK, width=1)
        d.text((lx, ly), label, font=font(13, bold=True), fill=INK)
    y = 494
    for t, txt in TIMELINE:
        d.text((690, y), t, font=font(13, bold=True), fill=RED)
        size = fit_size(d, txt, 13, 252)
        d.text((740, y), txt, font=font(size), fill=INK)
        y += 13


def draw_stories(d):
    d.text((28, 572), "THE DAY\u2019S NEWS \u2014 ALL DATED 5 DECEMBER 2026",
           font=font(18, bold=True), fill=NAVY)
    d.rectangle([28, 602, 996, 603], fill=INK)
    all_lines = LEFT_STORIES + RIGHT_STORIES
    size = 15.0
    while size > 12.0:
        fnt = font(size)
        fnt_b = font(size, bold=True)
        if all(d.textlength(r + " \u2014 " + h + " (" + s + ")", font=fnt) +
               d.textlength(r, font=fnt_b) - d.textlength(r, font=fnt) <= 472
               for r, h, s in all_lines):
            break
        size -= 0.5
    fnt = font(size)
    fnt_b = font(size, bold=True)
    for col, x0 in ((LEFT_STORIES, 28), (RIGHT_STORIES, 524)):
        y = 606
        for region, head, src in col:
            x = x0
            d.text((x, y), region, font=fnt_b, fill=RED)
            x += d.textlength(region, font=fnt_b)
            d.text((x, y), " \u2014 ", font=fnt, fill=INK)
            x += d.textlength(" \u2014 ", font=fnt)
            d.text((x, y), head, font=fnt, fill=INK)
            x += d.textlength(head, font=fnt)
            d.text((x, y), " (" + src + ")", font=fnt, fill=GRAY)
            y += 15.3


def draw_date_check(d):
    d.rectangle([28, 930, 996, 1008], outline=INK, width=2)
    d.text((36, 936), "DATE CHECK", font=font(16, bold=True), fill=RED)
    lines = wrap(d, DATE_CHECK_BODY, font(14), 952)
    y = 958
    for ln in lines:
        d.text((36, y), ln, font=font(14), fill=INK)
        y += 16


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_header(d)
    draw_banner(d)
    draw_top_story(d, 28, 500, "CUBA", CUBA[0], CUBA[1], CUBA[2])
    draw_top_story(d, 524, 996, "USA", USA[0], USA[1], USA[2])
    draw_numbers(d)
    draw_map(d)
    draw_stories(d)
    draw_date_check(d)
    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
