"""Final word onsets/offsets on the processed VO: CTC alignment, cross-checked with the raw alignment mapped through the
cut map, and snapped to measured speech onsets after every pause (alignment lands 20-90 ms late there)."""
import json, wave, numpy as np, sys
proc16, align_proc, align_raw, cutmap, out = sys.argv[1:6]
P = json.load(open(align_proc))["words"]; R = json.load(open(align_raw))["words"]; C = json.load(open(cutmap))
tempo = C["tempo"]; cuts = [(a / 1000, b / 1000) for a, b in C["cuts_raw_ms"]]
def raw_to_proc(t):
    rem = sum(min(b, t) - a for a, b in cuts if t > a)
    return (t - rem) / tempo
w = wave.open(proc16); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float64) / 32768
hop = 16; m = len(x) // hop  # 1 ms
env = 20 * np.log10(np.sqrt(np.mean(x[: m * hop].reshape(m, hop) ** 2, axis=1)) + 1e-12)
out_words = []
for i, (p, r) in enumerate(zip(P, R)):
    s_fa, e_fa = p["s"], p["e"]; s_map = raw_to_proc(r["s"])
    # look back up to 120 ms for a silence (< -60 dB) right before the aligned start
    k0 = int(s_fa * 1000); lo = max(0, k0 - 120)
    win = env[lo:k0 + 1]
    sil = np.where(win < -60)[0]
    if len(sil):
        last_sil = lo + sil[-1]
        # first ms after that silence above -50 dB = measured onset
        k = last_sil
        while k < m - 1 and env[k] < -50: k += 1
        s = k / 1000; how = "onset"
    else:
        s = s_fa - 0.025; how = "aligned-25ms"
    out_words.append({"i": i, "w": p["w"], "s": round(s, 3), "e": round(e_fa, 3), "s_fa": s_fa, "s_map": round(s_map, 3), "how": how})
# ends: a word ends no later than the next word's start
for a, b in zip(out_words, out_words[1:]):
    a["e"] = round(min(a["e"], b["s"]), 3)
json.dump({"duration_s": m / 1000, "words": out_words}, open(out, "w"), indent=1)
d = [abs(wd["s_fa"] - wd["s_map"]) * 1000 for wd in out_words]
print("onset-snapped:", sum(wd["how"] == "onset" for wd in out_words), "of", len(out_words),
      "| proc-align vs mapped-raw: median", round(float(np.median(d))), "ms, p90", round(float(np.percentile(d, 90))), "ms, max", round(max(d)), "ms")
