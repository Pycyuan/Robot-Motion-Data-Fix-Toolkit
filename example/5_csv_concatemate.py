"""
示例5: 动作文件拼接

本示例介绍如何将两个动作文件拼接在一起

涉及到的函数:
csv_process.concatenate_df 将两个动作文件简单地拼接在一起
csv_process.concatenate_df_with_align 将两个动作文件的首尾进行对齐后拼接在一起
"""
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

import csv_process
import robot_info

XML_PATH = Path(__file__).resolve().parent / "g1_29dof.xml"
CSV_PATH_1 = Path(__file__).resolve().parent / "dance5.csv"
CSV_PATH_2 = Path(__file__).resolve().parent / "dance2.csv"
CSV_PATH_CONCAT = Path(__file__).resolve().parent / "dance_concat1.csv"
CSV_PATH_CONCAT2 = Path(__file__).resolve().parent / "dance_concat2.csv"
robot_info.get_robot_info_xml(XML_PATH)

motion1 = csv_process.file_load(CSV_PATH_1)
motion2 = csv_process.file_load(CSV_PATH_2)

motion3 = csv_process.data_cut(motion1, 1000, 5500) 

motion4 = csv_process.data_cut(motion2, 97, 2178)

motion_concat1 = csv_process.concatenate_df(motion3, motion4) # 将两个动作文件简单地拼接在一起

csv_process.file_save(motion_concat1, CSV_PATH_CONCAT)

motion_concat2 = csv_process.concatenate_df_with_align(motion3, motion4) # 将两个动作文件的首尾进行对齐后拼接在一起

csv_process.file_save(motion_concat2, CSV_PATH_CONCAT2)

"""
在此之后可以分别用预览器观察两种拼接方式的效果
"""