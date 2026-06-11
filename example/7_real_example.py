"""
实际案例：
在本案例中，两个动作文件都有一些多余的动作以及明显的关节跳变，并且 dance2.csv 文件中的舞蹈动作前后没有站立姿势。本案例的目的是对两个动作文件进行平滑处理，并且把他们两个拼起来，形成一段非常连贯的舞蹈串烧。
灵活使用刚刚说的那些函数可以得到一些很不错的效果。

会介绍一个新函数：
csv_process.concatenate_df_with_interpolation: 将两个动作文件的首尾拼接，并且中间补充指定的帧数进行平滑处理
"""

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

import csv_process
import robot_info

XML_PATH = Path(__file__).resolve().parent / "g1_29dof.xml"
CSV_PATH = Path(__file__).resolve().parent / "dance2.csv"
CSV_PATH_2 = Path(__file__).resolve().parent / "dance5.csv"
CSV_PATH_SAVE = Path(__file__).resolve().parent / "dance_save.csv"

# 加载机器人的模型信息
robot_info.get_robot_info_xml(XML_PATH)

# 加载动作文件
motion = csv_process.file_load(CSV_PATH)
motion_2 = csv_process.file_load(CSV_PATH_2)

# 提取关键的动作
dance1 = csv_process.data_cut(motion, 97, 2259)
dance2 = csv_process.data_cut(motion_2, 1000, 5500)
stand_frame = csv_process.data_cut(motion_2, 998, 1000) # 使用剪切函数在motion_2中截取两帧站立的姿势

# 对文件中的跳变进行处理
dance1_smooth = csv_process.smooth_amplitude_limit(dance1, 1282-97, 1750-97, [19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35], 0.025)
dance2_smooth = csv_process.smooth_amplitude_limit(dance2, 1072-1000, 5380-1000, [19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35], 0.05)

# 将不同的动作进行对齐拼接，然后分开
part1 = csv_process.concatenate_df_with_align(dance2_smooth, dance1_smooth)
part2 = csv_process.concatenate_df_with_align(part1, stand_frame)

dance1_smooth_aligned = csv_process.data_cut(part1, 5500-1000, 2259-97+5500-1000)
stand_frame_aligned = csv_process.data_cut(part2, 2259-97+5500-1000, 2259-97+5500-1000 + 2)

# 将不同的动作文件中间进行插值平滑，拼接在一起
part3 = csv_process.concatenate_df_with_interpolation(dance2_smooth, dance1_smooth_aligned, 20)
part4 = csv_process.concatenate_df_with_interpolation(part3, stand_frame_aligned, 40)

# 对齐整个动作，进行高度offset之后，然后保存
part_aligned = csv_process.align_data(part4, None)

motion_save = csv_process.change_fps(part_aligned, 120, 30)
# motion_save = csv_process.foot_offset(part_aligned, -0.05)

csv_process.file_save(motion_save, CSV_PATH_SAVE)

"""
提示:
如果不同的舞蹈动作高度不一样的话，当然可以对每一块舞蹈动作进行高度offset之后然后再拼接

效果: 
操作完成之后可以实现不同的舞蹈动作去掉了多余的动作之后，自然地拼接在一起，并且不会出现跳变，以及首尾加入了站立姿势
"""