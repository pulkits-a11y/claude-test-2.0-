# Every on-screen phrase from the edit plan (Typography + each scene's Text table).
# (words, style, x, y, frame_in, frame_out, size_override)
# style: "cap" = caption (Light, 72 px); "hero" = hero word (Regular, 190 px unless overridden).
# "/" marks a forced line break in two-line hero words.
CUES = [
    # Scene 1
    ("my dad never said", "cap", 506, 1250, 0, 25, None),
    ("I was going to be a", "cap", 506, 1250, 25, 47, None),
    ("champion.", "hero", 506, 1250, 47, 60, None),
    ("he was always the", "cap", 506, 1250, 60, 77, None),
    ("opposite.", "hero", 506, 1250, 77, 105, None),
    ("he would tell me", "cap", 506, 1250, 105, 120, None),
    ("I was going to be", "cap", 506, 1250, 120, 138, None),
    ("a truck driver or—", "cap", 506, 1250, 138, 162, None),
    # Scene 2
    ("his own dad said", "cap", 506, 1250, 167, 195, None),
    ("he'd end up as a", "cap", 506, 1250, 195, 216, None),
    ("truck driver.", "hero", 506, 960, 216, 238, None),
    # Scene 3
    ("then, in Abu Dhabi", "cap", 506, 1250, 238, 271, None),
    ("that truck driver", "cap", 506, 1250, 271, 292, None),
    ("broke a record", "cap", 506, 1420, 292, 315, None),
    ("he'd once shared with", "cap", 506, 1420, 315, 342, None),
    ("Lewis Hamilton", "cap", 506, 1420, 342, 364, None),
    ("and he", "cap", 506, 1420, 364, 371, None),
    # Scene 4
    ("nearly didn't finish", "cap", 506, 1250, 371, 394, None),
    ("the race.", "cap", 506, 1250, 394, 416, None),
    ("halfway through the race,", "cap", 506, 1250, 416, 447, None),
    ("he said that", "cap", 506, 1250, 447, 459, None),
    ("his car was", "cap", 506, 1250, 459, 475, None),
    ("falling/apart,", "hero", 506, 960, 475, 503, None),
    ("and he almost", "cap", 506, 1250, 503, 519, None),
    ("retired it.", "cap", 506, 1250, 519, 542, None),
    # Scene 5 (top-down: captions at y 320, hero at y 820)
    ("then, he started", "cap", 506, 320, 542, 565, None),
    ("passing people,", "cap", 506, 320, 565, 595, None),
    ("four cars", "hero", 506, 820, 595, 610, None),
    ("in the last stint,", "cap", 506, 320, 610, 636, None),
    ("including Antonelli,", "cap", 506, 320, 636, 667, None),
    ("the new world champion.", "cap", 506, 1250, 667, 694, None),
    # Scene 6
    ("with two laps left,", "cap", 506, 320, 694, 723, None),
    ("there's just one car", "cap", 506, 320, 723, 748, None),
    ("ahead of him,", "cap", 506, 320, 748, 764, None),
    ("and it's", "cap", 506, 320, 764, 774, None),
    ("Oscar/Piastri.", "hero", 506, 1300, 774, 796, None),
    # Scene 7
    ("he gets past", "cap", 506, 1250, 796, 815, None),
    ("Piastri", "cap", 506, 1250, 815, 828, None),
    ("with one lap to go,", "cap", 506, 1250, 828, 859, None),
    ("and wins Abu Dhabi", "cap", 506, 1250, 859, 885, None),
    ("for the", "cap", 506, 1250, 885, 899, None),
    ("sixth time,", "hero", 506, 960, 899, 917, 160),
    ("an all-time/record.", "hero", 506, 1250, 919, 954, 160),
    ("it's the", "cap", 506, 1250, 954, 967, None),
    ("76th", "hero", 506, 1200, 967, 990, 300),
    ("win of his career.", "cap", 506, 1250, 990, 1012, None),
    # Scene 8
    ("he dedicated the win", "cap", 506, 1250, 1012, 1040, None),
    ("to his uncle,", "cap", 506, 1250, 1040, 1063, None),
    ("who passed away", "cap", 506, 1250, 1063, 1081, None),
    ("that week.", "cap", 506, 1250, 1081, 1098, None),
    # Scene 9
    ("not bad for a kid", "cap", 506, 1250, 1098, 1122, None),
    ("whose dad never said", "cap", 506, 1250, 1122, 1154, None),
]
