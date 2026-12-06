"""BuffettOracle3's finish, applied to each rendered frame (float BGR 0-255 in, float out).
  0-32    the title card (reel DgfQe49vPsF's 551-577): its words drawn here from Title.tsx's two passes (the card
          without them, and their coverage) with the fills and the glow measured on the reel (src/BuffettOracle3/
          title.json): each word's fill over the card, then its glow, a wide white halo knocked out of its own letters;
          then a little softness, a soft dark edge and fine grain
  33-54   "greatest": the same reel's opening as the first version cut it, black and white: softness, a darker edge
          and grain; the word drawn from layer "mask" (Greatest.tsx): its plain letters flat white, its white-hot ones
          as the reel draws its "2020", a soft burning core with the picture faintly showing through, a wide mottled
          halo, both screened on; the white flash (its 8-9, our 42-44): its negative shot (prep_footage.py's g_stage)
          blown out to the reel's light greys, 1 - (1 - x) ** 2, and the word's glow grown over the whole frame, the
          word still white beneath it as the reel's "2020" is: about 0.7 white at the letters, half ~120 px out, a
          tenth at the frame's edges, a little bigger each frame, mottled
  55-99   "investor of all time" typed (Greatest.tsx draws the type, flat, like the reel's): the same softness, edge
          and grain, and the reel's faint lift as the picture goes soft before the cut to 2.1x (its 26-28, our 64-67)
  111-164 the collage: BuffettOracle2's curved screen (scripts/buffett/post_collage.py, applied to each sub-frame by
          render_oracle3.py), its words drawn as above from layer "mask", bent with the screen (render_oracle3.py) and
          inverted with it on its inverts, then its grain
  165-194 "a man worth around" (reel DgieV0Zvmvn's opening): its vignette and inverts are in the component
          (Meeting.tsx), under and over the words; here a white halation round the highlights (white hair, shirt, the
          words), a little softness, the fine horizontal scanlines (a 3 px period on the reel's 720 px picture: 8 px
          here, about 2-3 % deep) and grain. The reel has no real RGB split: its colour fringes are its encoder's
          chroma, measured on the words' edges (channels aligned to 0.06 px).
  195-255 the countdown (the user's countdown reference, src/BuffettOracle3/countdown.json): a white click on each of
          the picture's cuts, under the number; the number drawn from Meeting.tsx's layer "mask" (red, unclipped):
          smeared across the roll's travel, cut to the reference's window, its white glow added round it (fitted to
          the reference's), then its warm white core; the white flash (195-196) over it all; a soft dark edge and grain
The frames here are the third version's: from "The" on (111-255) the film shows them PAUSE frames earlier, the
voiceover's pause after "all time" cut (source(), used by render_oracle3.py).
"""
import json, math, os
import numpy as np, cv2

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TITLE = json.load(open(os.path.join(ROOT, "src/BuffettOracle3/title.json")))
CD = json.load(open(os.path.join(ROOT, "src/BuffettOracle3/countdown.json")))

FPS = 30
PAUSE = 11  # frames of the voiceover's pause after "all time" cut (src/BuffettOracle3/timing.ts)
FRAMES = 256 - PAUSE  # the film's
W, H = 1920, 1080
G_START, B_START, M_START = 33, 111, 165
B_CUT = B_START - PAUSE  # the film's frame the collage starts on
TYPE_START = 55  # "investor of all time" typed (timing.ts): drawn in the picture, no mask
SCREEN_INVERT = {120, 126}  # the collage screen's whole-frame inverts (scripts/buffett/post_collage.py's INVERT)
FLASH = {42: 1.0, 43: 1.06, 44: 1.12}  # "greatest"'s white flash (the reel's 8-9): its glow's growth each frame
FLASH_LIFT = 2.0  # the negative under it blown out, 1 - (1 - x) ** 2,
FLASH_CAP = 0.86  # its whites held to 0.86 so the glow and the word read over it: with the glow, a mean of ~0.77
FLASH_GLOW = ((20, 0.001), (60, 0.854), (160, 1.162), (420, 11.304))  # (sigma, gain): 1 - exp(-sum gain * blur(word, sigma))
FLASH_MOTTLE = 0.25  # the glow mottled: the sum scaled by exp(0.25 * a slow noise)
CUT_LIFT = {64: 0.4, 65: 1.0, 66: 0.5, 67: 0.2}  # the reel's faint lift round the cut to 2.1x (its 26-28): black up ~6 levels at 1
CD_START = CD["start"]  # the countdown: its number drawn here from Meeting.tsx's layer "mask"
CD_CORE = np.array(CD["core"][::-1], np.float32) / 255  # BGR

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
R2 = ((xx / W * 2 - 1) ** 2 + (yy / H * 2 - 1) ** 2) / 2
SCAN = (1 + 0.028 * np.cos(2 * np.pi * np.arange(H, dtype=np.float32) / 8))[:, None, None]


def source(f):
    """the third version's frame that the film's frame f shows: f up to "all time", PAUSE frames on from "The" """
    return f if f < B_CUT else f + PAUSE


def vignette(x, amount, power=1.5):
    return x * (1 - amount * np.clip(R2, 0, 1) ** power)[..., None]


def soft(x, sigma):
    return cv2.GaussianBlur(x, (0, 0), sigma) if sigma > 0 else x


def grain(x, f, sigma):
    """f: the seed, the output frame (a new grain every frame, at 30 or 60 fps)"""
    rng = np.random.default_rng(3000 + f)
    g = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 0.65) * (sigma * 1.9)
    L = x.mean(2, keepdims=True)  # a little more in the mid-tones than in deep black or clipped white, like film
    return x + g[..., None] * (0.45 + 2.2 * L * (1 - L))


def glow(x, threshold, sigma, amount, tint=None):
    """light from what is brighter than threshold, spread by sigma and added back (screen)"""
    hi = np.clip(x - threshold, 0, None) / (1 - threshold)
    b = cv2.GaussianBlur(hi, (0, 0), sigma) * amount
    if tint is not None:
        b = b * tint
    return 1 - (1 - x) * (1 - np.clip(b, 0, 1))


def reel_frame(f):
    """the reel frame the title shows at our frame f (Title.tsx's reelFrame: JavaScript's Math.round)"""
    return int(math.floor(TITLE["reel"]["first"] + TITLE["reel"]["perFrame"] * f + 0.5))


def _at(v, k):
    return v[min(max(k, 0), len(v) - 1)]


def title_glow(m):
    """the reel's glow round one word: sum of amp * Gaussian blur(coverage, sigma), sigma x1.5 for 1080p; the wide
    ones on a smaller copy (they are smooth), nothing reflected in from beyond the frame's edges"""
    out = np.zeros_like(m)
    for sig, amp in zip(TITLE["glow720"]["sigma"], TITLE["glow720"]["amp"]):
        s = sig * 1.5
        k = 1 if s < 12 else 2 if s < 40 else 8
        src = m if k == 1 else cv2.resize(m, (W // k, H // k), interpolation=cv2.INTER_AREA)
        b = cv2.GaussianBlur(src, (0, 0), s / k, borderType=cv2.BORDER_CONSTANT)
        out += amp * (b if k == 1 else cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC))
    return out


TITLE_CHANNELS = (("warren", 2), ("subtitle", 0), ("buffett", 1))  # the mask pass's colours, BGR: Warren red, ...


def title(x, mask, f):
    """x: the card without the words (float BGR 0-1); mask: the words' coverage from Title.tsx's layer "mask" """
    n = reel_frame(f)
    glows = np.zeros((H, W), np.float32)
    for name, ch in TITLE_CHANNELS:
        w = TITLE["words"][name]
        k = n - w["start"]
        if k < 0:
            continue
        m = mask[..., ch]
        a = _at(w["fill"], k)
        g = w["gain"] * (_at(w["glow"], k) if w["glow"] else a)
        x = x * (1 - a * m[..., None]) + w["core"] * a * m[..., None]
        glows += g * title_glow(m) * (1 - m)
    return x + glows[..., None]


def _blur(m, s):
    """a Gaussian blur, the wide ones on a smaller copy"""
    k = 1 if s < 12 else 2 if s < 40 else 8
    src = m if k == 1 else cv2.resize(m, (W // k, H // k), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(src, (0, 0), s / k, borderType=cv2.BORDER_CONSTANT)
    return b if k == 1 else cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC)


def hot(x, m, f):
    """white-hot letters (coverage m, 0-1) screened onto x, as the reel's "2020" burns (its 4-7, 10-12): the letter a
    soft near-white core (fatter than the type, its edge ~12 px soft) with the picture faintly through it, and a wide
    bright halo, mottled like the reel's (a slow noise that changes every frame)"""
    rng = np.random.default_rng(700 + f)
    mot = cv2.resize(rng.standard_normal((H // 24, W // 24)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    mot = cv2.GaussianBlur(mot, (0, 0), 6)
    mot = 1 + 0.5 * mot / (mot.std() + 1e-6) * 0.22
    core = np.clip(1.35 * _blur(m, 5.0), 0, 1) * (0.92 + 0.08 * mot)
    halo = (0.95 * _blur(m, 11) + 0.8 * _blur(m, 28) + 0.6 * _blur(m, 70) + 0.34 * _blur(m, 160)) * mot
    a = np.clip(0.96 * core + halo, 0, 1)
    return 1 - (1 - x) * (1 - a[..., None])


def _noise(seed, cell):
    """a smooth noise, unit spread, its blobs about `cell` px across"""
    rng = np.random.default_rng(seed)
    n = rng.standard_normal((H // cell + 2, W // cell + 2)).astype(np.float32)
    n = cv2.resize(n, (W + 2 * cell, H + 2 * cell), interpolation=cv2.INTER_CUBIC)[cell : cell + H, cell : cell + W]
    return n / (n.std() + 1e-6)


def flash(x, m, f):
    """the reel's flash on its word (its 8-9), over the blown-out negative x: the letters' glow (coverage m, 0-1)
    grown over the whole frame, the word still there beneath it as the reel's "2020" is: about 0.7 white at the
    letters, 0.6 at 60 px, half at ~120, a quarter at ~330 and a tenth at the frame's edges (~700), a little bigger each
    frame, mottled (a slow noise, new each frame); then the letters' white core on top"""
    E = sum(g * _blur(m, s * FLASH[f]) for s, g in FLASH_GLOW)
    n = 0.7 * _noise(900 + f, 48) + 0.3 * _noise(950 + f, 16)
    a = 1 - np.exp(-E * np.exp(FLASH_MOTTLE * n))
    x = 1 - (1 - x) * (1 - a[..., None])
    core = np.clip(1.35 * _blur(m, 5.0), 0, 1)
    return 1 - (1 - x) * (1 - core[..., None])


def cd_step(f):
    """the countdown's roll at frame f: [from, position, stretch, travel px]"""
    st = CD["steps"][0]
    for s in CD["steps"]:
        if f >= s[0]:
            st = s
    return st


def cd_glow(m):
    """the reference's glow round its number: a sum of Gaussian blurs of the coverage (0-1 out)"""
    out = np.zeros_like(m)
    for s, a in zip(CD["glow"]["sigma"], CD["glow"]["amp"]):
        out += (a / 255) * _blur(m, s)
    return out


def cd_click(t):
    """how far the countdown's picture is flashed towards white at t (in frames): its latest cut's click, falling off"""
    k = 0.0
    for c in CD["clicks"]["at"]:
        if t >= c:
            k = CD["clicks"]["amp"] * math.exp(-(t - c) / CD["clicks"]["tau"])
    return k


def words(x, m, f):
    """the glowing words (GlowType.tsx) from their coverage m (0-1, BGR): the plain letters (green) flat white, as soft
    as the picture; the white-hot ones (red) burning"""
    plain = soft(m[..., 1], 0.7)
    x = x * (1 - plain[..., None]) + 0.95 * plain[..., None]
    if m[..., 2].max() > 0:
        x = hot(x, m[..., 2], f)
    return x


def countdown(x, m, f, glow_k=1.0):
    """the countdown's number (m's red: its strip, unclipped, each line already stretched by Meeting.tsx) on the
    picture x: smeared across the roll's travel with a sharper copy inside, cut to the window, then glowing (glow_k of
    its glow) and filled"""
    num = m[..., 2].copy()
    travel = cd_step(f)[3]
    if travel > 1:
        # the reference's roll: a continuous smear across the step's travel (the stems run on as bright bars), with a
        # sharper copy of where the strip is inside it (its bowls read as tall ovals, its figures half legible)
        smear = cv2.blur(num, (1, int(round(travel))), borderType=cv2.BORDER_CONSTANT)
        k = int(round(0.25 * travel))
        key = cv2.blur(num, (1, k), borderType=cv2.BORDER_CONSTANT) if k > 1 else num
        num = CD["smearMix"] * smear + (1 - CD["smearMix"]) * key
    top, bottom = CD["window"]
    num[:top] = 0
    num[bottom:] = 0
    x = x + glow_k * cd_glow(num)[..., None]
    return x * (1 - num[..., None]) + CD_CORE * num[..., None]


def post(img, f, mask=None, seed=None, t=None):
    """img: the averaged frame, float BGR 0-255; f: its frame (the third version's, 30 fps: see source()); mask: the
    coverage of the title's words, the glowing words or the countdown's number (float BGR 0-255; the collage's already
    bent with its screen); seed: the grain's, the output frame (default f; at 60 fps 2 f or 2 f + 1); t: its time in
    frames (default f)"""
    seed = f if seed is None else seed
    t = f if t is None else t
    x = np.clip(img / 255.0, 0, 1).astype(np.float32)
    m = None if mask is None else np.clip(mask / 255.0, 0, 1).astype(np.float32)
    if f < G_START:
        if m is not None:
            x = title(x, m, f)
        x = soft(x, 0.5)
        x = vignette(x, 0.25)
        x = grain(x, seed, 0.012)
    elif f < B_START:
        # the reel's opening as the first version finished it: soft (its 720p picture), "greatest" from the mask (in
        # the flash: the negative blown out, the word's glow over the whole frame), the faint lift at the typing's cut, a darker
        # edge and grain
        x = soft(x, 0.55)
        if f in FLASH:
            x = FLASH_CAP * (1 - (1 - x) ** FLASH_LIFT)
            if m is not None:
                x = flash(x, m[..., 2], f)
        elif m is not None:
            x = words(x, m, f)
        if f in CUT_LIFT:
            k = CUT_LIFT[f]
            x = x + 0.025 * k * (1 - x)
            x = glow(x, 0.7, 24, 0.12 * k)
        x = vignette(x, 0.3)
        x = grain(x, seed, 0.015)
    elif f < M_START:
        # the collage's screen (post_collage.py) is already on; its inverts take the words with them
        if m is not None:
            x = 1 - words(1 - x, m, f) if f in SCREEN_INVERT else words(x, m, f)
        x = grain(x, seed, 0.009)
    elif f < CD_START:
        x = glow(x, 0.62, 16, 0.55)  # white, like the words' own halo
        x = soft(x, 0.75)
        x = x * SCAN
        x = grain(x, seed, 0.016)
    else:
        x = soft(x, 0.6)
        k = cd_click(t)
        if k > 0.003:
            x = x * (1 - k) + CD["clicks"]["white"] * k  # the edit's white click, under the number
        if m is not None:
            x = countdown(x, m, f, 1 - k)
        x = vignette(x, 0.3)
        if f in CD["flash"]:
            grey, through = CD["flashMix"]
            x = grey + through * x  # the reference's flash: near white and flat, the picture faintly through
        x = grain(x, seed, 0.016)
    return np.clip(x, 0, 1) * 255.0
