# Tern 桌面主题能改哪些组件

这里按宿主源码列出 CSS 入口和限制。Meryu 已交付的效果与启用条件见 [插件说明](README.md)。下文路径相对 Tern 源码仓，`styles/` 和 `src/view/` 省略前缀 `app/tern/`。类名用于定位当前实现，升级后需核对源码。

主题可以改 `:root` 变量或直接选中元素。主题规则排在宿主和插件之后，声明按 `!important` 处理，仍让位于内联 `!important`。局部覆盖要限定组件，避免全局改写 `.on`、`.pop` 或 `.tree-row`。见 `docs/src/guides/themes.md:43-52`。

## Files 图标与文件行

| 位置 | 样式入口 | 宿主约束 |
| --- | --- | --- |
| 左侧文件树 | `.ft .ft-row` 和行内的 `.ft-ic` 都带条目属性。本地和远程根目录共用这套入口。给 14px × 14px 的 `.ft-ic` 设置 `background-image`，仅在有替代图的规则中隐藏其直接子元素 `svg.ico`。见 `docs/src/guides/chrome.md:502-545`、`styles/files.css:11-16,689-715`。 | 展开箭头 `svg.ico.tw` 与图标盒并列。符号链接按目标类型匹配，保留 `.link` 和 `.denied` 在 `.ft-ic::after` 上的角标，以及 Git 状态点 `.ft-st`、文件名状态色和忽略项的淡化。见 `src/view/files/rows.rs:426-456`、`styles/files.css:704-715,821-871`。 |
| 左侧文件树的选中与滚动 | 行的 `::before` 分别绘制 `:hover`、`.on` 和 `:focus-visible`；`.ft.focus .ft-row.on` 表示树持有焦点时的选中项。保留连续多选的上下拼接。见 `styles/files.css:907-972`。 | 虚拟列表只挂载可视区附近和键盘定位的行，按条目属性而非行序号匹配。保留 24px 行高和内容缩放；面板宽度与宿主预留宽度使用窗口像素，单改 CSS 不会同步布局计算。见 `src/view/files/rows.rs:1-4,865-879`、`styles/files.css:1-4,54-60`、`lib/kit/styles/tree.css:24-28`。 |
| 右侧文件管理器 | 列表与分栏用 `.ex-row-ico`，网格用 `.ex-tile-ico`，画廊用 `.ex-strip-ico`。见 `src/view/explorer/items.rs:850-867,915-929,1000-1016,1173-1184`。 | 这些图标盒没有左侧文件树的条目属性，不能照搬其名称匹配规则。网格和画廊还有缩略图，网格另有 Git 标记；各视图的虚拟行距由宿主计算。见同文件 `1-46`。 |
| 全局图标 | `.ico` 也用于菜单、导航和通知，按所属控件限定选择器。见 `lib/kit/styles/base.css:445-454,684-703`、`styles/inbox.css:31-48`。 | 隐藏全局 `.ico` 会连其他控件的图标一起隐藏；即使限定到 `.ft-row`，也会误伤展开箭头。见 `src/view/files/rows.rs:8-17`。 |

### 左侧文件树的图标回退

- **文件**：`[data-kind='file']` 下依次取精确名称（`[data-name='cargo.lock']`）、最长匹配后缀（`[data-name$='.test.ts']`）、末段扩展名（`[data-ext='ts']`）、默认文件图标。名称和扩展名均为小写。`.env`、无点或末尾是点的名称，其 `data-ext` 为空。
- **目录**：`[data-kind='dir']` 用 `data-open='true'` 和 `data-open='false'` 区分展开与收起。先取同名目录对应状态的图标，再退到该状态的默认目录图标。折叠成一行的目录链只取末级名称。目录的 `data-ext` 为空，文件没有 `data-open`。
- **层叠顺序**：宿主提供属性，CSS 决定命中哪张图。选择器优先级相同时，默认规则写在前面，后缀由短到长，精确名称最后写；同名目录的开合规则同时匹配名称和状态。见 `docs/src/guides/chrome.md:502-545`。插件全局样式的相对 `url()` 从 `plugin.toml` 所在目录解析；图片被拒绝时，隐藏原图的声明仍会生效。见同文 `467-490`。

## 其他桌面组件

| 组件 | 样式入口 | 宿主约束 |
| --- | --- | --- |
| 命令面板 | 用 `.tn-cmdk` 限定范围，区分 `.tn-pl-item[aria-selected='true']` 的键帽与普通键帽。见 `src/view/palette.rs:904,1003`、`styles/overlays.css:29,234-249`。 | 模糊检索对象、范围切换和回车动作由宿主决定。见 `src/view/palette.rs:1-17`。 |
| 垂直标签 | `.tn-vt .nav-row` 区分 `:hover` 和 `.on`，图标尺寸用 `--dk`，保留 `data-tc` 对应的自定义标签色。见 `styles/tabs.css:49-75`、`src/view/tabrow.rs:256-261`。 | 方向由外观设置选择；会话分组、过滤和跨会话点击由宿主处理。见 `docs/src/guide/settings.md:12`、`src/view/vtabs.rs:3-10,28-39`。 |
| 状态栏仪表 | `#widgetbar .wg` 可按 `data-widget`、`data-style`、`data-tone` 定位；条形填充和圆环弧线共用 `--wg-fill`。见 `docs/src/guides/chrome.md:231-239`、`styles/widgets.css:186-209`。 | 用户在编辑器中增删仪表、选择样式。`--v` 是条形显示比例，覆盖它会使图形与读数不符。见 `docs/src/guides/chrome.md:121-126`、`styles/widgets.css:193-196`。 |
| 原生时钟 | `.wg-clock-dial` 内可分别设置表圈、刻度、时针、分针和轴心。 | 保留夜间底色、悬停提亮和日进度轨道的 `--v`。见 `styles/skins/clock.css:43-130`。 |
| CPU 仪表 | `.wg-cpu-col.now` 是最新样本；历史柱上的 `.warn`、`.bad` 仍表示当时的告警。见 `styles/skins/cpu.css:20-55`。 | 柱图显示最近 12 个采样点，不是把当前读数分成 12 格。见 `src/view/widgets/skins/cpu.rs:1-15,37-53`。 |
| 应用内菜单 | 弹层共用 `.pop`；菜单行导出 `::part(label)`、`::part(keys)` 等。见 `lib/kit/styles/menu.css:1-7`、`lib/kit/styles/menu-row.css:1-27`。 | 菜单互斥、关闭与提交由宿主处理，不涉及操作系统菜单。见 `src/view/menus.rs:1-8`。 |
| 设置窗口 | `.pf.sheet`、`.tn-pf-scrim`、`.tn-stage > .pf` 对应窗口、遮罩和尺寸规则。内容随字号缩放，窗口边距用窗口像素。见 `styles/prefs.css:1-14`。 | 控件外观不改变选项值。设置页及生效方式见 `docs/src/guide/settings.md:3-12`。 |
| 项目搜索 | `#tn-ps` 内 `.ps-mark` 是命中，`.ps-del` 和 `.ps-ins` 是替换前后，可分别设置底色、文字和删除线。见 `styles/search.css:1-9,397-413`。 | 搜索根目录、执行主机、结果分组和跳转由宿主决定。见 `src/view/search/mod.rs:1-13`。 |
| 终端查找 | 稳定变量 `--tv-m1` 和 `--tv-m2` 分别表示普通命中和当前命中，与 `--tv-sel` 选区分开。见 `docs/src/styles/variables.md:277-281`。 | 查找条会测量自身位置以避开当前命中。给 `div.tn-find` 加位移动画会干扰定位。见 `styles/term-find.css:21-29`。 |
| Git 差异 | 在 `.gb-surface` 内区分 `.kd-r`、`.kd-h` 的 `.add` 和 `.del`。`.kd-g` 是行号栏，`.mk` 用比整行更强的底色标出行内差异。见 `styles/diff-rows.css:1-9,66-100`。 | 差异行样式与拉取请求共用。单栏或双栏、折叠范围与行内标记由宿主生成。见 `src/view/git/diff/mod.rs:5-14`、`src/view/git/diff/body.rs:1-8`。 |
| 通知 | `.tn-ib-badge.on` 是打开状态，`.tn-ib-pip` 显示计数。短提示用 `--accent`、`--warn`、`--bad` 区分图标，边框保持中性。见 `styles/inbox.css:31-58`、`lib/kit/styles/toast.css:1-11`。 | 通知中心汇总范围、计数和入口由宿主管理，不涉及系统通知。见 `src/view/inbox.rs:1-14`。 |
| 空状态 | 命令面板 `.tn-pl-empty-ic` 和 Git 历史 `.kg-empty-mark` 已有同心环，可单独调整。见 `styles/overlays.css:257-278`、`styles/git-graph.css:765-789`。 | 文件树 `.ft-state` 同时承载加载、空目录、无跟随目标和无匹配，整层加图会影响所有状态。见 `styles/files.css:1172-1192`。 |
