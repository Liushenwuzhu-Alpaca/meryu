// Capture author markup before Reveal, SVG and KaTeX decorate it.
const examples = new Map([...document.querySelectorAll('.slides > section')].map(slide => {
  const source = slide.outerHTML.replace(/ data-(?:sample|ruler-sample)="[^"]*"/g, '');
  return [slide, source];
}));

globalThis.openManuscriptCatalog = ({ deck, slides, canvas, toggleMode }) => {
  const parts = [
    ['纸面与套准', '切到净底，沿着纸边找到套准孔与桥拱底稿。'],
    ['行进页脚', '正文用单线尺，附录另起双线尺。刻度随增删页自动重排。'],
    ['书扉', '圆规两脚立在同一座城上。亮点右边的屋顶还只是银线。'],
    ['目录', '将指针停在章节上，看右侧哪张图纸留下来。点章名进入对应图版。'],
    ['章扉', '在两张章扉之间切换，看飞鸟从一张纸变成一圈时刻。'],
    ['正文与手批', '正文、手批分栏。另一张图版由 Markdown 排成。'],
    ['单句聚焦', '主句留在弦上方，解释退一层。'],
    ['归档图版', '用左下角的选项在彩绘、线稿和纯文字之间切换。'],
    ['卷末与索引', '城的最后一盏窗亮起。沿索引进入附录。'],
    ['附录', '换页核对推导、数表、矩阵与代码。每张都有返回正文的路标。'],
    ['标题与小节', '页眉、标题、命题各有一层。标题下的弧线也是透镜的吊点。'],
    ['层级列表', '主项用羽尖，次项用短箭。换图版看编号列表。'],
    ['重点与边界', '结论与成立条件各有一道收笔。比较晶体和张开的界尺。'],
    ['引文', '引号从左侧翻起，下一笔托住出处。'],
    ['结论批注', '小刻线标出句首，数字仍按阅读顺序排列。'],
    ['横向推演', '点重绘，再逐笔前进。笔锋走过的地方才有颜色，最后一笔列车进城。'],
    ['纵向推演', '重绘后逐片点亮透镜。第二片偏转的镜面把公式接到光路上。'],
    ['双联对照', '半扇门留在施工图里，另一半已经看得见远山。'],
    ['命题与证明', '先看印记、假设和公式，再翻到附录核对推导。'],
    ['四象限', '沿拱门的吊线找到原点，准星只圈住选定方案。'],
    ['指标读数', '三把弧尺对齐主读数。单位退半级，比较条件写在下方。'],
    ['游标尺', '指向一行或用 Tab 聚焦，右表同步亮起。越界值用断线箭头表示。'],
    ['数表与状态', '指向表格，反查左边的游标。换页看独立数表。'],
    ['代码', '重绘后逐步高亮。行号外的小金标指向当前代码段的首行。'],
    ['公式', '三种刻记与式中三种颜色一一对应。'],
    ['架构图', '重绘后逐笔查看数据流与右侧代码，输出时下方的指示灯才会亮。'],
    ['图版托架', '双图各用独立纵轴，对齐题注。换到单图看整幅套印。'],
    ['行内与页底', '按键、变量和旁注各有字形。沿箭头可以查看补充图版。'],
    ['星等矩阵', '刻星、半填、空心分别表示支持、部分支持、不支持。图例和数据共用同一组刻记。'],
    ['双栏代码对读', '点运算名，比较同一步在两栏的位置。一个操作可以对应多行，再点取消。'],
    ['文献星签', '从同一个签头起排，出处跟在题名之后。'],
  ];
  const groups = { 1: '纸面', 3: '八种版式', 11: '文字与推演', 20: '读数与计算', 27: '图版与微件' };
  const root = document.documentElement;
  const byId = id => document.getElementById(id);
  const sheet = byId('sheet'), bench = byId('bench'), sight = byId('sight');
  const subjects = byId('subjects'), menu = byId('compact-list'), jump = byId('jump');
  const markup = byId('markup');
  const frames = byId('frames'), turn = byId('turn'), zoom = byId('zoom');
  const label = n => 'M' + String(n).padStart(2, '0');
  const samples = parts.map((_, i) => {
    const selector = i === 1 ? '[data-ruler-sample] footer' : `[data-sample~="${label(i + 1)}"]`;
    return slides.flatMap(slide => {
      const targets = [...slide.querySelectorAll(selector)];
      if (slide.matches(selector)) {
        const subject = slide.querySelectorAll('.picture .subject, .picture [class^="layer-"], .colophon-links, [data-folio-plate]');
        targets.push(...(subject.length ? subject : [slide]));
      }
      return targets.length ? [{ slide, targets }] : [];
    });
  });
  let selected = 1, current, detail = false, returnTo;
  const entries = parts.map(([name], i) => {
    const n = i + 1;
    if (groups[n]) {
      jump.add(new Option(`${label(n)}　${groups[n]}`, n));
      const title = document.createElement('h3');
      title.textContent = groups[n];
      subjects.append(title);
    }
    const button = document.createElement('button');
    button.innerHTML = `<i>${label(n)}</i>${name}`;
    button.onclick = () => select(n);
    subjects.append(button);
    menu.add(new Option(`${label(n)}　${name}`, n));
    return button;
  });

  // Measure the live elements, including math and highlighted code, in slide units.
  // Never store offsets from a particular deck, font or page number.
  function aim() {
    if (bench.hidden) return;
    const bed = byId('bed').getBoundingClientRect();
    const bounds = current.slide.getBoundingClientRect();
    if (!bounds.width) return;
    const unit = 1600 / bounds.width;
    const targets = [...current.targets];
    if (selected === 22) targets.push(...current.slide.querySelectorAll('.scale-legend span'));
    if (selected === 16) targets.push(...current.slide.querySelectorAll('.picture svg:first-child'));
    if (selected === 17) targets.push(...current.slide.querySelectorAll('.optical-path'));
    const boxes = targets.map(el => el.getBoundingClientRect()).filter(box => box.width);
    if (!boxes.length) boxes.push(bounds);
    const x = Math.max(0, (Math.min(...boxes.map(r => r.left)) - bounds.left) * unit - 30);
    const y = Math.max(0, (Math.min(...boxes.map(r => r.top)) - bounds.top) * unit - 30);
    const w = Math.min(1600, (Math.max(...boxes.map(r => r.right)) - bounds.left) * unit + 30) - x;
    const h = Math.min(900, (Math.max(...boxes.map(r => r.bottom)) - bounds.top) * unit + 30) - y;
    const [left, top, width, height] = detail && selected !== 1 ? [x, y, w, h] : [0, 0, 1600, 900];
    const k = Math.min(bed.width / width, bed.height / height, 3);
    Object.assign(sheet.style, {
      left: `${bed.left + (bed.width - k * width) / 2}px`, top: `${bed.top + (bed.height - k * height) / 2}px`,
      width: `${width * k}px`, height: `${height * k}px`,
    });
    canvas.style.transform = `scale(${k}) translate(${-left}px,${-top}px)`;
    sheet.dataset.focus = detail ? label(selected) : '';
    sight.hidden = detail || selected <= 10;
    Object.assign(sight.style, { left: `${x*k}px`, top: `${y*k}px`, width: `${w*k}px`, height: `${h*k}px` });
    zoom.setAttribute('aria-pressed', String(detail));
    zoom.textContent = selected === 1 ? (detail ? '看正文' : '看净底') : (detail ? '恢复整页' : '放大局部');
    zoom.disabled = selected !== 1 && w === 1600 && h === 900;
    if (zoom.disabled) zoom.textContent = '整页';
  }

  function steps() {
    const all = [...current.slide.querySelectorAll('.fragment')];
    const count = new Set(all.map(el => el.dataset.fragmentIndex)).size;
    turn.hidden = !count;
    turn.textContent = all.some(el => !el.classList.contains('visible')) ? `下一笔　${deck.getIndices().f + 2} / ${count}` : '重绘 ↺';
  }

  function select(n, view = 0) {
    selected = (n - 1 + parts.length) % parts.length + 1;
    const [name, description] = parts[selected - 1];
    const views = samples[selected - 1];
    current = views[view];
    detail = false;
    sheet.classList.remove('replaying');
    menu.value = selected;
    jump.value = Object.keys(groups).filter(first => Number(first) <= selected).at(-1);
    entries.forEach((button, i) => {
      if (i + 1 === selected) button.setAttribute('aria-current', 'true');
      else button.removeAttribute('aria-current');
    });
    const active = entries[selected - 1];
    if (subjects.contains(document.activeElement)) active.focus({ preventScroll: true });
    active.scrollIntoView({ block: 'nearest' });
    byId('counter').textContent = label(selected);
    byId('subject').textContent = name;
    byId('caption').textContent = description;
    frames.replaceChildren();
    views.forEach(({ slide }, i) => {
      const button = document.createElement('button');
      button.textContent = (slide.hasAttribute('data-backup') ? '附录 ' : '图版 ') + slide.dataset.number;
      button.setAttribute('aria-pressed', String(i === view));
      button.onclick = () => select(selected, i);
      frames.append(button);
    });
    const stops = [...current.slide.querySelectorAll('.fragment')].map(el => Number(el.dataset.fragmentIndex));
    deck.slide(slides.indexOf(current.slide), 0, Math.max(-1, ...stops));
    deck.layout();
    steps();
    aim();
  }

  function locate(slide) {
    const matches = sample => sample.slide === slide;
    const i = samples[selected - 1].some(matches) ? selected - 1 : samples.findIndex(views => views.some(matches));
    if (i >= 0) select(i + 1, samples[i].findIndex(matches));
  }

  function toggle(present = false) {
    if (!bench.hidden) {
      bench.hidden = true;
      root.classList.remove('inspecting');
      sheet.removeAttribute('style');
      sheet.classList.remove('replaying');
      delete sheet.dataset.focus;
      canvas.style.removeProperty('transform');
      if (present) deck.slide(slides.indexOf(current.slide), 0, -1);
      else if (returnTo) deck.slide(returnTo.h, returnTo.v, returnTo.f);
      deck.layout();
      return;
    }
    if (deck.isOverview()) deck.toggleOverview(false);
    returnTo = deck.getIndices();
    bench.hidden = false;
    root.classList.add('inspecting');
    byId('mode').textContent = root.dataset.mode === 'dark' ? '看日间' : '看夜间';
    if (current) locate(deck.getCurrentSlide());
    else select(selected);
  }

  byId('source').onclick = () => {
    const text = markup.querySelector('textarea');
    text.value = examples.get(current.slide);
    markup.showModal();
    text.select();
  };
  turn.onclick = () => {
    sheet.classList.add('replaying');
    if (current.slide.querySelector('.fragment:not(.visible)')) deck.nextFragment();
    else deck.slide(slides.indexOf(current.slide), 0, -1);
    steps();
  };
  byId('mode').onclick = () => {
    toggleMode();
    byId('mode').textContent = root.dataset.mode === 'dark' ? '看日间' : '看夜间';
  };
  byId('present').onclick = () => toggle(true);
  byId('prev').onclick = () => select(selected - 1);
  byId('next').onclick = () => select(selected + 1);
  zoom.onclick = () => { detail = !detail; aim(); };
  for (const list of [menu, jump]) list.onchange = () => { list.blur(); select(Number(list.value)); };
  new ResizeObserver(aim).observe(byId('bed'));
  document.fonts.ready.then(aim);
  document.addEventListener('keydown', event => {
    if (markup.open || event.metaKey || event.altKey || event.ctrlKey || event.target.matches('select')) return;
    const key = event.key.toLowerCase();
    if (bench.hidden && key !== 'c') return;
    const action = {
      arrowup: () => select(selected - 1), arrowleft: () => select(selected - 1),
      arrowdown: () => select(selected + 1), arrowright: () => select(selected + 1),
      escape: () => toggle(), c: () => toggle(), m: () => byId('mode').click(), z: () => zoom.click(),
    }[key];
    if (action) { event.preventDefault(); event.stopImmediatePropagation(); action(); }
  }, true);
  canvas.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#/"]');
    if (bench.hidden || !link) return;
    event.preventDefault();
    event.stopPropagation();
    locate(byId(link.hash.slice(2)));
  }, true);
  const params = new URLSearchParams(location.search);
  const initial = Number(params.get('catalog'));
  if (Number.isInteger(initial) && initial >= 1 && initial <= entries.length) selected = initial;
  if (!params.has('present')) toggle();
  else current = { slide: deck.getCurrentSlide() };
};
