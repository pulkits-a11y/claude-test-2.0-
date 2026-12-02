"""House VO processing: cut pauses to ~30 ms either side of speech, 5 ms fades, then speed (pitch kept).
Writes VO_cut.wav (48k), cut map JSON (raw->cut time), and runs rubberband via ffmpeg."""
import sys, json, wave, numpy as np, subprocess
raw48, align_json, outdir, tempo = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
PAD, FADE, TH = 0.030, 0.005, -60.0
w = wave.open(raw48); sr = w.getframerate(); sw = w.getsampwidth(); n = w.getnframes()
b = w.readframes(n)
if sw == 3:
    a = np.frombuffer(b, dtype=np.uint8).reshape(-1, 3)
    x = (a[:, 0].astype(np.int32) | (a[:, 1].astype(np.int32) << 8) | (a[:, 2].astype(np.int32) << 16))
    x = np.where(x & 0x800000, x - 0x1000000, x).astype(np.float64) / 8388608.0
else:
    x = np.frombuffer(b, dtype=np.int16).astype(np.float64) / 32768.0
A = json.load(open(align_json))["words"]
# 1 ms envelope
hop = sr // 1000; m = len(x) // hop
env = 20 * np.log10(np.sqrt(np.mean(x[: m * hop].reshape(m, hop) ** 2, axis=1)) + 1e-12)
def runs(th, minms):
    s = env < th; r = []; i = 0
    while i < m:
        if s[i]:
            j = i
            while j < m and s[j]: j += 1
            if j - i >= minms: r.append([i, j])
            i = j
        else: i += 1
    return r
cand = runs(TH, 50)
# the short sub-threshold pause between "off" and "for" (dips to -65 dB but has a breathy edge)
cand += [r for r in runs(-45, 120) if all(r[1] <= c[0] or r[0] >= c[1] for c in cand)]
cand.sort()
def inside_word(a_ms, b_ms):
    # a silence is a pause between words when the next word starts right where it ends;
    # otherwise it is a closure inside a word (the t in "wristbands"), which must never be cut.
    a, b = a_ms / 1000, b_ms / 1000
    if a == 0 or b_ms >= m - 30: return False
    return not any(b - 0.06 <= wd["s"] <= b + 0.20 for wd in A)
cuts = []  # (start_ms, end_ms) removed, in raw ms
for a_ms, b_ms in cand:
    if inside_word(a_ms, b_ms): continue
    lead = a_ms == 0
    ra = a_ms + (0 if lead else PAD * 1000); rb = b_ms - PAD * 1000
    tail = b_ms >= m - 30
    if tail: rb = m  # trailing silence: keep PAD after last word then end
    if rb - ra >= 5: cuts.append((int(ra), int(rb)))
# build kept segments in samples
keep = []; cur = 0
for ra, rb in cuts:
    keep.append((cur, ra * hop)); cur = rb * hop
keep.append((cur, len(x)))
keep = [(s, e) for s, e in keep if e - s > 2 * int(FADE * sr)]
fl = int(FADE * sr); out = []
for k, (s, e) in enumerate(keep):
    seg = x[s:e].copy()
    if k > 0: seg[:fl] *= np.linspace(0, 1, fl)
    if k < len(keep) - 1: seg[-fl:] *= np.linspace(1, 0, fl)
    out.append(seg)
y = np.concatenate(out)
def write(path, data):
    d = np.clip(data, -1, 1); i24 = (d * 8388607).astype(np.int32)
    bb = np.stack([(i24 & 255), (i24 >> 8) & 255, (i24 >> 16) & 255], axis=1).astype(np.uint8).tobytes()
    with wave.open(path, "wb") as o:
        o.setnchannels(1); o.setsampwidth(3); o.setframerate(sr); o.writeframes(bb)
write(f"{outdir}/VO_cut.wav", y)
removed = sum((rb - ra) for ra, rb in cuts) / 1000
cmap = {"cuts_raw_ms": cuts, "removed_s": removed, "raw_s": len(x) / sr, "cut_s": len(y) / sr, "tempo": tempo}
json.dump(cmap, open(f"{outdir}/cutmap.json", "w"), indent=1)
print(f"cuts={len(cuts)} removed={removed:.2f}s raw={len(x)/sr:.2f}s cut={len(y)/sr:.2f}s -> at {tempo:.2f}x = {len(y)/sr/tempo:.2f}s")
af = f"rubberband=tempo={tempo}:pitch=1:transients=crisp:phase=independent:window=short:formant=preserved:pitchq=quality"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{outdir}/VO_cut.wav", "-af", af, "-ar", "48000", "-c:a", "pcm_s24le",
                f"{outdir}/VO_processed.wav"], check=True)
