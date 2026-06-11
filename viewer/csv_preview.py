"""MuJoCo passive viewer for GMR-format CSV robot motion."""

from __future__ import annotations

from pathlib import Path

import mujoco
import numpy as np
from mujoco import viewer
from scipy.spatial.transform import Rotation as R
from scipy.spatial.transform import Slerp

from viewer.motion_io import CsvRobotMotion, load_motion_csv
from viewer.playback import PlaybackState, make_key_callback
from viewer.preview_controls import launch_playback_panel
from viewer.scene_paths import resolve_scene_xml


def _sample_robot_frame(motion: CsvRobotMotion, frame_idx: float):
    n = motion.num_frames
    if n == 1:
        return motion.root_pos[0], motion.root_rot_wxyz[0], motion.dof_pos[0]
    fi = float(np.clip(frame_idx, 0.0, n - 1))
    i0 = int(np.floor(fi))
    i1 = min(i0 + 1, n - 1)
    blend = fi - i0
    if blend <= 1e-6 or i0 == i1:
        return motion.root_pos[i0], motion.root_rot_wxyz[i0], motion.dof_pos[i0]
    t = motion.root_pos[i0] * (1.0 - blend) + motion.root_pos[i1] * blend
    rots = R.from_quat([motion.root_rot_wxyz[i0], motion.root_rot_wxyz[i1]], scalar_first=True)
    q = Slerp([0.0, 1.0], rots)(blend).as_quat(scalar_first=True)
    joints = motion.dof_pos[i0] * (1.0 - blend) + motion.dof_pos[i1] * blend
    return t, q, joints


def _apply_qpos(data: mujoco.MjData, root_pos, root_rot_wxyz, dof_pos) -> None:
    data.qpos[:3] = root_pos
    data.qpos[3:7] = root_rot_wxyz
    data.qpos[7 : 7 + len(dof_pos)] = dof_pos


def _init_camera(cam: mujoco.MjvCamera, points: np.ndarray) -> None:
    center = points.mean(axis=0)
    extent = float(np.max(np.linalg.norm(points - center, axis=1)))
    cam.type = mujoco.mjtCamera.mjCAMERA_FREE
    cam.lookat[:] = center
    cam.distance = max(2.0, extent * 3.0)
    cam.elevation = -20.0
    cam.azimuth = -130.0


def run_csv_preview(
    *,
    robot_type: str = "unitree_g1",
    csv_path: str | Path,
    fps: float | None = None,
    scene_xml: str | Path | None = None,
    loop: bool = True,
    use_control_panel: bool = True,
) -> None:
    """播放 GMR 格式 CSV 动作（xyz + quat xyzw + dof）。"""
    motion = load_motion_csv(csv_path, fps=fps)
    xml_path = resolve_scene_xml(robot_type, str(scene_xml) if scene_xml else None)
    model = mujoco.MjModel.from_xml_path(str(xml_path))
    data = mujoco.MjData(model)

    state = PlaybackState(num_frames=motion.num_frames, fps=motion.fps, loop=loop)

    print(f"[INFO] CSV: {Path(csv_path).name}")
    print(f"[INFO] Scene: {xml_path.name}")
    print(f"[INFO] Frames: {motion.num_frames}, fps: {motion.fps:.3f}")
    print("[INFO] 播放与渲染解耦 (wall clock)；MuJoCo: LMB 旋转 | 滚轮缩放")

    if use_control_panel and motion.num_frames > 0:
        launch_playback_panel(state)

    mujoco.mj_forward(model, data)

    with viewer.launch_passive(
        model,
        data,
        show_left_ui=False,
        show_right_ui=False,
        key_callback=make_key_callback(state),
    ) as v:
        cam_init = False

        while v.is_running():
            state.wall_clock_step()
            fi, _, _, _, _, _ = state.snapshot()
            root_pos, root_rot, dof = _sample_robot_frame(motion, fi)
            _apply_qpos(data, root_pos, root_rot, dof)
            data.qvel[:] = 0.0
            mujoco.mj_forward(model, data)

            if not cam_init:
                _init_camera(v.cam, root_pos.reshape(1, 3))
                cam_init = True

            v.sync()
