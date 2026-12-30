# Meryu 幻灯片主题与组件手册

基于 Reveal.js 5.1.0 构建的古典天文图志风幻灯片系统。所有色彩与表面层级由仓库 [palette.json](../palette.json) 经 [build.py](build.py) 生成至 [meryu.css](meryu.css)，并在构建期自动校验昼夜对比度门禁；品牌徽标取自 [brand/](../brand/)，博物志线刻原稿取自 [星野博物志](./folio/)。

## 星野长卷 · 创世手稿

[组件台](genesis.html)与[空白母版](starter-genesis.html)是独立入口，沿用原来的离线依赖。原有博物志、学术版和星野长卷仍从 `index.html`、`starter.html` 和 `components.html` 进入。

```sh
./slides/fetch_vendor.sh  # 首次获取仓库规定的依赖；已有缓存可跳过
python slides/build.py
cp slides/starter-genesis.html slides/my-talk.html
```

直接在浏览器中打开 `slides/genesis.html`，不需要本地服务。选中 M01–M31 中的一项，点「源码」，复制未渲染的 `<section>` 到 `my-talk.html` 的 `.slides` 内。修改标题、`data-deck-title`、章节 `id` 与 `href="#/目标ID"`；示例使用合成数据。保留相对目录结构，单独拷走 HTML 不会携带资源。

- **浏览**：`?catalog=16` 直达绘桥。用方向键选件、Z 看局部、M 切昼夜，点「重绘」从头逐笔走。点「从此页放映」后，左右键可回退和前进，O 打开总览，C 返回组件台。`?present` 直接放映。母版没有组件台脚本。
- **版式**：每页用一个顶层 `section`。`data-variant` 可取 `cover`、`toc`、`section`、`focus`、`folio`、`colophon`。`data-leaf="engine"` 是第二种章扉。默认正文为 `text`；`divide`、`bridge`、`lens`、`circuit`、`measure`、`charts`、`proof`、`split` 分别对应双联、桥、透镜、架构、尺表、双图、证明、代码对读。`data-section-title` 是页脚短题，`data-backup` 另起附录编号。按 1600 × 900 画板撰写，窄窗等比缩放；建议保持短标题、三项目录、三片透镜和三栏读数。
- **逐步讲解**：桥按 `.orbit-step` 的数量分配行程，母版用三步，组件台用四步。透镜按三个 `.chronicle-item` 的次序点亮。添加 `fragment` 后可逐步推进。架构图上的 SVG 分组与代码共用 `data-fragment-index`；代码 `data-line-numbers` 的第一组入页即亮，后续各组与图上的步骤对应。
- **尺表与对读**：`.vernier-bars` 指定正数 `data-max` 和 `data-unit`。每条 `.vernier-row` 给出非负 `data-value`，以相同 `data-key` 对应表格行，不要求排序一致。一页多组时，每对用 `data-scale-group` 包裹。双栏 `code` 内用 `<span data-op="运算名">…</span>` 包住一行或连续多行，同名操作可重复；不需填写两边行号。
- **打印**：用 `?mode=light&print-pdf` 打开组件样例或母版，选择无边距并打印背景。每张图版只印一页，步骤展开，操作控件隐藏。

`genesis/` 内 18 幅 SVG 为 Meryu contributors 原创美术，按 [CC BY-NC 4.0](../LICENSE) 署名使用。品牌图来自 `brand/`，悬穹图与原有主题共用 `engraving.js`。`build.py` 校验昼夜墨色并在本地生成 `genesis/assets.js`；修改 SVG 后重新构建，不手改或提交生成的离线索引。第三方脚本和字体沿用各自许可，不包含在索引内。

## 构建与本地预览

在**仓库根目录**运行以下命令：

```sh
# 1. 拉取离线前端依赖（Reveal.js 5.1.0、KaTeX 0.16.11、Cormorant Garamond 字体）
./slides/fetch_vendor.sh

# 2. 编译 meryu.css 并执行昼夜表面与组件对比度检查
uv run --no-project python slides/build.py

# 3. 启动本地静态服务
uv run --no-project python -m http.server 8765 --bind 127.0.0.1
```

启动后在浏览器访问：

- 完整 14+4 页示范报告：`http://127.0.0.1:8765/slides/index.html`
- 全模块活体总览与审校台（`M01`-`M31`）：`http://127.0.0.1:8765/slides/components.html`
- 6+1 页空白起步母版：`http://127.0.0.1:8765/slides/starter.html`

## 从 `starter.html` 快速新建演示

直接复制空白母版即可开始撰写新的报告，无需修改样式表或运行时脚本：

```sh
cp slides/starter.html slides/my-talk.html
```

随后在浏览器打开 `http://127.0.0.1:8765/slides/my-talk.html` 即可实时预览。修改 `<title>` 与 `.reveal` 上的 `data-deck-title` 后，每张主图版页脚会自动同步标题与当前章节名。

## 昼夜模式、博物志切换与 PDF 导出

- **昼夜切换**：按键盘 `M` 键、点击左下角胶囊切换「夜色 / 昼色」，或在 URL 中传入 `?mode=dark` / `?mode=light`。
- **场景专属插画与博物志切换**：默认（`?folio=` 为空）自动按页面场景挂载手绘专属双态矢量插画——目录页 `toc-meridian`（《子午悬仪 · 银羽星钟》）、章节开襟页 `section-crest`（《斜襟燕尾 · 二十三度半星仪》）、三尺度装帧页 `celestial-vault`（《星历悬穹 · 浑仪观测台》）与牌记尾页 `colophon-seal`（《星回牌记 · 双羽浑仪藏书印》）。也可通过下拉框或 `?folio=celestial-vault|butterfly|booktide|phonobloom|whaleship|none` 全局切换套件；单图挂点 `data-folio-plate` 同时支持新归档彩釉画版 `drift`（《游天馆》）、`tideglass`（《星潮漏》）、`totality`（《食甚之前》）、`last-train`（《往天顶的末班车》）及线稿 `suxing`（《溯星》），运行时会自动隔离内部渐变 ID、保持原图比例并在白昼模式下为夜景画版垫上深靛画芯框。
- **演讲辅助键**：按 `S` 打开讲者备注窗口，按 `O` 进入全局缩略图总览。
- **导出 PDF**：点击左下角「打印视图」或在地址后追加 `?print-pdf`（可与模式参数组合，例如 `?mode=light&print-pdf`），在 Chromium 浏览器中按打印并选择「另存为 PDF」，边距设为「无」、勾选「背景图形」。

## 页面版式最小片段

### 1. 星图扉页 (`data-variant="cover"`)

```html
<section data-variant="cover">
    <div class="meryu-cover-top"><div data-meryu-brand></div></div>
    <div class="meryu-cover-main">
        <h1>报告主标题</h1>
        <p class="meryu-cover-subtitle">副标题与研究范围说明。</p>
    </div>
    <div class="meryu-cover-bottom">
        <span>汇报团队 · 2026</span>
        <span class="meryu-epigraph">lLYNkAkE Ameryu_lyuma ess olo/.</span>
    </div>
</section>
```

### 2. 目录页 (`data-variant="toc"`)

```html
<section data-variant="toc">
    <h2>目录</h2>
    <div class="toc-grid">
        <ol class="toc-list">
            <li class="toc-item is-active">
                <span class="toc-num">I</span>
                <div class="toc-body">
                    <div class="toc-title" data-plates="图版 III - VII">第一章标题</div>
                    <div class="toc-desc">本章核心议题简介。</div>
                </div>
            </li>
            <li class="toc-item is-dim">
                <span class="toc-num">II</span>
                <div class="toc-body">
                    <div class="toc-title" data-plates="图版 VIII - XI">第二章标题</div>
                    <div class="toc-desc">后续章节内容简介。</div>
                </div>
            </li>
        </ol>
        <div data-toc-folio="toc-meridian"></div>
    </div>
</section>
```

### 3. 章回开襟扉页 (`data-variant="section"`)

```html
<section data-variant="section">
    <div class="meryu-section-left">
        <div class="meryu-section-num">I</div>
        <div data-section-folio="section-crest"></div>
    </div>
    <div class="meryu-section-right">
        <h2>章节标题</h2>
        <p>章节导语。</p>
    </div>
</section>
```

### 4. 中场单句聚焦页 (`data-variant="focus"`)

若 `.focus-wrap` 内未手写 `.focus-rail`，运行时会自动在上下挂载渐隐星轨。

```html
<section data-variant="focus">
    <div class="focus-wrap">
        <div class="focus-eyebrow">阶段小结</div>
        <p class="focus-quote">整场报告最核心的一句判断或转折结论。</p>
        <p class="focus-sub">补充说明与下一章节的过渡铺垫。</p>
    </div>
</section>
```

### 5. 博物志三尺度套印页 (`data-variant="folio"`)

```html
<section data-variant="folio">
    <div data-folio-corner="celestial-vault"></div>
    <div class="cols-minor align-center">
        <div>
            <h2>图版说明标题</h2>
            <div data-folio-rule="celestial-vault"></div>
            <ol><li>要点一</li><li>要点二</li></ol>
        </div>
        <figure class="plate-mount">
            <div data-folio-plate="celestial-vault"></div>
            <figcaption>图版说明文字</figcaption>
        </figure>
    </div>
</section>
```

### 6. 纯 Markdown 页面 (`data-markdown`)

```html
<section data-markdown>
    <textarea data-template>
## 页面标题

- 要点一与行内代码 `BLOCK_M=64`
- 要点二

> 引用说明。
    </textarea>
</section>
```

### 7. 书籍牌记尾页 (`data-variant="colophon"`)

```html
<section data-variant="colophon">
    <div class="colophon-wrap">
        <div data-meryu-brand></div>
        <div class="colophon-ornament">
            <div data-colophon-folio="colophon-seal" data-folio-role="rule"></div>
        </div>
        <h2 class="colophon-title">感谢聆听 · 欢迎交流</h2>
        <div class="colophon-grid">
            <div class="colophon-cell"><strong>致谢</strong><span>合作者与团队说明。</span></div>
            <div class="colophon-cell"><strong>归档</strong><span>代码与复现入口。</span></div>
            <div class="colophon-cell"><strong>索引</strong><span>附录备查材料导航。</span></div>
        </div>
        <div class="colophon-links">
            <a class="backup-ref" href="#/backup-proof">附录 B1 · 补充证明</a>
        </div>
        <div class="colophon-imprint">
            <span class="meryu-epigraph">lLYNkAkE Ameryu_lyuma ess olo/.</span>
            <span> · 汇报单位 · 2026</span>
        </div>
    </div>
</section>
```

### 8. 附录备份页 (`data-backup`) 与正文互跳

```html
<!-- 正文页中放置跳转徽章 -->
<a class="backup-ref" href="#/backup-proof">→ 附录 B1</a>

<!-- 附录页不计入主线总页码，页脚自动显示「附录 B1」（可用 data-section-title 自定义左栏副标题） -->
<section id="backup-proof" data-backup>
    <span class="backup-badge">附录 B1</span>
    <h2>附录标题</h2>
    <a class="backup-ref" href="#/slide-theorem">← 返回正文</a>
</section>
```

## 内容组件最小片段

### 对照、引用与逐步讲解

- [M29 星等矩阵](components.html#M29)：用 `table.star-matrix` 排列特性，单元格和图例共用 `<span class="star-state" role="img" aria-label="支持"></span>`。可选名称为「支持」「部分支持」「不支持」。用 `col.is-ours` 标出目标列，并在图例中解释半蚀符号。
- [M30 双栏](components.html#M30)：在 `.split-plate` 内放两个 `figure`，每栏用 `figcaption` 标出改造前后，下接图、代码或 SVG。
- [M31 文献星签](components.html#M31)：把 `aside.citation-ribbon` 放在正文末尾，每篇文献写在一个 `cite` 内，用 `em` 标出会议与年份。
- 在 `.orbit-step`、`.chronicle-item` 或 `.vernier-row` 上加 `fragment` 类，按左右方向键逐步讲解或回退。静态步骤用 `is-active`，勿与渐进状态混用。系统开启减少动态效果时，按键顺序不变。
- [图版 IX](index.html#/slide-kernel) 用 SVG 的 `<g class="fragment" data-fragment-index="0">` 包住同一步的节点与引线。给代码的 `data-fragment-index` 设相同起始编号，第一组行号在入页时高亮，后续各组依次与图同步。

### 栅格与基础组件

布局容器提供 `.cols-2`、`.cols-3`、`.cols-major`（左宽右窄）、`.cols-minor`（左窄右宽）、`.stack-v`（纵向堆叠）和 `.align-center`。

- **星轨步骤条 (`.orbit-steps`)**：

```html
<div class="orbit-steps">
    <div class="orbit-step"><span class="orbit-node">I</span><strong>步骤一</strong><span>简述</span></div>
    <div class="orbit-step is-active"><span class="orbit-node">II</span><strong>当前步骤</strong><span>高亮节点</span></div>
</div>
```

- **藏书票重点匣 (`.plaque` / `.plaque-seal`)、引文与底批注 (`.takeaway`)**：

```html
<div class="plaque"><h3>核心结论</h3><p>内容说明。</p></div>
<div class="plaque plaque-seal"><h3>适用边界</h3><p>例外与退化条件。</p></div>
<blockquote><p>引用正文。</p><cite>出处说明</cite></blockquote>
<div class="takeaway">本页总结句。</div>
```

- **分度弧读数仪 (`.dial-stat`)、星历表 (`table`) 与代码块 (`pre[data-lang]`)**：

```html
<div class="dial-stat">
    <div class="dial-value">178.9<span class="dial-unit">TFLOP/s</span></div>
    <div class="dial-label">32K 实测吞吐</div>
    <span class="dial-delta">较基线提升 2.41×</span>
</div>
```

表格当前行加 `tr.is-current`，状态微签使用 `.tag`、`.tag-optic`、`.tag-seal`；数值强调使用 `.dim`、`.accent`、`.accent-gold`。离线染色公式托匣 `.math-plate` 支持式号 `.math-num`、底沿符号释义栏 `.math-gloss` 以及 `\htmlClass{dim}`、`\htmlClass{accent}`、`\htmlClass{accent-gold}` 局部着色：

```html
<div class="math-plate">
    <div class="math-plate-stage">
        <div class="math-plate-expr">$$\ell^{(j)} = \htmlClass{dim}{\ell^{(j-1)}} \cdot \htmlClass{accent}{e^{m^{(j-1)} - m^{(j)}}} + \sum_{i \in B^{(j)}} e^{x_i - \htmlClass{accent-gold}{m^{(j)}}}$$</div>
        <span class="math-num">（式 I）</span>
    </div>
    <div class="math-gloss">
        <span class="math-gloss-item dim"><span class="math-gloss-dot"></span>历史分母</span>
        <span class="math-gloss-item accent"><span class="math-gloss-dot"></span>在线衰减因子</span>
        <span class="math-gloss-item accent-gold"><span class="math-gloss-dot"></span>当前行极值</span>
    </div>
</div>
```

代码块通过 `<pre data-lang="Python"><code class="language-python" data-trim data-line-numbers="1-4|6-9">...</code></pre>` 渲染。

### 对比与论证组件

- **双翼对比框 (`.diptych`)**：

```html
<div class="diptych">
    <div class="diptych-pane is-prior">
        <div class="diptych-head"><span class="diptych-label">已有瓶颈</span><h3 class="diptych-title">旧方案局限</h3></div>
        <ul><li>瓶颈描述。</li></ul>
    </div>
    <div class="diptych-axis" aria-hidden="true"></div>
    <div class="diptych-pane is-ours">
        <div class="diptych-head"><span class="diptych-label">本文方案</span><h3 class="diptych-title">改进机制</h3></div>
        <ul><li>核心收益。</li></ul>
    </div>
</div>
```

- **定理与命题匣 (`.theorem`)**：

```html
<div class="theorem">
    <span class="theorem-badge">命题 I</span>
    <h3 class="theorem-title">命题标题</h3>
    <div class="theorem-body"><p>形式化陈述与公式。</p></div>
    <div class="theorem-note">成立条件与数值上界附注。</div>
</div>
```

- **纵向星轨推导轴 (`.chronicle`)**：

```html
<div class="chronicle">
    <div class="chronicle-item is-active">
        <span class="chronicle-pin">I</span>
        <div class="chronicle-content">
            <div class="chronicle-title">步骤标题</div>
            <div class="chronicle-desc">步骤说明。</div>
        </div>
    </div>
</div>
```

### 数据与图解组件

- **水平游标对比条 (`.vernier-bars`)**：支持 `.is-overflow`、`.is-baseline`、`.is-current` 三种状态。

```html
<div class="vernier-bars">
    <div class="vernier-row is-baseline">
        <span class="vernier-label">基线方案</span>
        <div class="vernier-track"><div class="vernier-fill" style="--pct: 62%;"></div></div>
        <span class="vernier-val">31.4 GB</span>
    </div>
    <div class="vernier-row is-current">
        <span class="vernier-label">当前方案</span>
        <div class="vernier-track"><div class="vernier-fill" style="--pct: 22%;"></div></div>
        <span class="vernier-val">11.3 GB</span>
    </div>
</div>
```

- **二维星象象限定位图 (`.quadrant`)**：通过内联变量 `--x`、`--y` 定位各方案点，当前方案添加 `.is-ours`。

```html
<div class="quadrant">
    <div class="quadrant-stage">
        <div class="quadrant-axis-x">吞吐（高）</div>
        <div class="quadrant-axis-y">精度（高）</div>
        <div class="quadrant-zone is-tl">左上象限</div>
        <div class="quadrant-zone is-tr">右上象限</div>
        <div class="quadrant-zone is-bl">左下象限</div>
        <div class="quadrant-zone is-br">右下象限</div>
        <div class="quadrant-point is-ours" style="--x: 84%; --y: 80%;">
            <span class="quadrant-dot"></span>
            <span class="quadrant-tag">本文方案</span>
        </div>
    </div>
</div>
```

- **双图并置托架 (`figure.plate-mount.is-dual`) 与诊断批注 (`.plate-callout`)**：

```html
<figure class="plate-mount is-dual">
    <div class="plate-pair">
        <div class="plate-sub"><svg viewBox="0 0 560 280"></svg><div class="plate-subcap">(a) 左图说明</div></div>
        <div class="plate-sub"><svg viewBox="0 0 560 280"></svg><div class="plate-subcap">(b) 右图说明</div></div>
    </div>
    <figcaption>双图总题注</figcaption>
</figure>
<div class="plate-callout">图表核心观测结论。</div>
```

- **差异高亮结构图 (`.diagram-frame` + `svg.meryu-diagram`)**：节点使用 `.diag-node`（可叠加 `.is-muted` 或 `.is-ours`），分组框用 `.diag-group`，连线用 `.diag-edge` / `.diag-edge-active`，标注用 `.diag-label`，底部配 `.diagram-legend` 与 `.legend-item` / `.legend-swatch`（`.is-muted` / `.is-ours` / `.is-flow`）。
- **页底附注、快捷键与附录跳转**：分别使用 `.footnote-rail`、`<kbd>M</kbd>` 与 `<a class="backup-ref" href="#/backup-proof">→ 附录 B1</a>`。
