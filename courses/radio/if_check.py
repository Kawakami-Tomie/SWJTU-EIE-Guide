"""调幅超外差接收机频率核算。使用 Python 3，所有输入频率均为 kHz。"""
import argparse
from math import isfinite


def plan(rf, lo, tone, center=465.0, bandwidth=8.0):
    """输入为普通双边带调幅。按理想混频和对称通带检查中心与两个边频。"""
    if not all(isfinite(x) and x > 0 for x in (rf, lo, tone, center, bandwidth)):
        raise ValueError("频率与带宽须为正的有限数")
    mid = abs(lo - rf)
    if tone >= min(rf, mid) or bandwidth >= 2 * center:
        raise ValueError("本例要求音频低于射频和差频，且通带下限为正")
    low, high = center - bandwidth/2, center + bandwidth/2
    products = tuple(abs(lo - f) for f in (rf - tone, rf, rf + tone))
    image = 2*lo - rf
    return {
        "difference": mid, "sum": lo+rf,
        "image": image if image > 0 else None,
        "passband": (low, high), "products": products,
        "offset": mid-center,
        "fits": min(products) >= low and max(products) <= high,
    }


def report(rf, lo, tone, center=465.0, bandwidth=8.0):
    x = plan(rf, lo, tone, center, bandwidth)
    scale = lambda values: " / ".join(f"{v:g}" for v in values)
    print(f"射频 {rf:g}，本振 {lo:g}，单音 {tone:g}  (kHz)")
    print(f"差频 {x['difference']:g}，和频 {x['sum']:g}，中心偏移 {x['offset']:+g}  (kHz)")
    print("镜像", f"{x['image']:g} kHz" if x["image"] is not None else "无对应的正频率")
    print("按射频下边频、载波、上边频的顺序，混频后为", scale(x["products"]), "kHz")
    print("理想通带", scale(x["passband"]), "kHz",
          "三个分量均在范围内" if x["fits"] else "至少有一个分量超出范围")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("params", nargs="*", type=float, metavar="kHz",
                        help="依次输入射频、本振、单音，可再给出中频中心和带宽")
    args = parser.parse_args()
    if not args.params:
        for case in [(1885,2350,1), (1900,2365,2), (1900,2350,2), (1900,2365,5)]:
            report(*case)
    elif len(args.params) in (3, 5):
        try:
            report(*args.params)
        except ValueError as exc:
            parser.error(str(exc))
    else:
        parser.error("请给出 3 个或 5 个数，例如 python if_check.py 1885 2350 1")
    print("只做频率核算。通带边界按包含端点处理，实际增益和失真需要测量。")
