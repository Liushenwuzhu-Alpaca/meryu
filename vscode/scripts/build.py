"""从共享色板构建 VS Code 主题。仓库根目录运行 python -m vscode.scripts.build。"""

import json
import shutil
import subprocess
from pathlib import Path

from scripts.identity import badge
from scripts.palette import PALETTES, contrast, flatten, resolve
from .syntax import syntax_colors

ROOT = Path(__file__).resolve().parent.parent
ANSI = ("Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White")


def workbench(spec: dict) -> dict:
    v, s, syn = spec["vars"], spec["effects"], spec["syntax"]
    dark = spec["mode"] == "dark"
    paper, chrome, card, shell = v["paper"], v["chrome"], v["card"], v["shell"]
    ink, soft, faint = v["ink"], v["inkSoft"], v["inkFaint"]
    line, optic, beam = v["line"], v["optic"], v["beam"]
    cursor = resolve(spec["cursor"], v)
    rule, rim, seam = s["border"], s["cardBorder"], s["seam"]
    selection, hover, shadow = s["selection"], s["hover"], s["shadow"]
    selected, inactive, raised = s["selected"], s["inactive"], s["raised"]
    tab_hover = flatten(hover, chrome)
    match = line + "33"
    added, removed, modified = v["mint"], v["seal"], syn["keyword"]
    colors = {
        "foreground": ink,
        "descriptionForeground": faint,
        "icon.foreground": soft,
        "disabledForeground": v["comment"],
        "errorForeground": removed,
        "focusBorder": optic,
        "selection.background": selection,
        "widget.shadow": shadow,
        "widget.border": rim,
        "sash.hoverBorder": beam,
        "progressBar.background": optic,
        "textLink.foreground": optic,
        "textLink.activeForeground": line,
        "textPreformat.foreground": v["opticSoft"],
        "textPreformat.background": v["well"],
        "textCodeBlock.background": card,
        "textBlockQuote.background": v["well"],
        "textBlockQuote.border": line,
        "textSeparator.foreground": rule,

        "titleBar.activeBackground": shell,
        "titleBar.activeForeground": soft,
        "titleBar.inactiveBackground": shell,
        "titleBar.inactiveForeground": faint,
        "titleBar.border": seam,
        "commandCenter.background": chrome,
        "commandCenter.foreground": soft,
        "commandCenter.border": rule,
        "commandCenter.activeBackground": paper,
        "commandCenter.activeForeground": optic,
        "commandCenter.activeBorder": optic,
        "activityBar.background": shell,
        "activityBar.foreground": line,
        "activityBar.inactiveForeground": faint,
        "activityBar.activeBorder": line,
        "activityBar.activeBackground": line + "17",
        "activityBar.activeFocusBorder": optic,
        "activityBar.border": seam,
        "activityBarTop.background": chrome,
        "activityBarTop.foreground": line,
        "activityBarTop.inactiveForeground": faint,
        "activityBarTop.activeBorder": line,
        "activityBarBadge.background": line,
        "activityBarBadge.foreground": v["primaryInk"],
        "sideBar.background": chrome,
        "sideBar.foreground": soft,
        "sideBar.border": seam,
        "sideBarTitle.foreground": line,
        "sideBarSectionHeader.background": chrome,
        "sideBarSectionHeader.foreground": soft,
        "sideBarSectionHeader.border": seam,
        "tree.indentGuidesStroke": s["borderStrong"],
        "tree.inactiveIndentGuidesStroke": seam,
        "list.activeSelectionBackground": selected,
        "list.activeSelectionForeground": line,
        "list.activeSelectionIconForeground": line,
        "list.inactiveSelectionBackground": inactive,
        "list.inactiveSelectionForeground": ink,
        "list.inactiveSelectionIconForeground": line,
        "list.focusBackground": raised,
        "list.focusForeground": ink,
        "list.focusOutline": s["cardBorderStrong"],
        "list.focusAndSelectionOutline": s["borderStrong"],
        "list.hoverBackground": hover,
        "list.hoverForeground": ink,
        "list.highlightForeground": optic,
        "list.focusHighlightForeground": optic,
        "list.errorForeground": removed,
        "list.warningForeground": v["ember"],
        "list.dropBackground": selection,
        "badge.background": raised,
        "badge.foreground": line,

        "editorGroup.border": rule,
        "editorGroupHeader.tabsBackground": chrome,
        "editorGroupHeader.noTabsBackground": chrome,
        "editorGroupHeader.connectedTabsBackground": chrome,
        "editorGroupHeader.tabsBorder": seam,
        "editorGroup.dropBackground": selection,
        "tab.activeBackground": paper,
        "tab.activeForeground": line,
        "tab.activeBorderTop": line,
        "tab.activeBorder": paper,
        "tab.activeModifiedBorder": optic,
        "tab.inactiveModifiedBorder": rim,
        "tab.selectedBorderTop": line,
        "tab.selectedBackground": selected,
        "tab.selectedForeground": line,
        "tab.inactiveBackground": chrome,
        "tab.inactiveForeground": faint,
        "tab.unfocusedActiveBackground": paper,
        "tab.unfocusedActiveForeground": soft,
        "tab.unfocusedActiveBorderTop": s["borderStrong"],
        "tab.hoverBackground": tab_hover,
        "tab.hoverForeground": optic,
        "tab.border": seam,
        "tab.lastPinnedBorder": s["borderStrong"],
        "tab.dragAndDropBorder": optic,

        # 现代工作台独立于传统标签与活动栏取色，连体标签不绘制普通顶部指示线。
        "modernUI.shellBackground": shell,
        "modernUI.inactiveShellBackground": shell,
        "modernPanel.border": rule,
        "modernSash.gripForeground": s["borderStrong"],
        "modernActivityBar.background": shell,
        "modernActivityBar.inactiveBackground": shell,
        "modernActivityBar.border": seam,
        "modernActivityBarItem.activeBackground": selected,
        "modernActivityBarItem.activeForeground": line,
        "modernActivityBarItem.hoverBackground": hover,
        "modernActivityBarItem.hoverForeground": optic,
        "modernTab.activeBackground": inactive,
        "modernTab.activeForeground": line,
        "modernTab.hoverBackground": hover,
        "modernTab.hoverForeground": optic,
        "modernEditorTab.activeBackground": paper,
        "modernEditorTab.activeForeground": line,
        "modernEditorTab.inactiveBackground": chrome,
        "modernEditorTab.hoverBackground": tab_hover,
        "modernEditorTab.hoverForeground": optic,
        "modernEditorTab.activeHoverBackground": paper,
        "modernEditorTab.selectedActionBackground": selected,

        "breadcrumb.background": paper,
        "breadcrumb.foreground": faint,
        "breadcrumb.focusForeground": optic,
        "breadcrumb.activeSelectionForeground": line,
        "breadcrumbPicker.background": card,
        "editor.background": paper,
        "editor.foreground": ink,
        "editorCursor.foreground": cursor,
        "editorCursor.background": paper,
        "editorLineNumber.foreground": v["comment"],
        "editorLineNumber.activeForeground": line,
        "editor.lineHighlightBackground": beam + "09",
        "editor.selectionBackground": selection,
        "editor.inactiveSelectionBackground": beam + "19",
        "editor.selectionHighlightBackground": beam + "16",
        "editor.selectionHighlightBorder": rim,
        "editor.wordHighlightBackground": beam + "15",
        "editor.wordHighlightStrongBackground": line + "1C",
        "editor.wordHighlightStrongBorder": s["borderStrong"],
        "editor.findMatchBackground": match,
        "editor.findMatchBorder": line,
        "editor.findMatchHighlightBackground": beam + "21",
        "editor.findMatchHighlightBorder": rim,
        "editor.findRangeHighlightBackground": beam + "0C",
        "editor.rangeHighlightBackground": hover,
        "editor.hoverHighlightBackground": hover,
        "editorLink.activeForeground": optic,
        "editorStickyScroll.background": paper,
        "editorStickyScroll.border": seam,
        "editorStickyScroll.shadow": shell + "33",
        "editorStickyScrollHover.background": tab_hover,
        "editorWhitespace.foreground": v["comment"] + "66",
        "editorIndentGuide.background1": v["rule"],
        "editorIndentGuide.activeBackground1": s["borderStrong"],
        "editorRuler.foreground": rule,
        "editorBracketMatch.background": beam + "1A",
        "editorBracketMatch.border": optic,
        "editorBracketHighlight.unexpectedBracket.foreground": removed,
        "editorInlayHint.background": v["well"],
        "editorInlayHint.foreground": faint,
        "editorCodeLens.foreground": faint,
        "editorGhostText.foreground": v["comment"],
        "editorError.foreground": removed,
        "editorWarning.foreground": v["ember"],
        "editorInfo.foreground": optic,
        "editorOverviewRuler.border": seam,
        "editorOverviewRuler.findMatchForeground": line + "A6",
        "editorOverviewRuler.selectionHighlightForeground": beam + "80",
        "scrollbar.shadow": shell + "40",
        "scrollbarSlider.background": faint + "26",
        "scrollbarSlider.hoverBackground": beam + "40",
        "scrollbarSlider.activeBackground": optic + "70",
        "minimapSlider.background": faint + "14",
        "minimapSlider.hoverBackground": beam + "26",
        "minimapSlider.activeBackground": beam + "40",
        "minimap.selectionHighlight": beam + "55",
        "minimap.findMatchHighlight": line + "88",

        "editorGutter.addedBackground": added,
        "editorGutter.modifiedBackground": modified,
        "editorGutter.deletedBackground": removed,
        "gitDecoration.addedResourceForeground": added,
        "gitDecoration.untrackedResourceForeground": added,
        "gitDecoration.modifiedResourceForeground": modified,
        "gitDecoration.renamedResourceForeground": optic,
        "gitDecoration.deletedResourceForeground": removed,
        "gitDecoration.conflictingResourceForeground": v["ember"],
        "gitDecoration.ignoredResourceForeground": v["comment"],
        "diffEditor.insertedLineBackground": added + "13",
        "diffEditor.removedLineBackground": removed + "13",
        "diffEditor.insertedTextBackground": added + "27",
        "diffEditor.removedTextBackground": removed + "27",
        "diffEditorGutter.insertedLineBackground": added + "33",
        "diffEditorGutter.removedLineBackground": removed + "33",
        "diffEditorOverview.insertedForeground": added + "B0",
        "diffEditorOverview.removedForeground": removed + "B0",
        "diffEditor.diagonalFill": v["rule"],
        "peekView.border": s["cardBorderStrong"],
        "peekViewEditor.background": paper,
        "peekViewEditor.matchHighlightBackground": match,
        "peekViewResult.background": chrome,
        "peekViewResult.fileForeground": ink,
        "peekViewResult.lineForeground": soft,
        "peekViewResult.matchHighlightBackground": match,
        "peekViewResult.selectionBackground": v["raise"],
        "peekViewResult.selectionForeground": ink,
        "peekViewTitle.background": card,
        "peekViewTitleLabel.foreground": line,

        "editorWidget.background": card,
        "editorWidget.foreground": ink,
        "editorWidget.border": rim,
        "editorWidget.resizeBorder": optic,
        "editorSuggestWidget.background": card,
        "editorSuggestWidget.foreground": soft,
        "editorSuggestWidget.border": rim,
        "editorSuggestWidget.highlightForeground": optic,
        "editorSuggestWidget.focusHighlightForeground": optic,
        "editorSuggestWidget.selectedBackground": raised,
        "editorSuggestWidget.selectedForeground": ink,
        "editorSuggestWidget.selectedIconForeground": line,
        "editorSuggestWidgetStatus.foreground": faint,
        "editorHoverWidget.background": card,
        "editorHoverWidget.border": rim,
        "editorHoverWidget.foreground": ink,
        "editorHoverWidget.highlightForeground": optic,
        "editorHoverWidget.statusBarBackground": chrome,
        "quickInput.background": card,
        "quickInput.foreground": ink,
        "quickInputTitle.background": chrome,
        "quickInputList.focusBackground": flatten(beam + "21", card),
        "quickInputList.focusForeground": ink,
        "quickInputList.focusIconForeground": line,
        "pickerGroup.foreground": line,
        "pickerGroup.border": rule,
        "input.background": paper,
        "input.foreground": ink,
        "input.placeholderForeground": faint,
        "input.border": s["borderStrong"],
        "inputOption.activeBackground": hover,
        "inputOption.activeBorder": optic,
        "inputOption.activeForeground": optic,
        "dropdown.background": card,
        "dropdown.foreground": ink,
        "dropdown.border": s["borderStrong"],
        "checkbox.background": paper,
        "checkbox.foreground": optic,
        "checkbox.border": s["borderStrong"],
        "button.background": line,
        "button.foreground": v["primaryInk"],
        "button.hoverBackground": v["lineSoft"],
        "button.secondaryBackground": raised,
        "button.secondaryForeground": ink,
        "button.secondaryHoverBackground": flatten(hover, raised),
        "menu.background": card,
        "menu.foreground": ink,
        "menu.border": rim,
        "menu.selectionBackground": selected,
        "menu.selectionBorder": s["borderStrong"],
        "menu.selectionForeground": ink,
        "menu.separatorBackground": rule,
        "notifications.background": card,
        "notifications.foreground": ink,
        "notifications.border": rule,
        "notificationToast.border": rim,
        "notificationCenter.border": rule,
        "notificationsInfoIcon.foreground": optic,
        "notificationsWarningIcon.foreground": v["ember"],
        "notificationsErrorIcon.foreground": removed,
        "notificationCenterHeader.background": chrome,
        "notificationCenterHeader.foreground": line,
        "chat.requestBackground": v["well"],
        "chat.requestBorder": rule,
        "chat.requestBubbleBackground": v["well"],
        "chat.requestBubbleHoverBackground": v["raise"],
        "chat.slashCommandBackground": hover,
        "chat.slashCommandForeground": optic,
        "chat.editedFileForeground": line,
        "inlineChat.background": card,
        "inlineChat.border": s["cardBorderStrong"],

        "panel.background": paper,
        "panel.border": rule,
        "panelTitle.activeBorder": line,
        "panelTitle.activeForeground": line,
        "panelTitle.inactiveForeground": faint,
        "terminal.background": v["paper"],
        "terminal.foreground": v["ink"],
        "terminal.border": rule,
        "terminal.selectionBackground": selection if dark else line + "24",
        "terminal.findMatchBackground": match,
        "terminal.findMatchBorder": line,
        "terminal.findMatchHighlightBackground": beam + "21",
        "terminal.findMatchHighlightBorder": rim,
        "terminal.tab.activeBorder": line,
        "terminalCursor.foreground": cursor,
        "terminalCursor.background": v["paper"],
        "statusBar.background": shell,
        "statusBar.foreground": soft,
        "statusBar.border": rule,
        "statusBar.focusBorder": optic,
        "statusBar.noFolderBackground": shell,
        "statusBar.noFolderForeground": soft,
        "statusBar.noFolderBorder": rule,
        "statusBar.debuggingBackground": line,
        "statusBar.debuggingForeground": v["primaryInk"],
        "statusBarItem.remoteBackground": raised,
        "statusBarItem.remoteForeground": optic,
        "statusBarItem.hoverBackground": tab_hover,
        "statusBarItem.hoverForeground": optic,
        "statusBarItem.focusBorder": optic,
    }
    for index, color in enumerate((line, syn["className"], optic) * 2, start=1):
        colors[f"editorBracketHighlight.foreground{index}"] = flatten(color + ("C8" if dark else "E0"), paper)
        colors[f"editorBracketPairGuide.background{index}"] = color + "18"
        colors[f"editorBracketPairGuide.activeBackground{index}"] = color + "80"
    names = (f"terminal.ansi{prefix}{color}" for prefix in ("", "Bright") for color in ANSI)
    colors.update((key, resolve(ref, v)) for key, ref in zip(names, spec["ansi"], strict=True))
    return colors


def audit(theme: dict) -> None:
    colors = theme["colors"]
    checks = [
        ("editor.foreground", "editor.background"),
        ("sideBar.foreground", "sideBar.background"),
        ("activityBar.foreground", "activityBar.background"),
        ("modernActivityBarItem.activeForeground", "modernActivityBarItem.activeBackground"),
        ("modernEditorTab.activeForeground", "modernEditorTab.activeBackground"),
        ("tab.activeForeground", "tab.activeBackground"),
        ("tab.inactiveForeground", "tab.inactiveBackground"),
        ("statusBar.foreground", "statusBar.background"),
        ("button.foreground", "button.background"),
        ("button.foreground", "button.hoverBackground"),
        ("list.activeSelectionForeground", "list.activeSelectionBackground"),
        ("list.inactiveSelectionForeground", "list.inactiveSelectionBackground"),
        ("quickInputList.focusForeground", "quickInputList.focusBackground"),
        ("editorSuggestWidget.foreground", "editorSuggestWidget.background"),
        ("editorSuggestWidget.selectedForeground", "editorSuggestWidget.selectedBackground"),
        ("terminal.foreground", "terminal.background"),
    ]
    for fg, bg in checks:
        if contrast(colors[fg], colors[bg]) < 4.5:
            raise SystemExit(f"{theme['name']}: {fg} / {bg} 对比度不足 4.5")
    tokens = {rule["settings"]["foreground"] for rule in theme["tokenColors"] if "foreground" in rule["settings"]}
    tokens.update(theme["semanticTokenColors"].values())
    tokens.update(color for key, color in colors.items() if key.startswith("editorBracketHighlight.foreground"))
    paper = colors["editor.background"]
    for bg in (paper, flatten(colors["editor.lineHighlightBackground"], paper),
               flatten(colors["editor.selectionBackground"], paper)):
        for token in tokens:
            if contrast(token, bg) < 3:
                raise SystemExit(f"{theme['name']}: 语法色 {token} / {bg} 对比度不足 3")


def main() -> None:
    manifest = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    # VS Code 只接收 PNG；普通用户可以用仓库随附的成品离线打包。
    if renderer := shutil.which("resvg"):
        png = subprocess.check_output(
            [renderer, "--resources-dir", ROOT, "-w", "256", "-", "-c"], input=badge("dark").encode()
        )
        (ROOT / manifest["icon"]).write_bytes(png)
    else:
        print("未找到 resvg，沿用仓库内已有的扩展图标")
    modes = {"vs-dark": "dark", "vs": "light"}
    specs = PALETTES.copy()
    for entry in manifest["contributes"]["themes"]:
        mode = modes[entry["uiTheme"]]
        spec = specs.pop(mode)
        theme = {
            "$schema": "vscode://schemas/color-theme",
            "name": entry["label"],
            "type": mode,
            "colors": workbench(spec),
            **syntax_colors(spec),
        }
        audit(theme)
        path = ROOT / entry["path"]
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(theme, indent=4, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        print(f"写入 {path.relative_to(ROOT)}，对比度审计通过")
    if specs:
        raise SystemExit(f"扩展清单缺少主题：{', '.join(specs)}")


if __name__ == "__main__":
    main()
