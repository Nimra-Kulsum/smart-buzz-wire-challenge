"""
Generate clean, royalty-free arcade sound effects (start.wav, mistake.wav, victory.wav)
into audio/ using Python standard library + numpy so laptop audio works immediately.
"""

import os
import wave
import numpy as np

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
AUDIO_DIR = os.path.join(ROOT_DIR, "audio")
SAMPLE_RATE = 44100


def _write_wav(path: str, samples: np.ndarray) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())


def _tone(freq: float, dur: float, wave_type: str = "sine", decay: float = 4.0) -> np.ndarray:
    t = np.linspace(0, dur, int(SAMPLE_RATE * dur), endpoint=False)
    if wave_type == "square":
        sig = np.sign(np.sin(2 * np.pi * freq * t))
    elif wave_type == "rich":
        sig = (
            0.65 * np.sin(2 * np.pi * freq * t)
            + 0.25 * np.sin(4 * np.pi * freq * t)
            + 0.10 * np.sin(6 * np.pi * freq * t)
        )
    else:
        sig = np.sin(2 * np.pi * freq * t)
    env = np.minimum(1.0, t / 0.015) * np.exp(-decay * t)
    return sig * env * 0.75


def generate_all() -> None:
    # 1. start.wav — bright ascending arcade ready chime
    start_seq = np.concatenate([
        _tone(523.25, 0.14, "rich", 5.0),   # C5
        _tone(659.25, 0.14, "rich", 5.0),   # E5
        _tone(783.99, 0.14, "rich", 5.0),   # G5
        _tone(1046.50, 0.35, "rich", 3.5),  # C6
    ])
    _write_wav(os.path.join(AUDIO_DIR, "start.wav"), start_seq)

    # 2. mistake.wav — unmistakable loud buzz-wire error tone
    dur = 0.50
    t = np.linspace(0, dur, int(SAMPLE_RATE * dur), endpoint=False)
    buzz_carrier = 0.55 * np.sign(np.sin(2 * np.pi * 165.0 * t)) + 0.35 * np.sign(np.sin(2 * np.pi * 235.0 * t))
    buzz_mod = 0.7 + 0.3 * np.sin(2 * np.pi * 28.0 * t)
    env = np.minimum(1.0, t / 0.01) * np.minimum(1.0, (dur - t) / 0.04)
    _write_wav(os.path.join(AUDIO_DIR, "mistake.wav"), buzz_carrier * buzz_mod * env * 0.85)

    # 3. victory.wav — celebratory completion fanfare
    victory_seq = np.concatenate([
        _tone(523.25, 0.13, "rich", 4.5),   # C5
        _tone(659.25, 0.13, "rich", 4.5),   # E5
        _tone(783.99, 0.13, "rich", 4.5),   # G5
        _tone(1046.50, 0.20, "rich", 3.5),  # C6
        _tone(783.99, 0.13, "rich", 4.5),   # G5
        _tone(1046.50, 0.55, "rich", 2.5),  # C6 sustained
    ])
    _write_wav(os.path.join(AUDIO_DIR, "victory.wav"), victory_seq)
    print("Generated audio assets in:", AUDIO_DIR)


if __name__ == "__main__":
    generate_all()
