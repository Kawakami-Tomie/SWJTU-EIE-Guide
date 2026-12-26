"""比较按交易汇总的仿真记录与用例表。此工具不生成售货机逻辑。"""
import csv
import sys
from pathlib import Path

FIELDS = ["case", "inputs", "dispense", "change_jiao", "balance_jiao"]


def read(path):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != FIELDS:
            raise ValueError(f"{path.name} 列名或顺序不符")
        for row in reader:
            key = row["case"]
            if not key or key in rows or None in row or None in row.values():
                raise ValueError(f"空行字段、重复用例或列数不符 {key!r}")
            sequence = row["inputs"].split()
            if not sequence or any(x not in {"5", "10", "0", "R"} for x in sequence):
                raise ValueError(f"{key} 输入序列有误")
            values = tuple(int(row[field]) for field in FIELDS[2:])
            if min(values) < 0:
                raise ValueError(f"{key} 计数与金额不能为负")
            rows[key] = (sequence, values)
    if not rows:
        raise ValueError("未读取到用例")
    return rows


def check_cases(rows):
    """按金额和投币事件核对测试表。这里不模拟时钟、按键抖动或显示电路。"""
    seen = set()
    for key, (events, expected) in rows.items():
        balance = sales = change = 0
        for event in events:
            seen.add((balance, event))
            if event == "R":
                balance = 0
            else:
                balance += int(event)
                if balance >= 15:
                    sales += 1
                    change += balance - 15
                    balance = 0
        if (sales, change, balance) != expected:
            raise ValueError(f"{key} 的预期汇总与交易规则不符")
    required = {(b, e) for b in (0, 5, 10) for e in ("0", "5", "10", "R")}
    if required - seen:
        raise ValueError(f"缺少以下余额与事件组合 {sorted(required-seen)}")
    return len(seen)


def compare(expected, observed):
    errors = []
    for key in sorted(set(expected) | set(observed)):
        if key not in observed:
            errors.append(f"{key} 缺少记录")
        elif key not in expected:
            errors.append(f"{key} 未定义的用例")
        elif expected[key][0] != observed[key][0]:
            errors.append(f"{key} 输入序列不同")
        elif expected[key][1] != observed[key][1]:
            errors.append(f"{key} 预期 {expected[key][1]}，记录 {observed[key][1]}")
    return errors


if __name__ == "__main__":
    expected = read(Path(__file__).with_name("cases.csv"))
    count = check_cases(expected)
    print(f"核对了 {len(expected)} 组交易，覆盖 {count} 种余额与输入组合。")
    if len(sys.argv) == 1:
        for key, (inputs, result) in expected.items():
            print(f"{key:12s} {' '.join(inputs):15s} {result}")
        print("以上仅为预期结果。核验记录请运行 python check_trace.py observed.csv")
    elif len(sys.argv) == 2:
        differences = compare(expected, read(Path(sys.argv[1])))
        if differences:
            sys.exit("\n".join(differences))
        print(f"{len(expected)} 组交易汇总与预期一致。仍需核对逐拍波形。")
    else:
        sys.exit("用法 python check_trace.py [observed.csv]")
