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

def read(p):
    return p.read_text(encoding="utf-8")

def load():
    result = []
    for folder in sorted((ROOT / "courses").iterdir()):
        if not folder.is_dir():
            continue
        if folder.name not in PUBLIC_COURSES or folder.is_symlink():
            raise ValueError("存在未核准公开的课程目录，已停止构建")
        d = tomllib.loads(read(folder / "course.toml"))
        if d["id"] != folder.name or not re.fullmatch("[a-z0-9-]+",d["id"]):
            raise ValueError(folder)
        labs = folder / "labs.toml"
        d["labs"] = tomllib.loads(read(labs))["lab"] if labs.exists() else []
        if bool(d["labs"]) != (d["level"] == "实验指南"):
            raise ValueError("检查课程级别 "+d["id"])
        result.append(d)
    return sorted(result,key=lambda d:(not bool(d["labs"]),d["id"]!="rf", ["大一上","大一下","大二上","大二下","大三上","大三下","大四"].index(d["semester"]),d["id"]))

def render():
    out = {}
    data = load()
    n = sum(len(d["labs"]) for d in data)
    home = f"""# 大学读不了一点

西南交通大学电子信息工程 · 2022 级个人学习记录，非学校官方资料。学期按个人修读记录排列，课程设置可能变化。

**{len(data)} 个课程与专题 · {n} 份实验指引**。第一次来可以先读 [通信电路](courses/rf/README.md) 或 [通信原理](courses/comm/README.md)。其他课程从学习提纲开始。

## 怎么用

- 在 GitHub 阅读时直接点课程名。每个实验都给出操作、核对方法和排错提示。
- 下载项目后，解压并用浏览器打开 [index.html](index.html)，搜索课程或调节实验参数。无需联网，网页曲线由公式生成。
- 课程页提到的旧工程只用于说明版本和已知问题。这里没有原始作业、模型文件或软件安装包，也没有对旧工程作运行承诺。

## 课程目录

| 学期 | 课程 | 工具或主题 | 内容 |
|---|---|---|---|
"""
    for d in data:
        k, name, labs = d["id"], d["name"], d["labs"]
        count = str(len(labs))+" 个实验" if labs else "学习提纲"
        home += f"| {d['semester']} | [{name}](courses/{k}/README.md) | {d['tools']} | {count} |\n"
        path = "courses/"+k+"/"
        guide = f"""[返回总目录](../../README.md)

# {name}

{d['cohort']} · {d['semester']} · {d['category']} · {d['tools']}

**学习主题**　{d['topics']}

## 从哪里开始

{d['start']}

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
        out[path+"README.md"] = guide
    out["README.md"] = home + """
## 一起补充

先读 [贡献方式](CONTRIBUTING.md) 和 [整理规范](AGENTS.md)。更正课程变化时请标明年级、学期和证据。仅提交有权分享且已清理个人信息的内容。

## 整理方法参考

- [HITSZ OpenAuto 课程模板](https://github.com/HITSZ-OpenAuto/course-template) 和 [浙江大学课程攻略](https://github.com/QSCTech/zju-icicles) 提供了课程组织和共同维护的思路。
- [MathWorks 教学实验室](https://github.com/MathWorks-Teaching-Resources/Virtual-Controls-Laboratory) 与 [Diátaxis](https://diataxis.fr/) 提供了实验导航和文档组织思路。

## 使用说明

当前为 v0.1 预览版，尚未指定代码及文档的开放许可。参考项目的许可不自动适用于本项目。没有收录同学投稿或付费资料。
"""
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
        if d["labs"]:
            permitted.add("courses/"+d["id"]+"/labs.toml")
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
    print(f"{len(load())} courses, {len(output)} generated files. Links and allowlist checked.")

if __name__=="__main__":
    main()
