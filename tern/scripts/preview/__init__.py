"""预览版各区域共用一张样式表，运行时只继承随包的基础配色。"""
from base64 import b64encode
from pathlib import Path
from urllib.parse import quote


def image(svg: str) -> str:
    return 'url("data:image/svg+xml,' + quote(svg, safe="/:,=") + '")'


def _daylight(css: str) -> str:
    """标准阅读页保留灯塔的矢量细线，水面不随分屏缩放反复绘制。"""
    art = Path(__file__).with_name("daylight")
    lantern = quote((art / "lantern.svg").read_text(encoding="utf-8").strip(), safe="")
    # 仅改岸线原画时在该目录用 resvg 0.47.0 重绘：resvg -z 2 shore.svg shore@2x.png
    shore = b64encode((art / "shore@2x.png").read_bytes()).decode("ascii")
    css = css.replace('url("daylight/lantern.svg")', f'url("data:image/svg+xml,{lantern}")')
    return css.replace('url("daylight/shore@2x.png")', f'url("data:image/png;base64,{shore}")')


def render(mode: str, colors: dict) -> str:
    from . import collaboration, desk, icons, reading, sessions, shell, tools

    def css(name: str) -> str:
        text = Path(__file__).with_name(f"{name}.css").read_text(encoding="utf-8")
        return _daylight(text) if name == "reader-light" else text

    # 工作态的月汐覆盖开场笺台；浮层最后绘制。
    layers = [
        shell.render(mode, colors), icons.render(mode, colors), desk.render(mode, colors),
        css(f"astral-{mode}"), css(f"reader-{mode}"), css("reader-dock"),
        sessions.render(mode), css("usage"), collaboration.render(mode),
        css("reader-return"), tools.render(mode), reading.render(mode), css("sidebar"),
        css(f"panes-{mode}"), css(f"popovers-{mode}"), css(f"mail-{mode}"),
    ]
    return "\n".join(layers)
