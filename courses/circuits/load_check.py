"""对照原分压网络与戴维南等效电路。仅需 Python 3。"""
from math import isclose


def voltages(load):
    if load <= 0:
        raise ValueError("负载电阻须为正数，单位为 Ω")
    # 12 V 经 1 kΩ 接到输出端，输出端已有 2 kΩ 对地，负载接在同一端口。
    vs, r1, r2 = 12.0, 1000.0, 2000.0
    parallel = r2 * load / (r2 + load)
    original = vs * parallel / (r1 + parallel)
    vth, rth = vs * r2 / (r1 + r2), r1 * r2 / (r1 + r2)
    equivalent = vth * load / (rth + load)
    return original, equivalent


if __name__ == "__main__":
    for load, expected in [(1000, 4.8), (2000, 6.0)]:
        a, b = voltages(load)
        assert isclose(a, b) and isclose(b, expected)
        print(f"RL = {load} ohm    Vout = {a:.3f} V    Vth loaded = {b:.3f} V")
