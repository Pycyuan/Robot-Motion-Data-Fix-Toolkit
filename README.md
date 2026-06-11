# 动作数据处理工具包

## 环境配置

代码已在 Ubuntu 24.04 上测试通过。

```bash
conda create -n data_fix_tools python=3.10 -y
conda activate data_fix_tools
pip install -r requirements.txt
conda install -c conda-forge pinocchio
```

## 效果预览

在 `example/` 中有原始csv文件 `example/dance2.csv` 与 `example/dance5.csv` 文件。`example/dance_save.csv`文件是在使用前两个csv文件使用了 `example/7_real_example.py` 进行了修理，详细的修理内容见 `example/7_real_example.py`开头。在`tools/`下使用命令:

```bash
conda activate data_fix_tools 
cd example
python 0_viewCSV.py --csv_path dance2.csv --fps 120
```

以及
```bash
python 0_viewCSV.py --csv_path dance5.csv --fps 120
```

以及
```bash
python 0_viewCSV.py --csv_path dance_save.csv --fps 30
```

分别查看这三个动作数据，以得知修改的效果。

## 功能

### 1. 动作预览器: 

基于mujoco的预览器，在保留很多十分好用的功能(**可拖动进度条功能，视角转换与缩放，帧率与倍速设置，暂停以及播放功能等**)的同时做到十分的**轻量**以及**迅速**。

### 2. 动作修理工具: 

全面的，十分简单易上手的工具，包括但不限于：

1. 基础的文件处理(文件导入，格式检查，文件保存等)

2. 基础的操作(动作裁剪，简单拼接，fps调整，倒放等)

3. 对齐操作(整体动作的平移以及旋转，两个动作的拼接时位置和姿态的对齐等)

4. 平滑处理(对跳变数据进行平滑处理，以及插值拼接等)

并且在`tools/examples`包括了很详细的使用案例。初学者可以依次按照顺序学习`example/`下的`.py`文件的内容(如果你不做retarget的标定，可以跳过第2部分)。

### 3. 动作修理工具函数详细介绍以及在example下的索引

#### 文件操作类

```python

def file_load(path: PathLike) -> pd.DataFrame:

```
功能: 解析csv文件，将csv文件中的数据储存到一个变量中

案例位置：`example/3_basicFileOperate.py`


```python

def file_format_check(df: pd.DataFrame) -> bool:

```
功能: 检查csv格式，如果不符合的话会报出可能的原因

案例位置：`example/3_basicFileOperate.py`

```python

def frames_count(df: pd.DataFrame) -> int:

```

功能: 获取csv文件的帧数

案例位置：`example/3_basicFileOperate.py`

```python

def file_save(df: pd.DataFrame, path: PathLike) -> None:

```

功能: 保存动作文件

案例位置：`example/3_basicFileOperate.py`

#### 基础数据操作类

```python

def data_cut(df: pd.DataFrame, start_frame: int, end_frame: int) -> pd.DataFrame:

```

功能: 截取csv文件的指定帧到指定帧的内容

案例位置：`example/3_basicFileOperate.py`

```python

def change_fps(
    df: pd.DataFrame, src_fps: float, dst_fps: float
) -> pd.DataFrame:

```

功能: 调整动作文件帧率

案例位置：`example/3_basicFileOperate.py`

```python

def reverse_motion(df: pd.DataFrame) -> pd.DataFrame:

```

功能: 将动作文件倒放

案例位置：`example/3_basicFileOperate.py`

```python

def foot_offset(df: pd.DataFrame, bias: float) -> pd.DataFrame:

```

功能: 调整高度，用于处理浮空以及穿模问题

案例位置：`example/4_data_alignment.py`

```python

def align_data(df1: pd.DataFrame, df2: pd.DataFrame | None) -> pd.DataFrame:

```

功能: 将动作 df1 的初始帧对齐和 df2 的末尾帧，使得 df1 的初始帧 root 的 x y 位置以及 yaw 姿态与 df2 的末尾帧相同，以实现实现动作的无缝拼接。如果 df2 的位置填 `None`,则将 df1 平移至0位置以及旋转至0姿态（对 BeyondMimic 和 SONIC 算法这样需要全局姿态的运控算法很有用）。

案例位置：`example/4_data_alignment.py`

```python

def align_data_with_height(df1: pd.DataFrame, df2: pd.DataFrame | None) -> pd.DataFrame:

```

功能: 在 `align_data` 的基础上同样对高度进行对齐（慎用，一般用`foot_offset代替`）

#### 动作拼接类

```python

def concatenate_df(df1: pd.DataFrame, df2: pd.DataFrame) -> pd.DataFrame:

```

功能: 将两个动作进行拼接(df1在前df2在后)

案例位置: `example/5_csv_concatemate.py`

```python

def concatenate_df_with_align(df1: pd.DataFrame, df2: pd.DataFrame) -> pd.DataFrame:

```

功能: 将两个动作位置姿态对齐之后进行拼接(df1在前df2在后)

案例位置: `example/5_csv_concatemate.py`

```python

def concatenate_df_with_interpolation(
    df1: pd.DataFrame,
    df2: pd.DataFrame,
    inserts: int,
) -> pd.DataFrame:

```

功能: 将两个动作进行拼接，在链接出加入 `inserts` 数量的帧进行平滑处理

案例位置: `example/7_real_example.py`


#### 动作平滑类

```python
def smooth_amplitude_limit(
    df: pd.DataFrame,
    start_frame: int,
    end_frame: int,
    columns: list[int],
    max_amplitude: float | dict[int, float] | np.ndarray | list[float],
) -> pd.DataFrame:
```
功能: 对动作序列中选中的一段动作中的指定的列进行平滑化处理，使得相邻帧的变化小于 `max_amplitude`

案例位置: `example/6_motion_smooth.py`
