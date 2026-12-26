# 大学读不了一点

西南交通大学电子信息工程 · 2022 级个人学习记录，非学校官方资料。学期按个人修读记录排列，课程设置可能变化。

**21 个课程与专题 · 72 组学习任务 · 14 个互动实验 · 7 个练习文件**

## 从手头的问题开始

| 想做什么 | 从哪里开始 | 怎样核对 |
|---|---|---|
| 第一次读电路图 | [电路基础](courses/circuits/README.md) → [模拟电子技术](courses/analog/README.md) | 用两组负载核对端口电压，再看示波器读数 |
| 调通一个收发系统 | [通信电路](courses/rf/README.md) → [调幅发射机与超外差接收机](courses/radio/README.md) | 从载波、本振一路核到中频和检波输出 |
| 读懂通信曲线 | [信号与系统](courses/signals/README.md) → [通信原理](courses/comm/README.md) | 核对频谱零点、采样间隔和误码率横轴 |
| 调试售货机课设 | [数字电子技术](courses/digital/README.md) → [饮料自动贩卖机](courses/vending/README.md) | 用投币、复位、找零等 12 组用例查交易汇总 |
| 恢复旧代码工程 | [程序设计基础](courses/cpp/README.md) → [软件设计综合实验](courses/qt/README.md) | 先找编译入口，再配对窗口类和界面文件 |

**[在线打开互动学习指南](https://kawakami-tomie.github.io/SWJTU-EIE-Guide/)**　·　[通信电路实验](https://kawakami-tomie.github.io/SWJTU-EIE-Guide/#rf/0)　·　[通信原理实验](https://kawakami-tomie.github.io/SWJTU-EIE-Guide/#comm/0)

## 使用方法

- 课程按个人修读学期排列。每页都有准备条件、学习任务、检查方法和相关课程。
- 下载项目后，解压并用浏览器打开 [index.html](index.html)，搜索课程或调节实验参数。无需联网，网页曲线由公式生成。
- 下面的练习均为独立示例。原始作业、工程与软件安装包不随指南分发。原工程的核验范围见各课说明。

## 独立练习文件

| 课程 | 文件 | 使用方法 |
|---|---|---|
| 电路基础 | [load_check.py](courses/circuits/load_check.py) | 运行 python load_check.py，比较两组负载下的原电路与等效电路电压。 |
| 软件设计综合实验 | [check_matrix.py](courses/qt/check_matrix.py) | 先运行 python check_matrix.py 查看输出格式。将自己的矩阵加法输出保存为 UTF-8 文件，再运行 python check_matrix.py output.txt 核对两次加法和维度错误提示。 |
| 信号与系统 | [pulse_null.m](courses/signals/pulse_null.m) | 在 MATLAB 当前目录执行 pulse_null。用同一采样率比较 2、4、8 ms 脉冲的第一个正频率零点。 |
| 饮料自动贩卖机 | [cases.csv](courses/vending/cases.csv) | 12 组交易的预期结果。每行独立从零余额开始，5 和 10 表示投币角数，0 为空闲，R 为复位。后三列依次为累计出货次数、累计找零角数和最终余额角数。 |
| 饮料自动贩卖机 | [check_trace.py](courses/vending/check_trace.py) | 将仿真汇总另存为同列名的 observed.csv，运行 python check_trace.py observed.csv。不传参数时，核验 3 种余额与 4 种输入的全部组合，再显示预期值。 |
| 自动控制原理 | [step_time.m](courses/control/step_time.m) | 在 MATLAB 当前目录执行 step_time。用欧拉法与解析解对照，检查三个时间常数下的响应。 |
| 调幅发射机与超外差接收机 | [if_check.py](courses/radio/if_check.py) | 运行 python if_check.py 比较四组条件。也可执行 python if_check.py 1885 2350 1，三个数依次为射频、本振和单音频率，单位均为 kHz。 |

## 课程目录

| 学期 | 课程 | 工具或主题 | 内容 |
|---|---|---|---|
| 大一下 | [程序设计基础](courses/cpp/README.md) | C++ | 7 组任务 |
| 大二上 | [模拟电子技术](courses/analog/README.md) | Multisim | 7 组任务 |
| 大二上 | [电路基础](courses/circuits/README.md) | Multisim | 3 组任务 · 1 个练习文件 |
| 大二上 | [数据结构与算法](courses/data/README.md) | C++ | 5 组任务 |
| 大二下 | [数字电子技术](courses/digital/README.md) | Quartus · Verilog | 4 组任务 |
| 大二下 | [信息论与编码](courses/info/README.md) | 手算 · 概率 | 2 组任务 |
| 大二下 | [电子测量技术](courses/measure/README.md) | LabVIEW | 3 组任务 |
| 大二下 | [软件设计综合实验](courses/qt/README.md) | Qt · C++ | 5 组任务 · 1 个练习文件 |
| 大二下 | [信号与系统](courses/signals/README.md) | MATLAB | 5 组任务 · 1 个练习文件 |
| 大二下 | [饮料自动贩卖机](courses/vending/README.md) | Verilog · Quartus | 3 组任务 · 2 个练习文件 |
| 大三上 | [通信原理](courses/comm/README.md) | MATLAB · Simulink | 3 组任务 · 8 个实验 |
| 大三上 | [自动控制原理](courses/control/README.md) | MATLAB | 2 组任务 · 1 个练习文件 |
| 大三上 | [微机原理](courses/micro/README.md) | 8086 · Proteus | 2 组任务 |
| 大三上 | [电机拖动](courses/motor/README.md) | 电机学 | 2 组任务 |
| 大三上 | [传感器网络](courses/sensors/README.md) | 传感器 · 数据分析 | 2 组任务 |
| 大三下 | [嵌入式系统](courses/embedded/README.md) | STM32 · FreeRTOS | 5 组任务 |
| 大三下 | [智能控制](courses/intelligent/README.md) | MATLAB · 路径数据 | 2 组任务 |
| 大三下 | [计算机网络](courses/net/README.md) | Socket · eNSP | 2 组任务 |
| 大三下 | [调幅发射机与超外差接收机](courses/radio/README.md) | Multisim | 3 组任务 · 1 个练习文件 |
| 大三下 | [铁路信息系统](courses/rail/README.md) | UML | 2 组任务 |
| 大三下 | [通信电路](courses/rf/README.md) | Multisim | 3 组任务 · 6 个实验 |

## 一起补充

先读 [贡献方式](CONTRIBUTING.md) 和 [整理规范](AGENTS.md)。更正课程变化时请标明年级、学期和证据。仅提交有权分享且已清理个人信息的内容。

## 整理方法参考

- [HITSZ OpenAuto 课程模板](https://github.com/HITSZ-OpenAuto/course-template) 和 [浙江大学课程攻略](https://github.com/QSCTech/zju-icicles) 提供了课程组织和共同维护的思路。
- [MathWorks 教学实验室](https://github.com/MathWorks-Teaching-Resources/Virtual-Controls-Laboratory) 与 [Diátaxis](https://diataxis.fr/) 提供了实验导航和文档组织思路。

## 使用说明

当前为课程指南预览版，尚未指定代码及文档的开放许可。参考项目的许可不自动适用于本项目。没有收录同学投稿或付费资料。
