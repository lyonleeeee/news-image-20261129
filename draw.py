#!/usr/bin/env python3
"""Draw the Sunday 29 November 2026 news-image entry (PIL, flat vector art).

A single 1024x1024 broadsheet: masthead, a red strip with the three
biggest stories, twelve lead cards in a 3x4 grid (each topped by a small
scene drawn in code), twenty-four one-line briefs, and a red DATE CHECK
footer. Black ink on white paper, one red accent. Every fact comes from
the verified list in stories.md (12 leads + 24 briefs); figures and
fragile-date wording follow its notes exactly. No photographs, no
generated imagery.
"""
import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 14
OUTFILE = "entry.png"

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

INK = (18, 18, 18)
PAPER = (255, 255, 255)
RED = (178, 34, 34)
GREY = (105, 105, 105)
PALE = (228, 228, 226)
BAND = (240, 240, 240)
NAVY = (31, 56, 100)
OCEAN = (62, 105, 150)
AMBER = (214, 158, 32)
LEAF = (46, 125, 70)
BROWN = (120, 70, 30)


def bold(size):
    return ImageFont.truetype(BOLD, size)


def plain(size):
    return ImageFont.truetype(REG, size)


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


# ------------------------------------------------------------------ data
# Condensed from stories.md. Fragile-date wording is fixed by its notes:
# L1 PP 134 / Vox 52 / PSOE 116 at 99.7% counted, turnout 79.5%;
# L3 "overnight into Sunday", "at least 6 across Ukraine and Russia";
# L5 Beijing's response only, never the vote; L6 Sunday announcement, no
# troop number as official; L7 "12 more injured Sunday"; L9 "began its
# journey back to Earth", never landed; brief #1 only the toll update;
# brief #3 SpaceX's denial only; briefs #18/#21 "set for Monday".

LEADS = [
    dict(tag="1 \u00b7 SPAIN \u00b7 ELECTIONS",
         head="PP WINS SNAP ELECTION; S\u00c1NCHEZ CONCEDES",
         body="PP 134, Vox 52, PSOE 116; PP+Vox hold 186 of 350. Vox enters "
              "government; turnout 79.5%.",
         src="Reuters, Nikkei", badge="CONFIRMED"),
    dict(tag="2 \u00b7 TWICKENHAM, UK \u00b7 RUGBY",
         head="FRANCE STUN SOUTH AFRICA 40\u201334 IN FINAL",
         body="Attissogbe's last-play try wins the first Nations "
              "Championship; France were down to 13 men.",
         src="Reuters, Sky Sports", badge="CONFIRMED"),
    dict(tag="3 \u00b7 UKRAINE / RUSSIA \u00b7 WAR",
         head="1,017 DRONES DOWNED; AT LEAST 6 KILLED",
         body="Moscow says it downed 1,017 drones overnight into Sunday; at "
              "least 6 killed in both countries.",
         src="AP, Ukrainska Pravda", badge="CONFIRMED"),
    dict(tag="4 \u00b7 ISRAEL / GAZA \u00b7 DIPLOMACY",
         head="ISRAEL APPROVES PILOT FORCE INTO GAZA",
         body="Cabinet approves a pilot stabilisation force to disarm Hamas; "
              "no size or timetable given.",
         src="Reuters", badge="OFFICIAL"),
    dict(tag="5 \u00b7 CHINA / TAIWAN \u00b7 DIPLOMACY",
         head="BEIJING: REUNIFICATION \u2018CANNOT BE STOPPED\u2019",
         body="Beijing vows to crack down on \u2018separatist forces\u2019 after "
              "Taiwan's elections; Taipei urges respect.",
         src="Nikkei, Focus Taiwan", badge="CONFIRMED"),
    dict(tag="6 \u00b7 PAKISTAN / SAUDI \u00b7 WAR",
         head="PAKISTAN TO SEND TROOPS TO SAUDI ARABIA",
         body="Troops announced to strengthen Saudi defences against "
              "Houthi attacks; no numbers given.",
         src="AP, Al Jazeera", badge="CONFIRMED"),
    dict(tag="7 \u00b7 TIRANA, ALBANIA \u00b7 PROTEST",
         head="ALBANIA PROTESTS TURN VIOLENT FOR SECOND DAY",
         body="Thousands demand PM Rama quit; police use tear gas and water "
              "cannon; 12 more injured Sunday.",
         src="Reuters, Al Jazeera", badge="CONFIRMED"),
    dict(tag="8 \u00b7 GLOBAL \u00b7 MARKETS / ENERGY",
         head="OPEC+ ENDS MEETING WITH NO 2027 QUOTAS",
         body="Existing output targets unchanged; no new quotas agreed after "
              "a weekend of argument over capacity.",
         src="Reuters", badge="CONFIRMED"),
    dict(tag="9 \u00b7 CHINA \u00b7 SPACE",
         head="SHENZHOU-23 UNDOCKS, HEADS BACK TO EARTH",
         body="Undocked 23:42 Beijing time with Pakistani and Hong Kong "
              "astronauts aboard; journey back begun.",
         src="Reuters", badge="CONFIRMED"),
    dict(tag="10 \u00b7 ISRAEL \u00b7 POLITICS",
         head="NETANYAHU\u2013EISENKOT UNITY TALKS FIZZLE",
         body="Two-hour talks in Tel Aviv end with no deal; Eisenkot plays "
              "down unity; no more meetings.",
         src="Reuters", badge="CONFIRMED"),
    dict(tag="11 \u00b7 LONDON \u00b7 FOOTBALL",
         head="ARSENAL HOLD CITY 2\u20132, KEEP 6-POINT LEAD",
         body="Haaland and Fern\u00e1ndez twice put City ahead; Havertz and "
              "Timber replied; Everton 1\u20131 Liverpool.",
         src="CNA (AFP)", badge="CONFIRMED"),
    dict(tag="12 \u00b7 CHRISTCHURCH, NZ",
         head="NEW ZEALAND LEAD BY 243 ON DAY THREE",
         body="NZ 133\u20133 at stumps after India 246; Bumrah 2\u201334 ends his "
              "longest wicket drought, 292 balls.",
         src="ESPNcricinfo", badge="CONFIRMED"),
]

BRIEFS = [
    ("Kunar school blast toll now 10 killed, 110 wounded, mostly children; "
     "accidental depot blast.", "AP", "CONFIRMED"),
    ("Dos Santos and Russell named World Athletes of the Year; both "
     "unbeaten, both world records in 2026.", "Reuters", "CONFIRMED"),
    ("SpaceX calls WaPo Iran-Starlink report \u2018patently false\u2019; "
     "Pentagon \u2018not aware\u2019 of cited report.", "CNA", "CONFIRMED"),
    ("Trump returns to White House after golf with Vance; calls S\u00e1nchez "
     "loss \u2018great news\u2019.", "Jerusalem Post", "REPORTED"),
    ("Jordan court upholds death sentences over church attack that killed "
     "9 in October; verdict final.", "Reuters", "CONFIRMED"),
    ("Kremlin: Europe is hindering Ukraine peace prospects by refusing "
     "direct talks.", "Reuters", "REPORTED"),
    ("Argentina beat Scotland 34\u201326 in Nations Championship, seventh "
     "place; Albornoz 14 points.", "Reuters", "CONFIRMED"),
    ("Giants 34\u201330 Colts; Texans 26\u201323 Ravens in OT; Vikings "
     "28\u201314 Falcons; Bengals 19\u20139 Saints.", "Field Level Media",
     "CONFIRMED"),
    ("Barcelona 5\u20131 Deportivo (Raphinha hat-trick); Como stun 10-man "
     "Juventus 3\u20130; Leverkusen 2\u20131 Dortmund.", "101 Great Goals",
     "CONFIRMED"),
    ("BYU and Indiana back in AP Top 10; Alabama falls to No. 13 after "
     "Iron Bowl loss.", "AP", "REPORTED"),
    ("Ecuador local elections held amid El Ni\u00f1o floods; 80%+ of 13.8m "
     "voted; results may wait until Feb 2027.", "CNE", "REPORTED"),
    ("Signs of preparation for a possible Kim visit to China: fences in "
     "Dandong, hotel stops bookings.", "Yonhap", "REPORTED"),
    ("Two experiments extend qubit lifetime without repeated measurements, "
     "reported Sunday in Nature Physics.", "Phys.org", "REPORTED"),
    ("Saudi coalition strikes Ras Isa port after warning civilians to "
     "evacuate, Houthi media say.", "Al Jazeera", "REPORTED"),
    ("Hundreds of nationalists march in Bago against ICJ genocide ruling; "
     "Wirathu speaks.", "Al Jazeera", "CONFIRMED"),
    ("Princess Kate's \u2018Heal\u2019 film airs on BBC: cancer recovery and "
     "her June Three Peaks climb.", "AP", "CONFIRMED"),
    ("White House downplays Huang affair security risk as Nvidia CEO heads "
     "to Senate hearing.", "AP", "REPORTED"),
    ("Trump to meet Board of Peace leaders Monday on Gaza rebuilding, "
     "Haaretz reports.", "Haaretz", "REPORTED"),
    ("Palestinians march in Gaza City against UNRWA cuts and staff "
     "layoffs.", "Haaretz", "REPORTED"),
    ("Thanksgiving travel weekend ends with foul weather and tech-failure "
     "worries.", "AP", "REPORTED"),
    ("Trump\u2013Putin summit set for Monday in Anchorage, 11:30 a.m. local, "
     "aiming for ceasefire.", "CFR", "REPORTED"),
    ("Coalition: Yemen war can end \u2018tomorrow\u2019 if Houthis take UN "
     "peace plan.", "Reuters", "REPORTED"),
    ("Bucks stun Thunder 119\u2013111, Ware career-high 30; Rockets rout "
     "76ers 131\u201393; Lakers 103\u201395 Grizzlies.", "GMA", "CONFIRMED"),
    ("Swiss voters back fireworks curbs (59.8%) and arms-export easing "
     "(54.3%); reject VAT rise.", "Reuters", "CONFIRMED"),
]

LEFT_OUT = (
    "Taiwan elections \u00b7 Victoria landslide \u00b7 LA quake \u00b7 Macy's "
    "parade do-over \u00b7 Ohio State 45\u20130 Michigan (all Sat 28 Nov) \u00b7 "
    "Thanksgiving nor'easter (Thu 26 Nov) \u00b7 Iron Bowl \u00b7 "
    "Washington\u2013Oregon \u00b7 Oklahoma\u2013Missouri (Sat 28 Nov)"
)

FOOTNOTE = ("Every story here happened, or was first reported, on Sunday "
            "29 November 2026 (local time where it happened). Pictures "
            "drawn in code, not photos.")

LEGEND = ("BADGES \u2014 CONFIRMED: 2+ outlets \u00b7 OFFICIAL: on the "
          "record \u00b7 REPORTED: one outlet \u00b7 CLAIM: one side's word")

TOP_STRIP = ("SPAIN ELECTION: PP 134 \u00b7 VOX 52 \u00b7 PSOE 116   \u2014   "
             "FRANCE 40\u201334 SOUTH AFRICA, NATIONS FINAL   \u2014   "
             "UKRAINE: 1,017 DRONES DOWNED")


# ------------------------------------------------------------------ scenes
# Every scene paints inside a 24 px tall band (x, y) .. (x + w, y + 24)
# with a few bold flat shapes. Text inside a scene is kept short and
# measured so nothing runs past the card edge.

def _drone(d, cx, cy):
    d.rectangle([cx - 9, cy - 3, cx + 9, cy + 3], fill=INK)
    d.rectangle([cx - 2, cy - 7, cx + 2, cy + 7], fill=INK)
    d.line([cx - 16, cy - 9, cx + 16, cy - 9], fill=INK, width=2)
    d.line([cx - 16, cy + 9, cx + 16, cy + 9], fill=INK, width=2)
    d.ellipse([cx - 2, cy + 9, cx + 2, cy + 13], fill=RED)


def scene_ballot(d, x, y, w):
    # ballot box with a red tick, Spanish flag, seat count
    d.rectangle([x + 8, y + 10, x + 58, y + 23], fill=PALE, outline=INK,
                width=2)
    d.rectangle([x + 24, y + 7, x + 42, y + 10], fill=INK)
    d.line([x + 14, y + 18, x + 22, y + 22, x + 38, y + 12], fill=RED,
           width=3)
    fx = x + 74
    d.rectangle([fx, y + 4, fx + 34, y + 8], fill=RED)
    d.rectangle([fx, y + 8, fx + 34, y + 15], fill=AMBER)
    d.rectangle([fx, y + 15, fx + 34, y + 19], fill=RED)
    d.text((x + 126, y + 4), "PP 134 \u00b7 VOX 52", font=bold(14),
           fill=INK)


def scene_rugby(d, x, y, w):
    # rugby ball, goal posts, final score
    cx, cy = x + 40, y + 12
    d.ellipse([cx - 34, cy - 9, cx + 34, cy + 9], fill=BROWN)
    d.line([cx - 16, cy, cx + 16, cy], fill=PAPER, width=2)
    for dx in (-9, -2, 5, 12):
        d.line([cx + dx, cy - 4, cx + dx, cy + 4], fill=PAPER, width=2)
    gx = x + 108
    d.line([gx, y + 2, gx, y + 23], fill=INK, width=3)
    d.line([gx + 34, y + 2, gx + 34, y + 23], fill=INK, width=3)
    d.line([gx, y + 5, gx + 34, y + 5], fill=INK, width=3)
    d.text((x + 168, y + 3), "40\u201334", font=bold(16), fill=RED)


def scene_drones(d, x, y, w):
    d.text((x + 2, y + 3), "1,017", font=bold(16), fill=RED)
    for cx in (x + 96, x + 148, x + 200):
        _drone(d, cx, y + 11)
    bx, by = x + w - 30, y + 12
    for ang in range(0, 360, 45):
        reach = 11 if ang % 90 == 0 else 6
        a = math.radians(ang)
        d.line([bx, by, bx + reach * math.cos(a),
                by + reach * math.sin(a)], fill=AMBER, width=3)
    d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=AMBER)


def scene_force(d, x, y, w):
    # two flags and a shield with a check mark
    for fx, col in ((x + 8, NAVY), (x + 44, LEAF)):
        d.line([fx, y + 2, fx, y + 23], fill=INK, width=2)
        d.polygon([(fx, y + 2), (fx + 26, y + 6), (fx, y + 10)], fill=col)
    sx = x + 96
    d.polygon([(sx, y + 2), (sx + 26, y + 2), (sx + 26, y + 12),
               (sx + 13, y + 23), (sx, y + 12)], fill=PALE, outline=NAVY,
              width=2)
    d.line([sx + 6, y + 11, sx + 11, y + 16, sx + 21, y + 6], fill=LEAF,
           width=3)
    d.text((x + 140, y + 4), "PILOT FORCE", font=bold(13), fill=INK)


def scene_flags_cn_tw(d, x, y, w):
    # China flag (red, yellow stars) and Taiwan flag (red, blue canton)
    fx = x + 8
    d.rectangle([fx, y + 3, fx + 44, y + 21], fill=RED)
    for sx, sy in ((fx + 8, y + 8), (fx + 16, y + 6), (fx + 15, y + 13),
                   (fx + 9, y + 14)):
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=AMBER)
    gx = x + 66
    d.rectangle([gx, y + 3, gx + 44, y + 21], fill=RED)
    d.rectangle([gx, y + 3, gx + 22, y + 12], fill=NAVY)
    d.ellipse([gx + 6, y + 5, gx + 16, y + 11], fill=PAPER)
    d.text((x + 128, y + 4), "BEIJING REPLIES", font=bold(13), fill=INK)


def scene_flags_pk_sa(d, x, y, w):
    # Pakistan flag (green, white stripe, crescent) and Saudi flag
    fx = x + 8
    d.rectangle([fx, y + 3, fx + 44, y + 21], fill=LEAF)
    d.rectangle([fx, y + 3, fx + 10, y + 21], fill=PAPER)
    d.ellipse([fx + 18, y + 7, fx + 30, y + 17], fill=PAPER)
    d.ellipse([fx + 21, y + 7, fx + 32, y + 17], fill=LEAF)
    gx = x + 66
    d.rectangle([gx, y + 3, gx + 44, y + 21], fill=LEAF)
    d.line([gx + 8, y + 9, gx + 36, y + 9], fill=PAPER, width=2)
    d.line([gx + 8, y + 15, gx + 36, y + 15], fill=PAPER, width=2)
    d.text((x + 128, y + 4), "TO SAUDI ARABIA", font=bold(13), fill=INK)


def scene_crowd(d, x, y, w):
    # five marchers and a placard
    for i, cx in enumerate((x + 20, x + 48, x + 76, x + 104, x + 132)):
        d.ellipse([cx - 6, y + 4, cx + 6, y + 12],
                  fill=INK if i % 2 == 0 else NAVY)
        d.rectangle([cx - 8, y + 13, cx + 8, y + 23], fill=PALE,
                    outline=INK, width=1)
    px = x + 158
    d.line([px + 8, y + 2, px + 8, y + 23], fill=INK, width=2)
    d.rectangle([px, y + 2, px + 52, y + 14], fill=PAPER, outline=RED,
                width=2)
    d.text((px + 4, y + 4), "RAMA OUT", font=bold(9), fill=RED)


def scene_oil(d, x, y, w):
    # oil barrel, derrick, red down arrow
    d.rectangle([x + 10, y + 6, x + 42, y + 23], fill=INK)
    d.rectangle([x + 10, y + 11, x + 42, y + 14], fill=RED)
    d.rectangle([x + 10, y + 18, x + 42, y + 20], fill=RED)
    dx = x + 66
    d.line([dx, y + 23, dx + 12, y + 2, dx + 24, y + 23], fill=NAVY,
           width=2)
    d.line([dx + 4, y + 14, dx + 20, y + 14], fill=NAVY, width=2)
    ax = x + 118
    d.line([ax, y + 3, ax, y + 18], fill=RED, width=3)
    d.polygon([(ax - 6, y + 14), (ax + 6, y + 14), (ax, y + 23)], fill=RED)
    d.text((x + 140, y + 4), "NO 2027 QUOTAS", font=bold(13), fill=INK)


def scene_capsule(d, x, y, w):
    # returning capsule under an orbit arc
    d.arc([x + 6, y - 6, x + 110, y + 26], start=200, end=340, fill=GREY,
          width=2)
    cx, cy = x + 58, y + 12
    d.rounded_rectangle([cx - 22, cy - 8, cx + 22, cy + 10], radius=8,
                        fill=PALE, outline=INK, width=2)
    d.ellipse([cx - 5, cy - 4, cx + 5, cy + 6], fill=OCEAN)
    for sx, sy in ((x + 130, y + 4), (x + 150, y + 10), (x + 170, y + 3)):
        d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=AMBER)
    d.text((x + 186, y + 4), "23:42", font=bold(13), fill=INK)


def scene_talks(d, x, y, w):
    # two speech bubbles facing each other, a red cross between them
    d.rounded_rectangle([x + 8, y + 3, x + 66, y + 17], radius=5,
                        fill=PAPER, outline=NAVY, width=2)
    d.polygon([(x + 20, y + 17), (x + 26, y + 17), (x + 20, y + 22)],
              fill=PAPER, outline=NAVY)
    d.text((x + 16, y + 5), "UNITY?", font=bold(10), fill=NAVY)
    d.rounded_rectangle([x + 96, y + 3, x + 154, y + 17], radius=5,
                        fill=PAPER, outline=INK, width=2)
    d.polygon([(x + 138, y + 17), (x + 144, y + 17), (x + 144, y + 22)],
              fill=PAPER, outline=INK)
    d.text((x + 104, y + 5), "NO DEAL", font=bold(10), fill=INK)
    d.line([x + 76, y + 5, x + 86, y + 15], fill=RED, width=3)
    d.line([x + 86, y + 5, x + 76, y + 15], fill=RED, width=3)
    d.text((x + 168, y + 4), "2-HOUR TALKS", font=bold(13), fill=INK)


def scene_soccer(d, x, y, w):
    # football with pentagon, score
    cx, cy = x + 34, y + 12
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=PAPER,
              outline=INK, width=2)
    d.polygon([(cx, cy - 5), (cx + 5, cy - 1), (cx + 3, cy + 5),
               (cx - 3, cy + 5), (cx - 5, cy - 1)], fill=INK)
    d.line([cx - 11, cy - 4, cx - 5, cy - 1], fill=INK, width=1)
    d.line([cx + 11, cy - 4, cx + 5, cy - 1], fill=INK, width=1)
    d.line([cx - 7, cy + 9, cx - 3, cy + 5], fill=INK, width=1)
    d.line([cx + 7, cy + 9, cx + 3, cy + 5], fill=INK, width=1)
    gx = x + 66
    d.line([gx, y + 2, gx, y + 23], fill=INK, width=3)
    d.line([gx + 30, y + 2, gx + 30, y + 23], fill=INK, width=3)
    d.line([gx, y + 5, gx + 30, y + 5], fill=INK, width=3)
    d.text((x + 116, y + 3), "ARSENAL 2\u20132 CITY", font=bold(13),
           fill=INK)


def scene_cricket(d, x, y, w):
    # bat, red ball, three stumps, lead
    bx = x + 30
    d.polygon([(bx, y + 2), (bx + 10, y + 2), (bx + 10, y + 14),
               (bx + 22, y + 23), (bx + 14, y + 23), (bx + 2, y + 14)],
              fill=BROWN, outline=INK, width=1)
    d.ellipse([x + 66, y + 6, x + 80, y + 20], fill=RED)
    for sx in (x + 96, x + 104, x + 112):
        d.line([sx, y + 6, sx, y + 23], fill=AMBER, width=3)
    d.line([x + 94, y + 6, x + 116, y + 6], fill=AMBER, width=2)
    d.text((x + 130, y + 4), "LEAD 243", font=bold(14), fill=INK)


SCENES = [scene_ballot, scene_rugby, scene_drones, scene_force,
          scene_flags_cn_tw, scene_flags_pk_sa, scene_crowd, scene_oil,
          scene_capsule, scene_talks, scene_soccer, scene_cricket]


# ------------------------------------------------------------------ render

def paint_masthead(d):
    """Title, date, story counts, double rule."""
    left = MARGIN
    d.text((left, 8), "THE WORLD IN ONE DAY", font=bold(23), fill=INK)
    d.text((left, 34), "SUNDAY, 29 NOVEMBER 2026", font=bold(44), fill=INK)
    d.text((left, 82), "36 STORIES  \u00b7  21 REGIONS  \u00b7  13 FIELDS",
           font=bold(15), fill=INK)
    d.rectangle([left, 102, W - MARGIN, 104], fill=INK)
    d.rectangle([left, 106, W - MARGIN, 107], fill=INK)


def paint_strip(d):
    """Red band with the three biggest stories, shrunk to fit."""
    top = 112
    d.rectangle([MARGIN, top, W - MARGIN, top + 28], fill=RED)
    size = 13
    while size > 8:
        fnt = bold(size)
        if d.textlength(TOP_STRIP, font=fnt) <= W - 2 * MARGIN - 16:
            break
        size -= 1
    fnt = bold(size)
    tw = d.textlength(TOP_STRIP, font=fnt)
    print("strip font size:", size, "width:", round(tw))
    d.text(((W - tw) / 2, top + 7), TOP_STRIP, font=fnt, fill=PAPER)


def measure_leads(d, inner_w):
    """Wrap every lead; every headline and summary must fit two lines."""
    tag_f, head_f, body_f = bold(10), bold(15), plain(12)
    measured = []
    for lead in LEADS:
        head_lines = fit_words(d, lead["head"], head_f, inner_w)
        body_lines = fit_words(d, lead["body"], body_f, inner_w)
        assert len(head_lines) <= 2, "headline too long: " + lead["head"]
        assert len(body_lines) <= 2, "summary too long: " + lead["body"]
        height = 50 + len(head_lines) * 15 + len(body_lines) * 13
        measured.append((lead, head_lines, body_lines, height))
    return measured


def paint_lead_card(d, x, y, col_w, card, scene_fn):
    """One lead card: scene band, tag + source + badge, headline, body."""
    lead, head_lines, body_lines, height = card
    pad = 8
    inner = col_w - 2 * pad
    d.rectangle([x, y, x + col_w, y + height],
                outline=(150, 150, 150), width=1)
    d.rectangle([x + 1, y + 1, x + col_w - 1, y + 25], fill=BAND)
    scene_fn(d, x + 8, y + 2, col_w - 16)

    tag_y = y + 29
    d.text((x + pad, tag_y), lead["tag"], font=bold(10), fill=RED)
    chip_left = badge_chip(d, x + col_w - pad, tag_y - 1, lead["badge"])
    # source fits between tag and badge; shorten, then drop, as needed
    shown = lead["src"]
    while shown:
        src_w = d.textlength(shown, font=plain(10))
        tag_w = d.textlength(lead["tag"], font=bold(10))
        if pad + tag_w + 8 + src_w + 6 <= chip_left - x:
            break
        if "," in shown:
            shown = shown.split(",")[0]
        else:
            shown = ""
    if shown:
        d.text((chip_left - 6 - d.textlength(shown, font=plain(10)),
                tag_y + 1), shown, font=plain(10), fill=GREY)

    hy = y + 43
    for j, line in enumerate(head_lines):
        d.text((x + pad, hy + j * 15), line, font=bold(15), fill=INK)
    by = hy + len(head_lines) * 15 + 2
    for j, line in enumerate(body_lines):
        d.text((x + pad, by + j * 13), line, font=plain(12), fill=INK)
    return height


def paint_lead_grid(d):
    """3 columns x 4 rows; each row as tall as its tallest card."""
    gap = 6
    col_w = (W - 2 * MARGIN - 2 * gap) // 3
    pad = 8
    inner = col_w - 2 * pad
    measured = measure_leads(d, inner)
    row_h = [max(measured[r * 3 + c][3] for c in range(3))
             for r in range(4)]
    top = 146
    print("row heights:", row_h, "grid ends at",
          top + sum(row_h) + 3 * gap)
    y = top
    for r in range(4):
        x = MARGIN
        for c in range(3):
            i = r * 3 + c
            paint_lead_card(d, x, y, col_w, measured[i], SCENES[i])
            x += col_w + gap
        y += row_h[r] + gap
    return y - gap


def paint_briefs(d, start_y):
    """24 briefs in two columns, numbered, source + badge inline."""
    y = start_y + 10
    d.text((MARGIN, y), "THE REST OF THE DAY \u2014 24 BRIEFS",
           font=bold(15), fill=INK)
    legend_w = d.textlength(LEGEND, font=bold(10))
    d.text((W - MARGIN - legend_w, y + 3), LEGEND, font=bold(10),
           fill=GREY)
    y += 24
    d.rectangle([MARGIN, y, W - MARGIN, y + 1], fill=INK)
    y += 6

    col_w = (W - 2 * MARGIN - 16) // 2
    wrapped = []
    for text, src, badge in BRIEFS:
        full = text + "  \u2014 " + src + " \u00b7 " + badge
        lines = fit_words(d, full, plain(12), col_w - 18)
        assert len(lines) <= 2, "brief too long: " + full
        wrapped.append(lines)
    end_y = y + 12 * 24
    print("briefs end at", end_y)
    for idx, lines in enumerate(wrapped):
        col, row = divmod(idx, 12)
        bx = MARGIN + col * (col_w + 16)
        ty = y + row * 24
        d.text((bx, ty), str(idx + 1) + ".", font=bold(11), fill=RED)
        for j, line in enumerate(lines):
            d.text((bx + 20, ty + j * 13), line, font=plain(12), fill=INK)
    return end_y


def paint_footer(d, start_y):
    """Red DATE CHECK box, then the one-line date footnote."""
    y = start_y + 6
    left_out = fit_words(d, LEFT_OUT, plain(11), W - 2 * MARGIN - 20)
    box_h = 20 + len(left_out) * 13 + 6
    print("footer lines:", len(left_out), "footer ends at", y + box_h)
    d.rectangle([MARGIN, y, W - MARGIN, y + box_h], fill=RED)
    d.text((MARGIN + 10, y + 4),
           "DATE CHECK \u2014 LEFT OUT AS EARLIER DAYS' NEWS:",
           font=bold(12), fill=PAPER)
    for j, line in enumerate(left_out):
        d.text((MARGIN + 10, y + 20 + j * 13), line, font=plain(11),
               fill=PAPER)
    fy = y + box_h + 4
    foot_lines = fit_words(d, FOOTNOTE, plain(10), W - 2 * MARGIN)
    for j, line in enumerate(foot_lines):
        d.text((MARGIN, fy + j * 12), line, font=plain(10), fill=INK)
    print("page ends at", fy + len(foot_lines) * 12)
    assert fy + len(foot_lines) * 12 <= H - 4, "page overflow"


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    paint_masthead(d)
    paint_strip(d)
    grid_end = paint_lead_grid(d)
    briefs_end = paint_briefs(d, grid_end)
    paint_footer(d, briefs_end)
    img.save(OUTFILE, optimize=True)
    print("saved", OUTFILE)


if __name__ == "__main__":
    build()
