"""
Laptop Audio Service using pygame.mixer (with safe winsound fallback).
Automatically plays through the Windows 11 default playback device
(laptop speakers or paired Bluetooth speaker) with live volume control.
"""

from __future__ import annotations

import os
import threading
from typing import Any

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_AUDIO_DIR = os.path.join(ROOT_DIR, "audio")


class AudioService:
    """Manages non-blocking laptop audio playback for start, mistake, and victory events."""

    SOUND_EVENTS = ("start", "mistake", "victory")

    def __init__(self, audio_dir: str | None = None, volume: float = 0.80, muted: bool = False) -> None:
        self.audio_dir = audio_dir or DEFAULT_AUDIO_DIR
        self._lock = threading.RLock()
        self._volume = max(0.0, min(1.0, float(volume)))
        self._muted = bool(muted)
        self._backend = "none"
        self._pygame = None
        self._sounds: dict[str, Any] = {}
        self._last_error: str | None = None
        self._init_backend()

    def _resolve_track_path(self, event_name: str) -> str | None:
        for ext in (".wav", ".mp3", ".ogg"):
            candidate = os.path.join(self.audio_dir, f"{event_name}{ext}")
            if os.path.isfile(candidate):
                return candidate
        return None

    def _init_backend(self) -> None:
        try:
            import pygame

            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
            self._pygame = pygame
            self._backend = "pygame"
            self.reload_sounds()
            return
        except Exception as exc:
            self._last_error = f"pygame mixer unavailable: {exc}"

        try:
            import winsound  # noqa: F401

            self._backend = "winsound"
        except Exception as exc:
            self._last_error = f"No audio backend available: {exc}"
            self._backend = "none"

    def reload_sounds(self) -> None:
        """Load or reload audio files from disk into mixer memory for zero-latency triggers."""
        with self._lock:
            if self._backend != "pygame" or self._pygame is None:
                return
            self._sounds.clear()
            for name in self.SOUND_EVENTS:
                path = self._resolve_track_path(name)
                if path and path.lower().endswith(".wav"):
                    try:
                        snd = self._pygame.mixer.Sound(path)
                        snd.set_volume(0.0 if self._muted else self._volume)
                        self._sounds[name] = snd
                    except Exception as exc:
                        self._last_error = f"Failed loading {name}: {exc}"

    def set_volume(self, volume: float) -> float:
        with self._lock:
            self._volume = max(0.0, min(1.0, float(volume)))
            effective = 0.0 if self._muted else self._volume
            for snd in self._sounds.values():
                snd.set_volume(effective)
            if self._backend == "pygame" and self._pygame is not None:
                try:
                    self._pygame.mixer.music.set_volume(effective)
                except Exception:
                    pass
            return self._volume

    def set_muted(self, muted: bool) -> bool:
        with self._lock:
            self._muted = bool(muted)
            self.set_volume(self._volume)
            return self._muted

    def play(self, event_name: str) -> dict[str, Any]:
        """Play 'start', 'mistake', or 'victory' asynchronously on the laptop."""
        if event_name not in self.SOUND_EVENTS:
            raise ValueError(f"Unsupported sound event: {event_name}")

        with self._lock:
            if self._muted or self._volume <= 0.0:
                return {"played": False, "reason": "muted", "event": event_name}

            path = self._resolve_track_path(event_name)
            if self._backend == "pygame" and self._pygame is not None:
                try:
                    snd = self._sounds.get(event_name)
                    if snd is not None:
                        snd.set_volume(self._volume)
                        snd.play()
                        return {"played": True, "backend": "pygame", "event": event_name}
                    if path:
                        self._pygame.mixer.music.load(path)
                        self._pygame.mixer.music.set_volume(self._volume)
                        self._pygame.mixer.music.play()
                        return {"played": True, "backend": "pygame-music", "event": event_name}
                except Exception as exc:
                    self._last_error = str(exc)

            if self._backend == "winsound" and path and path.lower().endswith(".wav"):
                try:
                    import winsound

                    winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
                    return {"played": True, "backend": "winsound", "event": event_name}
                except Exception as exc:
                    self._last_error = str(exc)

            return {
                "played": False,
                "backend": self._backend,
                "event": event_name,
                "reason": self._last_error or "audio file missing",
            }

    def status(self) -> dict[str, Any]:
        with self._lock:
            available_files = {
                name: bool(self._resolve_track_path(name)) for name in self.SOUND_EVENTS
            }
            return {
                "backend": self._backend,
                "volume_percent": round(self._volume * 100),
                "muted": self._muted,
                "available_tracks": available_files,
                "bluetooth_note": "Plays via Windows default output device (laptop or paired Bluetooth speaker).",
                "last_error": self._last_error,
            }
