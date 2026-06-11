#!/usr/bin/env python3
"""MuJoCo preview for a GMR-format CSV motion file."""

import argparse
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

from viewer import run_csv_preview

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="预览 GMR 格式 CSV 动作")
    parser.add_argument("--csv_path", required=True, type=str, help="CSV 文件路径")
    parser.add_argument("--robot", default="unitree_g1", type=str, help="机器人类型")
    parser.add_argument("--fps", default=None, type=float, help="播放帧率（默认 30）")
    parser.add_argument("--scene-xml", default=None, type=str, help="自定义 MuJoCo 场景 XML")
    parser.add_argument("--no-loop", action="store_true", help="关闭循环播放")
    parser.add_argument("--no-control-panel", action="store_true", help="不显示 Tk 控制面板")
    args = parser.parse_args()

    run_csv_preview(
        robot_type=args.robot,
        csv_path=args.csv_path,
        fps=args.fps,
        scene_xml=args.scene_xml,
        loop=not args.no_loop,
        use_control_panel=not args.no_control_panel,
    )
