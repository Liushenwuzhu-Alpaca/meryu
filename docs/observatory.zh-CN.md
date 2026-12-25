[← Meryu](../README.zh-CN.md) · [English](observatory.md)

# Observatory · 初光

First Light 是 Tern 观测窗的独立预览版。安装后按 `Ctrl+Shift+M`，在亮、暗两侧分别选择 **Meryu Observatory Preview**。下文的昼夜对照图均为左夜右昼。

[安装与停用](../tern/README.md#独立预览版) · [已知限制](../CHANGELOG.md)

## 星野画廊

我为新会话首页画了两组插画。切换昼夜时，画面会随配色变化。想换一幅画，可以在 Tern 里更改开场样式。

**写给群星的一封信** · Shockwave

![写给群星的一封信，昼夜开场原画](images/letter.png)

**月泊** · Dot-matrix

![月泊，昼夜开场原画](images/moor.png)

选用 Random 时，Tern 按窗格选画。在同一窗格里切换标签或执行 `/new` 都不会重新抽取。

文件图标也分昼夜两套。Tern 的状态角标仍然显示在图标旁边。

![文件图标选集](../.agents/skills/meryu-aesthetic/plates/files.png)

## 回港与月汐

进入对话后，开场画换成阅读器画框「回港」。分屏时，画框随窗格缩放，正文所在的一列会遮住底画。下方是输入区的「月汐」，停止和跳过按钮仍在原位。

![回港右上角与月汐输入区的昼夜纹样](images/reader.png)

*阅读器样式局部，使用预览版 CSS 在浏览器中单独渲染。手机、画中画和 glimpse 窗格不显示回港画框。*

## 悬弦与书口

横排标签下方的悬弦标出当前会话，标签栏边缘有一行细刻度。换成竖排后，切换会话时会看到薄页展开。文字和点击区域不随纸页移动。

![竖排标签翻页](../.agents/skills/meryu-aesthetic/plates/page.gif)

## 回弦与《诸天加冕》

文件树里，悬停、当前文件和键盘焦点各有自己的标记。指针经过文件名时，下方会闪过一道细线。

![回弦的余响](../.agents/skills/meryu-aesthetic/plates/ripple.gif)

把长列表滚到底，就能看到最后一个文件下方的《诸天加冕》。

<p align="center"><img src="images/crown.png" width="480" alt="Tern 文件树卷末实机局部"></p>

## 星图与星仪

打开命令面板「星图」，上下两沿会展开。切换分类时，光沿分类栏移动；移动选中行时，行下的笔画会重新落下。没有匹配项时，面板里会出现一尾跃出水面的鱼。

![搜索 split 时的星图，昼夜实机截图拼合](images/horizon.png)

状态栏的「星仪」用短柱、分段和曲线分别表示 CPU、内存和网络活动。磁盘一栏显示剩余空间。把指针移到挂件上可以查看详情；缺少的挂件可通过 **Edit widgets…** 添加。

![Tern 状态栏实机局部](images/instruments.png)

## 星笺、星语与星邮

「星笺」包括输入框、模型与推理力度选择器和发送键。输入框获得焦点时，边框会亮起。「星语」用于菜单和提示框，「星邮」用于通知。警告和错误仍沿用 Tern 原生图标。

![星邮通知的悬枝与翻角](../.agents/skills/meryu-aesthetic/plates/mail.gif)

本页三段动图均为浏览器局部复现。开启减少动态效果后，翻页和星图过渡会停用。高对比度下部分控件保留原生样式，详见 [Tern 插件说明](../tern/README.md#六组设计)。
