// Also loaded as a classic script by the file:// edition (no module fetch).
globalThis.MeryuEngraving = (() => {
const ROMAN = [
    'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X',
    'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
    'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII', 'XXIX', 'XXX',
];

let svgUid = 0;
function nextSvgUid() {
    svgUid += 1;
    return svgUid;
}

function toRoman(num) {
    if (!Number.isInteger(num) || num <= 0) return String(num || '');
    if (num <= ROMAN.length) return ROMAN[num - 1];
    const table = [
        [1000, 'M'], [900, 'CM'], [500, 'D'], [400, 'CD'],
        [100, 'C'], [90, 'XC'], [50, 'L'], [40, 'XL'],
        [10, 'X'], [9, 'IX'], [5, 'V'], [4, 'IV'], [1, 'I'],
    ];
    let remain = num;
    let out = '';
    for (const [val, sym] of table) {
        while (remain >= val) {
            out += sym;
            remain -= val;
        }
    }
    return out;
}

/** 为内联进同一 HTML 文档的画册 SVG 隔离内部 defs ID，避免多图同页时 #p / #fire / #brass 冲突。 */
function namespaceSvgIds(rawSvg, uid) {
    const ids = new Set();
    rawSvg.replace(/\bid="([^"]+)"/g, (_, id) => {
        ids.add(id);
        return '';
    });
    if (ids.size === 0) return rawSvg;
    let out = rawSvg;
    for (const id of ids) {
        const escaped = id.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        const nextId = `mf-${id}-${uid}`;
        out = out
            .replace(new RegExp(`\\bid="${escaped}"`, 'g'), `id="${nextId}"`)
            .replace(new RegExp(`url\\(#${escaped}\\)`, 'g'), `url(#${nextId})`)
            .replace(new RegExp(`(href=")#${escaped}"`, 'g'), `$1#${nextId}"`);
    }
    return out;
}

function parseSvgElement(svgString, className = '') {
    const doc = new DOMParser().parseFromString(svgString, 'image/svg+xml');
    const el = doc.documentElement;
    el.removeAttribute('width');
    el.removeAttribute('height');
    el.setAttribute('aria-hidden', 'true');
    if (className) el.setAttribute('class', className);
    return el;
}

function needleStar(cx, cy, ry, rx) {
    const qx = (rx * 0.09).toFixed(2);
    const qy = (ry * 0.09).toFixed(2);
    return `M${cx} ${cy - ry}Q${cx + Number(qx)} ${cy - Number(qy)} ${cx + rx} ${cy}Q${cx + Number(qx)} ${cy + Number(qy)} ${cx} ${cy + ry}Q${cx - Number(qx)} ${cy + Number(qy)} ${cx - rx} ${cy}Q${cx - Number(qx)} ${cy - Number(qy)} ${cx} ${cy - ry}Z`;
}

/**
 * M08 专属双态三尺度套件《星历悬穹 · 浑仪观测台》（celestial-vault）—— 主插画（760 x 448）：
 * 汲取《游天馆》《星潮漏》真三维环体遮挡与九幽一暖灯光叙事，且 100% 绑定双态语义色：
 * 1. -25 度黄铜分度椭圆双环拆为后半环与前半环，一前一后环抱半透玻璃观星穹顶；
 * 2. 弧面环廊 13 扇余弦透视尖拱花窗中仅非对称点亮 3 扇暖金星灯；
 * 3. 右上穹顶探出 -29 度折射望远镜锁定天顶目标星准星，下方有机薄纱潮羽与五枚计时星摆交织。
 */
function createVaultPlateSvg() {
    const uid = nextSvgUid();
    const gArc = `mfVpArc-${uid}`;
    const gDome = `mfVpDm-${uid}`;
    const gLace = `mfVpLc-${uid}`;
    const gTail = `mfVpTl-${uid}`;
    const gLit = `mfVpLt-${uid}`;
    const gRail = `mfVpRl-${uid}`;

    const ellipseTickGroup = (startDeg, endDeg, stepDeg) => {
        const segs = [];
        const rx = 258;
        const ry = 74;
        for (let deg = startDeg; deg <= endDeg; deg += stepDeg) {
            const rad = (deg * Math.PI) / 180;
            const c = Math.cos(rad);
            const s = Math.sin(rad);
            const x0 = rx * c;
            const y0 = ry * s;
            let nx = c / rx;
            let ny = s / ry;
            const nLen = Math.hypot(nx, ny) || 1;
            nx /= nLen;
            ny /= nLen;
            const major = deg % 16 === 0;
            const len = major ? 9.2 : 4.2;
            segs.push(
                `<path d="M${x0.toFixed(2)} ${y0.toFixed(2)}L${(x0 + nx * len).toFixed(2)} ${(y0 + ny * len).toFixed(2)}" stroke-width="${major ? '1.12' : '0.66'}"/>`
            );
        }
        return segs.join('');
    };

    const rearTicks = ellipseTickGroup(-172, -116, 4) + ellipseTickGroup(-64, -8, 4);
    const frontTicks = ellipseTickGroup(12, 68, 4) + ellipseTickGroup(112, 168, 4);

    const domeRibs = [];
    for (let i = -4; i <= 4; i += 1) {
        if (i === 0) {
            domeRibs.push('<path d="M384 62V223" stroke-width="1.15" stroke-opacity="0.72"/>');
        } else {
            const t = i / 4;
            const bx = (384 + 128 * Math.sin((t * Math.PI) / 2)).toFixed(2);
            const by = (204 + 19 * Math.cos((t * Math.PI) / 2)).toFixed(2);
            const cx1 = (384 + 54 * Math.sin((t * Math.PI) / 2)).toFixed(2);
            const cx2 = (384 + 114 * Math.sin((t * Math.PI) / 2)).toFixed(2);
            const sw = Math.abs(i) % 2 === 0 ? '1.10' : '0.66';
            domeRibs.push(`<path d="M384 62C${cx1} 74, ${cx2} 122, ${bx} ${by}" stroke-width="${sw}" stroke-opacity="0.68"/>`);
        }
    }

    const litSet = new Set([-1, 0, 3]);
    const windows = [];
    for (let k = -6; k <= 6; k += 1) {
        const rad = (k * 11.5 * Math.PI) / 180;
        const wx = (384 + 125 * Math.sin(rad)).toFixed(2);
        const wy = (244 + 18.5 * Math.cos(rad)).toFixed(2);
        const sx = Math.max(0.24, Math.cos(rad)).toFixed(3);
        const isLit = litSet.has(k);
        const glow = isLit ? `<circle cx="0" cy="-14" r="28" fill="url(#${gLit})"/>` : '';
        const fill = isLit ? 'var(--meryu-folio-gold)' : 'var(--meryu-card)';
        const fillOp = isLit ? '0.88' : '0.94';
        const stroke = isLit ? 'var(--meryu-folio-gold)' : 'var(--meryu-folio-ink)';
        const tracery = isLit ? 'var(--meryu-card)' : 'var(--meryu-folio-guide)';
        windows.push(
            `<g transform="translate(${wx} ${wy}) scale(${sx} 1)">`
            + glow
            + `<path d="M-7.8 0V-15.5Q-7.8 -23.5 0 -28.5Q7.8 -23.5 7.8 -15.5V0Z" fill="${fill}" fill-opacity="${fillOp}" stroke="${stroke}" stroke-width="1.12"/>`
            + `<path d="M0 0V-27.2M-7.5 -15.5H7.5M-6.6 -15.5Q0 -13.5 0 -7.2Q0 -13.5 6.6 -15.5" stroke="${tracery}" stroke-width="0.86" stroke-opacity="0.82"/>`
            + '</g>'
        );
    }

    const scallops = [];
    for (let j = 0; j < 9; j += 1) {
        const a0 = ((-72 + j * 16) * Math.PI) / 180;
        const a1 = ((-72 + (j + 1) * 16) * Math.PI) / 180;
        const am = (a0 + a1) / 2;
        const x0 = (384 + 131 * Math.sin(a0)).toFixed(2);
        const y0 = (249 + 19 * Math.cos(a0)).toFixed(2);
        const x1 = (384 + 131 * Math.sin(a1)).toFixed(2);
        const y1 = (249 + 19 * Math.cos(a1)).toFixed(2);
        const xm = (384 + 131 * Math.sin(am)).toFixed(2);
        const ymLow = (275 + 21 * Math.cos(am)).toFixed(2);
        const ymIn = (262 + 20 * Math.cos(am)).toFixed(2);
        scallops.push(
            `<path d="M${x0} ${y0}Q${xm} ${ymLow} ${x1} ${y1}Q${xm} ${ymIn} ${x0} ${y0}Z" fill="var(--meryu-well)" stroke="var(--meryu-folio-ink)" stroke-width="1.02" stroke-opacity="0.86"/>`
        );
    }

    const moonRad = (142 * Math.PI) / 180;
    const moonX = (258 * Math.cos(moonRad)).toFixed(2);
    const moonY = (74 * Math.sin(moonRad)).toFixed(2);
    const nodeRad = (34 * Math.PI) / 180;
    const nodeX = (258 * Math.cos(nodeRad)).toFixed(2);
    const nodeY = (74 * Math.sin(nodeRad)).toFixed(2);

    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 448" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <defs>
            <linearGradient id="${gArc}" x1="-266" y1="-40" x2="266" y2="40" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-gold)" stop-opacity="0.68"/>
                <stop offset="0.52" stop-color="var(--meryu-folio-gold)" stop-opacity="1"/>
                <stop offset="1" stop-color="var(--meryu-folio-gold)" stop-opacity="0.72"/>
            </linearGradient>
            <linearGradient id="${gDome}" x1="310" y1="62" x2="462" y2="236" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-card)"/>
                <stop offset="0.58" stop-color="var(--meryu-well)"/>
                <stop offset="1" stop-color="var(--meryu-card)"/>
            </linearGradient>
            <linearGradient id="${gTail}" x1="384" y1="256" x2="180" y2="424" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-ink)" stop-opacity="0.96"/>
                <stop offset="0.62" stop-color="var(--meryu-folio-guide)" stop-opacity="0.82"/>
                <stop offset="1" stop-color="var(--meryu-folio-guide)" stop-opacity="0.28"/>
            </linearGradient>
            <linearGradient id="${gLace}" x1="384" y1="254" x2="260" y2="422" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-optic)" stop-opacity="0.18"/>
                <stop offset="0.56" stop-color="var(--meryu-dream)" stop-opacity="0.07"/>
                <stop offset="1" stop-color="var(--meryu-folio-guide)" stop-opacity="0.13"/>
            </linearGradient>
            <radialGradient id="${gLit}" cx="0" cy="-14" r="28" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-gold)" stop-opacity="0.34"/>
                <stop offset="1" stop-color="var(--meryu-folio-gold)" stop-opacity="0"/>
            </radialGradient>
            <linearGradient id="${gRail}" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0" stop-color="var(--meryu-folio-guide)" stop-opacity="0"/>
                <stop offset="0.25" stop-color="var(--meryu-folio-guide)" stop-opacity="0.56"/>
                <stop offset="0.75" stop-color="var(--meryu-folio-guide)" stop-opacity="0.56"/>
                <stop offset="1" stop-color="var(--meryu-folio-guide)" stop-opacity="0"/>
            </linearGradient>
        </defs>

        <!-- 1. 天球赤道基准游标与远景星座连线 -->
        <g stroke="var(--meryu-folio-guide)" stroke-width="0.8">
            <path d="M22 214H98M662 214H738" stroke="url(#${gRail})"/>
            <path d="M46 210v8m10 -6v4m10 -4v4m10 -6v8M684 210v8m10 -6v4m10 -4v4m10 -6v8" stroke-opacity="0.48"/>
            <path d="M98 118L142 86L186 104L228 72M596 346L638 318L678 334L712 296" stroke-width="0.72" stroke-opacity="0.52"/>
        </g>
        <g fill="var(--meryu-folio-ink)" fill-opacity="0.85">
            <circle cx="98" cy="118" r="1.6"/><circle cx="142" cy="86" r="2.2"/><circle cx="186" cy="104" r="1.5"/><circle cx="228" cy="72" r="1.9"/>
            <circle cx="596" cy="346" r="1.5"/><circle cx="638" cy="318" r="2.1"/><circle cx="678" cy="334" r="1.4"/><circle cx="712" cy="296" r="1.8"/>
        </g>
        <path d="${needleStar(142, 86, 6.2, 3.8)}" fill="var(--meryu-folio-gold)" fill-opacity="0.9"/>
        <path d="${needleStar(638, 318, 5.8, 3.6)}" fill="var(--meryu-folio-optic)" fill-opacity="0.9"/>

        <!-- 2. 后半黄铜分度椭圆双环（位于穹顶后方，被穹顶实心遮挡产生真三维景深） -->
        <g transform="translate(384 206) rotate(-25)" stroke="url(#${gArc})">
            <path d="M-230 0A230 64 0 0 1 230 0" stroke="var(--meryu-folio-guide)" stroke-width="0.72" stroke-opacity="0.52" stroke-dasharray="1.5 5.5"/>
            <path d="M-258 0A258 74 0 0 1 258 0" stroke-width="1.22"/>
            <path d="M-266 0A266 79 0 0 1 266 0" stroke-width="0.62" stroke-opacity="0.76"/>
            ${rearTicks}
        </g>

        <!-- 3. 下方银青有机薄纱潮羽与计时垂摆（柔与刚交织） -->
        <g>
            <path d="M302 260C244 268, 238 346, 118 358C176 344, 214 334, 242 296Q266 254 302 260Z" fill="url(#${gLace})" stroke="url(#${gTail})" stroke-width="0.86"/>
            <path d="M298 258C236 266, 236 348, 102 356" stroke="url(#${gTail})" stroke-width="1.68"/>
            <path d="M288 263C236 271, 238 338, 146 351M292 265C244 276, 242 336, 162 349M296 267C252 281, 246 334, 178 347" stroke="var(--meryu-folio-guide)" stroke-width="0.64" stroke-opacity="0.54"/>

            <path d="M344 268C288 304, 356 356, 224 408C178 426, 152 422, 134 408C172 414, 206 398, 248 374C342 322, 276 288, 344 268Z" fill="url(#${gLace})" stroke="url(#${gTail})" stroke-width="0.86"/>
            <path d="M340 268C282 304, 352 358, 218 410C176 426, 146 420, 128 404" stroke="url(#${gTail})" stroke-width="1.72"/>
            <path d="M332 272C284 306, 336 354, 214 402M336 274C294 308, 344 354, 228 400M340 276C304 310, 352 354, 242 398" stroke="var(--meryu-folio-guide)" stroke-width="0.64" stroke-opacity="0.54"/>

            <path d="M406 272C462 346, 332 372, 356 422C368 442, 412 438, 434 422C398 430, 376 416, 382 384C394 334, 466 326, 428 270Z" fill="url(#${gLace})" stroke="url(#${gTail})" stroke-width="0.86"/>
            <path d="M412 272C470 348, 338 374, 362 424C374 444, 422 438, 444 418" stroke="url(#${gTail})" stroke-width="1.66"/>
            <path d="M408 274C452 344, 346 370, 368 416M415 274C460 344, 356 370, 376 414M422 274C468 344, 366 370, 384 412" stroke="var(--meryu-folio-guide)" stroke-width="0.64" stroke-opacity="0.52"/>

            <path d="M462 264C516 306, 456 356, 522 394C558 414, 598 408, 616 388C584 400, 548 392, 524 366C482 322, 528 292, 478 260Z" fill="url(#${gLace})" stroke="url(#${gTail})" stroke-width="0.86"/>
            <path d="M468 262C524 306, 462 358, 528 396C564 416, 606 408, 624 384" stroke="url(#${gTail})" stroke-width="1.52"/>
            <path d="M466 266C512 306, 466 352, 526 386M472 266C520 306, 474 352, 536 384" stroke="var(--meryu-folio-guide)" stroke-width="0.64" stroke-opacity="0.50"/>

            <g stroke="var(--meryu-folio-gold)" stroke-width="0.85" stroke-opacity="0.84">
                <path d="M278 262Q262 302 268 334"/><circle cx="268" cy="337" r="3" fill="var(--meryu-card)"/>
                <path d="M332 272Q322 324 326 372"/><circle cx="326" cy="375" r="3" fill="var(--meryu-card)"/>
                <path d="M384 276Q390 318 386 352"/><circle cx="386" cy="355" r="3" fill="var(--meryu-card)"/>
                <path d="M442 270Q452 328 448 382"/><circle cx="448" cy="385" r="3" fill="var(--meryu-card)"/>
                <path d="M494 258Q512 296 506 326"/><circle cx="506" cy="329" r="3" fill="var(--meryu-card)"/>
            </g>
            <g fill="var(--meryu-folio-gold)" fill-opacity="0.9">
                <path d="${needleStar(268, 347, 5.2, 3.2)}"/>
                <path d="${needleStar(326, 385, 5.6, 3.4)}"/>
                <path d="${needleStar(386, 365, 5.2, 3.2)}"/>
                <path d="${needleStar(448, 395, 5.6, 3.4)}"/>
                <path d="${needleStar(506, 339, 5.0, 3.0)}"/>
            </g>
        </g>

        <!-- 4. 观星穹顶主体、折射望远镜与十三花窗（实心渐变底遮挡后半椭圆环） -->
        <g>
            <path d="M252 204C252 116, 310 62, 384 62S516 116, 516 204Q384 240 252 204Z" fill="url(#${gDome})" stroke="var(--meryu-folio-ink)" stroke-width="1.85"/>
            <path d="M352 66Q372 54 384 48Q396 54 416 66Q384 63 352 66Z" fill="var(--meryu-well)" stroke="var(--meryu-folio-gold)" stroke-width="1.08"/>
            <circle cx="384" cy="44" r="3.8" fill="var(--meryu-card)" stroke="var(--meryu-folio-gold)" stroke-width="1.05"/>
            <path d="${needleStar(384, 31, 8.6, 5.2)}" fill="var(--meryu-folio-gold)"/>

            <g stroke="var(--meryu-folio-ink)">${domeRibs.join('')}</g>
            <path d="M258 176Q384 210 510 176M272 138Q384 170 496 138M304 98Q384 124 464 98" stroke="var(--meryu-folio-guide)" stroke-width="0.65" stroke-opacity="0.48"/>
            <path d="M294 172L318 144L352 152L392 116L426 132L462 110" stroke="var(--meryu-folio-guide)" stroke-width="0.85" stroke-opacity="0.86"/>
            <g fill="var(--meryu-folio-optic)">
                <circle cx="294" cy="172" r="1.8"/><circle cx="318" cy="144" r="2.3"/><circle cx="352" cy="152" r="1.7"/>
                <circle cx="392" cy="116" r="2.7"/><circle cx="426" cy="132" r="1.7"/><circle cx="462" cy="110" r="2.1"/>
            </g>
            <path d="${needleStar(392, 116, 7.6, 4.8)}" fill="var(--meryu-folio-optic)"/>

            <path d="M442 154Q436 136 450 128L492 116Q508 130 516 154L464 176Z" fill="var(--meryu-well)" stroke="var(--meryu-folio-guide)" stroke-width="1.05"/>
            <g transform="translate(450 156) rotate(-29)">
                <path d="M0 -6L62 -8.5V-11L136 -14.5V14.5L62 11V8.5L0 6Z" fill="var(--meryu-card)" stroke="var(--meryu-folio-gold)" stroke-width="1.28"/>
                <path d="M4 -3.2L131 -9.8M4 3.2L131 9.8" stroke="var(--meryu-folio-gold)" stroke-width="0.62" stroke-opacity="0.76"/>
                <path d="M14 -6.6V6.6M20 -6.8V6.8M56 -8.4V8.4M62 -11V11M118 -13.8V13.8M124 -14V14" stroke="var(--meryu-folio-gold)" stroke-width="1.05"/>
                <rect x="131" y="-17" width="10" height="34" rx="1.8" fill="var(--meryu-well)" stroke="var(--meryu-folio-gold)" stroke-width="1.15"/>
                <ellipse cx="141" cy="0" rx="3.6" ry="15.5" fill="var(--meryu-folio-optic)" fill-opacity="0.45" stroke="var(--meryu-folio-ink)" stroke-width="0.95"/>
                <line x1="152" y1="0" x2="206" y2="0" stroke="var(--meryu-folio-gold)" stroke-width="0.85" stroke-dasharray="1.6 4.8"/>
            </g>

            <g transform="translate(634 54) rotate(-29)">
                <circle cx="0" cy="0" r="11.5" stroke="var(--meryu-folio-gold)" stroke-width="0.95" stroke-opacity="0.88"/>
                <ellipse cx="0" cy="0" rx="20" ry="6.2" stroke="var(--meryu-folio-guide)" stroke-width="0.82" stroke-opacity="0.74"/>
                <path d="M0 -23V-14M0 14V23M-25 0H-15M15 0H25" stroke="var(--meryu-folio-gold)" stroke-width="0.82" stroke-opacity="0.78"/>
            </g>
            <path d="${needleStar(634, 54, 11.2, 6.8)}" fill="var(--meryu-folio-gold)"/>
            <circle cx="634" cy="54" r="2" fill="var(--meryu-folio-optic)"/>

            <path d="M254 196Q384 234 514 196L507 246Q384 286 261 246Z" fill="var(--meryu-well)" stroke="var(--meryu-folio-ink)" stroke-width="1.65"/>
            ${windows.join('')}
            <path d="M246 193Q384 231 522 193L516 202Q384 240 252 202ZM257 243Q384 281 511 243L518 249Q384 289 250 249Z" fill="var(--meryu-card)" stroke="var(--meryu-folio-ink)" stroke-width="1.38"/>
            <path d="M248 197Q384 235 520 197M253 249Q384 287 515 249" stroke="var(--meryu-folio-gold)" stroke-width="1.02"/>
            ${scallops.join('')}
        </g>

        <!-- 5. 前半黄铜分度椭圆双环（跨过穹顶与环廊正前方，配月相圆章与游标星核） -->
        <g transform="translate(384 206) rotate(-25)">
            <path d="M-258 0A258 74 0 0 0 258 0" stroke="url(#${gArc})" stroke-width="1.72"/>
            <path d="M-266 0A266 79 0 0 0 266 0" stroke="var(--meryu-folio-gold)" stroke-width="0.82" stroke-opacity="0.88"/>
            <g stroke="url(#${gArc})">${frontTicks}</g>

            <circle cx="${moonX}" cy="${moonY}" r="8.8" fill="var(--meryu-card)" stroke="var(--meryu-folio-gold)" stroke-width="1.18"/>
            <path d="M${moonX} ${(Number(moonY) - 6.4).toFixed(2)}a6.4 6.4 0 0 0 0 12.8q-7.2 -6.4 0 -12.8Z" fill="var(--meryu-folio-gold)"/>

            <circle cx="${nodeX}" cy="${nodeY}" r="5.2" fill="var(--meryu-card)" stroke="var(--meryu-folio-gold)" stroke-width="1.15"/>
            <circle cx="${nodeX}" cy="${nodeY}" r="2.0" fill="var(--meryu-folio-optic)"/>
        </g>
    </svg>`;
    return parseSvgElement(svg, 'meryu-folio-svg');
}

    return { nextSvgUid, toRoman, namespaceSvgIds, parseSvgElement, needleStar, createVaultPlateSvg };
})();
