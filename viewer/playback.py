"""Wall-clock playback (decoupled from MuJoCo render vsync)."""

from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field


def _clip(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


@dataclass
class PlaybackState:
    num_frames: int
    fps: float = 30.0
    speed: float = 1.0
    playing: bool = True
    loop: bool = True
    frame_idx: float = 0.0
    scrubbing: bool = False
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)
    _next_advance: float = field(default=0.0, repr=False)

    def __post_init__(self) -> None:
        self._next_advance = time.perf_counter()

    def _period_unlocked(self) -> float:
        return 1.0 / max(self.fps * self.speed, 1e-6)

    def set_frame(self, idx: float) -> None:
        with self._lock:
            self.frame_idx = float(idx)
            hi = max(0, self.num_frames - 1)
            self.frame_idx = float(max(0.0, min(self.frame_idx, hi)))
            self._next_advance = time.perf_counter() + self._period_unlocked()

    def begin_scrub(self) -> None:
        with self._lock:
            self.scrubbing = True
            self.playing = False

    def end_scrub(self) -> None:
        with self._lock:
            self.scrubbing = False
            self._next_advance = time.perf_counter() + self._period_unlocked()

    def toggle_play(self) -> None:
        with self._lock:
            self.playing = not self.playing
            if self.playing:
                self._next_advance = time.perf_counter() + self._period_unlocked()

    def step_frame(self, delta: int) -> None:
        with self._lock:
            self.playing = False
            self.frame_idx += delta
            hi = max(0, self.num_frames - 1)
            self.frame_idx = float(max(0.0, min(self.frame_idx, hi)))

    def adjust_speed(self, factor: float) -> None:
        with self._lock:
            self.speed = float(_clip(self.speed * factor, 0.05, 8.0))

    def adjust_fps(self, delta: float) -> None:
        with self._lock:
            self.fps = float(_clip(self.fps + delta, 1.0, 120.0))

    def wall_clock_step(self) -> bool:
        if self.num_frames <= 0:
            return False
        now = time.perf_counter()
        with self._lock:
            if not self.playing:
                self._next_advance = now
                return False
            if now < self._next_advance:
                return False
            period = 1.0 / max(self.fps * self.speed, 1e-6)
            if self.frame_idx >= self.num_frames - 1:
                if self.loop:
                    self.frame_idx = 0.0
                else:
                    self.frame_idx = float(self.num_frames - 1)
                    self.playing = False
            else:
                self.frame_idx += 1.0
            self._next_advance += period
            return True

    def snapshot(self) -> tuple[float, bool, float, float, bool, bool]:
        with self._lock:
            return self.frame_idx, self.playing, self.fps, self.speed, self.loop, self.scrubbing


def make_key_callback(state: PlaybackState):
    _MJ_LEFT, _MJ_RIGHT = 263, 262

    def _cb(keycode: int) -> None:
        if keycode == _MJ_LEFT:
            state.step_frame(-1)
            return
        if keycode == _MJ_RIGHT:
            state.step_frame(1)
            return
        try:
            ch = chr(keycode)
        except ValueError:
            return
        if ch == " ":
            state.toggle_play()
        elif ch in (",", "a"):
            state.step_frame(-1)
        elif ch in (".", "d"):
            state.step_frame(1)
        elif ch == "r":
            state.set_frame(0.0)
            with state._lock:
                state.playing = True
        elif ch == "l":
            with state._lock:
                state.loop = not state.loop
        elif ch in ("=", "+"):
            state.adjust_speed(1.25)
        elif ch == "-":
            state.adjust_speed(0.8)
        elif ch == "[":
            state.adjust_fps(-5.0)
        elif ch == "]":
            state.adjust_fps(5.0)

    return _cb
