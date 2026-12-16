"""v5 sound pass (16 Dec): voiceover chain, the Mitski bed edited to the story, SFX, master limiter.

Everything is native: one Audio layer per music section and per cue, volume and filter moves as
mixer automation, EQ/compressor/de-esser/limiter as mixer inserts. Times below are composition
seconds ("video time" = VO time + 0.1 s, the VO starts on frame 3).

The music, "Washing Machine Heart" (Mitski), 106 BPM, bars every 2.264 s from 0.28 s
(tsrct detect-tempo). Sections used, found from a lyric transcript of the song:
  intro drums 2.55-7.1 · instrumental break 38.77-55.8 · "do mi ti" chant 72.7-127.04 (song ends 127.04)
Story arc:
  hook ......... intro under "For seven years ... Lewis Hamilton"
  "Then," ...... music drops out, a riser under "Max Verstappen", the break slams in on "happened."
  the quote .... music dips and goes radio-thin (high cut) under "my car is falling apart"
  "nothing left to race for" ... the bed sinks and closes (high cut to 700 Hz), then cuts dead on "for,"
  "Except, there was." in silence, on a sub drop and a hit (the black card)
  the uncle .... the break comes back muffled, low, with a little reverb
  "So the car ... starts hunting" ... the filter opens and a riser builds; the chant slams in on "hunting"
  "the gap…" ... dead air and a short riser through "and gets past him"
  "Six" ........ impact, the chant's last section from a downbeat, riding to the song's real ending
  "Not bad ..." . the bed dips for the last line, surges after "apart." and stops with the song (cut to black)
"""
import json
import os
import subprocess

from lib import ms

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SFX_RAW = os.path.join(ROOT, "sfx", "raw")
SFX_DIR = os.path.join(ROOT, "sfx")
SONG = os.path.join(ROOT, "music", "Mitski_Washing_Machine_Heart.mp3")
SONG_MS = 128914
VO_DELAY = 0.1          # VO starts at frame 3

# master and bed levels (linear); calibrated with tsrct export-audio --report (see README)
BED = 0.113             # music under speech, about -19 dB: ~12 dB under the voice (measured)
VO_TRIM_DB = 6.0        # voice-only measured -21.4 LUFS before this trim
SFX_TRIM_DB = 0.0
MASTER_IN_DB = 1.8      # gain into the master limiter, set from the measured mix to land at -14 LUFS
RISER_OPEN_DB = -4.0    # v6 opening riser: well up in the mix, as asked

# file: (source file in sfx/raw, transient offset s = where its hit/peak is, keep s)
SFX = {
    "hit_cine":    ("cinematic_hit_1.wav", 0.02, 3.2),
    "hit_snap":    ("hit_impact_fx_09.wav", 0.00, 0.55),
    "hit_1":       ("hit_1.mp3", 0.05, 2.4),
    "impact_02":   ("impact_02.wav", 0.04, 2.6),
    "sub_drop":    ("sub_drop.mp3", 0.03, 2.6),
    "glitch_imp":  ("glitch_impact.wav", 0.00, 0.6),
    "engine_off":  ("impact_engine_off.wav", 0.28, 1.8),
    "riser_gran":  ("riser_granular_01.wav", 1.26, 1.33),
    "riser_fast":  ("riser_faster.wav", 1.04, 1.10),
    "riser_acc":   ("riser_accent_2.wav", 1.78, 1.95),
    "wh_mini02":   ("whoosh_deep_mini_02.wav", 0.77, 0.85),
    "wh_mini09":   ("whoosh_deep_mini_09.wav", 1.15, 1.5),
    "wh_mini13":   ("whoosh_deep_mini_13.wav", 0.12, 0.4),
    "wh_mini14":   ("whoosh_deep_mini_14.wav", 0.19, 0.62),
    "wh_mini01":   ("whoosh_deep_mini_01.wav", 0.22, 0.82),
    "wh_27":       ("whoosh_27.wav", 0.97, 1.8),
    "wh_deeper":   ("whoosh_deeper_fx_06.wav", 1.19, 1.6),
    "cam_flash":   ("camera_flash_1.wav", 0.15, 0.52),
    "glitch_19":   ("glitch_text_19.wav", 0.03, 0.33),
    "glitch_32":   ("glitch_text_32.wav", 0.10, 0.45),
    "glitch_14":   ("glitch_text_14.wav", 0.06, 0.36),
    "glitch_01":   ("glitch_text_01.wav", 0.03, 0.81),
    "click":       ("mouse_click.mp3", 0.07, 0.25),
}


def db(x):
    return 10 ** (x / 20)


RISER_OPEN_PEAK = 3.72   # s into riser_open.wav where it peaks (and stops dead)


def make_riser_open():
    """The opening riser (v6, asked for 16 Dec: 'a very hearable riser at 0:00'). No riser in the Drive
    libraries is longer than 1.3 s, so: the granular riser stretched 2.85x (rubberband, pitch kept) to
    3.7 s, with the fast riser stacked on its last second. Both peak together and stop dead, so the riser
    sucks into the silence when the music cuts on 'Then,'."""
    dst = os.path.join(SFX_DIR, "riser_open.wav")
    if os.path.exists(dst):
        return dst
    gran, fast = os.path.join(SFX_RAW, "riser_granular_01.wav"), os.path.join(SFX_RAW, "riser_faster.wav")
    fast_at = RISER_OPEN_PEAK - 1.04
    fc = (f"[0:a]aresample=48000,atrim=0:1.30,rubberband=tempo=0.3514:transients=smooth:window=long,"
          f"aformat=channel_layouts=stereo,adelay=20|20,volume=1.0[g];"
          f"[1:a]aresample=48000,atrim=0:1.04,aformat=channel_layouts=stereo,volume=0.63,"
          f"adelay={int(fast_at * 1000)}|{int(fast_at * 1000)}[f];"
          f"[g][f]amix=inputs=2:normalize=0,atrim=0:{RISER_OPEN_PEAK + 0.01:.3f},"
          # lift the start (+30 dB at 0 s, easing to 0 dB at the peak) so it is heard from the first frame
          f"volume='pow(10,1.5*pow(1-t/{RISER_OPEN_PEAK},1.2))':eval=frame,"
          f"afade=t=out:st={RISER_OPEN_PEAK - 0.006:.3f}:d=0.016,loudnorm=I=-14:TP=-1:LRA=11:linear=true")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", gran, "-i", fast, "-filter_complex", fc,
                           "-ar", "48000", "-c:a", "pcm_s16le", dst])
    return dst


def prepare_sfx():
    """Trim each cue to what is heard (5 ms fade in, 30 ms fade out) as 48 kHz WAV in sfx/."""
    out = {}
    dst = make_riser_open()
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                       "-of", "csv=p=0", dst], text=True))
    out["riser_open"] = (dst, RISER_OPEN_PEAK, int(d * 1000))
    for key, (fn, off, keep) in SFX.items():
        dst = os.path.join(SFX_DIR, f"{key}.wav")
        if not os.path.exists(dst):
            subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(SFX_RAW, fn), "-t", f"{keep:.3f}",
                                   "-af", f"afade=t=in:d=0.005,afade=t=out:st={max(0, keep - 0.03):.3f}:d=0.03",
                                   "-ar", "48000", "-c:a", "pcm_s16le", dst])
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                           "-of", "csv=p=0", dst], text=True))
        out[key] = (dst, off, int(d * 1000))
    return out


class Sound:
    def __init__(self, b, words, phrases, transitions, flash_plan, cuts):
        self.b = b
        self.w = words
        self.phrases = phrases
        self.transitions = transitions
        self.flash_plan = flash_plan
        self.cuts = cuts
        self.eid = 60000          # mixer effect / EQ band ids
        self.kid = 0
        self.cues = []            # cue sheet rows
        self.events = []          # times of structural cues (caption clicks keep clear of them)

    # ---- helpers -------------------------------------------------------------------------------
    def on(self, word, n=1):
        """Video time of the n-th onset of a spoken word."""
        k = 0
        for x in self.w:
            if x["word"].lower().strip(".,…’'") == word.lower():
                k += 1
                if k == n:
                    return round(x["start"] + VO_DELAY, 3)
        raise KeyError(word)

    def end(self, word, n=1):
        k = 0
        for x in self.w:
            if x["word"].lower().strip(".,…’'") == word.lower():
                k += 1
                if k == n:
                    return round(x["end"] + VO_DELAY, 3)
        raise KeyError(word)

    def nid(self):
        self.eid += 1
        return self.eid

    def autom(self, layer, control, keys, t0):
        """keys: [(time_s, value, ease)] on composition time; stored on the layer's clock."""
        kfs, last = [], None
        for t, v, e in sorted(keys, key=lambda k: k[0]):
            lt = max(0, int(round((t - t0) * 1000)))
            if last is not None and lt <= last:
                lt = last + 1
            last = lt
            self.kid += 1
            ease = {"lin": {"type": "linear"}, "hold": {"type": "hold"},
                    "out": {"type": "cubicBezier", "x1": 0.16, "y1": 1, "x2": 0.3, "y2": 1},
                    "in": {"type": "cubicBezier", "x1": 0.7, "y1": 0, "x2": 0.84, "y2": 0},
                    "inout": {"type": "cubicBezier", "x1": 0.65, "y1": 0, "x2": 0.35, "y2": 1}}[e]
            kfs.append({"id": f"a{self.kid}", "layerTime": lt, "value": {"type": "float", "value": float(v)},
                        "easing": ease})
        self.b.add({"type": "setFxAutomationKeyframes", "layerId": layer, "control": control, "keyframes": kfs})

    def layer(self, name, asset, t0, dur_s, src0_s, src_total_ms, vol, parent):
        lid = self.b.nid()
        self.b.add({"type": "createFxAudioLayer", "layerId": lid, "name": name, "parentLayerId": parent,
                    "activeRange": {"start": int(round(t0 * 1000)), "duration": int(round(dur_s * 1000))},
                    "sourceRange": {"start": int(round(src0_s * 1000)), "duration": int(round(dur_s * 1000))},
                    "sourceIntrinsicDuration": src_total_ms, "volume": vol, "source": {"assetId": asset}})
        return lid

    def fx(self, layer, effect, index=None):
        eid = self.nid()
        a = {"type": "addFxMixerEffect", "layerId": layer, "effect": {"id": eid, "effect": effect}}
        if index is not None:
            a["index"] = index
        self.b.add(a)
        return eid

    # ---- voice -----------------------------------------------------------------------------------
    def voice(self, parent, asset, dur_ms):
        lid = self.b.nid()
        self.b.add({"type": "createFxAudioLayer", "layerId": lid, "name": "VO5 (gaps cut, 115 %, cleaned)",
                    "parentLayerId": parent, "activeRange": {"start": int(VO_DELAY * 1000), "duration": dur_ms},
                    "sourceRange": {"start": 0, "duration": dur_ms}, "sourceIntrinsicDuration": dur_ms,
                    "volume": 1.0, "source": {"assetId": asset}})
        # Clean and present: rumble cut, a little less boxiness, presence and air, even level, soft esses.
        self.fx(lid, {"type": "eq", "outputDb": 0, "bands": [
            {"id": self.nid(), "shape": "lowCut", "frequencyHz": 85, "gainDb": 0, "q": 0.707, "slopeDbPerOct": 24},
            {"id": self.nid(), "shape": "bell", "frequencyHz": 280, "gainDb": -2, "q": 1.0},
            {"id": self.nid(), "shape": "bell", "frequencyHz": 3500, "gainDb": 2.5, "q": 0.9},
            {"id": self.nid(), "shape": "highShelf", "frequencyHz": 10000, "gainDb": 1.5, "q": 0.707}]})
        self.fx(lid, {"type": "compressor", "thresholdDb": -30, "ratio": 3, "attackMs": 6, "releaseMs": 120,
                      "kneeDb": 6, "makeupDb": 9})
        self.fx(lid, {"type": "deEsser", "frequencyHz": 6500, "thresholdDb": -30, "reductionDb": 5})
        if VO_TRIM_DB:
            self.b.add({"type": "updateFxMixerChannel", "layerId": lid, "values": {"trimDb": VO_TRIM_DB}})
        self.cues.append((VO_DELAY, "VO", "VO5_115.wav", "voiceover, EQ + compressor + de-esser", "0 dB"))
        return lid

    # ---- music -----------------------------------------------------------------------------------
    def music_section(self, parent, name, t0, t1, s0, vol_keys, hc_keys=None, reverb=False, note=""):
        lid = self.layer(f"BGM {name}", "bgm", t0, t1 - t0, s0, SONG_MS, BED, parent)
        # every music section: a gentle dip where the voice's consonants live, and a high cut to automate
        band = self.nid()
        hc = (hc_keys or [(t0, 20000, "lin")])[0][1]
        self.fx(lid, {"type": "eq", "outputDb": 0, "bands": [
            {"id": self.nid(), "shape": "bell", "frequencyHz": 2800, "gainDb": -3, "q": 0.8},
            {"id": band, "shape": "highCut", "frequencyHz": hc, "gainDb": 0, "q": 0.707, "slopeDbPerOct": 24}]})
        if reverb:
            self.fx(lid, {"type": "reverb", "decayMs": 2600, "preDelayMs": 20, "size": 0.7, "damping": 0.6,
                          "width": 1, "mix": 0.3, "diffusion": 0.8, "earlyReflections": 0,
                          "modulationRateHz": 1, "modulationDepth": 0, "freeze": False})
        self.autom(lid, {"type": "channel", "propertyType": "volume"},
                   [(t, BED * db(g) if g > -90 else 0.0, e) for t, g, e in vol_keys], t0)
        if hc_keys and len(hc_keys) > 1:
            # Measured on export-audio renders (16 Dec): an EQ band's keys play on the composition's clock,
            # while the layer's volume keys play on the layer's, so the filter keys are timed from 0.
            self.autom(lid, {"type": "item", "itemId": band, "propertyName": "frequencyHz"}, hc_keys, 0.0)
        self.cues.append((t0, "BGM", f"Mitski, song {s0:.2f}-{s0 + t1 - t0:.2f} s", note, f"bed {20 * __import__('math').log10(BED):.0f} dB"))
        return lid

    def music(self, parent):
        on, end = self.on, self.end
        T_then, T_happened = on("then", 1), on("happened")
        T_for = end("for", 3)                       # "race for,"
        T_except, T_that = on("except"), on("that", 3)
        T_so, T_hunting = on("so"), on("hunting")
        T_gap_end, T_six = end("gap"), on("six")
        T_not, T_last = on("not"), end("apart", 3)
        q0, q1 = end("says"), on("there's", 1)       # the quote
        T_looked2 = on("it", 2)                       # "It looked like there was nothing..."
        self.T = dict(then=T_then, happened=T_happened, race_for=T_for, except_=T_except, that=T_that,
                      so=T_so, hunting=T_hunting, gap=T_gap_end, six=T_six, not_=T_not, apart=T_last,
                      quote0=q0, quote1=q1)
        # 1. hook: the intro, full band from its 2.55 s downbeat, cut at "Then,"
        self.music_section(parent, "1 intro (hook)", 0.0, T_then, 2.55,
                           [(0.0, -1.5, "lin"), (T_then - 0.02, -1.5, "lin"), (T_then, -99, "lin")],
                           note="hook; hard cut on 'Then,'")
        # 2. the break slams in on "happened." and runs to "race for,"
        s2 = 38.77 - 0.02
        self.music_section(parent, "2 break", T_happened - 0.02, T_for + 0.02, s2,
                           [(T_happened - 0.02, 0, "lin"), (T_happened + 0.01, 3, "lin"), (T_happened + 0.6, 3, "lin"),
                            (T_happened + 1.4, 0, "inout"),
                            (q0 - 0.15, 0, "lin"), (q0 + 0.05, -6, "out"), (q1 - 0.1, -6, "lin"), (q1 + 0.25, 0, "out"),
                            (T_looked2, 0, "lin"), (T_for - 0.05, -9, "in"), (T_for, -99, "lin")],
                           [(T_happened, 20000, "lin"), (q0 - 0.15, 20000, "lin"), (q0 + 0.05, 1400, "out"),
                            (q1 - 0.1, 1400, "lin"), (q1 + 0.25, 20000, "out"), (T_looked2, 20000, "lin"),
                            (T_for - 0.05, 650, "out")],
                           note="slam on 'happened.'; radio-thin dip under the quote; sinks and closes, then cuts dead on 'race for,'")
        # 3. the uncle: the break again, muffled, from its 41.04 s downbeat; it opens up under "So the car..."
        self.music_section(parent, "3 uncle -> hunting", T_that - 0.1, T_hunting, 41.04,
                           [(T_that - 0.1, -99, "lin"), (T_that + 0.5, -7, "out"), (T_so, -7, "lin"),
                            (T_hunting - 0.05, 0, "in"), (T_hunting, -99, "lin")],
                           [(T_that, 600, "lin"), (T_so, 600, "lin"), (T_hunting - 0.05, 16000, "in")],
                           reverb=True, note="muffled + reverb under the uncle; filter opens over 'So the car ... starts'")
        # 4. the chase: the "do mi ti" chant from its 72.74 s downbeat, on "hunting", until "the gap"
        self.music_section(parent, "4 chant (the chase)", T_hunting - 0.01, T_gap_end + 0.02, 72.74 - 0.01,
                           [(T_hunting - 0.01, 2, "lin"), (T_hunting + 0.5, 2, "lin"), (T_hunting + 1.2, 0, "inout"),
                            (T_gap_end - 0.03, 0, "lin"), (T_gap_end + 0.02, -99, "lin")],
                           note="slams in on 'hunting'; dead air on 'the gap…'")
        # 5. the payoff: the chant's last section, a downbeat on "Six", to the song's real end
        s5 = 115.76 - 0.01
        song_end_t = T_six - 0.01 + (127.04 + 0.35 - s5)
        self.music_section(parent, "5 payoff -> the end", T_six - 0.01, song_end_t, s5,
                           [(T_six - 0.01, 4, "lin"), (T_six + 1.5, 3, "lin"), (T_six + 2.2, 0, "inout"),
                            (T_not - 0.1, 0, "lin"), (T_not + 0.15, -6, "out"), (T_last - 0.05, -6, "lin"),
                            (T_last + 0.15, 4, "out")],
                           [(T_six, 20000, "lin"), (T_not - 0.1, 20000, "lin"), (T_not + 0.15, 2500, "out"),
                            (T_last - 0.05, 2500, "lin"), (T_last + 0.2, 20000, "out")],
                           note="big return on 'Six'; dips for 'Not bad...'; surges after 'apart.' to the song's final hit")
        self.song_end = T_six - 0.01 + (127.04 - s5)
        return self.song_end

    # ---- sfx -------------------------------------------------------------------------------------
    def cue(self, parent, key, t, gain_db, why, structural=True, dur=None):
        path, off, d_ms = self.files[key]
        start = t - off
        src0 = 0.0
        if start < 0:
            src0, start = -start, 0.0
        dur_s = (dur or d_ms / 1000) - src0
        lid = self.layer(f"SFX {key} @ {t:.2f}s", f"sfx_{key}", start, dur_s, src0, d_ms, db(gain_db + SFX_TRIM_DB), parent)
        src = SFX[key][0] if key in SFX else "riser_granular_01.wav stretched + riser_faster.wav"
        self.cues.append((t, "SFX", f"{key}.wav ({src})", why, f"{gain_db:+.0f} dB"))
        if structural:
            self.events.append(t)
        return lid

    def sfx(self, parent):
        on, end, T = self.on, self.end, self.T
        c = self.cue
        # the hook
        c(parent, "hit_snap", 0.02, -10, "first frame: a hard open")
        c(parent, "riser_open", T["then"] - 0.02, RISER_OPEN_DB, "opening riser from 0:00, peaks and stops dead as the music cuts on 'Then,'")
        c(parent, "glitch_32", on("lewis") , -8, "Hamilton's silhouette strobe starts")
        c(parent, "glitch_19", on("hamilton"), -6, "strobe on 'Hamilton'")
        # Then, Max Verstappen happened.
        c(parent, "wh_mini14", T["then"], -7, "burn transition into Max (music out)")
        c(parent, "riser_gran", T["happened"], -13, "riser under 'Max Verstappen', peaks on 'happened.'")
        c(parent, "hit_cine", T["happened"], -12, "impact on 'happened.' as the music slams in")
        c(parent, "hit_snap", T["happened"], -12, "transient on top of the impact")
        # the radio quote
        c(parent, "glitch_01", on("my"), -12, "radio crackle into the quote")
        c(parent, "glitch_imp", on("falling", 1), -14, "the flicker of short shots on 'falling apart'")
        c(parent, "engine_off", end("apart", 1) - 0.25, -16, "engine dying under 'apart.'")
        # except, there was.
        c(parent, "sub_drop", T["race_for"] + 0.02, -12, "music cuts dead; sub drop into the black card")
        c(parent, "hit_1", T["except_"], -14, "hit on 'Except'")
        # hunting
        c(parent, "riser_acc", T["hunting"], -11, "riser over 'So the car that's falling apart starts'", dur=1.95)
        c(parent, "impact_02", T["hunting"], -9, "impact on 'hunting' as the chant slams in")
        # the gap ... past him
        c(parent, "riser_fast", T["six"], -13, "riser through 'and gets past him' (music out)")
        c(parent, "hit_cine", T["six"], -9, "big impact on 'Six'")
        c(parent, "sub_drop", T["six"], -14, "sub under 'Six'")
        c(parent, "hit_snap", T["six"], -11, "transient on 'Six'")
        # Six fast cuts and the double flickers: camera-flash snaps
        for t, kind in self.flash_plan:
            v = t + VO_DELAY
            if kind == "double" and abs(v - T["six"]) > 0.1:
                c(parent, "cam_flash", v, -26, "strobe flicker on a fast cut")
        # Nobody's ever had that: the dark room
        c(parent, "glitch_14", on("nobody's"), -16, "into the dark-room shots")
        # transitions: a whoosh on each structural transition, alternating, skipping ones under a bigger cue
        busy = [T["then"], T["happened"], T["hunting"], T["six"], T["except_"]]
        whips = ["wh_27", "wh_mini13"]
        swish = ["wh_mini02", "wh_mini09", "wh_mini01", "wh_deeper"]
        wi = si = 0
        for kind, t in self.transitions:
            v = t + VO_DELAY
            if any(abs(v - x) < 0.25 for x in busy):
                continue
            if kind == "whip":
                c(parent, whips[wi % 2], v, -11, "whip pan"); wi += 1
            elif kind == "leak":
                c(parent, "wh_deeper", v, -11, "light leak (soft)")
            else:
                key = swish[si % 3]
                c(parent, key, v, {"wh_mini02": -21, "wh_mini09": -8, "wh_mini01": -8}[key], f"{kind} transition"); si += 1

    def caption_clicks(self, parent):
        """A soft click as each caption phrase appears, kept clear of the structural cues."""
        n = 0
        for t0, _t1, items in self.phrases:
            v = t0 + VO_DELAY
            if any(abs(v - e) < 0.15 for e in self.events):
                continue
            self.cue(parent, "click", v, -10, f"caption: {' '.join(w for w, _, _ in items)}", structural=False)
            n += 1
        return n

    def master(self):
        # glue and a true-peak ceiling for the encoded file
        self.fx(None, {"type": "limiter", "ceilingDb": -1.5, "releaseMs": 120, "lookaheadMs": 5, "truePeak": True,
                       "inputDb": MASTER_IN_DB, "stereoLink": 1})

    def build(self, parent, files, vo_asset, vo_ms_):
        self.files = files
        self.voice(parent, vo_asset, vo_ms_)
        end = self.music(parent)
        self.sfx(parent)
        clicks = self.caption_clicks(parent)
        self.master()
        return end, clicks

    def cue_sheet(self, path):
        rows = sorted(self.cues, key=lambda r: r[0])
        lines = ["# Verstappen Abu Dhabi v5: sound cue sheet", "",
                 "Times are seconds on the video's timeline. Gains are each cue's layer gain (the master has a "
                 "-1.5 dBTP true-peak limiter). Music: Mitski, \"Washing Machine Heart\" (supplied). SFX: Botanica v4 "
                 "and PRISFX packs from the shared Drive folder.", "",
                 "| Time | Type | Sound | What it does | Gain |", "|---|---|---|---|---|"]
        for t, kind, sound, why, gain in rows:
            lines.append(f"| {t:6.2f} | {kind} | {sound} | {why} | {gain} |")
        open(path, "w").write("\n".join(lines) + "\n")
