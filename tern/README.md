# Meryu · Tern 主题插件

![Meryu](../brand/mark-md.svg)

Meryu 为 Tern 提供正式版纯配色与观测窗昼夜主题、可选的[天文钟和月相](#添加月相和天文钟)，以及独立的观测窗预览版。视觉规范见 [Meryu 设计系统](../.agents/skills/meryu-aesthetic/design.md)和[场景规则](../.agents/skills/meryu-aesthetic/scenarios.md)。

## 独立预览版

**Meryu Observatory Preview 0.3.0** 沿用初光（First Light）0.2.0 的插件 ID `meryu-preview`。它可与正式版 `meryu` 共存，不改变正式版主题、Antigravity、VS Code 或共享色板。测试目标为 Linux 上的 Tern 1.0.7；候选状态与已知限制见 [CHANGELOG.md](../CHANGELOG.md)。

0.3.0 让分屏里待回应的问题、当前选项和工具输出更易区分。启动提示和删除警告在窄窗也能读清。日间 Standard 阅读区预绘水面与远岸，灯塔和屋檐保留矢量细线；夜间的水面倒影共用透明度遮罩。Wide 和 Full 沿用原有背景。

### 六组设计

1. **星野画廊（Opening gallery and file icons）**：新会话首页按 Tern 开场样式显示《写给群星的一封信》（Shockwave）或《月泊》（Dot-matrix）的昼夜配对画作。选择 Random 时由宿主按窗格选取，本次会话内切换标签、昼夜不换画；同窗格 `/new` 不重新抽取。文件图标覆盖文件树及相关图标区域，保留扩展名与目录回退及宿主状态角标。进入对话后，开场画让位于 Reader 布局；对话中的 Reader 画框见下一组。
2. **回港与月汐（Harbor return and Moon Tide）**：回港是 Reader 画框，月汐是 Reader 输入区处理。回港画框保留在单窗格、分屏和放大窗格中，也保留在回复生成期间；手机、画中画（PIP）和 glimpse 窗格不套用。画框与阅读遮罩一起缩放，不再在低于 1100 px 时消失。月汐保留在原生停止和跳过控件之后。高对比度下隐藏这些装饰，保留原生控件。
3. **悬弦与书口（Hanging chord and page edge）**：横向标签栏显示当前项的悬弦、标签栏页口刻度和终端、关闭、新增按钮的小型装饰；竖向标签把会话行处理为薄页并显示翻页动画。竖向标签不显示横向标签栏的悬弦。命中区域和文字保持原位；减少动态效果时去掉动画，高对比度下隐藏装饰。
4. **回弦与《诸天加冕》（Returning chord and crown）**：文件树带悬停、当前项和键盘焦点的回弦标记、分叉与交点装饰，以及滚到底部才出现的卷末《诸天加冕》。这些效果在平铺布局中生效，横向标签和竖向标签均可显示；长文件树需滚到底部才能看到卷末。虚拟列表和交互仍由宿主管理。
5. **星图与星仪（Star Chart and Astral instruments）**：星图把命令面板处理为 Vista Base：打开时上下沿展开，切换分类与选中行时显示流光和落笔，无匹配时显示跃水飞鱼。减少动态效果时保留静态图案，高对比度下保留原生面板。星仪为 CPU 柱状、内存分段、网络曲线、磁盘剩余空间和弹性间隔绘制专用纹样，同时保留原生读数（CPU、内存、网络、磁盘和时钟）与详情浮层；挂件布局不变，缺少挂件时用 **Edit widgets…** 添加。高对比度下保留原生样式。
6. **星笺、星语与星邮（Star letter, Star words, and Star mail）**：星笺处理输入笺台、模型与力度选择、聚焦边框和发送键帽；星语为菜单和提示框添加纹样；星邮为通知添加纹样。这些效果只在宿主暴露对应结构时生效，高对比度下保留原生控件。通知的警告与错误纹样尚未接入真实严重级别，警告和错误仍使用原生图标。

### 从归档安装

对照 `SHA256SUMS` 核验 `meryu-observatory-preview-0.3.0.zip` 或 `.tar.gz`，再解压到空目录。顶层的 `tern-preview/` 内含插件文件、`LICENSE` 和 `NOTICE`。在它的上一级目录运行：

```sh
tern plugin install ./tern-preview
```

`install` 会把插件复制到 Tern 的插件目录并重载守护进程中的插件，之后可以移走解压目录。更新时解压新归档并运行：

```sh
tern plugin install ./tern-preview --force
```

运行 `tern plugin list`，确认 `meryu-preview` 为 `0.3.0`。`--force` 只替换已安装副本，不会替换链接副本。

如需回退，将[初光 0.2.0](https://github.com/Liushenwuzhu-Alpaca/meryu/releases/tag/tern-preview-v0.2.0) 解压到另一个空目录，在该目录运行相同的 `--force` 命令，重启后核对版本与主题设置。

### 从源码链接

在**仓库根目录**运行[安装脚本](../scripts/install.py)：

```sh
python scripts/install.py --tern-preview
```

脚本把 `meryu-preview` 链接到仓库的 `tern-preview/` 目录，请保留该目录。等价命令是 `tern plugin link ./tern-preview`。更新链接安装时重新运行脚本或重载插件即可。无需先安装正式版，预览版也不会覆盖正式版。不要对同一个插件 ID 同时使用归档安装和源码链接；切换方式前先清理并 `unlink` 旧方式，因为 `--force` 不会替换链接副本。

### 选择预览主题

安装或重载后打开 Tern，按 `Ctrl+Shift+M`（或进入 **Settings › Appearance › Theme**），在暗色与亮色两侧各选一次：

- **Meryu Observatory Preview**：在配色上叠加观测窗预览样式。
- **Meryu Preview**：仅含配色。

若只有一侧显示图案，请检查另一侧是否也选了这个版本。插件的 `window.luau` 会在加载或重载时把两份 JSON 和两份 CSS 同步到 `<config>/themes/`，Tern 监视该目录，通常约一秒后载入。命令面板还提供 **同步 Meryu Preview 主题** 和 **移除 Meryu Preview 主题文件**。

### 停用预览版

1. 先换回其他主题。
2. 在命令面板执行 **移除 Meryu Preview 主题文件**，删除已复制到主题目录的文件。
3. 然后按安装方式移除插件：
   - 归档安装（复制副本）：`tern plugin remove meryu-preview`
   - 源码链接（链接副本）：`tern plugin unlink meryu-preview`

先执行清理命令，再执行 `remove` 或 `unlink`。只停用或解除链接而不清理时，主题文件可能留在 `<config>/themes/`，重新加载插件也会再次同步。

## 正式版：安装与选择主题

确认 `tern` 命令可用，在**仓库根目录**运行[安装脚本](../scripts/install.py)：

```sh
python scripts/install.py --tern
```

脚本把 `meryu` 插件链接到仓库的 `tern/` 目录，更新时再次运行即可重载。请保留该目录。打开 Tern，按 `Ctrl+Shift+M`（或进入 **Settings › Appearance › Theme**），在暗色与亮色两侧各选一次：

- **Meryu**：纯净 JSON 配色版，零 CSS 覆盖。
- **Meryu Observatory**：在 JSON 配色上叠加观测窗 CSS，保留原生玻璃效果。若只有一侧显示图案，请检查两侧是否都选了这个版本。

也可以在 Tern 窗格里执行以下命令启用观测窗。只切换一侧就只运行对应的一行；纯配色版把 `meryu-observatory` 换成 `meryu`。

```sh
tern ctl theme dark meryu-observatory
tern ctl theme light meryu-observatory
```

## 观测窗桌面样式

以下为正式版 **Meryu Observatory** 的桌面样式。First Light 预览版的六组设计见上文，其中 Reader 的回港画框、月汐输入区和竖向标签书口由预览插件单独提供。

横向标签栏空白处显示弦月与「星回」铭牌，OMP 新会话下方是穹顶；竖向标签列表顶部使用「中天」铭牌，新会话改用浑天仪。进入对话后换成右上角的棱镜星座。普通终端右下角是静态机芯。高对比度模式隐藏工作区背景装饰。

命令面板顶部有对焦星和刻度。文件树区分选中、悬停与键盘焦点；查找区分当前和其他命中。应用内菜单、设置和通知沿用宿主操作，空状态图标外加刻度。

| 场景 | 显示效果与设置 |
| :-- | :-- |
| 终端「行间」 | 细线标出原生命令结果和表头，切到 **Raw** 时保留整行宽度。查找无匹配时计数变红。开启 **Native prompt** 后，历史命令之间显示渐隐分隔线。主题不改变提示符设置。 |
| 代码编辑器「行标」 | 文件名、当前行号和光标同色，路径栏用细线标出当前符号。当前行铺淡青底，查找时区分当前和其他命中，保留原生选区与 Git 增删标记。 |
| Git 变更审阅「合镜」 | 右侧分卡显示未暂存和已暂存的文件，行号栏标出增删，正文突出改动的词。当前差异块和选行工具条使用同一强调色。单栏或双栏、折行、路径列表或目录树仍由你选择。 |
| Git 提交历史 | 色带串起分支名和图节点，未推送的提交编号单独着色。右侧分卡显示提交说明、作者、父提交和文件；连续选择多条提交时，第一张卡改为区间摘要。 |
| OMP Reader 工具记录「行记」 | 选择 **Chat style: Reader** 后，工具名用等宽字，命令和输出用细线分隔。运行、完成和失败沿用同一排版，失败时工具名标红。开启 **Fold work** 时显示紧凑摘要，不改变折叠偏好。 |
| OMP Reader 回答正文「合刊」 | 衬线标题区分章节，表头用浅底，细列线帮助对齐数据。正文和代码块保持紧凑，思考摘要用正体。选择 **Markdown headings: Annotated** 时保留原生标题标记和字号；高对比度下使用原生排版。 |

## 添加月相和天文钟

在命令面板打开 **Edit widgets…**，或执行 `tern ctl widgets edit on`。向下滚到 **Plugins** 分组，将「Meryu · 天文钟」或「Meryu · 月相」拖到底栏。悬停或点击查看详情。插件不会替你改动布局。Linux 下 `Ctrl+Alt+Shift+J` 切换底栏显示，`Ctrl+Shift+\` 切换横竖标签。

- **Meryu · 天文钟** (`meryu/clock`)：每分钟刷新本地时间，详情显示日期、UTC、近似格林尼治平恒星时和 UTC 日进度。观测窗主题的双针表盘显示本地时间，纯色版使用原生进度条。不替换 Tern 自带的日历时钟。
- **Meryu · 月相** (`meryu/moon`)：显示近似月相、月龄、亮面比例和下一次主要月相的 UTC 日期。按平均朔望月离线估算，不作精密星历使用。

## 构建与运行边界

修改共享[色板](../palette.json)或[品牌 SVG 正式原稿](../brand/)后，在仓库根目录运行 `python scripts/build.py` [重建三端主题](../README.md#构建与校验)。只修改 Tern 样式时，可在仓库根目录单独构建：

```sh
python tern/scripts/build.py
```

- **生成主题**：[scripts/build.py](scripts/build.py) 映射 omp 和终端颜色，生成 `crescent.svg`、`themes/*.json` 和 `themes/*-observatory.css`，不要手改这些文件。WCAG 对比度审计或 CSS 兼容性静态校验失败时，构建以退出码 1 结束。
- **预览版**：同一命令从 [scripts/preview/](scripts/preview/) 的图标、画作和组件样式生成 [独立的主题文件](../tern-preview/themes/)，只依赖随包的预览配色，不依赖本地实验目录。修改原稿后重新构建，不要直接修改产物。
- **生成样式**：[scripts/observatory.py](scripts/observatory.py) 处理玻璃材质、语法高亮、星盘、动效和 Reader 排版；[scripts/workbench.py](scripts/workbench.py) 处理终端、编辑器、文件树、搜索、Git、菜单、设置和通知。样式只能改变已有组件的外观，交互和布局由 Tern 管理，详见[组件表](component-map.md)。
- **运行插件**：Tern 插件不能直接向主题选择器注册主题。[window.luau](window.luau) 提供两个仪表，并在加载或重载时把两份 JSON 和两份 CSS 同步到 `<config>/themes/`；预览版 [window.luau](../tern-preview/window.luau) 用同样方式同步预览文件。Tern 监视这个目录，通常约一秒后载入。也可在命令面板执行对应的“同步”命令。
- **预览归档**：在仓库根目录运行 `python scripts/package_preview.py <输出目录>`，生成 `meryu-observatory-preview-0.3.0.zip`、`meryu-observatory-preview-0.3.0.tar.gz` 和 `SHA256SUMS`；归档内容仅含 `tern-preview/` 插件文件与 `LICENSE`、`NOTICE`。构建成功只说明产物和检查一致，不代表宿主已加载或已发布。

## 停用

正式版先在命令面板执行“移除 Meryu 主题文件”，再在 Preferences › Plugins 停用插件或执行 `tern plugin unlink meryu`。预览版的清理命令与 `remove`/`unlink` 的对应关系见[停用预览版](#停用预览版)。
