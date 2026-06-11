"""
示例1: 加载一个机器人的xml模型并且查看机器人的关节数量, 关节顺序以及关节上下限。用于不同机器人在retarget之前进行标定。

涉及到的函数:
robot_info.get_robot_info_xml 加载机器人的xml模型, 输入机器人模型文件的路径, 将机器人的模型的信息的变量赋值给一个变量 model 
robot_info.show_robot_info 输出机器人关节数量，关节顺序和上下限制的信息，便于retarget的查看

*本示例已经对xml文件进行了测试，对于urdf文件是同样的用法。
"""


import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

import robot_info

XML_PATH = Path(__file__).resolve().parent / "g1_29dof.xml"

model = robot_info.get_robot_info_xml(XML_PATH) #输入机器人xml文件的路径，将机器人的模型的信息的变量赋值给一个变量 model 

robot_info.show_robot_info(model) #输出机器人关节数量，关节顺序和上下限制的信息，便于retarget的查看