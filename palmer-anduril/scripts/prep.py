"""Cut every clip in scripts/edl.py out of its source, plus the voiceover and the textures.

    python3 -I scripts/prep.py <palmer-edit dir> <drive downloads dir> [clip ids...]

<palmer-edit dir>/raw holds the Palmer clips (palmer-edit/scripts/fetch_raw.sh); the Drive
downloads dir holds the files listed in sources.tsv (dl/ entries). Writes assets/clips/<id>.mp4
(muted H.264, the shot's length plus a 0.25 s handle, cropped and scaled to its size),
assets/audio/vo_raw.wav (VO 32.25 s on, 48 kHz stereo, padded to 48.2 s; scripts/mix_audio.py levels it) and assets/tex/*.jpg.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edl  # noqa: E402

ROOT = os.path.dirname(HERE)
PE, DL = sys.argv[1], sys.argv[2]
ONLY = set(sys.argv[3:])
OUT = os.path.join(ROOT, "assets", "clips")
os.makedirs(OUT, exist_ok=True)


def src_path(key):
    kind, name = key.split("/", 1)
    return os.path.join(PE, "raw", name + ".mp4") if kind == "raw" else os.path.join(DL, name + ".mp4")


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate,color_transfer", "-of", "json", path], capture_output=True, text=True)
    s = json.loads(r.stdout)["streams"][0]
    n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), s.get("color_transfer", "")


# HDR sources (the Iron Man clip is AV1 10-bit BT.2020 PQ) are tone-mapped to SDR Rec.709 first,
# so every clip in assets/clips is plain 8-bit Rec.709 like the rest of the film
TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
TAGS = ["-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709"]


def crop_box(W, H, w, h, z, cx, cy):
    a = w / h
    if W / H > a:
        ch, cw = H, H * a
    else:
        cw, ch = W, W / a
    cw, ch = cw / z, ch / z
    x = min(max(cx * W - cw / 2, 0), W - cw)
    y = min(max(cy * H - ch / 2, 0), H - ch)
    ev = lambda v: int(round(v / 2) * 2)  # noqa: E731
    return ev(cw), ev(ch), ev(x), ev(y)


for s in edl.SHOTS:
    if ONLY and s["id"] not in ONLY:
        continue
    path = src_path(s["src"])
    W, H, fps, trc = probe(path)
    w, h = s["size"]
    cw, ch, x, y = crop_box(W, H, w, h, s.get("z", 1.0), s.get("cx", 0.5), s.get("cy", 0.5))
    rate = s.get("rate", 1.0)
    dur = (s["f1"] - s["f0"]) / edl.FPS + 0.25
    vf = f"crop={cw}:{ch}:{x}:{y},scale={w}:{h}:flags=lanczos,setsar=1"
    if s["src"] == "raw/circuit_war_king":  # Bloomberg's corner mark, painted out from its surroundings
        vf = "delogo=x=1768:y=64:w=70:h=80," + vf
    for bx, by, bw, bh in s.get("delogo", ()):  # other burned-in text, painted out the same way
        vf = f"delogo=x={bx}:y={by}:w={bw}:h={bh}," + vf
    if trc in ("smpte2084", "arib-std-b67"):
        vf = TONEMAP + vf
    if s.get("gray"):
        vf += ",hue=s=0,eq=contrast=1.12"
    if rate != 1.0:
        vf += f",setpts=PTS/{rate}"
    out = os.path.join(OUT, s["id"] + ".mp4")
    if s.get("freeze"):
        # one frame of the video, held: grab it, then loop it for the shot's length
        still = out[:-4] + "_still.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s['ss']:.3f}", "-i", path, "-frames:v", "1",
                        "-vf", vf, still], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "30", "-t", f"{dur:.3f}",
                        "-i", still, "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
                        "-g", "6", "-movflags", "+faststart"] + TAGS + [out], check=True)
        os.remove(still)
        print(f"{s['id']:5s} {s['src']:34s} {s['ss']:8.2f}s  frozen -> {w}x{h}")
        continue
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{s['ss']:.3f}", "-t", f"{dur * rate:.3f}", "-i", path,
           "-vf", vf, "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
           "-g", "6", "-movflags", "+faststart"] + TAGS
    if rate != 1.0:
        cmd += ["-r", f"{fps:.3f}"]
    subprocess.run(cmd + [out], check=True)
    print(f"{s['id']:5s} {s['src']:34s} {s['ss']:8.2f}s  {W}x{H}@{fps:.2f} crop {cw}x{ch}+{x}+{y} -> {w}x{h}")

if not ONLY:
    # voiceover: 32.25 s on, padded with silence to the film's length
    os.makedirs(os.path.join(ROOT, "assets", "audio"), exist_ok=True)
    dur = edl.DUR_F / edl.FPS
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{edl.VO_START}", "-i",
                    os.path.join(PE, "raw", "palmer_luckey_vo.mp3"), "-af", f"apad=whole_dur={dur}",
                    "-t", f"{dur}", "-ar", "48000", "-ac", "2", os.path.join(ROOT, "assets", "audio", "vo_raw.wav")],
                   check=True)
    # textures from the Drive "texture element" folder, scaled for the 1920x1080 frame
    tex = os.path.join(ROOT, "assets", "tex")
    os.makedirs(tex, exist_ok=True)
    for name, out in (("paper_304.jpg", "paper.jpg"), ("halftone_grunge.jpg", "grunge.jpg"),
                      ("grunge_340.jpg", "grunge2.jpg")):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(DL, name), "-vf",
                        "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080",
                        "-q:v", "4", os.path.join(tex, out)], check=True)
    print("vo.wav and textures written")
