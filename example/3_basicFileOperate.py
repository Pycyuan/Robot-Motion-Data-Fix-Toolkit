"""
示例3: 基本文件操作

本示例介绍基本的文件操作，包括加载动作文件，检查动作文件是否符合格式要求，保存动作文件。

涉及到的函数:
csv_process.file_load 加载动作文件，将csv文件里面的内容提取成一个变量赋值给motion。后续对动作的操作都是对这个变量的操作
csv_process.file_format_check 检查动作文件是否符合格式要求. 如果不符合要求的话会报出具体的错误信息(有无表头，列数是否正确，四元数是否合法，关节是否超限等)便于检查。
csv_process.frames_count 查看动作文件的帧数

csv_process.data_cut 截取指定帧的动作
csv_process.change_fps 调整动作文件帧率
csv_process.reverse_motion 将动作倒放

csv_process.file_save 保存动作文件
"""


import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

import csv_process
import robot_info

XML_PATH = Path(__file__).resolve().parent / "g1_29dof.xml"
CSV_PATH = Path(__file__).resolve().parent / "dance5.csv"
CSV_PATH_SAVE = Path(__file__).resolve().parent / "dance5_cutChangeFPSandReverse.csv" # 设置保存动作文件的位置

robot_info.get_robot_info_xml(XML_PATH) #使用某些功能需要先加载机器人模型

motion = csv_process.file_load(CSV_PATH) #加载动作文件，将csv文件里面的内容提取成一个变量赋值给motion。后续对动作的操作都是对这个变量的操作

csv_process.file_format_check(motion) #检查动作文件是否符合格式要求(这里会有一段输出)

print(csv_process.frames_count(motion)) #查看动作文件的帧数

motion2 = csv_process.data_cut(motion, 1000, 5500) #截取动作的第1000帧到第5500帧

motion3 = csv_process.change_fps(motion2, 120, 30) #将动作的fps从120调整为30

motion4 = csv_process.reverse_motion(motion3) #将动作倒放

csv_process.file_save(motion4, CSV_PATH_SAVE) #保存动作文件,将动作保存到同文件夹下的dance5_cutChangeFPSandReverse.csv文件中

"""
在此之后，你可以使用0_viewCSV.py中所说的预览方法查看这个新的动作文件
"""
