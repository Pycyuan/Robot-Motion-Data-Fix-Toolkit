"""
示例2: 四元数运算函数

本示例介绍常用的四元数计算的工具，便于retarget的标定。

四元数格式说明：

在LAFAN格式下的csv动作文件中的四元数是 xyzw 顺序，在GMR的ikmap中的标定的顺序是 wxyz 顺序，在这里使用的是xyzw顺序（../csv_process.py中line 132），如果使用这里的工具进行标定的话，请提前进行转化。

涉及到的函数:
csv_process._quat_multiply 计算两个四元数的乘积
csv_process._quat_inv 计算一个四元数的逆
csv_process._yaw_decompose_quaternion 将一个四元数 q 分解，使得 q = (0,0,z1,w1) * (x2,y2,0,w2)。仅输出前面的那个四元数。
csv_process.quaternion_interpolation 在两个相邻四元数之间做球面插值，插入指定的点的数量（不含两端）。
"""

import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_DIR))

import csv_process
import numpy as np

quat1 = np.array([0., 0., 0.7071, 0.7071]) # 绕z轴正向转90度
quat2 = np.array([0.7071, 0., 0., 0.7071]) # 绕x轴正向转90度

quat3 = csv_process._quat_multiply(quat1, quat2) # 先绕z轴转90度，再绕x轴转90度

print("两个四元数相乘结果: ", quat3) # 输出结果为 [0.5, 0.5, 0.5, 0.5]

quat4 = csv_process._quat_inv(quat1) # 计算quat1的逆
print("逆结果: ", quat4)
test =  csv_process._quat_multiply(quat4, quat1) # 测试逆是否正确
print("四元数的逆 * 原四元数结果: ", test) # 输出结果为 [0., 0., 0., 1.]

quat5 = csv_process._yaw_decompose_quaternion(quat3) # 将quat3分解为两个四元数，使得 quat3 = (0,0,z1,w1) * (x2,y2,0,w2)。仅输出前面的那个四元数。
print("分解结果: ", quat5) # 输出结果为 [0., 0., 0.7071, 0.7071]

print("四元数球面插值结果: ", csv_process.quaternion_interpolation(quat1, quat2, 10)) # 在quat1和quat2中作四元数球面插值，插入10个点，并且打印结果