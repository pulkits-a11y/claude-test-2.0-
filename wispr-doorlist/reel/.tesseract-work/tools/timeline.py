"""Re-time the edit plan (section 11) to the processed voiceover.

Rules from the plan:
  * every cut lands on the first frame of a spoken word (word onset frame);
  * each shot keeps its share of its line (plan frame counts are the shares);
  * hook shots (frames 0-124 in the plan, scenes 1-2) may run 10-38 frames;
  * body footage shots run 12-20 frames; hero/graphic holds up to 44; nothing >= 64.

Shots whose start is tied to particular words (a big word, a black beat, a
caption placed relative to a card, ...) are hard anchors. The remaining cut
points are chosen by dynamic programming over word onsets, minimising the
squared deviation from each shot's share plus a penalty for leaving the
plan's length range.

Writes timeline.json next to this script's parent (.tesseract-work/).
"""
import json, math, os, sys

FPS = 25
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
W = json.load(open(os.path.join(WORK, "vo", "words_processed.json")))
WORDS = W["words"]
ON = [int(math.floor(w["s"] * FPS + 1e-6)) for w in WORDS]          # onset frame
END_FRAME = int(math.ceil(W["duration_s"] * FPS))                    # exclusive
TXT = [w["w"] for w in WORDS]

# kind: hook | footage | graphic (hero holds, cards, designed scenes)
# start: word index for a hard anchor, or None for a free cut
SCENES = [
 dict(n=1, words=(0, 13), shots=[
   dict(n=1, plan=37, kind="hook", start=0),
   dict(n=2, plan=22, kind="hook", start=5),      # college
   dict(n=3, plan=22, kind="hook", start=8),      # students
   dict(n=4, plan=22, kind="hook", start=11)]),   # get
 dict(n=2, words=(14, 16), shots=[
   dict(n=5, plan=22, kind="hook", start=14)]),
 dict(n=3, words=(17, 29), shots=[
   dict(n=6, plan=36, kind="footage", start=17, maxlen=38),
   dict(n=7, plan=15, kind="footage", start=None),
   dict(n=8, plan=15, kind="footage", start=24),  # swapping
   dict(n=9, plan=8, kind="graphic", start=None),
   dict(n=10, plan=22, kind="graphic", start=27)]),  # for
 dict(n=4, words=(30, 41), shots=[
   dict(n=11, plan=15, kind="footage", start=30),
   dict(n=12, plan=14, kind="footage", start=None),
   dict(n=13, plan=22, kind="graphic", start=34),  # four
   dict(n=14, plan=15, kind="footage", start=None),
   dict(n=15, plan=22, kind="graphic", start=39)]),  # three
 dict(n=5, words=(42, 52), shots=[
   dict(n=16, plan=22, kind="footage", start=42),
   dict(n=17, plan=22, kind="graphic", start=None),
   dict(n=18, plan=14, kind="footage", start=None),
   dict(n=19, plan=23, kind="graphic", start=50)]),  # a (party app?)
 dict(n=6, words=(53, 66), shots=[
   dict(n=20, plan=22, kind="footage", start=53),
   dict(n=21, plan=22, kind="footage", start=None),
   dict(n=22, plan=14, kind="footage", start=None),
   dict(n=23, plan=15, kind="footage", start=None),
   dict(n=24, plan=15, kind="footage", start=None),
   dict(n=25, plan=15, kind="graphic", start=65)]),
 dict(n=7, words=(67, 75), shots=[
   dict(n=26, plan=22, kind="footage", start=67),
   dict(n=27, plan=14, kind="footage", start=None),
   dict(n=28, plan=15, kind="footage", start=None),
   dict(n=29, plan=15, kind="graphic", start=74)]),  # with (Wispr.)
 dict(n=8, words=(76, 87), shots=[
   dict(n=30, plan=22, kind="footage", start=76),
   dict(n=31, plan=22, kind="graphic", start=79),   # making
   dict(n=32, plan=29, kind="graphic", start=82),   # move
   dict(n=33, plan=15, kind="graphic", start=86)]),  # on
 dict(n=9, words=(88, 109), shots=[
   dict(n=34, plan=22, kind="graphic", start=88),
   dict(n=35, plan=22, kind="footage", start=91),   # the (fastest way)
   dict(n=36, plan=22, kind="footage", start=None),
   dict(n=37, plan=22, kind="footage", start=None),
   dict(n=38, plan=22, kind="footage", start=None),
   dict(n=39, plan=29, kind="graphic", start=103),  # a (company whose distribution)
   dict(n=40, plan=23, kind="graphic", start=107)]),  # complements
 dict(n=10, words=(110, 114), shots=[
   dict(n=41, plan=15, kind="graphic", start=110),
   dict(n=42, plan=22, kind="graphic", start=112)]),  # what
 dict(n=11, words=(115, 126), shots=[
   dict(n=43, plan=15, kind="footage", start=115),
   dict(n=44, plan=22, kind="footage", start=None),
   dict(n=45, plan=14, kind="footage", start=None),
   dict(n=46, plan=37, kind="graphic", start=122)]),  # for (a year or two)
 dict(n=12, words=(127, 140), shots=[
   dict(n=47, plan=15, kind="footage", start=127),
   dict(n=48, plan=22, kind="footage", start=None),
   dict(n=49, plan=14, kind="footage", start=None),
   dict(n=50, plan=22, kind="footage", start=None),
   dict(n=51, plan=30, kind="graphic", start=137)]),  # for (years to come)
]


def scene_end(si):
    if si + 1 < len(SCENES):
        return ON[SCENES[si + 1]["words"][0]]
    return END_FRAME


def penalty(shot, L):
    kind = shot["kind"]
    if kind == "hook":
        lo, hi = 10, shot.get("maxlen", 38)
    elif kind == "footage":
        lo, hi = 12, shot.get("maxlen", 20)
    else:
        lo, hi = 8, 44
    p = 0.0
    if L < lo:
        p += 40.0 * (lo - L) ** 2
    if L > hi:
        p += 40.0 * (L - hi) ** 2
    if L < 4:
        p += 1e6
    if L >= 64:
        p += 1e6
    return p


def solve_segment(shots, a, b, wlo, whi):
    """Choose cut frames for shots[1:] (shots[0] starts at frame a), ending at b.
    Candidate cuts are word onsets of words in (wlo, whi]."""
    total_plan = sum(s["plan"] for s in shots)
    span = b - a
    targets = [s["plan"] * span / total_plan for s in shots]
    cands = sorted(set(ON[i] for i in range(wlo + 1, whi + 1) if a < ON[i] < b))
    n = len(shots)
    if n == 1:
        return [a], targets
    # allowed candidate sets per shot (by word index)
    def allowed(k, f):
        al = shots[k].get("allowed")
        if al is None:
            return True
        return f in [ON[i] for i in al]
    best = {}  # (k, start_frame) -> (cost, path)
    best[(0, a)] = (0.0, [a])
    for k in range(1, n):
        for f in cands:
            if not allowed(k, f):
                continue
            opts = []
            for (kk, s0), (c, path) in list(best.items()):
                if kk != k - 1 or s0 >= f:
                    continue
                L = f - s0
                c2 = c + (L - targets[k - 1]) ** 2 + penalty(shots[k - 1], L)
                opts.append((c2, path + [f]))
            if opts:
                best[(k, f)] = min(opts)
    finals = []
    for (kk, s0), (c, path) in best.items():
        if kk == n - 1:
            L = b - s0
            finals.append((c + (L - targets[-1]) ** 2 + penalty(shots[-1], L), path))
    c, path = min(finals)
    return path, targets


def build_shots():
    out = []
    for si, sc in enumerate(SCENES):
        shots = sc["shots"]
        s_end = scene_end(si)
        # split into anchored segments
        idx = [k for k, s in enumerate(shots) if s["start"] is not None]
        assert idx[0] == 0
        starts = [None] * len(shots)
        targets = [None] * len(shots)
        for j, k0 in enumerate(idx):
            k1 = idx[j + 1] if j + 1 < len(idx) else len(shots)
            a = ON[shots[k0]["start"]]
            b = ON[shots[k1]["start"]] if k1 < len(shots) else s_end
            wlo = shots[k0]["start"]
            whi = shots[k1]["start"] - 1 if k1 < len(shots) else sc["words"][1]
            path, tg = solve_segment(shots[k0:k1], a, b, wlo, whi)
            for m, f in enumerate(path):
                starts[k0 + m] = f
                targets[k0 + m] = tg[m]
        for k, s in enumerate(shots):
            st = starts[k]
            en = starts[k + 1] if k + 1 < len(shots) else s_end
            w0 = ON.index(st) if st in ON else None
            out.append(dict(scene=sc["n"], shot=s["n"], kind=s["kind"], start=st, end=en,
                            length=en - st, target=round(targets[k], 1), plan=s["plan"],
                            first_word=TXT[w0] if w0 is not None else None))
    return out


# glitch micro-cuts: plan frame -> shot number that starts there
GLITCH_INTO_SHOT = [2, 3, 7, 8, 12, 14, 17, 18, 21, 22, 23, 24, 27, 28, 30, 35, 36, 39, 44, 45, 47, 48, 49, 50]
FLASH_ON_SHOT = [4, 9, 33, 37, 43]
PIXEL_RESOLVE_SHOT = [1, 29, 42]


def main():
    shots = build_shots()
    # sanity: contiguous, no gaps
    prev = 0
    for s in shots:
        assert s["start"] == prev, (s, prev)
        prev = s["end"]
    assert prev == END_FRAME
    bys = {s["shot"]: s for s in shots}
    tl = dict(fps=FPS, frames=END_FRAME, duration_s=END_FRAME / FPS,
              words=[dict(i=i, w=TXT[i], f=ON[i], s=WORDS[i]["s"], e=WORDS[i]["e"]) for i in range(len(WORDS))],
              scenes=[dict(n=sc["n"], start=ON[sc["words"][0]], end=scene_end(si),
                           words=list(sc["words"])) for si, sc in enumerate(SCENES)],
              shots=shots,
              glitches=[dict(into_shot=n, frames=[bys[n]["start"] - 2, bys[n]["start"] - 1]) for n in GLITCH_INTO_SHOT],
              flashes=[dict(shot=n, frame=bys[n]["start"]) for n in FLASH_ON_SHOT],
              pixel_resolves=[dict(shot=n, frames=[bys[n]["start"], bys[n]["start"] + 5]) for n in PIXEL_RESOLVE_SHOT])
    json.dump(tl, open(os.path.join(WORK, "timeline.json"), "w"), indent=1)
    for s in shots:
        flag = ""
        if s["kind"] == "footage" and not (12 <= s["length"] <= 20):
            flag = "  <-- outside 12-20"
        print(f"S{s['scene']:>2} shot {s['shot']:>2} {s['kind']:<8} {s['start']:>4}-{s['end']-1:<4} len {s['length']:>3} "
              f"(target {s['target']:>5}, plan {s['plan']:>2}) first word: {s['first_word']}{flag}")
    print("frames", END_FRAME, "duration", END_FRAME / FPS)


if __name__ == "__main__":
    main()
