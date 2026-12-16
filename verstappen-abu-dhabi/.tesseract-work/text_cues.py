"""On-screen words: at most three at a time, centred on the screen (540, 960).

L01 is Max's own audio (frames 0-162): its chunks split the old caption cues by syllable.
L02-L09 are timed from the narrator's word timings (timings.json), with the narration starting at
frame 177 (a 0.5 s pause after "or-"). Each chunk shows from its first word until the next chunk.
CUES rows: (words, style, x, y, frame_in, frame_out, size_override); "/" forces a line break.
"""
import json, os

FPS = 30
VO_START = 177
TOTAL = 1164
X, Y = 540, 960
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

L01 = [("my dad", 0, 12), ("never said", 12, 25), ("I was going", 25, 36), ("to be a", 36, 47),
       ("champion.", 47, 60, "hero"), ("he was", 60, 68), ("always the", 68, 77),
       ("opposite.", 77, 105, "hero"), ("he would", 105, 112), ("tell me", 112, 120),
       ("I was going", 120, 129), ("to be a", 129, 138), ("truck driver", 138, 154), ("or—", 154, 162)]

# Chunks of the narration, in order; "*" marks a hero chunk, a number after "|" its size.
VO = """his own dad | said he'd | end up as a | *truck driver.
then, | in Abu Dhabi, | that truck driver | broke a record | he'd once shared | with Lewis Hamilton.
and he nearly | didn't finish | the race. | halfway through | the race, | he said that | his car was | *falling/apart, | and he almost | retired it.
then, he started | passing people, | *four cars | in the | last stint, | including Antonelli, | the new | world champion.
with two | laps left, | there's just | one car | ahead of him, | and it's | *Oscar/Piastri.
he gets past | Piastri | with one lap | to go, | and wins | Abu Dhabi | for the | *sixth time,|160 | *an all-time/record.|150 | it's the | *76th|300 | win of | his career.
he dedicated | the win | to his uncle, | who passed away | that week.
not bad | for a kid | whose dad | never said"""


def build():
    words = json.load(open(os.path.join(ROOT, "timings.json")))["narrator_words_in_vo_file"]
    chunks = []
    for line in VO.splitlines():
        parts = [p.strip() for p in line.split(" | ")]
        for p in parts:
            size = None
            if "|" in p:
                p, size = p.split("|")
                size = int(size)
            chunks.append((p.lstrip("*"), "hero" if p.startswith("*") else "cap", size))
    cues = [(w, (r[3] if len(r) > 3 else "cap"), X, Y, r[1], r[2], None) for r in L01 for w in [r[0]]]
    i = 0
    starts = []
    for text, style, size in chunks:
        n = len(text.replace("/", " ").split())
        token = words[i]["word"].lower().strip(",.")
        first = text.replace("/", " ").split()[0].lower().strip(",.")
        assert token == first, (token, first, text)
        starts.append(VO_START + round(words[i]["start"] * FPS))
        i += n
    assert i == len(words), (i, len(words))
    for k, (text, style, size) in enumerate(chunks):
        f1 = starts[k + 1] if k + 1 < len(starts) else TOTAL
        cues.append((text, style, X, Y, starts[k], f1, size))
    return cues


CUES = build()

if __name__ == "__main__":
    for c in CUES:
        print(f"{c[4]:5d}-{c[5]:5d} {c[1]:4s} {c[0]}")
