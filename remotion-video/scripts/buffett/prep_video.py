"""Moving footage for BuffettOracle as 30 fps JPEG sequences in public/buffett/seq/<name>/f000.jpg...
(24/25 fps sources are frame-rate converted with motion-compensated blending so every frame moves).
usage: python3 -I prep_video.py <clips_dir> <public_buffett_dir> [names...]
"""
import sys, os, subprocess, shutil

src, out = sys.argv[1:3]
only = set(sys.argv[3:])

# name: (clip, start s, duration s, filter chain before scaling, output width)
HBO = "delogo=x=1108:y=622:w=154:h=74"
YR = "delogo=x=96:y=122:w=146:h=68"  # the 2016 label on words_archives
CBS = "delogo=x=985:y=598:w=92:h=96"  # the CBS Sunday Morning sun
LIFE = "crop=1916:900:0:0"  # drops the "From Becoming Warren Buffett / HBO/Life Stories" caption
CLIPS = {
    # "the greatest investor of all time": three interviews cut under the caption
    "hbo_cu": ("hbo_becoming", 22.05, 1.35, HBO, 1920),
    "bloom_cu": ("words_archives", 77.0, 1.3, f"{YR},delogo=x=56:y=956:w=300:h=84", 1920),
    # collage backdrop: the colourful close-up from the same 2016 sit-down
    "bg_face": ("words_archives", 161.0, 2.2, YR, 1920),
    # the Berkshire meeting stage (Buffett and Munger) for "a man worth around $150 billion"
    "agm": ("funniest", 393.4, 3.4, "crop=1046:588:117:0", 1920),
    # collage tiles: short moving clips
    "t_drive": ("hbo_becoming", 0.05, 2.2, "crop=1080:608:0:0", 640),
    "t_desk": ("hbo_becoming", 8.75, 2.2, "crop=1080:608:0:0", 640),
    "t_door": ("hbo_becoming", 15.6, 1.35, "crop=1080:608:0:0", 640),
    "t_ticker": ("hbo_becoming", 38.85, 2.15, "crop=1080:608:0:0", 640),
    "t_young": ("hbo_becoming", 13.75, 1.75, "crop=1080:608:0:0", 640),
    "t_medal": ("advisoranalyst", 64.0, 2.2, "crop=676:380:0:0", 640),
    "t_crowd": ("advisoranalyst", 94.2, 2.2, "crop=730:410:120:0", 640),
    "t_ukulele": ("advisoranalyst", 45.6, 2.2, "", 640),
    "t_coke": ("mauryakurunji", 63.6, 2.2, "", 640),
    "t_news": ("mauryakurunji", 24.3, 2.2, "", 640),
    "t_oracle": ("mauryakurunji", 9.6, 2.2, "", 640),
    "t_munger": ("funniest", 19.6, 2.2, "crop=1280:520:0:0", 640),
    "t_gates": ("funniest", 138.0, 2.2, "crop=1280:576:0:0", 640),
    "t_cadillac": ("rebeccajarvis", 5.6, 2.2, "crop=1040:585:0:0", 640),
    "t_mcd": ("rebeccajarvis", 39.6, 2.0, "crop=1040:585:0:0", 640),
    "t_dq": ("words_archives", 17.2, 2.2, "crop=1700:956:220:124", 640),
    "t_wife": ("hbo_becoming", 48.45, 2.1, "crop=1080:608:0:0", 640),
    "t_garden": ("advisoranalyst", 56.4, 2.2, "crop=600:338:0:0", 640),
    # collage v2 (the reference's layout): CBS Sunday Morning close-up as the moving backdrop (vivid painted wall,
    # face centred like the reel's speech shot), HD Becoming Warren Buffett shots (HBO/Life Stories caption cropped off)
    "bg_cbs": ("cbs_sunday", 160.4, 2.0, CBS, 1920),
    "c_fans": ("lifestories", 245.4, 2.3, LIFE, 1280),
    "c_lobby": ("lifestories", 256.0, 2.3, LIFE, 960),
    "c_stage": ("cbs_sunday", 405.6, 2.2, CBS, 960),
}


def fps_of(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
    a, b = r.split("/")
    return float(a) / float(b)


for name, (clip, ss, dur, vf, width) in CLIPS.items():
    if only and name not in only:
        continue
    path = f"{src}/{clip}.mp4"
    fr = fps_of(path)
    chain = [c for c in [vf] if c]
    if abs(fr - 30) > 0.2:
        chain.append("minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    chain.append(f"scale={width}:-2:flags=lanczos")
    d = f"{out}/seq/{name}"
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", str(dur), "-i", path, "-vf", ",".join(chain), "-q:v", "3" if width > 1000 else "4", "-start_number", "0", f"{d}/f%03d.jpg"], check=True)
    n = len(os.listdir(d))
    print(f"{name:10s} {n:3d} frames from {clip} @ {fr:.2f} fps")
