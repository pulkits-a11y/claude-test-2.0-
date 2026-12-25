#!/usr/bin/env python3
"""Puts the film together: v5 with everything up to "And that's how it went" replaced.     usage: python3 -I scripts/assemble.py [out.mp4] [part ...]
Parts: opening (new, "This is the most hated man ... when he lost all of it"), album (new, "Back in 2002 ... And that's how it went"), rest (v5 from "Every time somebody said no" on). It also
writes the opening alone (-start) and the film with v5's Grammy speech (speech, v5 0-13.2 s) in front of it (-with-speech). Every part is encoded once into renders/parts and kept; name parts
to encode them again. 1920x1080, 60 fps: the opening is drawn 60 times a second, the second part's and v5's 30 pictures a second are shown twice. The sound is v5's own, cut at the sample, with
the two parts of scripts/mix.py laid in."""
import os, subprocess, sys, time
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE); V5, FR, PARTS = "renders/v5.mp4", "renders/frames", "renders/parts"; os.makedirs(PARTS, exist_ok=True); A = sys.argv[1:]; OUT = A.pop(0) if A and A[0].endswith(".mp4") else "renders/kanye-west-film-v8.mp4"
SR, KA, FB = 48000, 891, 385
# name, frames of v5 (30 a second), or pictures and their rate, frames at 60
CUT = [("speech", ("v5", 0, 396), 792), ("opening", ("png", 0, KA, 60), 891), ("album", ("png", KA, FB, 30), 770), ("rest", ("v5", 1189, 2833), 3288)]
X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-maxrate", "40M", "-bufsize", "60M", "-g", "120", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-video_track_timescale", "15360", "-an"]


def job(name, src, n):
    out = f"{PARTS}/{name}.part.mp4"      # gets its real name when it is finished
    if src[0] == "v5": a, b = src[1:]; cmd = ["-ss", f"{max(0, a / 30 - 1 / 120):.5f}", "-i", V5, "-vf", "setpts=N/30/TB,fps=60", "-frames:v", str(n)]
    else: i, m, r = src[1:]; cmd = ["-framerate", str(r), "-start_number", str(i), "-i", f"{FR}/%03d.png", "-vf", "fps=60:round=near,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-frames:v", str(n)]
    return ["ffmpeg", "-v", "error", "-y", *cmd, *X264, "-threads", "3", out]


todo = [c for c in CUT if c[0] in A or not os.path.exists(f"{PARTS}/{c[0]}.mp4")]; todo.sort(key=lambda c: -c[2]); run = []
while todo or run:
    while todo and len(run) < 2: c = todo.pop(0); run.append((c[0], subprocess.Popen(job(*c))))
    time.sleep(.2)
    for c in [c for c in run if c[1].poll() is not None]: run.remove(c); assert c[1].returncode == 0, c[0]; os.replace(f"{PARTS}/{c[0]}.part.mp4", f"{PARTS}/{c[0]}.mp4"); print("encoded", c[0], flush=True)
count = lambda p: int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
for name, _, n in CUT: assert count(f"{PARTS}/{name}.mp4") == n, (name, count(f"{PARTS}/{name}.mp4"), n)


def pcm(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
v, one, two = pcm(V5), pcm(PARTS + "/opening.wav"), pcm(PARTS + "/album.wav"); S = lambda t: round(t * SR); ramp = lambda n: np.linspace(0, 1, n)[:, None]; total = sum(c[2] for c in CUT); W = np.zeros((S(total / 60), 2)); at = 0; 
def lay(x, t, fade_in=.004, fade_out=.004):
    x = x.copy(); a, b = S(fade_in), S(fade_out); x[:a] *= ramp(a); x[-b:] *= 1 - ramp(b); i = S(t); x = x[:len(W) - i]; W[i:i + len(x)] += x
lay(v[:S(13.2)], 0., .001, .012); lay(one, 13.2 - 1); t = 13.2 + KA / 60      # the two new parts bring a second before and after them, which lies over their neighbours
lay(two, t - 1); t += FB / 30
lay(v[S(1189 / 30 - .195):], t - .195, .010, .001)      # the join lies in the breath after "went": v5's own whoosh into "Every time" starts there and is kept whole


def write(out, parts, x):
    """the encoded parts one after the other, untouched, with their sound"""
    open(PARTS + "/list.txt", "w").writelines(f"file '{n}.mp4'\n" for n in parts); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", "renders/film.wav"], input=x.astype(np.float32).tobytes(), check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", PARTS + "/list.txt", "-i", "renders/film.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", str(SR), "-movflags", "+faststart", out], check=True)
    print(out, subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration:format=duration,size", "-of", "compact=nk=0", out], capture_output=True, text=True).stdout.replace("\n", " "))
i = S(13.2); Z = np.vstack([W[i:i + 240] * ramp(240), W[i + 240:]]); write(OUT, [c[0] for c in CUT[1:]], Z)      # the film: it opens on "This is the most hated man"
n = S(KA / 60); write(OUT.replace(".mp4", "-start.mp4"), ["opening"], np.vstack([Z[:n - 720], Z[n - 720:n] * (1 - ramp(720))])); write(OUT.replace(".mp4", "-with-speech.mp4"), [c[0] for c in CUT], W); print("wanted", total - 792, "frames,", KA, "and", total)
