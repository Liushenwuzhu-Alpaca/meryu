"""预览版各区域共用一张样式表，运行时只继承随包的基础配色。"""
from pathlib import Path
from urllib.parse import quote


def image(svg: str) -> str:
    return 'url("data:image/svg+xml,' + quote(svg, safe="/:,=") + '")'


def render(mode: str, colors: dict) -> str:
    from . import collaboration, desk, icons, reading, sessions, shell, tools

    def css(name: str) -> str:
        return Path(__file__).with_name(f"{name}.css").read_text(encoding="utf-8")

    # 工作态的月汐覆盖开场笺台；浮层最后绘制。
    layers = [
        shell.render(mode, colors), icons.render(mode, colors), desk.render(mode, colors),
        css(f"astral-{mode}"), css(f"reader-{mode}"), css("reader-dock"),
        sessions.render(mode), css("usage"), collaboration.render(mode),
        css("reader-return"), tools.render(mode), reading.render(mode), css("sidebar"),
        css(f"panes-{mode}"), css(f"popovers-{mode}"), css(f"mail-{mode}"),
    ]
    return "\n".join(layers)
