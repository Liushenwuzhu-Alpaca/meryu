"""三端共用的弦月、字标和珐琅徽章，轮廓只在设计原稿中维护。"""

import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.palette import PALETTES

ART = Path(__file__).resolve().parents[1] / "brand"


def art(name: str, ink: str, accent: str) -> str:
    """独立 SVG 不能从宿主继承 currentColor 和 --accent。"""
    svg = ET.parse(ART / f"{name}.svg").getroot()
    paths = []
    for path in svg.findall("{*}path"):
        path.tag = "path"
        if path.get("fill", "").startswith("var(--accent"):
            path.set("fill", accent)
        if path.get("stroke") == "currentColor":
            path.set("stroke", ink)
        paths.append(ET.tostring(path, encoding="unicode"))
    return f'<g fill="{ink}">{"".join(paths)}</g>'


def badge(mode: str) -> str:
    """128 单位的独立徽章，夜间为金边蓝釉，日间为冷银钴蓝。"""
    v = PALETTES[mode]["vars"]
    rim = v["line"]
    glint = v["lineSoft"] if mode == "dark" else v["comment"]
    ticks = "".join(
        f'<path transform="rotate({i * 30} 64 64)" d="M64 7v{4 if i % 3 == 0 else 2}"/>'
        for i in range(12)
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
  <defs>
    <radialGradient id="my-glaze" cx=".34" cy=".22" r=".8">
      <stop stop-color="{v["raise"]}"/><stop offset=".72" stop-color="{v["paper"]}"/>
      <stop offset="1" stop-color="{v["shell"]}"/>
    </radialGradient>
    <linearGradient id="my-metal" gradientUnits="userSpaceOnUse" x1="24" y1="8" x2="91" y2="121">
      <stop stop-color="{rim}"/><stop offset=".28" stop-color="{glint}"/>
      <stop offset=".37" stop-color="{v["ink"]}"/><stop offset=".52" stop-color="{rim}"/>
      <stop offset=".79" stop-color="{glint}"/><stop offset="1" stop-color="{rim}"/>
    </linearGradient>
  </defs>
  <circle cx="64" cy="64" r="62" fill="url(#my-glaze)" stroke="url(#my-metal)" stroke-width="2"/>
  <circle cx="64" cy="64" r="58" fill="none" stroke="{rim}" stroke-opacity=".52" stroke-width=".7"/>
  <g stroke="{rim}" stroke-opacity=".72" stroke-width="1.2">{ticks}</g>
  <g transform="translate(12 14) scale(.82)">
    {art("mark-md", "url(#my-metal)", v["optic"])}
  </g>
</svg>
'''
