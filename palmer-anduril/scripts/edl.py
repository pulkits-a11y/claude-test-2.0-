"""The Palmer Luckey edit's later part, as an edit decision list.

Every time is a frame on the reference reel's 30 fps grid (F / 30 s). The film runs from
VO 32.25 s (where PalmerVR ends) to 48.2 s later. Word onsets come from the voiceover's
own waveform (whisper's times were early after every pause), see README.md.

SHOTS: one entry per picture clip.
  id, scene, f0, f1      the clip shows over frames [f0, f1) of the film
  src                    raw/<name>.mp4 (palmer-edit/raw) or dl/<name>.mp4 (Drive downloads)
  ss                     source in-point in seconds
  size                   output pixels of the clip (w, h); the scene places it
  z, cx, cy              crop: zoom over the largest box of that aspect, centred at (cx, cy) of the source
  rate                   playback speed of the cut (1 = real time)
  freeze                 hold the in-point frame for the whole shot (a still pulled from the video)
  gray                   black and white (baked here, so a treatment's colour fringes stay visible on it)
"""

FPS = 30
DUR_F = 1446  # 48.2 s
VO_START = 32.25  # seconds into palmer-edit/raw/palmer_luckey_vo.mp3
MUSIC_START = 24.365  # seconds into Frozen Thunder: its drop (62.155 s) lands on "He" (37.79 s)

FULL = (1920, 1080)
NAME = (614, 560)  # name-card photo window
PIP = (1000, 562)  # picture in picture
POL = (360, 252)  # timeline polaroid picture
POSTER = (520, 740)  # poster-wall centre card picture
CARD = (330, 220)  # poster-wall small cards
WIN = (1360, 620)  # clip window on white

# fmt: off
SHOTS = [
    # A  "At 21, Zuckerberg buys the whole thing for two billion dollars."
    dict(id="a1", scene="sA1", f0=0,   f1=11,  src="raw/circuit_war_king",          ss=314.8, size=FULL, z=1.06, cx=0.47, cy=0.53),
    dict(id="a2", scene="sA1", f0=11,  f1=15,  src="raw/60min_autonomous_weapons",  ss=473.7, size=FULL, z=1.2, cx=0.54, cy=0.57),
    dict(id="a3", scene="sA1", f0=15,  f1=18,  src="raw/circuit_war_king",          ss=319.1, size=FULL, z=1.06, cx=0.47, cy=0.53),
    dict(id="a4", scene="sA2", f0=18,  f1=44,  src="raw/circuit_war_king",          ss=329.6, size=NAME, z=1.08, cx=0.68, cy=0.47),
    dict(id="a5", scene="sA3", f0=44,  f1=50,  src="raw/wsj_reinvent_defense",      ss=97.9,  size=FULL, z=1.1, cx=0.455, cy=0.55),
    dict(id="a6", scene="sA3", f0=50,  f1=78,  src="raw/wsj_reinvent_defense",      ss=98.25, size=FULL, z=1.9, cx=0.277, cy=0.736),
    dict(id="a7", scene="sA3", f0=78,  f1=83,  src="raw/circuit_war_king",          ss=333.1, size=FULL, z=1.06, cx=0.47, cy=0.53),
    dict(id="a8", scene="sA3", f0=83,  f1=111, src="dl/money_asset",                ss=0.15,  size=FULL),
    dict(id="a9", scene="sA3", f0=111, f1=138, src="dl/money_blend_bg",             ss=1.0,   size=FULL),
    # B  "That's where the story was supposed to end."
    dict(id="b1", scene="sB1", f0=138, f1=162, src="raw/circuit_war_king",          ss=24.6,  size=FULL, z=1.06, cx=0.47, cy=0.53),
    dict(id="b2", scene="sB1", f0=138, f1=162, src="raw/ted_ai_arsenal",            ss=161.3, size=PIP),
    dict(id="b3", scene="sB2", f0=162, f1=203, src="raw/ted_ai_arsenal",            ss=162.1, size=FULL),
    # C  "24, rich, a couple of lambos, never work again."
    dict(id="c1", scene="sC", f0=203, f1=230, src="raw/circuit_war_king",          ss=375.6, size=FULL, z=1.06, cx=0.47, cy=0.53),
    dict(id="c2", scene="sC", f0=230, f1=245, src="raw/circuit_war_king",          ss=415.6, size=FULL, z=1.06, cx=0.47, cy=0.53),
    dict(id="c3", scene="sC", f0=245, f1=265, src="dl/lf_create_opportunities",    ss=9.15,  size=FULL, rate=0.55),
    dict(id="c4", scene="sC", f0=265, f1=287, src="dl/lf_create_opportunities",    ss=11.18, size=FULL, rate=0.55),
    dict(id="c5", scene="sC", f0=287, f1=304, src="raw/60min_autonomous_weapons",  ss=624.3, size=FULL, z=1.2, cx=0.54, cy=0.57),
    dict(id="c6", scene="sC", f0=304, f1=325, src="raw/circuit_war_king",          ss=272.6, size=FULL, z=1.06, cx=0.47, cy=0.53),
    # D  "But instead of retiring to a beach,"
    dict(id="d1", scene="sD", f0=325, f1=356, src="raw/circuit_war_king",          ss=31.6,  size=FULL, z=1.06, cx=0.47, cy=0.53),
    dict(id="d2", scene="sD", f0=356, f1=382, src="raw/ted_ai_arsenal",            ss=163.0, size=FULL, z=2.0, cx=0.78, cy=0.62),
    # E  "Palmer takes his flip-flops into the Pentagon and starts building weapons."
    dict(id="e1", scene="sE", f0=382, f1=399, src="raw/ted_ai_arsenal",            ss=94.4,  size=FULL),
    dict(id="e2", scene="sE", f0=399, f1=417, src="raw/60min_autonomous_weapons",  ss=618.7, size=FULL, z=1.2, cx=0.54, cy=0.57),
    dict(id="e3", scene="sE", f0=417, f1=446, src="raw/circuit_war_king",          ss=127.7, size=FULL, z=1.06, cx=0.47, cy=0.53),
    dict(id="e4", scene="sE", f0=446, f1=476, src="raw/anduril_fact",              ss=5.2,   size=FULL),
    dict(id="e5", scene="sE", f0=476, f1=503, src="raw/anduril_fight_unfair",      ss=16.6,  size=FULL),
    # F  "He names the company Anduril,"  (the grey timeline; its polaroids play these)
    dict(id="f1", scene="sF", f0=503, f1=552, src="raw/circuit_war_king",          ss=319.0, size=POL, z=1.06, cx=0.47, cy=0.53),
    dict(id="f2", scene="sF", f0=503, f1=552, src="raw/anduril_edit_montage",      ss=0.2,   size=POL, z=1.15, cx=0.5, cy=0.5),
    # G  "after the sword from Lord of the Rings that was broken and forged again."
    dict(id="g1", scene="sG", f0=552, f1=576, src="raw/ironman_cave_forging",      ss=20.6,  size=FULL, z=1.35),
    dict(id="g2", scene="sG", f0=576, f1=597, src="raw/ironman_cave_forging",      ss=6.6,   size=FULL, z=1.35, gray=True),
    dict(id="g3", scene="sG", f0=597, f1=624, src="raw/ironman_cave_forging",      ss=13.6,  size=FULL, z=1.35, gray=True),
    dict(id="g4", scene="sG", f0=624, f1=642, src="raw/ironman_cave_forging",      ss=27.6,  size=FULL, z=1.35),
    dict(id="g5", scene="sG", f0=642, f1=663, src="raw/ironman_cave_forging",      ss=36.3,  size=FULL, z=1.35),
    # H  "Built drones that hunt on their own, towers that never sleep, fighter jets with no pilots,
    #     and one brain running all of it."
    dict(id="h1",  scene="sH", f0=663, f1=680, src="raw/secret_tech_lab",           ss=126.8, size=FULL, z=1.16, cx=0.5, cy=0.43),
    dict(id="h2",  scene="sH", f0=680, f1=691, src="raw/secret_tech_lab",           ss=128.9, size=FULL, z=1.16, cx=0.5, cy=0.43),
    dict(id="h3",  scene="sH", f0=691, f1=700, src="raw/secret_tech_lab",           ss=131.0, size=FULL, z=1.16, cx=0.5, cy=0.43),
    dict(id="h4",  scene="sH", f0=700, f1=725, src="raw/secret_tech_lab",           ss=132.9, size=FULL, z=1.16, cx=0.5, cy=0.43),
    dict(id="h5",  scene="sH", f0=725, f1=743, src="raw/circuit_war_king",          ss=654.4, size=FULL, z=1.15, cx=0.52, cy=0.56),
    dict(id="h6",  scene="sH", f0=743, f1=753, src="raw/circuit_war_king",          ss=656.3, size=FULL, z=1.06, cx=0.47, cy=0.53,
         delogo=((108, 62, 100, 36),)),  # the documentary's small "Anduril" title, painted out
    dict(id="h7",  scene="sH", f0=753, f1=777, src="dl/eye",                        ss=17.2,  size=FULL),
    dict(id="h8",  scene="sH", f0=777, f1=802, src="raw/anduril_edit_montage",      ss=9.94,  size=FULL),
    dict(id="h9",  scene="sH", f0=802, f1=815, src="raw/60min_autonomous_weapons",  ss=708.4, size=FULL, z=1.2, cx=0.54, cy=0.57),
    dict(id="h10", scene="sH", f0=815, f1=839, src="raw/60min_autonomous_weapons",  ss=730.2, size=FULL, z=1.2, cx=0.54, cy=0.57),
    dict(id="h11", scene="sH", f0=839, f1=848, src="raw/anduril_montage_2",         ss=16.6,  size=FULL),
    dict(id="h12", scene="sH", f0=848, f1=869, src="dl/lf_fast_cinematic",          ss=0.70,  size=FULL, freeze=True),
    dict(id="h13", scene="sH", f0=869, f1=906, src="raw/wsj_reinvent_defense",      ss=137.2, size=FULL, z=1.1, cx=0.45, cy=0.5),
    # I  "Silicon Valley hated it, but Palmer didn't care."
    dict(id="i1", scene="sI", f0=906, f1=930, src="raw/circuit_war_king",          ss=493.6, size=FULL, z=1.06, cx=0.47, cy=0.53),
    dict(id="i2", scene="sI", f0=930, f1=941, src="raw/circuit_war_king",          ss=892.4, size=FULL, z=2.0, cx=0.531, cy=0.25),  # "hated" between the sign's lines
    dict(id="i3", scene="sI", f0=941, f1=952, src="raw/circuit_war_king",          ss=894.8, size=FULL, z=1.06, cx=0.47, cy=0.53),
    # J  "He goes toe-to-toe with Lockheed, Boeing and Northrop Grumman."
    dict(id="j1", scene="sJ1", f0=998,  f1=1013, src="raw/circuit_war_king",        ss=915.8, size=FULL, z=1.06, cx=0.47, cy=0.53),
    dict(id="j2", scene="sJ1", f0=1013, f1=1025, src="dl/pint_videos",              ss=3.0,   size=FULL, z=1.0, cx=0.5, cy=0.5),
    dict(id="jp1", scene="sJ2", f0=1025, f1=1042, src="raw/fighter_jet_edit",       ss=23.1,  size=POSTER),
    dict(id="jp2", scene="sJ2", f0=1042, f1=1063, src="raw/video_by_anduril_8s",    ss=0.0,   size=POSTER, z=1.0, cx=0.42, cy=0.5),
    dict(id="jp3", scene="sJ2", f0=1063, f1=1100, src="raw/shock_vfx_21s",          ss=2.5,   size=POSTER, z=1.0, cx=0.5, cy=0.5),
    dict(id="jw1", scene="sJ2", f0=1025, f1=1100, src="raw/anduril_fight_unfair",   ss=24.6,  size=CARD),
    dict(id="jw2", scene="sJ2", f0=1025, f1=1100, src="raw/anduril_montage_2",      ss=36.64, size=CARD, rate=0.6),
    dict(id="jw3", scene="sJ2", f0=1025, f1=1100, src="raw/circuit_war_king",       ss=656.0, size=CARD, z=1.06, cx=0.47, cy=0.53),
    dict(id="jw4", scene="sJ2", f0=1025, f1=1100, src="raw/anduril_fact",           ss=27.4,  size=CARD),
    dict(id="jw5", scene="sJ2", f0=1025, f1=1100, src="raw/secret_tech_lab",        ss=132.6, size=CARD, z=1.16, cx=0.5, cy=0.43),
    dict(id="jw6", scene="sJ2", f0=1025, f1=1100, src="raw/anduril_montage_2",      ss=22.84, size=CARD, rate=0.8),
    # K  "And guess what? He beats all of them."
    dict(id="k1", scene="sK", f0=1100, f1=1133, src="raw/video_by_anduril_16s",   ss=1.0,   size=FULL),
    dict(id="k2", scene="sK", f0=1133, f1=1181, src="raw/video_by_anduril_16s",   ss=5.4,   size=FULL),
    # L  "Peter Thiel's Founders Fund backed the company,"
    dict(id="l1", scene="sL", f0=1181, f1=1201, src="raw/circuit_war_king",       ss=552.3, size=FULL, z=1.15, cx=0.5, cy=0.42, gray=True),
    dict(id="l2", scene="sL", f0=1218, f1=1241, src="raw/60min_autonomous_weapons", ss=368.4, size=FULL, z=1.2, cx=0.54, cy=0.57),
    # M  "and military contracts started rolling in."
    dict(id="m1", scene="sM", f0=1241, f1=1262, src="raw/60min_autonomous_weapons", ss=737.5, size=FULL, z=1.2, cx=0.54, cy=0.57),
    dict(id="m2", scene="sM", f0=1262, f1=1280, src="raw/anduril_fact",           ss=10.8,  size=FULL),
    dict(id="m3", scene="sM", f0=1280, f1=1325, src="raw/anduril_fact",           ss=26.8,  size=FULL),
    dict(id="m4", scene="sM", f0=1280, f1=1325, src="dl/money_blend_bg",          ss=4.0,   size=FULL),
    # N  "And Zuckerberg?"
    dict(id="n1", scene="sN", f0=1325, f1=1357, src="raw/circuit_war_king",       ss=332.2, size=FULL, z=1.06, cx=0.47, cy=0.53),
    # O  "He came back to build military headsets with him."  (clips in a window on white)
    dict(id="o1", scene="sO", f0=1357, f1=1376, src="raw/ted_ai_arsenal",         ss=328.4, size=WIN),
    dict(id="o2", scene="sO", f0=1376, f1=1395, src="raw/anduril_night_vision_demo", ss=18.6, size=WIN),
    dict(id="o3", scene="sO", f0=1395, f1=1415, src="raw/ted_ai_arsenal",         ss=329.6, size=WIN),
    dict(id="o4", scene="sO", f0=1415, f1=1446, src="raw/anduril_night_vision_demo", ss=30.6, size=WIN),
]
# fmt: on

# Scenes: id -> (first frame, end frame)
SCENES = {
    "sA1": (0, 18), "sA2": (18, 44), "sA3": (44, 138), "sB1": (138, 162), "sB2": (162, 203), "sC": (203, 325), "sD": (325, 382), "sE": (382, 503),
    "sF": (503, 552), "sG": (552, 663), "sH": (663, 906), "sI": (906, 998), "sJ1": (998, 1025), "sJ2": (1025, 1100),
    "sK": (1100, 1181), "sL": (1181, 1241), "sM": (1241, 1325), "sN": (1325, 1357), "sO": (1357, 1446),
}

# Plain caption groups: (first frame, end frame, [(word, frame), ...], style)
# A word shows from its frame (one frame before the voice says it) until the group ends.
# style: "blur" (blurs in where it lands) or "rise" (rises ~45 px into place, blurred while it moves);
# "red" draws the words in the keyword red (over bright pictures, as the reel does).
CAPTIONS = [
    (75,   83,   [("for", 75)], "blur"),
    (137,  158,  [("That's", 137), ("where", 143), ("the", 146), ("story", 151)], "blur red"),
    (158,  203,  [("was", 158), ("supposed", 162), ("to", 173), ("end.", 176)], "blur"),
    (244,  286,  [("a", 244), ("couple", 246), ("of", 259), ("lambos,", 264)], "blur"),
    (286,  324,  [("never", 286), ("work", 293), ("again.", 303)], "blur"),
    (324,  355,  [("But", 324), ("instead", 328), ("of", 336), ("retiring", 340)], "blur"),
    (355,  381,  [("to", 355), ("a", 358), ("beach,", 360)], "blur"),
    (381,  416,  [("Palmer", 381), ("takes", 389), ("his", 393), ("flip-flops", 398)], "blur"),
    (445,  475,  [("and", 445), ("starts", 448), ("building", 459)], "blur"),
    (551,  575,  [("after", 551), ("the", 556), ("sword", 561), ("from", 570)], "blur"),
    (596,  623,  [("that", 596), ("was", 604), ("broken", 610)], "blur"),
    (662,  679,  [("Built", 662), ("drones", 668)], "rise"),
    (679,  695,  [("that", 679), ("hunt", 690)], "rise"),
    (695,  724,  [("on", 695), ("their", 699), ("own,", 709)], "rise"),
    (724,  742,  [("towers", 724), ("that", 734)], "rise"),
    (742,  776,  [("never", 742), ("sleep,", 752)], "rise"),
    (776,  801,  [("fighter", 776), ("jets", 791)], "rise"),
    (801,  838,  [("with", 801), ("no", 810), ("pilots,", 814)], "rise"),
    (905,  929,  [("Silicon", 905), ("Valley", 916)], "blur"),
    (929,  952,  [("hated", 929), ("it,", 940)], "blur"),
    (955,  998,  [("but", 955), ("Palmer", 958), ("didn't", 967), ("care.", 977)], "blur"),
    (998,  1025, [("He", 998), ("goes", 1001), ("toe-to-toe", 1006), ("with", 1019)], "blur"),
    (1105, 1133, [("And", 1105), ("guess", 1108), ("what?", 1115)], "blur"),
    (1217, 1240, [("backed", 1217), ("the", 1223), ("company,", 1225)], "blur"),
    (1240, 1279, [("and", 1240), ("military", 1246), ("contracts", 1261)], "blur"),
    (1279, 1324, [("started", 1279), ("rolling", 1293), ("in.", 1308)], "blur"),
]

# Credit lines under the captions in the product run, as the reel's "Akira (1988)"
CREDITS = [
    (662, 724, "Anduril Roadrunner"),
    (724, 776, "Anduril Sentry Tower"),
    (776, 839, "Anduril Fury (YFQ-44A)"),
]
