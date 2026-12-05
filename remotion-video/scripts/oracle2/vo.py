"""BuffettOracle2's sound: the voiceover alone, no effects (as asked), with BuffettV2's chain: a gentle compressor, the
gain measured to reach -16 LUFS, a limiter holding peaks under -2 dBFS, measured again and corrected once, faded over
the last 10 frames. Writes public/buffett_oracle2/audio/vo.wav (48 kHz stereo, 24 bit, 256 frames at 30 fps).
usage (from remotion-video/): python3 -I scripts/oracle2/vo.py
"""
import os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VO = os.path.join(ROOT, "public/buffett/audio/vo_full.mp3")
OUT = os.path.join(ROOT, "public/buffett_oracle2/audio/vo.wav")
FRAMES, FPS = 256, 30
DUR = FRAMES / FPS

pre = f"atrim=0:{DUR:.4f},asetpts=PTS-STARTPTS,acompressor=threshold=0.0631:ratio=3:attack=4:release=90:knee=4"
fade = f"afade=t=out:st={(FRAMES - 10) / FPS:.4f}:d={10 / FPS:.4f}"


def lufs(chain):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", VO, "-af", f"{chain},ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    tail = err[err.rindex("Integrated loudness:") :]
    return float(tail[tail.index("I:") :].split()[1]), float(tail[tail.index("Peak:") :].split()[1])


chain = lambda g: f"{pre},volume={g:.2f}dB,alimiter=limit=0.794:attack=1.5:release=60:level=false,{fade}"
gain = -16 - lufs(f"{pre},{fade}")[0]
gain += -16 - lufs(chain(gain))[0]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VO, "-af", f"{chain(gain)},apad=whole_dur={DUR:.4f}", "-t", f"{DUR:.4f}", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s24le", OUT], check=True)
i, tp = lufs(f"{pre},volume={gain:.2f}dB,alimiter=limit=0.794:attack=1.5:release=60:level=false,{fade}")
print(f"wrote {OUT}: {DUR:.3f} s, {i} LUFS integrated, true peak {tp} dBFS")
