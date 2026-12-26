"""读取矩阵加法练习的控制台输出，独立核对数值、维度和原地加法。"""
import math
from pathlib import Path
import re
import sys


def parse(text):
    """按行识别 a、b、c、d = a + b、a += b、e = a + c 六个区段。"""
    headers = {"a": "a", "b": "b", "c": "c", "d=a+b": "sum", "a+=b": "update", "e=a+c": "mismatch"}
    blocks = {}
    key = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        tag = re.sub(r"\s+", "", line).rstrip(":：").lower()
        if tag in headers:
            key = headers[tag]
            if key in blocks:
                raise ValueError(f"标题重复 {tag}")
            blocks[key] = []
        elif key == "mismatch":
            blocks[key].append(line)
        elif key:
            values = [float(v) for v in line.split()]
            if any(not math.isfinite(v) for v in values):
                raise ValueError("有无效数值")
            blocks[key].append(values)
    if list(blocks) != list(headers.values()):
        raise ValueError("缺少标题，需按示例顺序输出六个区段")
    return blocks


def verify(text):
    blocks = parse(text)

    def shape(key):
        rows = blocks[key]
        if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
            raise ValueError(f"矩阵 {key} 为空或行长不同")
        return len(rows), len(rows[0])

    dims = shape("a")
    if shape("b") != dims or shape("c") == dims:
        raise ValueError("练习要求 a 与 b 同形，c 与 a 维度不同")
    for key in ("sum", "update"):
        if shape(key) != dims:
            raise ValueError(f"{key} 输出维度有误")
        for i, row in enumerate(blocks[key]):
            for j, actual in enumerate(row):
                reference = blocks["a"][i][j] + blocks["b"][i][j]
                if not math.isclose(actual, reference, rel_tol=1e-5, abs_tol=1e-8):
                    raise ValueError(f"{key} 第 {i+1} 行第 {j+1} 列应为 {reference:g}，读到 {actual:g}")
    mismatch = " ".join(blocks["mismatch"])
    if len(blocks["mismatch"]) != 1 or not re.search(r"不相同|不匹配|无法相加|维度不同|mismatch|incompatible|invalid|different size", mismatch, re.I):
        raise ValueError("未看到形状不匹配的错误提示")
    return dims


EXAMPLE = """a:
1.5 3
b:
2 0.25
c:
1
d = a + b:
3.5 3.25
a += b:
3.5 3.25
e = a + c:
size mismatch
"""

if __name__ == "__main__":
    if len(sys.argv) > 2:
        sys.exit("用法 python check_matrix.py [output.txt]")
    if len(sys.argv) == 1:
        print("用以下示例自检。传入 UTF-8 的控制台输出文件即可检查自己的结果。")
        print(EXAMPLE)
        data = EXAMPLE
    else:
        data = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
    try:
        h, w = verify(data)
    except ValueError as err:
        sys.exit(str(err))
    print(f"{h} × {w} 的两次加法结果吻合，并发现维度不符提示。此检查只核对文本。")
