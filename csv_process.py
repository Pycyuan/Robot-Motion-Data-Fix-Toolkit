"""CSV motion processing utilities."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import robot_info

PathLike = str | Path

ROOT_POS_SLICE = slice(0, 3)
ROOT_QUAT_SLICE = slice(3, 7)
JOINT_START_COL = 7

QUAT_NORM_TOLERANCE = 0.01
JOINT_LIMIT_TOLERANCE = 1e-6
BAD_ROW_RATIO_THRESHOLD = 0.10

def file_load(path: PathLike) -> pd.DataFrame:
    """Load a motion CSV into a DataFrame (no header, one row per frame)."""
    return pd.read_csv(path, header=None)

def _is_default_integer_axis(axis: pd.Index, length: int) -> bool:
    if length == 0:
        return True
    try:
        values = axis.to_numpy(dtype=np.int64)
    except (ValueError, TypeError):
        return False
    return np.array_equal(values, np.arange(length, dtype=np.int64))

def _check_no_table_headers(df: pd.DataFrame) -> bool:
    """Correct CSV should have no column header row or row index header."""
    ok = True

    if not _is_default_integer_axis(df.columns, df.shape[1]):
        print("CSV 格式错误: 存在列表头")
        ok = False

    non_numeric_cols = [
        col for col in df.columns if not pd.api.types.is_numeric_dtype(df[col])
    ]
    if non_numeric_cols:
        print("CSV 格式错误: 存在非数值列，可能存在列表头")
        ok = False

    if not _is_default_integer_axis(df.index, df.shape[0]):
        print("CSV 格式错误: 存在行表头")
        ok = False

    first_row_numeric = pd.to_numeric(df.iloc[0], errors="coerce")
    if first_row_numeric.isna().any():
        print("CSV 格式错误: 首行含非数值内容，可能存在列表头")
        ok = False

    return ok

def _check_quaternion_norm(df: pd.DataFrame) -> bool:
    quat = df.iloc[:, ROOT_QUAT_SLICE].to_numpy(dtype=np.float64)
    norm_sq = np.sum(quat * quat, axis=1)
    bad_rows = ~np.isclose(norm_sq, 1.0, atol=QUAT_NORM_TOLERANCE)
    bad_ratio = bad_rows.mean() if len(df) > 0 else 0.0

    if bad_ratio > BAD_ROW_RATIO_THRESHOLD:
        print("姿态四元数格式有误")
        return False
    return True

def _check_joint_limits(df: pd.DataFrame) -> bool:
    if robot_info.number_of_joints == 0:
        print("CSV 格式错误: 请先加载机器人模型以获取关节限位")
        return False

    joint_cols = df.shape[1] - JOINT_START_COL
    if joint_cols != robot_info.number_of_joints:
        return True

    joints = df.iloc[:, JOINT_START_COL:].to_numpy(dtype=np.float64)
    lower = np.asarray(robot_info.joint_lower_limit, dtype=np.float64)
    upper = np.asarray(robot_info.joint_upper_limit, dtype=np.float64)

    out_of_range = (joints < lower - JOINT_LIMIT_TOLERANCE) | (
        joints > upper + JOINT_LIMIT_TOLERANCE
    )
    bad_rows = out_of_range.any(axis=1)
    bad_ratio = bad_rows.mean() if len(df) > 0 else 0.0

    if bad_ratio > BAD_ROW_RATIO_THRESHOLD:
        print(
            "存在多行关节超出限制，请检查角度制与弧度制的情况或关节顺序"
        )
        return False
    return True

def file_format_check(df: pd.DataFrame) -> bool:
    """Check if a loaded motion DataFrame is formatted correctly."""
    ok = True
    expected_cols = robot_info.number_of_joints + 7

    if robot_info.number_of_joints == 0:
        print("CSV 格式错误: 请先加载机器人模型")
        return False

    if df.shape[1] != expected_cols:
        print(f"CSV 格式错误: 列数应为 {expected_cols}, 实际为 {df.shape[1]}")
        ok = False
    else:
        ok = _check_no_table_headers(df) and ok
        ok = _check_quaternion_norm(df) and ok
        ok = _check_joint_limits(df) and ok

    if ok:
        print("CSV 格式正确")
    return ok

def frames_count(df: pd.DataFrame) -> int:
    """Return the number of frames in a loaded motion DataFrame."""
    return int(df.shape[0])

def file_save(df: pd.DataFrame, path: PathLike) -> None:
    """Save a DataFrame to a CSV file."""
    df.to_csv(path, header=False, index=False)

def data_cut(df: pd.DataFrame, start_frame: int, end_frame: int) -> pd.DataFrame:
    """Cut a DataFrame to a specified range of frames."""
    return df.iloc[start_frame:end_frame]

def _quat_multiply(quat1, quat2):
    x1, y1, z1, w1 = quat1
    x2, y2, z2, w2 = quat2
    return np.array([x1*w2 + y1*z2 - z1*y2 + w1*x2, -x1*z2 + y1*w2 + z1*x2 + w1*y2, x1*y2 - y1*x2 + z1*w2 + w1*z2, -x1*x2 - y1*y2 - z1*z2 + w1*w2])

def _quat_inv(quat):
    x, y, z, w = quat
    return np.array([-x, -y, -z, w])

def _quat_rotate_vector(quat: np.ndarray, vec: np.ndarray) -> np.ndarray:
    """Rotate 3D vector by quaternion (xyzw)."""
    q_xyz = quat[:3]
    q_w = quat[3]
    t = 2.0 * np.cross(q_xyz, vec)
    return vec + q_w * t + np.cross(q_xyz, t)

def _yaw_decompose_quaternion(quat):
    x, y, z, w = quat
    if np.sqrt(w**2 + z**2) < 1e-6:
        w1 = 1.0
        z1 = 0.0
        return np.array([0.0, 0.0, z1, w1])
    z1 = z/np.sqrt(w**2 + z**2)
    w1 = w/np.sqrt(w**2 + z**2)
    return np.array([0.0, 0.0, z1, w1])

def align_data(df1: pd.DataFrame, df2: pd.DataFrame | None) -> pd.DataFrame:
    df1 = df1.copy()
    src = df1.copy()

    quat_init = _yaw_decompose_quaternion(
        src.iloc[0, ROOT_QUAT_SLICE].to_numpy(dtype=np.float64)
    )
    x_init = src.iloc[0, [0, 1]].to_numpy(dtype=np.float64)

    if df2 is None:
        quat_init2 = np.array([0.0, 0.0, 0.0, 1.0])
        x_init2 = np.array([0.0, 0.0])
    else:
        quat_init2 = _yaw_decompose_quaternion(
            df2.iloc[-1, ROOT_QUAT_SLICE].to_numpy(dtype=np.float64)
        )
        x_init2 = df2.iloc[-1, [0, 1]].to_numpy(dtype=np.float64)

    q_align = _quat_multiply(quat_init2, _quat_inv(quat_init))

    for i in range(df1.shape[0]):
        quat_i = src.iloc[i, ROOT_QUAT_SLICE].to_numpy(dtype=np.float64)
        df1.iloc[i, ROOT_QUAT_SLICE] = _quat_multiply(q_align, quat_i)

        rel_xy = np.array(
            [
                src.iloc[i, 0] - x_init[0],
                src.iloc[i, 1] - x_init[1],
                0.0,
            ],
            dtype=np.float64,
        )
        rot_xy = _quat_rotate_vector(q_align, rel_xy)
        df1.iloc[i, 0] = x_init2[0] + rot_xy[0]
        df1.iloc[i, 1] = x_init2[1] + rot_xy[1]

    return df1

def align_data_with_height(df1: pd.DataFrame, df2: pd.DataFrame | None) -> pd.DataFrame:
    df1 = df1.copy()
    src = df1.copy()

    quat_init = _yaw_decompose_quaternion(
        src.iloc[0, ROOT_QUAT_SLICE].to_numpy(dtype=np.float64)
    )
    x_init = src.iloc[0, [0,1,2]].to_numpy(dtype=np.float64)

    if df2 is None:
        quat_init2 = np.array([0.0, 0.0, 0.0, 1.0])
        x_init2 = np.array([0.0, 0.0, src.iloc[0, 2]])
    else:
        quat_init2 = _yaw_decompose_quaternion(
            df2.iloc[-1, ROOT_QUAT_SLICE].to_numpy(dtype=np.float64)
        )
        x_init2 = df2.iloc[-1, [0, 1, 2]].to_numpy(dtype=np.float64)

    q_align = _quat_multiply(quat_init2, _quat_inv(quat_init))

    for i in range(df1.shape[0]):
        quat_i = src.iloc[i, ROOT_QUAT_SLICE].to_numpy(dtype=np.float64)
        df1.iloc[i, ROOT_QUAT_SLICE] = _quat_multiply(q_align, quat_i)

        rel_xy = np.array(
            [
                src.iloc[i, 0] - x_init[0],
                src.iloc[i, 1] - x_init[1],
                src.iloc[i, 2] - x_init[2],
            ],
            dtype=np.float64,
        )
        rot_xy = _quat_rotate_vector(q_align, rel_xy)
        df1.iloc[i, 0] = x_init2[0] + rot_xy[0]
        df1.iloc[i, 1] = x_init2[1] + rot_xy[1]
        df1.iloc[i, 2] = x_init2[2] + rot_xy[2]
    return df1

def concatenate_df(df1: pd.DataFrame, df2: pd.DataFrame) -> pd.DataFrame:
    return pd.concat([df1, df2])

def concatenate_df_with_align(df1: pd.DataFrame, df2: pd.DataFrame) -> pd.DataFrame:
    return concatenate_df(df1, align_data(df2, df1))

def concatenate_df_with_interpolation(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    inserts: int,
) -> pd.DataFrame:
    """拼接两段动作，在 df1 末帧与 df2 首帧之间插入 ``inserts`` 帧（不含两端）。"""
    if inserts < 0:
        raise ValueError("inserts must be >= 0")
    if df1.shape[1] != df2.shape[1]:
        raise ValueError(
            f"列数不一致: df1={df1.shape[1]}, df2={df2.shape[1]}"
        )

    if df1.empty:
        return df2.copy()
    if df2.empty:
        return df1.copy()

    row1 = df1.iloc[-1].to_numpy(dtype=np.float64)
    row2 = df2.iloc[0].to_numpy(dtype=np.float64)
    mid = frame_interpolation(row1, row2, inserts)

    chunks = [df1.to_numpy(dtype=np.float64)]
    if mid.size > 0:
        chunks.append(mid)
    chunks.append(df2.to_numpy(dtype=np.float64))
    return pd.DataFrame(np.vstack(chunks))

def _quaternion_slerp(quat1: np.ndarray, quat2: np.ndarray, t: float) -> np.ndarray:
    """Spherical interpolation between two xyzw quaternions (t in [0, 1])."""
    q1 = np.asarray(quat1, dtype=np.float64)
    q2 = np.asarray(quat2, dtype=np.float64)

    dot = np.dot(q1, q2)
    if dot < 0.0:
        q2 = -q2
        dot = -dot

    if dot > 0.9995:
        result = q1 + t * (q2 - q1)
        norm = np.linalg.norm(result)
        return result if norm < 1e-12 else result / norm

    theta = np.arccos(np.clip(dot, -1.0, 1.0))
    sin_theta = np.sin(theta)
    w1 = np.sin((1.0 - t) * theta) / sin_theta
    w2 = np.sin(t * theta) / sin_theta
    return w1 * q1 + w2 * q2

def cartesian_interpolation(
    array1: np.ndarray, array2: np.ndarray, inserts: int
) -> np.ndarray:
    """在两个相邻向量之间插入 ``inserts`` 个点（不含两端）。

    例如 inserts=2 时，返回 2 个中间点；与两端拼在一起共 4 个点。
    """
    if inserts < 0:
        raise ValueError("inserts must be >= 0")

    a1 = np.asarray(array1, dtype=np.float64)
    a2 = np.asarray(array2, dtype=np.float64)
    if inserts == 0:
        return np.empty((0, *a1.shape), dtype=np.float64)

    ts = np.linspace(0.0, 1.0, inserts + 2)[1:-1]
    return np.array([(1.0 - t) * a1 + t * a2 for t in ts], dtype=np.float64)

def quaternion_interpolation(
    quat1: np.ndarray, quat2: np.ndarray, inserts: int
) -> np.ndarray:
    """在两个相邻四元数之间做球面插值，插入 ``inserts`` 个点（不含两端）。"""
    if inserts < 0:
        raise ValueError("inserts must be >= 0")
    if inserts == 0:
        return np.empty((0, 4), dtype=np.float64)

    ts = np.linspace(0.0, 1.0, inserts + 2)[1:-1]
    return np.array(
        [_quaternion_slerp(quat1, quat2, t) for t in ts], dtype=np.float64
    )

def frame_interpolation(
    row1: np.ndarray, row2: np.ndarray, inserts: int
) -> np.ndarray:
    """在两帧之间插入 ``inserts`` 帧（不含两端）。

    xyz / 关节角线性插值，四元数球面插值。
    """
    row1 = np.asarray(row1, dtype=np.float64)
    row2 = np.asarray(row2, dtype=np.float64)

    pos = cartesian_interpolation(row1[ROOT_POS_SLICE], row2[ROOT_POS_SLICE], inserts)
    quat = quaternion_interpolation(
        row1[ROOT_QUAT_SLICE], row2[ROOT_QUAT_SLICE], inserts
    )
    joints = cartesian_interpolation(
        row1[JOINT_START_COL:], row2[JOINT_START_COL:], inserts
    )
    if inserts == 0:
        return np.empty((0, row1.shape[0]), dtype=np.float64)
    return np.hstack([pos, quat, joints])

def _frame_at_alpha(row1: np.ndarray, row2: np.ndarray, alpha: float) -> np.ndarray:
    """在 row1 与 row2 之间按 alpha∈[0,1] 插一帧。"""
    row1 = np.asarray(row1, dtype=np.float64)
    row2 = np.asarray(row2, dtype=np.float64)
    pos = (1.0 - alpha) * row1[ROOT_POS_SLICE] + alpha * row2[ROOT_POS_SLICE]
    quat = _quaternion_slerp(row1[ROOT_QUAT_SLICE], row2[ROOT_QUAT_SLICE], alpha)
    joints = (1.0 - alpha) * row1[JOINT_START_COL:] + alpha * row2[JOINT_START_COL:]
    return np.hstack([pos, quat, joints])

def interpolate_motion(df: pd.DataFrame, inserts: int) -> pd.DataFrame:
    """对整段动作，在每一对相邻帧之间各插入 ``inserts`` 帧。"""
    if inserts < 0:
        raise ValueError("inserts must be >= 0")

    rows = df.to_numpy(dtype=np.float64)
    n = rows.shape[0]
    if n == 0:
        return df.copy()
    if n == 1 or inserts == 0:
        return df.copy()

    chunks = [rows[0:1]]
    for i in range(n - 1):
        mid = frame_interpolation(rows[i], rows[i + 1], inserts)
        if mid.size > 0:
            chunks.append(mid)
        chunks.append(rows[i + 1 : i + 2])
    return pd.DataFrame(np.vstack(chunks))

def change_fps(
    df: pd.DataFrame, src_fps: float, dst_fps: float
) -> pd.DataFrame:
    """按目标 FPS 重采样整段动作（基于帧插值）。"""
    if src_fps <= 0 or dst_fps <= 0:
        raise ValueError("fps must be > 0")

    rows = df.to_numpy(dtype=np.float64)
    n = rows.shape[0]
    if n == 0:
        return df.copy()
    if n == 1 or src_fps == dst_fps:
        return df.copy()

    duration = (n - 1) / src_fps
    n_new = max(2, int(round(duration * dst_fps) + 1))

    out = []
    for j in range(n_new):
        t_src = j / (n_new - 1) * (n - 1)
        i0 = int(np.floor(t_src))
        i1 = min(i0 + 1, n - 1)
        alpha = t_src - i0
        out.append(_frame_at_alpha(rows[i0], rows[i1], alpha))

    return pd.DataFrame(out)

def reverse_motion(df: pd.DataFrame) -> pd.DataFrame:
    """倒放：最后一帧变第一帧，第一帧变最后一帧。"""
    return df.iloc[::-1].reset_index(drop=True)

def foot_offset(df: pd.DataFrame, bias: float) -> pd.DataFrame:
    df = df.copy()
    df.iloc[:, 2] = df.iloc[:, 2] + bias
    return df

def _resolve_amplitude_limits(
    columns: list[int],
    max_amplitude: float | dict[int, float] | np.ndarray | list[float],
) -> np.ndarray:
    if isinstance(max_amplitude, dict):
        return np.array([float(max_amplitude[col]) for col in columns], dtype=np.float64)
    if isinstance(max_amplitude, (list, tuple, np.ndarray)):
        limits = np.asarray(max_amplitude, dtype=np.float64)
        if limits.shape[0] != len(columns):
            raise ValueError("max_amplitude 数量必须与 columns 一致")
        return limits
    return np.full(len(columns), float(max_amplitude), dtype=np.float64)

def smooth_amplitude_limit(
    df: pd.DataFrame,
    start_frame: int,
    end_frame: int,
    columns: list[int],
    max_amplitude: float | dict[int, float] | np.ndarray | list[float],
) -> pd.DataFrame:
    """振幅限制平滑：区间内首帧保留，后续帧相对前一帧的增量按阈值截断。

    对区间 ``[start_frame, end_frame)`` 内指定列，从第二帧起逐帧处理：
    若当前值相对前一帧（已平滑结果）的变化超过阈值，则只保留阈值内的部分。
    """
    if start_frame < 0 or end_frame < 0:
        raise ValueError("帧索引不能为负数")
    if start_frame >= end_frame:
        return df.copy()

    n_rows, n_cols = df.shape
    end_frame = min(end_frame, n_rows)
    if end_frame - start_frame <= 1:
        return df.copy()

    invalid_cols = [col for col in columns if col < 0 or col >= n_cols]
    if invalid_cols:
        raise ValueError(f"列索引越界: {invalid_cols}")

    limits = _resolve_amplitude_limits(columns, max_amplitude)
    if np.any(limits < 0):
        raise ValueError("振幅阈值不能为负数")

    result = df.copy()
    data = result.to_numpy(dtype=np.float64)

    for i in range(start_frame + 1, end_frame):
        for j, col in enumerate(columns):
            prev_val = data[i - 1, col]
            curr_val = data[i, col]
            delta = curr_val - prev_val
            limit = limits[j]
            if abs(delta) > limit:
                data[i, col] = prev_val + np.sign(delta) * limit

    result.iloc[:, :] = data
    return result

