#!/usr/bin/env python3
"""Meryu Tern 主题构建脚本：把共享色板映射为 omp JSON 与 Observatory CSS。

运行：uv run --no-project python scripts/build.py
产物：themes/ 下的昼夜主题，由本脚本派生，禁止手改。
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent))

from scripts.identity import art
from scripts.palette import PALETTES, contrast, resolve

NAME = "meryu"
PREVIEW = "meryu-preview"
SCHEMA = "https://raw.githubusercontent.com/can1357/oh-my-pi/main/packages/coding-agent/theme-schema.json"

# omp 只加载 colors 含全部 token 的主题；清单取自 Tern 内置 dark-catppuccin
OMP_TOKENS = 69


def theme(mode: str, spec: dict) -> dict:
    dark = mode == "dark"
    syntax = spec["syntax"]
    highlight = "line" if dark else "ember"
    # Tern 的 JSON 主题共用同一个焦点和选区色，第二个渐变色由 borderAccent 提供。
    colors = {
        "accent": "optic", "border": "rule", "borderAccent": "line", "borderMuted": "well",
        "success": "mint", "error": "seal", "warning": "ember",
        "muted": "inkFaint", "dim": "dim", "text": "ink", "thinkingText": "inkFaint",
        "selectedBg": spec["effects"]["selected"], "userMessageBg": "card" if dark else "chrome",
        "userMessageText": "", "customMessageBg": "well", "customMessageText": "",
        "customMessageLabel": "optic", "toolPendingBg": "card" if dark else "well",
        "toolSuccessBg": "okBg", "toolErrorBg": "badBg", "toolText": "",
        "toolTitle": "lineSoft" if dark else "line", "toolOutput": "inkFaint",
        "mdHeading": "line", "mdLink": "optic", "mdLinkUrl": "inkFaint", "mdCode": "opticSoft",
        "mdCodeBlock": "property", "mdCodeBlockBorder": "rule", "mdQuote": "inkSoft",
        "mdQuoteBorder": "line" if dark else "quoteRule", "mdHr": "rule", "mdListBullet": "line",
        "toolDiffAdded": syntax["inserted"], "toolDiffRemoved": syntax["deleted"],
        "toolDiffContext": "comment", "link": "optic",
        "syntaxComment": syntax["comment"], "syntaxKeyword": syntax["keyword"],
        "syntaxFunction": syntax["function"], "syntaxVariable": syntax["variable"],
        "syntaxString": syntax["string"], "syntaxNumber": syntax["number"],
        "syntaxType": syntax["className"], "syntaxOperator": syntax["operator"],
        "syntaxPunctuation": syntax["punctuation"],
        "thinkingOff": "thinkOff", "thinkingMinimal": "dim" if dark else "thinkMin",
        "thinkingLow": "thinkLow", "thinkingMedium": "optic", "thinkingHigh": "lavender",
        "thinkingXhigh": highlight, "bashMode": "mint", "pythonMode": highlight, "btwMode": "lavender",
        "statusLineBg": "shell", "statusLineSep": "rule", "statusLineModel": "line",
        "statusLinePath": "optic", "statusLineGitClean": "mint", "statusLineGitDirty": "ember",
        "statusLineContext": "inkFaint", "statusLineSpend": "lavender", "statusLineStaged": "mint",
        "statusLineDirty": "ember", "statusLineUntracked": "inkFaint", "statusLineOutput": "inkSoft",
        "statusLineCost": "lineSoft" if dark else "ember", "statusLineSubagents": "lavender",
    }
    export = {"pageBg": "paper", "cardBg": "card", "infoBg": "well"}
    terminal = {
        "background": "paper", "foreground": "ink", "chrome": "chrome", "widget": "card",
        "cursor": spec["cursor"],
    }
    if len(colors) != OMP_TOKENS:
        raise SystemExit(f"{mode}: colors 需 {OMP_TOKENS} 项")
    # Tern 也会从 vars 中选取界面色，仅导出各节实际引用的色名。
    refs = {
        ref for section in (colors.values(), export.values(), terminal.values(), spec["ansi"])
        for ref in section if ref and not ref.startswith("#")
    }
    v = spec["vars"]
    missing = refs - v.keys()
    if missing:
        raise SystemExit(f"{mode}: 未定义的色名 {sorted(missing)}")
    return {
        "$schema": SCHEMA,
        "name": f"{mode}-{NAME}",
        "vars": {name: color for name, color in v.items() if name in refs},
        "colors": colors,
        "export": export,
        "terminal": {**terminal, "ansi": spec["ansi"]},
    }


# 注释、muted/dim 与低档思考色只需 3:1；其余文字 token 需 4.5:1
SOFT = {"accent", "syntaxComment", "toolDiffContext", "muted", "dim", "borderAccent",
        "thinkingOff", "thinkingMinimal"}
# 细线类 token 保留低对比值供 omp TUI 使用；Tern 会在原色相内自动提亮到 3:1，不审
SKIP = {"border", "borderMuted", "mdHr", "mdCodeBlockBorder", "mdQuoteBorder", "statusLineSep"}


def audit(mode: str, theme_data: dict) -> list[str]:
    v = theme_data["vars"]
    terminal = theme_data["terminal"]
    bg, fill = v["paper"], v["card"]
    fails = []
    checks = [("terminal.foreground", resolve(terminal["foreground"], v), 4.5)]
    for token, ref in theme_data["colors"].items():
        if not ref or token in SKIP or token.endswith("Bg"):
            continue
        checks.append((token, resolve(ref, v), 3.0 if token in SOFT else 4.5))
    # ANSI：黑与白在各自主场作填充色使用，Tern 不修正，审计同样跳过
    skip_idx = {0, 7, 8, 15} if mode == "light" else {0}
    for i, ref in enumerate(terminal["ansi"]):
        if i not in skip_idx:
            checks.append((f"ansi{i}", resolve(ref, v), 3.0))
    for name, color, need in checks:
        for surface_name, surface in (("paper", bg), ("card", fill)):
            ratio = contrast(color, surface)
            if ratio < need:
                fails.append(f"{mode}: {name} {color} / {surface_name} {surface} = {ratio:.2f} < {need}")
    return fails


def main() -> int:
    import observatory
    import preview

    out = ROOT / "themes"
    out.mkdir(exist_ok=True)
    trial = ROOT.parent / "tern-preview" / "themes"
    trial.mkdir(parents=True, exist_ok=True)
    (ROOT / "crescent.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 128 128">'
        + art("mark-md", "currentColor", "currentColor") + "</svg>\n", encoding="utf-8", newline="\n"
    )
    fails = []
    for mode, spec in PALETTES.items():
        data = theme(mode, spec)
        fails += audit(mode, data)
        path = out / f"{mode}-{NAME}.json"
        path.write_text(json.dumps(data, indent=4, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(f"写入 {path.relative_to(ROOT)}")
        # 预览版单独安装、移除，不占用正式版的主题名称。
        data["name"] = f"{mode}-{PREVIEW}"
        (trial / f'{data["name"]}.json').write_text(
            json.dumps(data, indent=4, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
        )
    if fails:
        print("\n".join(fails), file=sys.stderr)
        return 1
    print("对比度审计通过")
    for mode, spec in PALETTES.items():
        for target, base, title in ((out, NAME, "meryu-observatory"),
                                    (trial, PREVIEW, "meryu-observatory-preview")):
            css_text = observatory.render_css(mode, spec, base)
            if base == PREVIEW:
                css_text += preview.render(mode, spec["vars"])
            errors = observatory.validate_css(mode, css_text, base)
            if errors:
                print("\n".join(errors), file=sys.stderr)
                return 1
            path = target / f"{mode}-{title}.css"
            path.write_text(css_text, encoding="utf-8", newline="\n")
            print(f"写入 {path.relative_to(ROOT.parent)}")
    print("Observatory CSS 静态校验通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
