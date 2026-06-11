"""
示例6: 动作平滑

本示例介绍如何将动作文件进行平滑处理

涉及到的函数:
csv_process.smooth_amplitude_limit 将动作文件进行平滑处理
"""

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

import csv_process
import robot_info

XML_PATH = Path(__file__).resolve().parent / "g1_29dof.xml"
CSV_PATH = Path(__file__).resolve().parent / "dance2.csv"
CSV_PATH_SAVE = Path(__file__).resolve().parent / "dance2_smooth.csv"

robot_info.get_robot_info_xml(XML_PATH)

motion = csv_process.file_load(CSV_PATH)

motion_smooth = csv_process.smooth_amplitude_limit(motion, 1282, 1750, [22,23,24,25,26,27,28,29,30,31,32,33,34,35], 0.025)

"""
参数说明：

motion 代表的是要处理的动作对应的变量
1282 和 1750 代表要处理1282和1750帧之间的动作。如果关节在第1000帧处发生了跳变，则应该选择950和1050.确保区间足够大。
[22,23,24,25,26,27,28,29,30,31,32,33,34,35]代表要处理列(可对照1_robot.py中的关节顺序进行查看)，由于关节22-35是手臂的关节，所以需要进行平滑处理（不要对[3,4,5,6]这里面的四元数进行使用！！！）
0.025代表平滑处理时两帧之间的最大限制。参数大小根据FPS进行调整。FPS越大，则两帧之间的最大限制越小，反之越大

"""

csv_process.file_save(motion_smooth, CSV_PATH_SAVE)

"""
在此之后可以分别用预览器观察平滑处理前和平滑处理后的效果
"""