"""v4 shot list (16 Dec): v3 with the dark-room shots of Max moved after the win, sad shots under
"nothing left to race for", and a flash on nearly every cut.

v3 notes: the new script and voiceover (VO3_115.wav), cut in the style of DPPTbLEkhtk.

Times are seconds in the processed voiceover (VO3_115.wav, word timings in timings_v3.json). The
voiceover starts at frame VO_OFF, so a VO time t lands on timeline frame round(t * 30) + VO_OFF.
Each shot runs from its own time to the next shot's time. Horizontal clips fill the frame (no black
bars, as asked on 15 Dec): cover-fit, then slid so the subject (sx, sy in source px) sits near x 540.

Reels (no captions or overlays used): IG1 DgBrBZUgqPw, IG2 DgnHhKVAjlg, IG3 DgnPgKytZAl,
IG4 DgCYAkPGfkX, IG5 DgC1bnwK2e5. Broadcast bugs, tickers and burned captions are cropped off with box.
"""
VO_OFF = 3            # frames
END_HOLD = 0.55       # seconds after the last word
VO_END = 49.92        # last word ends (processed VO)


def F(t):
    return int(round(t * 30)) + VO_OFF


TOTAL = F(VO_END + END_HOLD)

B14 = (0, 0, 1920, 925)        # under the battle/lower-third strip
B14T = (0, 100, 1920, 925)     # also under the "NEW RACE LEADER" banner
B12 = (0, 90, 1920, 960)       # under its header, above its subtitles
B27 = (0, 0, 1920, 975)        # above the SUBSCRIBED button
IG2 = (210, 0, 1080, 1550)     # right of the F1 bug, above the caption zone
IG4 = (0, 110, 864, 1080)      # under the FOX/Kayo bug
B17 = (0, 372, 608, 706)       # the clean onboard strip of a vertical Short
B21 = (0, 340, 608, 1080)      # under the Short's burned caption

# (VO time of the cut, source, source in-point, options)
CUTS = [
    # "For seven years, nobody had won more in Abu Dhabi than Lewis Hamilton."
    (0.00, "B46", 404.28, dict(sx=570, sy=700, what="2019: Hamilton's trophy")),
    (0.51, "B43", 163.36, dict(box=(0, 0, 1920, 820), dim=35, what="2014: Hamilton on the podium")),
    (0.96, "B44", 214.20, dict(sx=1320, sy=360, what="2016: Hamilton on the podium, white cap")),
    (1.73, "B08", 125.56, dict(sx=600, sy=420, what="Yas Marina from the air at dusk")),
    (2.70, "B44", 212.30, dict(sx=925, sy=290, rate=0.62, what="2016: Hamilton podium close-up (slowed)")),
    # "Then, Max Verstappen happened."
    (3.87, "IG3", 17.56, dict(what="onboard, at night")),
    (4.23, "IG3", 12.56, dict(rate=0.46, what="Max in the cockpit, helmet on (slowed)")),
    (5.08, "IG3", 0.61, dict(rate=0.8, what="Max at night, pointing up (slowed)")),
    # "Last Sunday, Max Verstappen took that record for himself."
    (5.67, "B14", 617.76, dict(box=B14, sx=1100, sy=720, what="2026: chequered flag as Max arrives")),
    (6.33, "B14", 651.12, dict(sx=900, sy=400, what="2026: points to the sky, fireworks")),
    (7.06, "IG2", 4.00, dict(box=IG2, what="Abu Dhabi: waves to the crowd")),
    (7.87, "B27", 270.00, dict(box=B27, sx=1100, sy=548, what="2026: trophy lift")),
    # "In a car he almost gave up on."
    (8.55, "B12", 235.30, dict(box=(0, 250, 1920, 960), sx=1060, sy=680, what="cockpit onboard, slowing (lap 29)")),
    (9.45, "IG5", 13.12, dict(what="black and white: head bowed in the helmet")),
    # "Literally halfway through the race, he gets on the radio and says,"
    (10.28, "B14", 233.90, dict(box=B14, sx=880, sy=430, what="lone Red Bull on track, wide")),
    (11.02, "B12", 227.30, dict(box=(0, 60, 1920, 960), sx=700, sy=600, what="lap 29: Antonelli passes the struggling Red Bull")),
    (11.84, "B12", 82.85, dict(box=B12, sx=950, sy=430, what="GP Lambiase at the screens, headset on")),
    (12.72, "IG3", 13.29, dict(rate=0.75, what="visor close-up (slowed)")),
    # "my car is falling apart."  (a flicker of short shots on "falling apart")
    (13.15, "B14", 642.00, dict(box=(0, 40, 1920, 860), sx=1040, sy=430, what="Max in the cockpit, visor down")),
    (13.61, "B12", 235.60, dict(box=(0, 250, 1920, 960), sx=1060, sy=680, what="flicker: cockpit onboard")),
    (13.81, "IG3", 23.80, dict(what="flicker: bodywork")),
    (13.98, "IG3", 19.16, dict(what="flicker: kerb from above")),
    (14.18, "IG3", 20.63, dict(what="flicker: visor")),
    (14.40, "IG5", 25.03, dict(rate=0.9, what="flicker: helmet in the dark")),
    # "There's 16 laps left, and he's only in fifth position."
    (14.75, "B14", 410.70, dict(box=B14, sx=1000, sy=450, what="lap 41: Russell ahead, Max fifth")),
    (15.60, "B14", 412.00, dict(box=B14, sx=1000, sy=450, what="lap 41: closing on Russell")),
    (16.54, "B14", 235.00, dict(box=B14, sx=880, sy=430, what="the Red Bull on its own, wide")),
    # "It really looked like Antonelli had already won the title at that point."
    (17.47, "B14", 542.41, dict(box=B14, sx=850, sy=450, what="Antonelli's Mercedes")),
    (18.43, "B20", 119.40, dict(sx=1040, sy=230, what="Antonelli lifted by his crew, champion")),
    (19.48, "B20", 235.00, dict(what="Antonelli on the championship podium")),
    (20.08, "B20", 120.60, dict(sx=1040, sy=230, what="Antonelli celebrating")),
    # "It looked like there was nothing left to race for,"
    (20.71, "IG5", 16.30, dict(what="black and white: Max in the garage")),
    (21.56, "B27", 21.40, dict(box=B27, sx=960, sy=400, what="2026: head down, hand over his eyes")),
    (22.15, "B27", 24.00, dict(box=B27, sx=1500, sy=380, what="2026: head down, alone")),
    # "except there was."  (black card on "except")
    (22.72, "BLACK", 0, dict(what="black card: except")),
    (23.22, "IG3", 14.82, dict(rate=0.47, what="arms up (slowed)")),
    # "That week, Max lost his uncle,"
    (24.15, "B27", 52.00, dict(sx=800, sy=400, what="2026: head down, wiping his eyes")),
    (24.69, "IG2", 8.00, dict(box=IG2, what="Abu Dhabi: hands over his face")),
    (25.26, "B27", 54.00, dict(sx=900, sy=360, what="2026: wiping his eyes")),
    # "and he promised his family one thing,"
    (25.84, "IG2", 9.10, dict(box=IG2, what="Abu Dhabi: close, emotional")),
    (26.44, "IG4", 13.00, dict(box=IG4, sx=432, sy=300, what="Max at a press conference")),
    # "which is that he'd win this one for him."
    (27.35, "IG3", 27.04, dict(rate=0.52, what="black and white: helmet (slowed)")),
    (28.07, "IG3", 22.87, dict(rate=0.8, what="cockpit, Oracle 3 (slowed)")),
    (28.57, "IG3", 0.28, dict(rate=0.58, what="helmet in hand, at night (slowed)")),
    # "So the car that's falling apart starts hunting,"
    (29.11, "IG3", 22.43, dict(rate=0.58, what="Red Bull chasing on track (slowed)")),
    (29.84, "B14", 442.00, dict(box=B14, sx=900, sy=450, what="Red Bull close, chasing")),
    (30.51, "B14", 571.00, dict(box=B14, sx=1000, sy=450, what="Red Bull, motion blur")),
    (30.84, "IG3", 32.31, dict(rate=0.5, what="Red Bull on track (slowed)")),
    # "Russell, Norris."
    (31.40, "B14", 414.35, dict(box=B14, sx=850, sy=480, what="lap 41: alongside Russell")),
    (31.91, "B14", 514.90, dict(box=B14, sx=1000, sy=500, what="lap 53: past Norris")),
    # "Then there's one car left, Oscar Piastri."
    (32.48, "B14", 565.90, dict(box=B14, sx=1350, sy=500, what="lap 57: Piastri leading at the hairpin")),
    (33.21, "B21", 2.50, dict(box=B21, sx=200, sy=530, what="grandstand: closing on the McLaren")),
    (34.05, "B14", 566.00, dict(box=B14, sx=1000, sy=450, what="right behind the McLaren")),
    # "With just one lap left, Max goes for the gap and gets past him."
    (35.15, "B17", 4.87, dict(box=B17, sx=330, sy=450, what="onboard, McLaren ahead")),
    (35.50, "B14", 567.00, dict(box=B14, sx=1000, sy=450, what="Red Bull close")),
    (36.32, "B21", 4.00, dict(box=B21, sx=372, sy=700, what="side by side under the Lenovo boards")),
    (37.08, "B14", 580.44, dict(box=B14, sx=810, sy=420, what="THE PASS: Turn 9, lap 57")),
    (38.19, "B14", 586.00, dict(box=B14T, sx=760, sy=500, what="new race leader")),
    # "Six Abu Dhabi wins."  (six fast cuts)
    (38.60, "B38", 12.00, dict(box=(0, 0, 1920, 960), sx=1040, sy=400, what="2020")),
    (38.87, "B40", 353.10, dict(box=(0, 0, 1920, 940), sx=1006, sy=800, what="2022: across the line")),
    (39.14, "B41", 398.80, dict(box=(0, 0, 1920, 930), sx=1100, sy=780, what="2023: across the line")),
    (39.41, "IG3", 28.17, dict(rate=0.8, what="2021 Abu Dhabi: Red Bull at dusk")),
    (39.68, "B14", 619.20, dict(box=B14, sx=1100, sy=720, what="2026: the flag")),
    (39.95, "B14", 651.60, dict(sx=900, sy=400, what="2026: fireworks")),
    # "Nobody's ever had that."
    (40.24, "IG3", 13.63, dict(what="Max standing in a dark room")),
    (40.64, "IG3", 7.13, dict(rate=0.95, what="Max from behind, in a dark room")),
    # "It's an all-time record,"
    (41.47, "IG3", 3.86, dict(rate=0.55, what="arms up, fireworks (slowed)")),
    (42.23, "IG3", 24.57, dict(rate=0.55, what="arms out in the dark (slowed)")),
    # "and it's the 76th win of his career."
    (42.80, "IG3", 25.77, dict(rate=0.45, what="trophy, flags (slowed)")),
    (43.36, "IG5", 22.05, dict(what="black and white: waving from the podium")),
    (43.99, "B33", 249.80, dict(sx=1350, sy=300, what="2026: trophy raised with the team")),
    # "It came in his last race with his engineer of 10 years."
    (44.91, "B27", 46.00, dict(sx=1300, sy=400, what="2026: climbing out of the car")),
    (45.78, "B12", 83.90, dict(box=B12, sx=950, sy=430, what="GP Lambiase at the screens")),
    (46.93, "B15", 62.40, dict(box=(0, 0, 1920, 900), sx=960, sy=195, what="2026 winners' press conference")),
    # "Not bad for a car that was falling apart."
    (47.99, "B14", 643.00, dict(box=(0, 40, 1920, 860), sx=1040, sy=430, what="parc ferme: the car")),
    (48.44, "IG3", 32.61, dict(rate=0.57, what="cockpit, halo (slowed)")),
    (48.87, "IG3", 33.28, dict(rate=0.78, what="Max at night, flares (slowed)")),
    (49.40, "B27", 271.00, dict(box=B27, sx=1100, sy=548, what="2026: trophy lift")),
]

# Cuts on words, transitions as in the references (flash, burn, leak, whip).
TRANSITIONS = [
    ("burn", 3.87), ("flash", 5.67), ("leak", 8.55), ("whip", 10.28), ("burn", 14.75),
    ("burn", 17.47), ("leak", 20.71), ("flash", 23.22), ("leak", 24.15), ("burn", 29.11),
    ("whip", 31.40), ("whip", 31.91), ("flash", 32.48), ("whip", 37.08), ("flash", 38.60),
    ("burn", 41.47), ("leak", 44.91), ("flash", 47.99),
]


def shots():
    out = []
    for i, (t, src, in_, opt) in enumerate(CUTS):
        t1 = CUTS[i + 1][0] if i + 1 < len(CUTS) else VO_END + END_HOLD
        s = dict(id=f"v4_{i:02d}", f0=F(t), f1=F(t1) if i + 1 < len(CUTS) else TOTAL, src=src, in_=in_, t=t, **opt)
        out.append(s)
    return out


# v4: a flash on nearly every cut (16 Dec: "a lot of flash effects, flash transitions throughout").
# The v3 transitions above stay; every other cut gets one of these, chosen by flash_plan():
#   hard:    warm-white, 3 frames from 85 %          quick:  2 frames from 65 %
#   soft:    5 frames from 40 % (the uncle section)   double: a two-hit strobe (transitions.flicker)
# No flash on the first frame, on the black "except" card, or on Hamilton's close-up (his silhouette
# strobes there instead).
SOFT_ZONE = (24.15, 29.11)
DOUBLE = {13.61, 38.19, 38.87, 39.14, 39.41, 39.68, 39.95, 40.24}
NO_FLASH = {0.00, 2.70, 22.72}
WHIP_FLASH = True   # whips also get a quick flash on the cut


def flash_plan():
    """[(t, kind)] for every cut that gets a v4 flash."""
    done = {t for k, t in TRANSITIONS if k in ("flash", "burn", "leak")}
    whips = {t for k, t in TRANSITIONS if k == "whip"}
    out = []
    for i, (t, src, _, _) in enumerate(CUTS):
        if t in NO_FLASH or t in done or src == "BLACK":
            continue
        if t in whips:
            out.append((t, "quick"))
        elif t in DOUBLE:
            out.append((t, "double"))
        elif SOFT_ZONE[0] <= t < SOFT_ZONE[1]:
            out.append((t, "soft"))
        else:
            out.append((t, "hard" if i % 2 == 0 else "quick"))
    return out
