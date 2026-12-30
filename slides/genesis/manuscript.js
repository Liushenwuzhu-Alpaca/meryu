// This edition uses classic scripts so authors can open a copy directly from disk.
(() => {
  'use strict';
  const root = document.documentElement;
  const params = new URLSearchParams(location.search);
  const printing = params.has('print-pdf');
  const { art, inks } = globalThis.MeryuManuscript;
  const { nextSvgUid, toRoman, namespaceSvgIds, createVaultPlateSvg } = globalThis.MeryuEngraving;
  const canvas = document.querySelector('.reveal');
  const slides = [...canvas.querySelectorAll('.slides > section')];
  const drawings = {
    cover: ['front'], toc: ['contents'], section: ['origin'], engine: ['engine'],
    divide: ['divide'], bridge: ['viaduct', 'gloss'], lens: ['lens'], focus: ['focus'],
    circuit: ['circuit'], measure: ['measure'], charts: ['charts'], folio: ['exhibit'],
    text: ['foundation'], proof: ['foundation', 'gloss'], split: ['split'], colophon: ['end'],
  };

  function setMode(mode) {
    root.dataset.mode = mode;
    for (const [key, value] of Object.entries(inks[mode])) root.style.setProperty(`--${key}`, value);
  }
  setMode(params.get('mode') === 'light' ? 'light' : 'dark');
  const toggleMode = () => setMode(root.dataset.mode === 'light' ? 'dark' : 'light');

  function mount(host, name) {
    host.insertAdjacentHTML('beforeend', namespaceSvgIds(art[name], nextSvgUid()));
  }

  // The ruler follows the actual reading order, with a separate scale for answers.
  const main = slides.filter(s => !s.hasAttribute('data-backup'));
  const appendix = slides.filter(s => s.hasAttribute('data-backup'));
  function bindLeaf(slide) {
    const leaf = slide.dataset.leaf ||= slide.dataset.variant || 'text';
    if (!Object.hasOwn(drawings, leaf)) throw new Error(`Unknown manuscript leaf: ${leaf}`);
    if (leaf === 'engine' || leaf === 'section') slide.dataset.variant = 'section';
    const backup = slide.hasAttribute('data-backup');
    const series = backup ? appendix : main;
    const index = series.indexOf(slide);
    const number = backup ? `B${index + 1}` : toRoman(index + 1);
    const rubric = slide.dataset.sectionTitle || slide.querySelector('h1,h2,.focus-eyebrow')?.textContent.trim() || '';
    slide.dataset.number = number;
    slide.dataset.folioName = `${number}　${[...rubric].slice(0, 9).join('')}`;
    const picture = document.createElement('div');
    picture.className = 'picture';
    picture.setAttribute('aria-hidden', 'true');
    slide.prepend(picture);
    for (const name of drawings[leaf]) mount(picture, name);
    if (['cover', 'section', 'engine', 'focus', 'colophon'].includes(leaf)) return;
    mount(picture, 'register');
    const heading = document.createElement('header');
    heading.innerHTML = '创世手稿 <i>⁄</i>';
    heading.append(backup ? `附录 ${number}` : `图版 ${number}`);
    slide.querySelector('.backup-badge')?.remove();
    slide.append(heading);
    const footer = document.createElement('footer');
    footer.innerHTML = '<span></span><b aria-hidden="true"><span></span></b><i></i>';
    footer.firstChild.textContent = [canvas.dataset.deckTitle, rubric].filter(Boolean).join('　·　');
    footer.lastChild.textContent = number;
    const step = 100 / Math.max(1, series.length - 1);
    footer.style.setProperty('--point', `${index * step}%`);
    footer.style.setProperty('--step', `${step}%`);
    slide.append(footer);
  }

  function decorate() {
    for (const md of canvas.querySelectorAll('textarea[data-template]')) {
      const body = document.createElement('div');
      body.className = 'record-text';
      body.innerHTML = RevealMarkdown().marked.parse(md.value.trim());
      md.replaceWith(body);
    }
    slides.forEach(bindLeaf);
    for (const brand of canvas.querySelectorAll('[data-meryu-brand]')) {
      mount(brand, 'mark-md');
      mount(brand, 'type-culmination');
    }
    for (const host of canvas.querySelectorAll('[data-folio-plate="celestial-vault"]')) {
      host.append(createVaultPlateSvg());
    }
    for (const select of canvas.querySelectorAll('[data-ink-switch]')) {
      select.onchange = () => { select.closest('section').dataset.ink = select.value; };
    }
    renderMathInElement(canvas, {
      delimiters: [{ left: '$$', right: '$$', display: true }, { left: '$', right: '$', display: false }],
      trust: context => context.command === '\\htmlClass', strict: false,
    });
    const symbols = new DOMParser().parseFromString(art.notae, 'image/svg+xml').documentElement;
    symbols.replaceChildren(symbols.querySelector('defs'));
    symbols.setAttribute('aria-hidden', 'true');
    symbols.style.cssText = 'position:absolute;width:0;height:0';
    document.body.prepend(symbols);
    function mark(selector, name, width, height, atEnd=false) {
      for (const host of canvas.querySelectorAll(selector)) {
        const side = atEnd ? 'beforeend' : 'afterbegin';
        host.insertAdjacentHTML(side,`<svg aria-hidden="true" class="notation n-${name}" viewBox="0 0 ${width} ${height}" width="${width}" height="${height}"><use href="#n-${name}"/></svg>`);
      }
    }
    mark('.stack-v > ul > li, .record-text > ul > li','quill',22,25);
    mark('blockquote','quote',90,95);
    mark('.theorem-badge','signet',36,38);
    mark('.plaque:not(.plaque-seal) h3','constant',155,21,true);
    mark('.plaque-seal h3','limit',155,21,true);
    mark('.diptych-label','diptych',32,30);
    mark('.is-ours .quadrant-dot','aim',150,110);
    mark('.takeaway strong','mark',165,33,true);
    mark('.citation-ribbon','source',32,29);
  }

  // Ruler and table can be sorted independently: data-key names the observation.
  function bindScale(bars) {
    const max = Number(bars.dataset.max);
    if (!(max > 0 && Number.isFinite(max))) throw new Error('Expected a positive data-max');
    const legend = document.createElement('div');
    legend.className = 'scale-legend';
    legend.dataset.unit = bars.dataset.unit || '';
    for (const value of [0, max / 2, max]) {
      const tick = document.createElement('span');
      tick.textContent = value;
      legend.append(tick);
    }
    bars.prepend(legend);
    const group = bars.closest('[data-scale-group], section');
    const rows = new Map([...group.querySelectorAll('tr[data-key]')]
      .map(row => [row.dataset.key, row]));
    const measures = [...bars.querySelectorAll('.vernier-row')];
    for (const [index, row] of measures.entries()) {
      const value = Number(row.dataset.value);
      if (!(value >= 0 && Number.isFinite(value))) throw new Error('Expected a non-negative data-value');
      row.style.setProperty('--pct', `${Math.min(value / max, 1) * 100}%`);
      row.classList.toggle('is-overflow', value > max);
      row.insertAdjacentHTML('beforeend', '<span class="vernier-track"><span class="vernier-fill"></span></span><span class="vernier-val"></span>');
      row.lastChild.textContent = `${value} ${legend.dataset.unit}`;
      const twin = rows.get(row.dataset.key);
      if (!twin) continue;
      if (row.classList.contains('fragment')) {
        row.dataset.fragmentIndex ??= index;
        twin.classList.add('fragment');
        twin.dataset.fragmentIndex = row.dataset.fragmentIndex;
      }
      const match = () => {
        const lit = [row, twin].some(el => el.matches(':hover,:focus'));
        for (const target of [row, twin]) target.classList.toggle('reading', lit);
      };
      for (const target of [row, twin]) {
        target.tabIndex = 0;
        for (const event of ['pointerenter', 'pointerleave', 'focus', 'blur']) target.addEventListener(event, match);
      }
    }
  }

  // Read operation labels before Highlight replaces the source with numbered rows.
  // A label can span several lines or recur at non-adjacent positions on either side.
  function bindComparison(split) {
    const labels = new Set();
    const listings = [...split.querySelectorAll('figure pre > code')].map(code => {
      const source = code.textContent.trim();
      const operations = [];
      let offset = 0;
      for (const child of code.childNodes) {
        const label = child.dataset?.op;
        if (label) {
          labels.add(label);
          const start = code.textContent.slice(0, offset).trimStart().split('\n').length - 1;
          for (const [i] of child.textContent.split('\n').entries()) operations[start + i] = label;
        }
        offset += child.textContent.length;
      }
      code.textContent = source;
      code.dataset.lineNumbers = '';
      return { code, operations };
    });
    if (!labels.size) return;
    const tools = document.createElement('div');
    tools.className = 'compare';
    tools.setAttribute('role', 'group');
    tools.setAttribute('aria-label', '按运算对照两段代码');
    tools.textContent = '对读';
    for (const label of labels) {
      const button = document.createElement('button');
      button.type = 'button';
      button.textContent = label;
      button.setAttribute('aria-pressed', 'false');
      button.onclick = () => {
        const active = button.getAttribute('aria-pressed') === 'false';
        for (const tab of tools.children) tab.setAttribute('aria-pressed', String(active && tab === button));
        for (const { code, operations } of listings) {
          code.querySelectorAll('tr').forEach((tr, i) => tr.classList.toggle('paired', active && operations[i] === label));
        }
      };
      tools.append(button);
    }
    split.append(tools);
  }

  function drawBridge(slide) {
    const steps = [...slide.querySelectorAll('.orbit-step')];
    if (!steps.length) return;
    const finished = steps.filter(step => step.matches('.visible,:not(.fragment)')).length;
    // The nib travels between the two abutments of the 1600-unit illustration.
    slide.style.setProperty('--steps', steps.length);
    slide.style.setProperty('--reach', `${88 + 1349 * finished / steps.length}px`);
  }

  function layoutOverview() {
    const columns = Math.ceil(Math.sqrt(slides.length * 1.45));
    const rows = Math.ceil(slides.length / columns);
    const w = 1540 / columns, h = 680 / rows;
    const scale = Math.min(w / 1700, h / 1250);
    slides.forEach((slide, i) => {
      slide.style.setProperty('--thumb-x', `${30 + (i % columns) * w + (w - scale * 1600) / 2}px`);
      slide.style.setProperty('--thumb-y', `${122 + Math.floor(i / columns) * h}px`);
      slide.style.setProperty('--thumb-scale', scale);
    });
  }

  decorate();
  layoutOverview();
  canvas.querySelectorAll('.vernier-bars[data-max]').forEach(bindScale);
  canvas.querySelectorAll('.split-plate').forEach(bindComparison);
  const deck = new Reveal(canvas, {
    width: 1600, height: 900, center: false, margin: 0, hash: !printing, scrollActivationWidth: 0,
    transition: 'none', backgroundTransition: 'none', progress: false, controls: false,
    pdfSeparateFragments: false, pdfMaxPagesPerSlide: 1, plugins: [RevealHighlight],
    keyboard: { 77: toggleMode },
    keyboardCondition: event => !root.classList.contains('inspecting') &&
      !event.target.closest('select,input,textarea') &&
      !(event.target.closest('button,a') && ['Enter', ' '].includes(event.key)),
  });
  const refresh = () => canvas.querySelectorAll('[data-leaf="bridge"]').forEach(drawBridge);
  for (const event of ['fragmentshown', 'fragmenthidden', 'slidechanged', 'ready']) deck.on(event, refresh);
  for (const link of canvas.querySelectorAll('a[href^="#/"]')) {
    if (printing) link.hash = link.hash.replace('#/', '#');
    else link.addEventListener('click', event => {
      const target = document.getElementById(link.hash.slice(2));
      if (!slides.includes(target) || deck.isOverview()) return;
      event.preventDefault();
      deck.slide(slides.indexOf(target));
    });
  }
  deck.initialize().then(() => {
    refresh();
    if (!printing && document.getElementById('bench')) {
      globalThis.openManuscriptCatalog({ deck, slides, canvas, toggleMode });
    }
  });
})();
