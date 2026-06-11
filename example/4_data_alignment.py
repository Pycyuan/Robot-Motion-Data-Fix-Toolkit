"""
示例4: 数据对齐

本示例介绍如何将动作文件的数据进行对齐(将整体的动作进行平移以及旋转)。供BM这种需要绝对旋转坐标的算法使用

涉及到的函数:
csv_process.align_data 将动作文件的数据进行对齐
csv_process.foot_offset 将脚底高度进行调整
"""

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

import csv_process
import robot_info

XML_PATH = Path(__file__).resolve().parent / "g1_29dof.xml"
CSV_PATH = Path(__file__).resolve().parent / "dance5.csv"
CSV_PATH_SAVE = Path(__file__).resolve().parent / "dance5_align.csv"

robot_info.get_robot_info_xml(XML_PATH)

motion = csv_process.file_load(CSV_PATH)

motion_align = csv_process.align_data(motion, None) # 对动作数据进行整体的评议与旋转，使得第一帧动作的水平位置为0，并且朝向归零

motion_offset = csv_process.foot_offset(motion_align, -0.05) # 对动作数据的高度进行整体的平移，单位为米(机器人向下移动5厘米)

csv_process.file_save(motion_offset, CSV_PATH_SAVE) # 保存动作数据
