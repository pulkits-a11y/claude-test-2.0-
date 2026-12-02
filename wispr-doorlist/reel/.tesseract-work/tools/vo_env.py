"""VO loudness envelope sampled at any timeline frame (25 fps): drives the waveform inside the v7 glass pill."""
import wave
import numpy as np

_P = '/home/user/claude-test-2.0-/wispr-doorlist/reel/source/vo/VO_processed.wav'
_w = wave.open(_P)
_sr, _n, _sw = _w.getframerate(), _w.getnframes(), _w.getsampwidth()
_raw = np.frombuffer(_w.readframes(_n), dtype=np.uint8)
assert _sw == 3 and _w.getnchannels() == 1
_b = _raw.reshape(-1, 3).astype(np.int32)
_x = (_b[:, 0] | (_b[:, 1] << 8) | (_b[:, 2] << 16))
_x = np.where(_x >= 1 << 23, _x - (1 << 24), _x) / float(1 << 23)
_hop = _sr // 100                                   # 10 ms hops
_frames = len(_x) // _hop
_rms = np.sqrt(np.mean(_x[:_frames * _hop].reshape(_frames, _hop) ** 2, axis=1))
_db = 20 * np.log10(np.maximum(_rms, 1e-5))
_lo, _hi = -48.0, np.percentile(_db, 97)
_lin = np.clip((_db - _lo) / (_hi - _lo), 0, 1)
# fast attack, slower release, so bars jump on syllables and fall back smoothly
_env = np.zeros_like(_lin)
for i in range(len(_lin)):
    p = _env[i - 1] if i else 0.0
    _env[i] = p + (_lin[i] - p) * (0.7 if _lin[i] > p else 0.25)


def env(f):
    """0..1 loudness at timeline frame f (float)."""
    t = f / 25.0 * 100
    i = int(np.clip(t, 0, len(_env) - 2))
    u = t - i
    return float(_env[i] * (1 - u) + _env[i + 1] * u)


if __name__ == '__main__':
    print(' '.join(f'{env(f):.2f}' for f in range(320, 392, 2)))
