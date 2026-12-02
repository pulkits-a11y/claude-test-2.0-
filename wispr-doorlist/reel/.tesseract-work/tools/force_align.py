"""CTC forced alignment of a known transcript (wav2vec2, letters) -> word start/end seconds."""
import sys, json, re, numpy as np, torch, wave
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
wav_path, script_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
MODEL = "facebook/wav2vec2-large-960h-lv60-self"
# display word -> spoken spelling for the letter model
SPOKEN = {"WISPR": "WHISPER", "WISPR'S": "WHISPERS", "QR": "KYUAR", "AI": "AYEYE"}
with wave.open(wav_path) as w:
    sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
assert sr == 16000
words = re.findall(r"[A-Za-z']+", open(script_path).read())
proc = Wav2Vec2Processor.from_pretrained(MODEL); model = Wav2Vec2ForCTC.from_pretrained(MODEL).eval()
with torch.inference_mode():
    iv = proc(x, sampling_rate=16000, return_tensors="pt").input_values
    em = torch.log_softmax(model(iv).logits[0], dim=-1).numpy()
vocab = proc.tokenizer.get_vocab(); blank = vocab["<pad>"]; sep = vocab["|"]
toks, owner = [], []
for i, wd in enumerate(words):
    sp = SPOKEN.get(wd.upper(), wd.upper())
    for ch in sp:
        toks.append(vocab[ch]); owner.append(i)
    if i < len(words) - 1:
        toks.append(sep); owner.append(-1)
T, N = em.shape[0], len(toks)
tr = np.full((T + 1, N + 1), -np.inf, dtype=np.float64); tr[0, 0] = 0
tr[1:, 0] = np.cumsum(em[:, blank])
for t in range(T):
    stay = tr[t, 1:] + em[t, blank]
    move = tr[t, :-1] + em[t, toks]
    tr[t + 1, 1:] = np.maximum(stay, move)
# backtrack
j = N; path = []
for t in range(T, 0, -1):
    stay = tr[t - 1, j] + em[t - 1, blank]
    move = tr[t - 1, j - 1] + em[t - 1, toks[j - 1]] if j > 0 else -np.inf
    if j > 0 and move > stay:
        path.append((j - 1, t - 1)); j -= 1
    else:
        if j > 0: path.append((j - 1, t - 1))  # still in token j-1 (repeat/blank between)
    if j == 0: break
path.reverse()
ratio = len(x) / sr / T
first, last = {}, {}
for tok_i, t in path:
    o = owner[tok_i]
    if o < 0: continue
    first.setdefault(o, t); last[o] = t
res = []
for i, wd in enumerate(words):
    s = first[i] * ratio; e = (last[i] + 1) * ratio
    res.append({"i": i, "w": wd, "s": round(s, 3), "e": round(e, 3)})
json.dump({"model": MODEL, "frame_s": ratio, "words": res}, open(out_path, "w"), indent=1)
print(len(res), "words aligned; frame", round(ratio * 1000, 2), "ms")
