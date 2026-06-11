"""Tk panel: progress scrubber, play/pause, fps, speed."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk

from viewer.playback import PlaybackState


def launch_playback_panel(state: PlaybackState, title: str = "CSV Preview") -> threading.Thread:
    def _run() -> None:
        root = tk.Tk()
        root.title(title)
        root.geometry("480x160")

        frame_var = tk.DoubleVar(value=0.0)
        playing_var = tk.BooleanVar(value=state.playing)
        fps_var = tk.DoubleVar(value=state.fps)
        speed_var = tk.DoubleVar(value=state.speed)
        loop_var = tk.BooleanVar(value=state.loop)
        status_var = tk.StringVar(value="")
        _syncing_slider = False

        def _refresh_status() -> None:
            fi, playing, fps, speed, loop, _ = state.snapshot()
            status_var.set(
                f"帧 {int(fi) + 1}/{state.num_frames} | "
                f"{'播放' if playing else '暂停'} | {fps:.1f} fps × {speed:.2f} | "
                f"循环 {'开' if loop else '关'}"
            )

        def _on_scrub(_value: str) -> None:
            if _syncing_slider:
                return
            state.set_frame(float(frame_var.get()))
            _refresh_status()

        def _on_scrub_press(_event) -> None:
            state.begin_scrub()
            playing_var.set(False)
            _refresh_status()

        def _on_scrub_release(_event) -> None:
            state.end_scrub()
            _refresh_status()

        ttk.Label(root, textvariable=status_var).grid(row=0, column=0, columnspan=4, sticky="ew", padx=8, pady=4)
        scale = ttk.Scale(
            root,
            from_=0,
            to=max(0, state.num_frames - 1),
            orient=tk.HORIZONTAL,
            variable=frame_var,
            command=_on_scrub,
        )
        scale.grid(row=1, column=0, columnspan=4, sticky="ew", padx=8, pady=4)
        scale.bind("<ButtonPress-1>", _on_scrub_press)
        scale.bind("<ButtonRelease-1>", _on_scrub_release)

        def _toggle_play() -> None:
            state.toggle_play()
            playing_var.set(state.playing)
            _refresh_status()

        def _toggle_loop() -> None:
            with state._lock:
                state.loop = bool(loop_var.get())

        def _apply_fps() -> None:
            with state._lock:
                state.fps = float(fps_var.get())
            _refresh_status()

        def _apply_speed() -> None:
            with state._lock:
                state.speed = float(speed_var.get())
            _refresh_status()

        ttk.Button(root, text="播放/暂停 (Space)", command=_toggle_play).grid(row=2, column=0, padx=4)
        ttk.Checkbutton(root, text="循环", variable=loop_var, command=_toggle_loop).grid(row=2, column=1)
        ttk.Label(root, text="帧率").grid(row=3, column=0, sticky="e", padx=4)
        ttk.Spinbox(root, from_=1, to=120, textvariable=fps_var, width=6, command=_apply_fps).grid(row=3, column=1, sticky="w")
        ttk.Label(root, text="倍速").grid(row=3, column=2, sticky="e", padx=4)
        ttk.Spinbox(root, from_=0.05, to=8.0, increment=0.05, textvariable=speed_var, width=6, command=_apply_speed).grid(row=3, column=3, sticky="w")
        ttk.Label(root, text="Space 暂停 | ,/. 步进 | +/- 倍速 | [/] 帧率 | r 重播 | l 循环", font=("", 8)).grid(row=4, column=0, columnspan=4, padx=8)

        def _poll() -> None:
            fi, playing, fps, speed, loop, scrubbing = state.snapshot()
            if not scrubbing:
                nonlocal _syncing_slider
                _syncing_slider = True
                frame_var.set(fi)
                _syncing_slider = False
            playing_var.set(playing)
            fps_var.set(fps)
            speed_var.set(speed)
            loop_var.set(loop)
            _refresh_status()
            root.after(50, _poll)

        _poll()
        root.mainloop()

    thread = threading.Thread(target=_run, daemon=True, name="csv-preview-panel")
    thread.start()
    return thread
