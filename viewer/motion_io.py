"""Load GMR-format robot motion CSV for preview."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

PathLike = str | Path


@dataclass
class CsvRobotMotion:
    root_pos: np.ndarray
    root_rot_wxyz: np.ndarray
    dof_pos: np.ndarray
    fps: float

    @property
    def num_frames(self) -> int:
        return int(self.root_pos.shape[0])


def load_motion_csv(
    path: PathLike,
    *,
    fps: float | None = None,
) -> CsvRobotMotion:
    """CSV columns: xyz + quat xyzw + joint angles (no header)."""
    data = np.loadtxt(path, delimiter=",", dtype=np.float64)
    if data.ndim == 1:
        data = data.reshape(1, -1)
    if data.shape[1] < 8:
        raise ValueError(f"CSV needs at least 8 columns, got {data.shape[1]}")

    root_pos = data[:, :3]
    root_rot_xyzw = data[:, 3:7]
    dof_pos = data[:, 7:]
    root_rot_wxyz = root_rot_xyzw[:, [3, 0, 1, 2]]
    return CsvRobotMotion(
        root_pos=root_pos,
        root_rot_wxyz=root_rot_wxyz,
        dof_pos=dof_pos,
        fps=float(fps if fps is not None else 30.0),
    )
