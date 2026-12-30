![Meryu](docs/images/cover.png)

[English](README.md) · 简体中文

Meryu 是一项围绕日常工作环境展开的视觉设计计划，包含昼夜配色、原创插画、图标与界面动效。

目前支持 Antigravity、Tern 和 VS Code。

## Observatory · 观测窗

在 Tern 上，观测窗主题还会改变文件树、标签栏和命令面板的外观。下图由「星图」命令面板的两张实机截图拼合而成，左侧为夜间，右侧为日间。

![星图命令面板昼夜对照](docs/images/horizon.png)

**Meryu Observatory Preview** 是观测窗的独立预览版，可与 Tern 正式版插件共存。[查看初光的六组设计](docs/observatory.zh-CN.md) · [0.3.0 更新与已知限制](CHANGELOG.md)

## 安装

使用 Python 3.12 或更高版本，在仓库根目录运行对应命令（也可将 `python` 换为 `python3` 或 `py -3`）：

| 平台 | 命令 |
| --- | --- |
| Antigravity | `python scripts/install.py --antigravity` |
| Tern | `python scripts/install.py --tern` |
| VS Code | `python scripts/install.py --vscode` |
| Tern · Observatory Preview | `python scripts/install.py --tern-preview` |

[安装依赖、启用与更新](docs/guide.zh-CN.md#安装与更新) · [平台与验证范围](docs/guide.zh-CN.md#平台与验证范围)

## 星野画室

我用 AI 绘画、写程序，自己定方向、比较稿件、决定留下什么。无论用不用 AI，都欢迎[参与创作和开发](CONTRIBUTING.md)。

我把绘画和界面设计的经验整理成了两套 Skill：[星野光绘](.agents/skills/stellar-light/SKILL.md) 和 [Meryu 美学](.agents/skills/meryu-aesthetic/SKILL.md)。画室收录了 18 幅 SVG 原画。

[原画选读](.agents/skills/stellar-light/references/stellar-common.md#核心参考) · [艺术家人格](art-profile/) · [幻灯片主题与模板](slides/)

---

<a id="构建与校验"></a>

[开发与构建](docs/guide.zh-CN.md#构建与校验) · [参与贡献](CONTRIBUTING.md) · [许可](LICENSE) · [署名](NOTICE)
