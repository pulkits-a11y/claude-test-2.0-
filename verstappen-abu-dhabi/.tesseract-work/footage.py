"""Footage shots: cut selects from the originals, import them, place them cover-fit.

Each shot is cut to its own select (in-point minus a 0.5 s handle), so the
.tsrct carries only the seconds it uses, not 3 GB of full highlights videos.
"""
import json, os, subprocess

from lib import Batch, rng, ms, xf, W, H

ROOT = "/home/user/claude-test-2.0-/verstappen-abu-dhabi"
TSRCT = os.path.expanduser("~/.local/share/Tesseract/bin/tsrct")
HANDLE = 0.5
CRF = 18


def probe(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0",
                                   "-show_entries", "stream=width,height", "-of", "json", path])
    s = json.loads(out)["streams"][0]
    return s["width"], s["height"]


def make_select(shot):
    """Cut [in - handle, in + srcdur + handle] from the original (CRF 18: transparent on these web sources, and keeps the .tsrct under GitHub's 100 MB file limit)."""
    src = os.path.join(ROOT, "broll", shot["src"] + ".mp4")
    srcdur = (shot["f1"] - shot["f0"]) / 30 * shot.get("rate", 1.0)
    start = max(0.0, shot["in"] - HANDLE)
    shot["handle"] = shot["in"] - start
    tag = f"_{shot['in']:.2f}" if shot["id"].startswith(("v3_", "v4_", "v5_")) else ""   # v3: the in-point is in the name, so a changed in-point never reuses a stale select
    out = os.path.join(ROOT, "selects", f"{shot['id'].replace('.', '_')}_{shot['src']}{tag}.mp4")
    if not os.path.exists(out):
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-i", src,
                               "-t", f"{srcdur + shot['handle'] + HANDLE:.3f}", "-c:v", "libx264",
                               "-crf", str(CRF), "-preset", "medium", "-pix_fmt", "yuv420p", "-an", out])
    shot["select"] = out
    shot["w"], shot["h"] = probe(out)
    return out


def import_select(project, shot):
    aid = "v_" + shot["id"].replace(".", "_")
    r = subprocess.run([TSRCT, "project", "import-video", "--project", project, "--file", shot["select"],
                        "--asset-id", aid], capture_output=True, text=True)
    if r.returncode != 0 and "exists" not in (r.stderr + r.stdout):
        raise RuntimeError(r.stderr + r.stdout)
    info = json.loads(r.stdout) if r.returncode == 0 else None
    shot["asset"] = aid
    if info:
        shot["durMs"] = info["durationMs"]
    else:
        out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", shot["select"]], text=True)
        shot["durMs"] = int(float(out) * 1000)
    return aid


def frame_rect(shot):
    """Cover-fit frame rect so the subject's x lands on its target x.

    shot["box"] = [x0, y0, x1, y1] (source px) cover-fits only that part of the source: used to crop
    burned-in captions off vertical Shorts and to fill the frame from a box or PiP inside a broadcast.
    """
    w, h = shot["w"], shot["h"]
    bx0, by0, bx1, by1 = shot.get("box", (0, 0, w, h))
    if shot.get("letterbox"):
        # Horizontal or square clip: the whole width on the canvas, centred, black bars above and below.
        k = W / (bx1 - bx0)
        x0 = -bx0 * k
        y0 = H / 2 - (by0 + by1) / 2 * k
        return {"x": round(x0, 1), "y": round(y0, 1), "width": round(w * k, 1), "height": round(h * k, 1)}, k, x0
    if shot.get("fill"):
        # v8 blur fill: the whole source height at shot["fill"] x, centred on the frame, x on the subject,
        # never short of the frame's sides (the blurred copy behind fills above and below).
        k = shot["fill"]
        sx = shot.get("sx", w / 2)
        x0 = min(0.0, max(W - w * k, shot.get("tx", 540) - sx * k))
        y0 = H / 2 - h * k / 2
        return {"x": round(x0, 1), "y": round(y0, 1), "width": round(w * k, 1), "height": round(h * k, 1)}, k, x0
    k = max(W / (bx1 - bx0), H / (by1 - by0))
    sx = shot.get("sx", (bx0 + bx1) / 2)
    tx = shot.get("tx", 540)
    x0 = min(-bx0 * k, max(W - bx1 * k, tx - sx * k))
    y0 = min(-by0 * k, max(H - by1 * k, H / 2 - (by0 + by1) / 2 * k))
    return {"x": round(x0, 1), "y": round(y0, 1), "width": round(w * k, 1), "height": round(h * k, 1)}, k, x0


def place(b: Batch, shot, parent, broadcast_fx=True):
    """Create the Video layer for a shot. Returns its layer id."""
    rect, k, x0 = frame_rect(shot)
    sy = shot.get("sy", shot["h"] / 2)
    # Pivot for pushes: the subject (eyes / face) in canvas space.
    ax = x0 + shot.get("sx", shot["w"] / 2) * k
    ay = rect["y"] + sy * k
    ax = min(max(ax, 0), W)
    lid = b.nid()
    f0, f1 = shot["f0"], shot["f1"]
    srcdur_ms = round((f1 - f0) / 30 * shot.get("rate", 1.0) * 1000)
    b.add({"type": "createFxVideoLayer", "layerId": lid, "name": f"{shot['id']} {shot['src']} {shot.get('what','')}"[:80],
           "parentLayerId": parent, "insertIndex": 0,
           "activeRange": rng(f0, f1),
           "sourceRange": {"start": round(shot["handle"] * 1000), "duration": srcdur_ms},
           "sourceIntrinsicDuration": shot["durMs"], "volume": 0.0,
           "transform": xf((ax, ay), (ax, shot.get("ty", ay)), shot.get("scale0", 100)),
           "source": {"assetId": shot["asset"], "fit": "cover", "sourceRect": rect}})
    shot["layer"] = lid
    shot["pos"] = (ax, shot.get("ty", ay))
    if shot.get("rate", 1.0) < 1:
        b.add({"type": "setFxVideoFrameBlending", "layerId": lid, "enabled": True, "mode": "opticalFlow"})
    if shot.get("broadcast") and broadcast_fx:
        # Broadcast correction from "The look": saturation 0.85, temperature +4.
        b.effect(lid, {"type": "hueSaturation", "hue": 0, "saturation": -15, "lightness": 0})
        b.effect(lid, {"type": "temperatureTint", "temperature": 4, "tint": 0})
    if shot.get("push"):
        b.scale_keys(lid, shot["push"], f0)
    return lid
