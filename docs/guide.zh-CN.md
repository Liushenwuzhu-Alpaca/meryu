# Meryu · 安装与开发

[← Meryu](../README.zh-CN.md)

## First Light：六组设计

1. **星野画廊（Opening gallery and file icons）**：新会话首页按 Tern 开场样式显示两幅昼夜配对画作之一——《写给群星的一封信》（Shockwave）或《月泊》（Dot-matrix）。选择 Random 时由宿主按窗格选取；本次会话内切换标签、昼夜不换画，同窗格 `/new` 不重新抽取。文件图标覆盖文件树及相关图标区域，保留扩展名与目录回退以及宿主状态角标。
2. **回港与月汐（Harbor return and Moon Tide）**：回港是 Reader 画框，月汐是 Reader 输入区处理。回港画框保留在单窗格、分屏和放大窗格中，也保留在回复生成期间；手机、画中画（PIP）和 glimpse 窗格不套用。画框与阅读遮罩一起缩放，不再在低于 1100 px 时消失。月汐保留在原生停止和跳过控件之后。
3. **悬弦与书口（Hanging chord and page edge）**：横向标签栏带当前项的悬弦、标签栏的页口刻度，以及终端、关闭和新增按钮的小型装饰。竖向标签把会话行样式化为薄页，并显示翻页动画；竖向标签不显示横向的悬弦。命中区域和文字保持原位，减少动态效果时去掉动画，高对比度下隐藏装饰。
4. **回弦与《诸天加冕》（Returning chord and crown）**：文件树带悬停、当前项和键盘焦点的回弦标记、分叉与交点装饰，以及滚到底部才出现的卷末《诸天加冕》。这些效果在平铺布局的横向和竖向标签下都生效；长文件树需滚到底部才能看见卷末。虚拟列表与交互仍由宿主管理。
5. **星图与星仪（Star Chart and Astral instruments）**：星图把命令面板处理为 Vista Base：打开时上下沿展开，切换分类与选中行时显示流光与落笔，无匹配时显示跃水飞鱼。减少动态效果时保留静态图案；高对比度下保留原生面板。星仪为 CPU 柱状、内存分段、网络曲线、磁盘剩余空间和弹性间隔绘制专用纹样，同时保留原生读数（CPU、内存、网络、磁盘和时钟）与详情浮层。挂件布局不变，缺少挂件时用 **Edit widgets…** 添加。高对比度下保留原生样式。
6. **星笺、星语与星邮（Star letter, Star words, and Star mail）**：星笺处理输入笺台、模型与力度选择、聚焦边框和发送键帽；星语为菜单和提示框添加纹样；星邮为通知添加纹样。这些效果只在宿主暴露对应结构时生效，高对比度下保留原生控件。通知的警告与错误纹样尚未接入真实严重级别，因此警告和错误仍使用原生图标。

## 安装与更新

观测窗预览版单独安装，不会替换 Tern 正式版插件 `meryu`。0.3.0 与初光 0.2.0 使用同一插件 ID `meryu-preview`，可直接更新。

### 从归档安装观测窗预览版

对照 `SHA256SUMS` 中的同名条目，核验 `meryu-observatory-preview-0.3.0.zip` 或 `.tar.gz` 的 SHA-256。解压到空目录，得到含插件文件、`LICENSE` 和 `NOTICE` 的 `tern-preview/`。在它的上一级目录运行：

```sh
tern plugin install ./tern-preview
```

`install` 会把插件复制到 Tern 的插件目录，并重载守护进程中的插件。更新时解压新归档并运行：

```sh
tern plugin install ./tern-preview --force
```

运行 `tern plugin list`，确认 `meryu-preview` 显示为 `0.3.0`。`--force` 只替换已安装副本，不会替换链接副本。

如需回退，把[初光 0.2.0](https://github.com/Liushenwuzhu-Alpaca/meryu/releases/tag/tern-preview-v0.2.0) 解压到另一个空目录，在该目录运行 `tern plugin install ./tern-preview --force`。重启 Tern 后核对版本和主题选择。

### 从源码检出安装观测窗预览版

在仓库根目录运行：

```sh
python scripts/install.py --tern-preview
```

脚本把 `meryu-preview` 链接到仓库的 `tern-preview/` 目录，请保留该目录。等价的直接命令是 `tern plugin link ./tern-preview`。更新链接安装时重新运行脚本或重载插件即可。不要对同一个插件 ID 同时使用归档安装和源码链接：`--force` 不会把链接副本转成已安装副本；切换方式前先清理并 `unlink` 旧方式。

### 选择预览主题

安装或重载后打开 Tern，按 `Ctrl+Shift+M`，或进入 **Settings › Appearance › Theme**。暗色和亮色两侧各选一次 **Meryu Observatory Preview**。如果只要配色，两侧都改选 **Meryu Preview**。若只有一侧显示图案，检查另一侧选的是不是对应主题。插件还在命令面板提供 **同步 Meryu Preview 主题** 和 **移除 Meryu Preview 主题文件**。

### 停用观测窗预览版

1. 先换回其他主题。
2. 在命令面板执行 **移除 Meryu Preview 主题文件**，删除已复制到主题目录的文件。
3. 然后按安装方式移除插件：
   - 归档安装（复制副本）：`tern plugin remove meryu-preview`
   - 源码链接（链接副本）：`tern plugin unlink meryu-preview`

先执行清理命令，再执行 `remove` 或 `unlink`。如果只停用或解除链接而不清理，主题文件可能留在 Tern 的主题目录中，重新加载插件时也会再次同步。

### 正式主题与 Skill

所有命令都在**仓库根目录**运行。仓库已包含生成好的主题，首次安装和更新都可直接运行[安装脚本](../scripts/install.py)。按需选择一行：

| 安装目标 | 命令 | 需要的命令行工具 |
| :-- | :-- | :-- |
| Antigravity | `python scripts/install.py --antigravity` | — |
| Tern（正式版） | `python scripts/install.py --tern` | `tern` |
| Tern 观测窗预览版（源码链接） | `python scripts/install.py --tern-preview` | `tern` |
| Tern 观测窗预览版（归档复制） | `tern plugin install ./tern-preview` | `tern`，在解压后的归档目录运行 |
| VS Code | `python scripts/install.py --vscode` | `code`，可用 `VSCODE_CLI` 指定其他命令，如 `code-insiders` |
| 设计系统 Skill | `python scripts/install.py --skill` | — |

要安装全部正式项目，运行 `python scripts/install.py`。缺少 VS Code 命令时会跳过该扩展；缺少 `tern` 会中断安装。安装脚本不会替你选择主题或修改外观偏好。

- **Antigravity**：插件默认同步到 `~/.gemini/config/plugins/meryu/`。在插件页点击 **Apply**，夜间选 **Meryu Nocturne**，日间选 **Meryu Glacier**。
- **Tern（正式版）**：安装脚本将 `meryu` 插件链接到本仓库的 `tern/`，请保留该目录。按 `Ctrl+Shift+M` 分别选择暗色和亮色主题。两种版本的区别和可选仪表见 [Tern 使用说明](../tern/README.md)。
- **设计系统 Skill**：`.agents/skills/meryu-aesthetic/` 的全部内容和仓库根目录的 `palette.json` 默认同步到 `~/.gemini/config/skills/meryu-aesthetic/`。安装目录中的色板仅供参考，更新时修改仓库中的色板并重新同步。

Antigravity 和 Skill 可分别用 `AGY_PLUGIN_DIR` 和 `AGY_SKILL_DIR` 指定安装目录。**请使用专用目录**，更新会覆盖同名文件，保留其余文件。

### VS Code

安装脚本从仓库内的主题 JSON 离线打包并安装扩展。也可以先[构建](#构建与校验)，再在扩展面板选择“从 VSIX 安装...”，打开 `vscode/meryu.vsix`。

按 `Ctrl+K Ctrl+T` 选择 **Meryu Nocturne** 或 **Meryu Glacier**。如需跟随系统昼夜切换，在用户 `settings.json` 中设置：

```json
{
    "window.autoDetectColorScheme": true,
    "workbench.preferredDarkColorTheme": "Meryu Nocturne",
    "workbench.preferredLightColorTheme": "Meryu Glacier"
}
```

主题适配 VS Code 现代与传统两种界面。普通只读变量与属性保持原色，数字、布尔值和枚举成员用朱砂色。函数声明比调用更醒目，具体区分取决于语言服务和语法支持。扩展只使用原生颜色接口，不注入 CSS，不修改用户设置，也不叠加 Tern 版 Meryu Observatory 的星盘壁纸、玻璃模糊与动效。

## 平台与验证范围

预览版 0.3.0 的测试目标是 Linux 上的 Tern 1.0.7。插件适配 Linux、macOS 和 Windows 的配置路径，尚未在 macOS 和 Windows 桌面实测。已知限制见 [CHANGELOG.md](../CHANGELOG.md)。归档安装需要 `tern` 命令。

## 修改配色与图形

三端共用 [palette.json](../palette.json) 中的色板，弦月与字标的正式 SVG 原稿位于 [brand/](../brand/)。修改源文件后先构建，再安装需要更新的主题。不要直接编辑 `*/themes/`、`antigravity/assets/*.svg`、`tern/crescent.svg` 或 `vscode/icon.png`，这些生成文件随仓库提交以便直接安装。

| 路径 | 职责 |
| :-- | :-- |
| [scripts/palette.py](../scripts/palette.py) | 解析色名，合成透明图层和语法明度层级，提供 WCAG 对比度计算 |
| [scripts/identity.py](../scripts/identity.py) | 从品牌 SVG 生成共用徽章与路径 |
| [antigravity/scripts/build.py](../antigravity/scripts/build.py) | 映射主题字段，控制星盘构图和壁纸光照，使用 [透镜遮罩](../antigravity/assets/src/lens-g2-mask.webp) |
| [Tern 构建与运行入口](../tern/README.md#构建与运行边界) | 映射 omp 与终端，生成观测窗 CSS；宿主组件范围见 [Tern 组件表](../tern/component-map.md) |
| [vscode/scripts/build.py](../vscode/scripts/build.py) 和 [syntax.py](../vscode/scripts/syntax.py) | 映射工作台、集成终端、TextMate 与语义高亮 |

### 色板字段

| 你想改什么 | 在 `palette.json` 里改哪里 |
| :-- | :-- |
| 外壳、侧栏、阅读区、浮层 | `dark` 或 `light` 下的 `shell`、`chrome`、`paper`、`card` |
| 当前项、链接、选区 | `line` 是定位主线，`optic` 是可读的青色文字，`beam` 是光效与选区用色 |
| 关键字、函数、常量等语法色 | `syntax` 把语法角色映射到基础色名。`constant` 和错误色 `seal` 分开 |
| 卡片、边缘、选中底色 | `layers` 指定 `source` 和明暗两套十六进制透明度。带 `over` 的图层会先与指定底色合成 |
| Tern 和 VS Code 的光标与 ANSI 16 色 | `terminal.dark`、`terminal.light`，ANSI 顺序为标准八色再接高亮八色 |

基础色写 `#RRGGBB`，也可以直接引用同模式的一个原色名。例如改 `dark.line` 会一起改变夜间主线、引用它的字符串与终端光标。只想改夜间字符串时，改 `dark.string`，不要改 `line`。

昼夜共用语法映射：关键字钴蓝、函数青、字符串金、数字与常量朱砂、类型淡紫，注释灰蓝。Tern 与 VS Code 共用终端光标和 ANSI 16 色，夜间光标为琥珀金，日间为深青。

新应用从 `scripts.palette` 读取 `PALETTES["dark"]` 和 `PALETTES["light"]`，映射 `vars`、`syntax`、`detail` 和 `effects`，不要导入其他应用的构建脚本。

## 构建与校验

安装 Python 3.12 或更高版本后，在仓库根目录运行[构建脚本](../scripts/build.py)，生成三端主题和 `vscode/meryu.vsix`。修改弦月或徽章色值后，需要用 `resvg` 重新生成 `vscode/icon.png`；构建脚本找不到它时会沿用仓库内的 PNG。

```sh
python scripts/build.py
```

构建会审计三端的 WCAG 对比度并静态校验 Tern CSS。若有 `xmllint`，还会检查 Antigravity 的 SVG。任一检查失败时，脚本以非零退出码结束。

只构建 Tern 主题（包括预览版产物）：

```sh
python tern/scripts/build.py
```

构建本地预览归档和校验和：

```sh
python scripts/package_preview.py <输出目录>
```

该命令生成 `meryu-observatory-preview-0.3.0.zip`、`meryu-observatory-preview-0.3.0.tar.gz` 和 `SHA256SUMS`。构建成功只说明产物已生成且检查通过，不代表宿主已加载插件，也不代表已发布。

## 许可

原始源代码、构建与安装脚本以及文档采用 MIT License。原始视觉作品，包括插画、徽章、纹章、弦月与字标、图标，以及嵌入样式表或 JSON 的原创 SVG，采用 CC BY-NC 4.0，署名 “Meryu contributors”。第三方素材不包含在上述两种许可内，仍适用其自身条款。完整条款见 [LICENSE](../LICENSE)。发布归档在 `tern-preview/` 包内附带 `LICENSE` 和 `NOTICE`。

### 生成全部安装包

源码命令需要 Python 3.12+。也可使用 `scripts/build.sh`、`scripts/install.sh` 或同名 `.ps1` 入口。以下命令使用新的空目录，不会发布或安装：

```sh
python scripts/package_all.py ../meryu-dist
python scripts/check_portable.py ../meryu-dist
```

用 `SHA256SUMS` 核对下载的包。安装成品无需构建工具：

- Tern：任选 ZIP 或 tar.gz 解压，运行 `tern plugin install ./tern` 或 `tern plugin install ./tern-preview`。
- VS Code：在扩展面板选择“从 VSIX 安装…”。
- Antigravity：把解压出的 `meryu/` 放入 `~/.gemini/config/plugins/` 或自定义插件目录。
- Skill：将 `meryu-aesthetic/` 或 `stellar-light/` 解压到工具识别的 Skills 目录。艺术家人格单独打包在 `art-profile.zip` 中。
