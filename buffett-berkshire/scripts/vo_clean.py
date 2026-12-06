"""The segment's voice without the background music:  python3 -I scripts/vo_clean.py <user video> <vo_full.mp3> assets/vo.wav

The user's video mixes the voiceover (remotion-video/public/buffett/audio/vo_full.mp3, the clean recording) with music.
The segment (35.000-38.783) is found in the clean recording by cross-correlation (log envelopes over the whole file,
then the waveform to the sample), and taken at the gain it has in the user's mix (least squares), so the voice sits
exactly where and as loud as it was, alone. 5 ms fades at the ends.
"""
import subprocess, sys
import numpy as np

VIDEO, VO, OUT = sys.argv[1:4]
SR, T0, DUR = 48000, 35.0, 227 / 60


def pcm(args):
    raw = subprocess.run(["ffmpeg", "-v", "error", *args, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float64) / 32768


mix = pcm(["-ss", f"{T0}", "-i", VIDEO, "-t", f"{DUR:.5f}", "-vn"])
vo = pcm(["-i", VO])


def env(x, win=960):                                   # 50 Hz log envelope
    n = len(x) // win
    return np.log(np.sqrt((x[:n * win].reshape(n, win) ** 2).mean(1)) + 1e-4)


em, ev = env(mix), env(vo)
em = (em - em.mean()) / em.std()
scores = []
for k in range(len(ev) - len(em)):
    s = ev[k:k + len(em)]
    scores.append(((s - s.mean()) / (s.std() + 1e-9) * em).mean())
coarse = int(np.argmax(scores)) * 960
best = max(range(max(0, coarse - 2400), coarse + 2401),
           key=lambda i: np.dot(vo[i:i + len(mix)], mix) / (np.linalg.norm(vo[i:i + len(mix)]) + 1e-12))
seg = vo[best:best + len(mix)]
gain = np.dot(seg, mix) / np.dot(seg, seg)
corr = np.dot(seg, mix) / np.linalg.norm(seg) / np.linalg.norm(mix)
print("voice found at %.5f s of the clean recording, correlation %.3f, gain %.2f dB" % (best / SR, corr, 20 * np.log10(gain)))
out = seg * gain
f = int(0.005 * SR)
out[:f] *= np.linspace(0, 1, f)
out[-f:] *= np.linspace(1, 0, f)
print("peak before limiting %.2f dBFS" % (20 * np.log10(np.abs(out).max())))
# the music's mix held the voice's peaks down; alone it would clip, so a fast limiter at -1 dBFS keeps its level
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                "-af", "alimiter=limit=0.891:attack=1:release=40:level=0,pan=stereo|c0=c0|c1=c0", "-c:a", "pcm_s16le", OUT],
               input=out.astype(np.float32).tobytes(), check=True)
print("wrote", OUT)
