![Meryu](docs/images/cover.png)

[English](README.md) · 简体中文

Meryu 是一项围绕日常工作环境展开的视觉设计计划，包含昼夜配色、原创插画、图标与界面动效。

目前支持 Antigravity、Tern 和 VS Code。

## Observatory · 观测窗

在 Tern 上，观测窗主题还会改变文件树、标签栏和命令面板的外观。下图由「星图」命令面板的两张实机截图拼合而成，左侧为夜间，右侧为日间。

![星图命令面板昼夜对照](docs/images/horizon.png)

**First Light** 是观测窗的独立预览版，可与正式版共存。[查看预览版的六组设计](docs/observatory.zh-CN.md) · [已知限制](CHANGELOG.md)

## 安装

在仓库根目录运行对应的命令：

| 平台 | 命令 |
| --- | --- |
| Antigravity | `./scripts/install.sh --antigravity` |
| Tern | `./scripts/install.sh --tern` |
| VS Code | `./scripts/install.sh --vscode` |
| Tern · First Light | `./scripts/install.sh --tern-preview` |

[安装依赖、启用与更新](docs/guide.zh-CN.md#安装与更新) · [平台与验证范围](docs/guide.zh-CN.md#平台与验证范围)

## 星野画室

我把绘画和界面设计的经验整理成了两套 Skill：[星野光绘](.agents/skills/stellar-light/SKILL.md) 和 [Meryu 美学](.agents/skills/meryu-aesthetic/SKILL.md)。画室收录了 18 幅 SVG 原画。

[原画选读](.agents/skills/stellar-light/references/stellar-common.md#核心参考) · [艺术家人格](art-profile/)

---

<a id="构建与校验"></a>

[开发与构建](docs/guide.zh-CN.md#构建与校验) · [参与贡献](CONTRIBUTING.md) · [许可](LICENSE) · [署名](NOTICE)
