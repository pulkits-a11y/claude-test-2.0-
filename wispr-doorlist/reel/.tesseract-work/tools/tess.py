"""Small helpers for building Tesseract action batches."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(HERE)
FPS = 25

CURVES = {  # plan section 10
    "snapOut": (0.16, 1.0, 0.3, 1.0),
    "glide": (0.22, 1.0, 0.36, 1.0),
    "swing": (0.87, 0.0, 0.13, 1.0),
    "settle": (0.34, 1.32, 0.64, 1.0),
    "breath": (0.45, 0.0, 0.55, 1.0),
    "accel": (0.7, 0.0, 0.84, 0.0),
    "linear": (0.0, 0.0, 1.0, 1.0),   # baked curves (motion-curves recipes sampled per frame)
    "snap": (0.05, 0.9, 0.1, 1.0),    # hard ease-out for punches
    "expo": (0.95, 0.0, 0.05, 1.0),   # long hold, fast middle
    # v5: the user's easing rules (Frame.io notes #11 and #15)
    "enter": (0.22, 1.0, 0.36, 1.0),  # exponential ease-out: elements entering the screen
    "exit": (0.32, 0.0, 0.67, 0.0),   # fast ease-in: elements exiting
    "state": (0.4, 0.0, 0.2, 1.0),    # smooth: on-screen state changes
    "spring": (0.34, 1.56, 0.64, 1.0),  # slight overshoot: interactive pops
}


def ms(frame):
    """Frame index -> integer milliseconds at 25 fps."""
    return int(round(frame * 1000 / FPS))


def easing(name):
    if name == "hold":
        return {"type": "hold"}
    x1, y1, x2, y2 = CURVES[name]
    return {"type": "cubicBezier", "x1": x1, "y1": y1, "x2": x2, "y2": y2}


def xf(pos=(0, 0), anchor=(0, 0), scale=(100, 100), rot=0.0, opacity=100.0):
    return {"anchorPoint": [float(anchor[0]), float(anchor[1])],
            "position": [float(pos[0]), float(pos[1])],
            "scale": [float(scale[0]), float(scale[1])],
            "rotation": float(rot), "opacity": float(opacity)}


def rng(start_frame, end_frame):
    """Half-open frame window -> {start, duration} in ms."""
    a, b = ms(start_frame), ms(end_frame)
    return {"start": a, "duration": b - a}


def shader_src(name):
    d = os.path.join(WORK, "shaders")
    return open(os.path.join(d, "common_head.wgsl")).read() + "\n" + open(os.path.join(d, name)).read()


def dump(actions, path):
    with open(path, "w") as f:
        json.dump(actions, f, indent=1)
