"""Build from reviewed in-repo text only. Python 3.11+, no dependencies."""
import re, json, sys, tomllib, argparse
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
# Only these course directories have been approved for the public guide.
PUBLIC_COURSES = frozenset("""
analog circuits comm control cpp data digital embedded info intelligent
measure micro motor net qt radio rail rf sensors signals vending
""".split())

# Independent exercises reviewed separately from source materials.
PRACTICE = {
    "circuits": {"load_check.py"},
    "control": {"step_time.m"},
    "signals": {"pulse_null.m"},
    "vending": {"cases.csv", "check_trace.py"},
    "qt": {"check_matrix.py"},
    "radio": {"if_check.py"},
}
TERMS = ["大一上", "大一下", "大二上", "大二下", "大三上", "大三下", "大四"]


def read(p):
    return p.read_text(encoding="utf-8")

def load():
    result = []
    for folder in sorted((ROOT / "courses").iterdir()):
        if not folder.is_dir():
            continue
        if folder.name not in PUBLIC_COURSES or folder.is_symlink():
            raise ValueError("存在未核准公开的课程目录，已停止构建")
        if (folder / "course.toml").is_symlink() or (folder / "labs.toml").is_symlink():
            raise ValueError("配置文件不能使用符号链接")
        d = tomllib.loads(read(folder / "course.toml"))
        if d["id"] != folder.name or not re.fullmatch("[a-z0-9-]+",d["id"]):
            raise ValueError(folder)
        labs = folder / "labs.toml"
        d["labs"] = tomllib.loads(read(labs))["lab"] if labs.exists() else []
        if bool(d["labs"]) != (d["level"] == "实验指南"):
            raise ValueError("检查课程级别 "+d["id"])
        guide = d["guide"]
        if not guide["units"] or any(len(row) != 3 or not all(row) for row in guide["units"]):
            raise ValueError("核对学习主题 " + d["id"])
        related = guide["related"]
        if not set(related) <= PUBLIC_COURSES - {d["id"]} or len(set(related)) != len(related):
            raise ValueError("关联课程有误 " + d["id"])
        files = [f for f, _ in guide.get("files", [])]
        if set(files) != PRACTICE.get(d["id"], set()) or len(files) != len(set(files)):
            raise ValueError("自测文件与审核清单不匹配 " + d["id"])
        result.append(d)
    if {d["id"] for d in result} != PUBLIC_COURSES:
        raise ValueError("课程与公开名单不一致")
    return sorted(result, key=lambda d: (TERMS.index(d["semester"]), d["id"]))

def render():
    out = {}
    data = load()
    n = sum(len(d["labs"]) for d in data)
    labels = {d["id"]: d["name"] for d in data}
    n_units = sum(len(d["guide"]["units"]) for d in data)
    n_files = sum(len(d["guide"].get("files", [])) for d in data)
    home = f"""# 大学读不了一点

西南交通大学电子信息工程 · 2022 级个人学习记录，非学校官方资料。学期按个人修读记录排列，课程设置可能变化。

**{len(data)} 个课程与专题 · {n_units} 组学习任务 · {n} 个互动实验 · {n_files} 个练习文件**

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
"""
    for d in data:
        for file, desc in d["guide"].get("files", []):
            home += f"| {d['name']} | [{file}](courses/{d['id']}/{file}) | {desc} |\n"
    home += """
## 课程目录

| 学期 | 课程 | 工具或主题 | 内容 |
|---|---|---|---|
"""
    for d in data:
        k, name, labs = d["id"], d["name"], d["labs"]
        refs = d["guide"]
        count = f'{len(refs["units"])} 组任务'
        if labs:
            count += f" · {len(labs)} 个实验"
        if refs.get("files"):
            count += f' · {len(refs["files"])} 个练习文件'
        home += f"| {d['semester']} | [{name}](courses/{k}/README.md) | {d['tools']} | {count} |\n"
        path = "courses/"+k+"/"
        guide = f"""[返回总目录](../../README.md)

# {name}

{d['cohort']} · {d['semester']} · {d['category']} · {d['tools']}

**学习主题**　{d['topics']}

## 从哪里开始

{d['start']}

{refs['prepare']}

## 任务与检查方法

| 主题 | 动手做 | 结果怎么判断 |
|---|---|---|
"""
        for unit in refs["units"]:
            guide += "| " + " | ".join(s.replace("|", "&#124;") for s in unit) + " |\n"
        if refs.get("files"):
            guide += "\n## 独立练习文件\n\n在本课程目录运行。使用自己的观测记录时，保留原始输入和单位。\n\n"
            for filename, note in refs["files"]:
                guide += f"- [{filename}]({filename})　{note}\n"
        guide += f"""
## 动手练习

{d['task']}

## 自查

{d['check']}
"""
        if labs:
            guide += "\n## 实验指南\n\n以下为独立教学练习。可在离线首页同名实验中调节参数。所列原工程仅做静态核对，未随指南分发。\n\n"
        for i, x in enumerate(labs,1):
            idx = f"{i:02}"
            code = f"{k}-{idx}"
            if not (x["min"] <= x["initial"] <= x["max"] and x["step"]>0):
                raise ValueError(code)
            guide += f"- [{idx}　{x['title']}](labs/{idx}.md)　{x['goal']}\n"
            prev = f"[上一讲]({i-1:02}.md)" if i>1 else ""
            nxt = f"[下一讲]({i+1:02}.md)" if i<len(labs) else ""
            out[path+"labs/"+idx+".md"] = f"""[返回{name}](../README.md)　{prev}　{nxt}

# {idx}　{x['title']}

{x['goal']}

## 准备

{x['setup']}

离线实验页可调节 **{x['knob']}**，范围 {x['min']} 至 {x['max']}，初始值 {x['initial']}。以下数值按示例条件计算。

## 跟着做

1. {x['first']}
2. {x['second']}
3. {x['third']}

## 怎样核对

{x['result']}

## 结果不对时

{x['fix']}

## 为什么

{x['why']}

## 自己试一次

{x['think']}

> 工程备注　{x['status']} 原始工程未分发，未做运行验证。
"""
        if refs.get("evidence"):
            guide += "\n## 资料核对说明\n\n" + refs["evidence"] + "\n"
        links = [f"[{labels[j]}](../{j}/README.md)" for j in refs["related"]]
        guide += "\n## 接着读\n\n" + "　·　".join(links) + "\n"
        out[path+"README.md"] = guide
    out["README.md"] = home + """
## 一起补充

先读 [贡献方式](CONTRIBUTING.md) 和 [整理规范](AGENTS.md)。更正课程变化时请标明年级、学期和证据。仅提交有权分享且已清理个人信息的内容。

## 整理方法参考

- [HITSZ OpenAuto 课程模板](https://github.com/HITSZ-OpenAuto/course-template) 和 [浙江大学课程攻略](https://github.com/QSCTech/zju-icicles) 提供了课程组织和共同维护的思路。
- [MathWorks 教学实验室](https://github.com/MathWorks-Teaching-Resources/Virtual-Controls-Laboratory) 与 [Diátaxis](https://diataxis.fr/) 提供了实验导航和文档组织思路。

## 使用说明

当前为课程指南预览版，尚未指定代码及文档的开放许可。参考项目的许可不自动适用于本项目。没有收录同学投稿或付费资料。
"""
    for k, files in PRACTICE.items():
        for file in files:
            exercise = ROOT/"courses"/k/file
            if exercise.is_symlink() or not exercise.is_file():
                raise ValueError("缺少独立练习或指向外部文件")
    # Keep exercises usable even when the site hosts only index.html.
    for d in data:
        d["exercises"] = {
            file: read(ROOT/"courses"/d["id"]/file)
            for file in sorted(PRACTICE.get(d["id"], ()))
        }
    page = read(ROOT/"tools/template.html")
    out["index.html"] = page.replace("/*__WAVE__*/",read(ROOT/"tools/waves.js")).replace("/*__CATALOG__*/",json.dumps(data,ensure_ascii=False).replace("<",r"\u003c"))
    return out

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    output = render()
    for filename,content in output.items():
        path = ROOT/filename
        if args.check:
            if not path.is_file() or read(path)!=content:
                raise ValueError("需重新构建 "+filename)
        else:
            path.parent.mkdir(exist_ok=True,parents=True)
            path.write_text(content, encoding="utf-8",newline="\n")
    manual = {"AGENTS.md","CONTRIBUTING.md",".gitignore","tools/template.html","tools/waves.js","tools/build.py","tools/test.cjs","tools/browser-test.cjs"}
    permitted = manual | set(output)
    for d in load():
        permitted.add("courses/"+d["id"]+"/course.toml")
        for file in PRACTICE.get(d["id"], set()):
            permitted.add("courses/"+d["id"]+"/"+file)
        if d["labs"]:
            permitted.add("courses/"+d["id"]+"/labs.toml")
    for name in permitted:
        if not (ROOT/name).is_file():
            raise ValueError("缺少文件 " + name)
    for p in ROOT.rglob("*"):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(".git/"): continue
        if p.is_symlink() or (p.is_file() and rel not in permitted):
            raise ValueError("未列入清单 "+rel)
        if not p.is_file(): continue
        txt = read(p)
        if re.search(r"(?<!\d)20[12]\d{7}(?!\d)|(?i:[a-z]:[\\/]users[\\/])|(?<!\d)1[3-9]\d{9}(?!\d)|[\w.+-]+@[\w.-]+\.[a-z]+",txt):
            raise ValueError("疑似个人信息 "+rel)
        if p.suffix==".md":
            for ref in re.findall(r'\]\(([^)]+)\)',txt):
                if ref.startswith("https://"): continue
                target = (p.parent/unquote(ref.split("#")[0])).resolve()
                if not target.is_relative_to(ROOT) or not target.is_file():
                    raise ValueError(f"{rel} -> {ref}")
    print(f"{len(load())} courses, {len(output)} generated, {len(permitted)} files checked.")

if __name__=="__main__":
    main()
