"""Process the v5 voiceover: cut pauses (keep a few beats), speed to 115 %,
and write timings_v5.json in the same shape as timings_v3.json (181 words,
old word spellings) so captions/scenes can be re-timed by word index.

Usage: python3 process_vo5.py RAW_WORDS_JSON
"""
import json, subprocess, sys, difflib, re
from pathlib import Path

P = Path(__file__).resolve().parent.parent
RAW = P / "voiceover/v5/VO5_raw.wav"
OUT = P / "voiceover/v5/VO5_115.wav"
TEMPO = 1.15
PAD = 0.030
BEAT = 0.30          # raw seconds of silence kept at a beat
FADE = 0.005
RAW_LEN = 63.164

SIL = [(1.076,1.337),(4.278,4.884),(5.323,5.509),(6.666,7.258),(10.323,10.878),
       (12.715,13.274),(16.322,16.640),(18.274,18.780),(21.788,22.264),(25.291,25.725),
       (27.684,28.140),(28.695,29.037),(29.658,30.208),(30.782,31.022),(32.090,32.511),
       (34.259,34.623),(36.131,36.630),(37.978,38.155),(39.043,39.588),(40.036,40.472),
       (41.072,41.525),(43.179,43.640),(44.530,44.964),(46.231,46.471),(47.517,48.091),
       (49.096,49.575),(51.098,51.427),(52.796,53.168),(54.368,54.768),(56.928,57.374),
       (60.618,61.060),(62.894,63.164)]
# silences that stay as a short beat: after "Hamilton.", "happened.", "himself…",
# "race for,", "there was.", "for him.", "gap…", and before "Not bad"
BEATS = {4.278, 6.666, 10.323, 28.695, 29.658, 36.131, 47.517, 60.618}


def segments():
    segs, start = [], 0.07
    for a, b in SIL:
        if a >= 62.8:                       # trailing silence
            segs.append((start, a + 0.12)); start = None; break
        keep = BEAT / 2 if a in BEATS else PAD
        segs.append((start, a + keep))
        start = b - keep
    if start is not None:
        segs.append((start, RAW_LEN))
    return segs


def raw_to_out(t, segs):
    acc = 0.0
    for s, e in segs:
        if t < s:
            return acc / TEMPO              # inside a removed gap: snap to next kept audio
        if t <= e:
            return (acc + t - s) / TEMPO
        acc += e - s
    return acc / TEMPO


def snap_onset(t):
    for a, b in SIL:
        if a <= t < b:
            # whisper put the onset inside a pause: it belongs to the side it is nearer
            return b if (t - a) > (b - t) else max(a - 0.18, 0)
    return t


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower().replace("’", "'"))


def main():
    segs = segments()
    parts, labels = [], []
    for i, (s, e) in enumerate(segs):
        d = e - s
        parts.append(f"[0:a]atrim={s:.4f}:{e:.4f},asetpts=PTS-STARTPTS,"
                     f"afade=t=in:d={FADE},afade=t=out:st={d-FADE:.4f}:d={FADE}[s{i}]")
        labels.append(f"[s{i}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(segs)}:v=0:a=1[cat];" \
        f"[cat]rubberband=tempo={TEMPO}:pitch=1:pitchq=quality:formant=preserved[out]"
    (P / "voiceover/v5/cut.ffscript").write_text(graph)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(RAW), "-filter_complex_script",
                    str(P / "voiceover/v5/cut.ffscript"), "-map", "[out]", "-ar", "48000",
                    "-ac", "1", str(OUT)], check=True)
    out_len = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
        "format=duration", "-of", "csv=p=0", str(OUT)]).decode())

    # Word onsets: this first pass maps whisper times from the raw read; timings_v5.json was then
    # rewritten from a Parakeet transcript of the processed file (more accurate; see the README).
    raw = json.load(open(sys.argv[1]))
    raw = raw if isinstance(raw, list) else raw["words"]
    new = [{"w": x.get("text", x.get("word")), "s": snap_onset(x["start"]), "e": x["end"]} for x in raw]
    old = json.load(open(P / "timings_v3.json"))["words"]

    # align old (181) to new (182) by normalised spelling; merge "all"+"time"
    a = [norm(x["word"]) for x in old]
    b = [norm(x["w"]) for x in new]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    mapped = [None] * len(old)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal" or (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                mapped[i1 + k] = (new[j1 + k]["s"], new[j1 + k]["e"])
        else:
            for k in range(i2 - i1):          # n:m — spread the span
                jj = j1 + min(k, j2 - j1 - 1)
                mapped[i1 + k] = (new[jj]["s"], new[min(j2 - 1, jj + (j2 - j1) - (i2 - i1))]["e"])
            print("non-1:1", a[i1:i2], b[j1:j2])
    words = []
    for ow, (s, e) in zip(old, mapped):
        words.append({"word": ow["word"], "start": round(raw_to_out(s, segs), 3),
                      "end": round(raw_to_out(e, segs), 3)})
    for i in range(1, len(words)):           # keep onsets monotonic
        if words[i]["start"] <= words[i-1]["start"]:
            words[i]["start"] = round(words[i-1]["start"] + 0.04, 3)
    json.dump({"fps": 30, "speed": "115%", "vo_file": "voiceover/v5/VO5_115.wav",
               "raw_file": "voiceover/v5/VO5_raw.wav",
               "processing": "silences below -45 dB and 0.15 s or longer cut to 30 ms either side "
                             "(5 ms fades); 0.30 s raw beats kept after 'Lewis Hamilton.', 'happened.', "
                             "'himself…', 'race for', 'there was.', 'for him.', 'the gap…' and before "
                             "'Not bad'; then 115 % with Rubber Band, pitch and formants kept",
               "vo_length_s": round(out_len, 3), "vo_timeline_offset_frames": 3,
               "words": words}, open(P / "timings_v5.json", "w"), indent=1)
    print("segments", len(segs), "processed length", round(out_len, 3))


if __name__ == "__main__":
    main()
