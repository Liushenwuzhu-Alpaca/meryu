![Meryu](docs/images/cover.png)

English · [简体中文](README.zh-CN.md)

Meryu is a visual design project for everyday workspaces. It brings together light and dark color schemes, original illustrations, icons, and interface animations.

Currently available for Antigravity, Tern, and VS Code.

## Observatory

In Tern, Observatory also styles the file tree, tabs, and command palette. The image below combines two screenshots of the Star Chart command palette, with dark mode on the left and light mode on the right.

![Star Chart command palette in dark and light modes](docs/images/horizon.png)

**Meryu Observatory Preview** installs alongside the stable Tern plugin. [Explore the six First Light designs](docs/observatory.md) · [What's new in 0.3.0 and known limitations](CHANGELOG.md)

<a id="安装与更新"></a>

## Installation

From the repository root, use Python 3.12+ (`python`, `python3`, or `py -3`):

| Platform | Command |
| --- | --- |
| Antigravity | `python scripts/install.py --antigravity` |
| Tern | `python scripts/install.py --tern` |
| VS Code | `python scripts/install.py --vscode` |
| Tern · Observatory Preview | `python scripts/install.py --tern-preview` |

[Requirements, setup, and updates](docs/guide.md#installation-and-update) · [Platform support](docs/guide.md#platform-and-verification)

## Studio

I use AI to draw and build Meryu. I choose the direction, compare drafts and decide what stays. [Contributions](CONTRIBUTING.md) are welcome with or without AI.

I’ve collected my notes on illustration and interface design in two Skills: [Stellar Light](.agents/skills/stellar-light/SKILL.md) and [Meryu Aesthetic](.agents/skills/meryu-aesthetic/SKILL.md). The collection includes 18 original SVG illustrations.

[Selected artwork](.agents/skills/stellar-light/references/stellar-common.md#核心参考) · [Artist profile](art-profile/) · [Meryu Slides — Reveal.js theme and templates](slides/)

---

<a id="构建与校验"></a>

[Development and builds](docs/guide.md#build-and-checks) · [Contributing](CONTRIBUTING.md) · [License](LICENSE) · [Credits](NOTICE)
