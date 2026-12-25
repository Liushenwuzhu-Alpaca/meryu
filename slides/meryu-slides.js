/**
 * Meryu 古典天文图志风 Reveal.js 幻灯片运行时：
 * 1. 为每张图页挂载不封口受光纸缘（M01，零星零点、双丝交叉叠锋）与无遮罩一笔送达页脚（M02）；
 * 2. 完整重映射《星野博物志》全部 14 个原稿色值，支持 corner / rule / plate / section / toc / colophon 六类挂点；
 * 3. 为扉页挂载大尺度天球掠弧（M03），为章节页挂载「开襟」叠襟露衬与跨襟水平托线（M05），为聚焦页按需挂载星轨并支持附录跳转。
 */

const BRAND_DIR = '../brand';
const FOLIO_DIR = './folio';

const FOLIO_SUITES = {
    butterfly: '蝶仪',
    booktide: '书中潮',
    whaleship: '浮鲸夜航',
    phonobloom: '花间留声',
};

const FOLIO_PLATES = new Set([
    ...Object.keys(FOLIO_SUITES),
    'drift',
    'last-train',
    'lunaria',
    'quill',
    'reflection',
    'rose',
    'shell',
    'suxing',
    'swan',
    'tide-bell',
    'tideglass',
    'totality',
]);

/** 自带多层彩釉渐变与深夜内景的新归档画版：禁止做单色线稿替换，并在白昼模式下启用黑曜石画芯衬底。 */
const RICH_GLAZED_PLATES = new Set([
    'drift',
    'last-train',
    'tideglass',
    'totality',
]);

const FULLBLEED_GLAZED_PLATES = new Set([
    'last-train',
]);

const SUITE_ALIASES = {
    gramophone: 'phonobloom',
};

const ROMAN = [
    'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X',
    'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX',
    'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII', 'XXVIII', 'XXIX', 'XXX',
];

const VALID_FOLIO_ROLES = new Set(['corner', 'rule', 'plate']);
const svgCache = new Map();
let svgUid = 0;
let activeFolioSuite = '';
let catalogKeyBound = false;

function nextSvgUid() {
    svgUid += 1;
    return svgUid;
}

function normalizeSuiteId(raw) {
    if (!raw) return '';
    const trimmed = String(raw).trim();
    if (!trimmed) return '';
    return SUITE_ALIASES[trimmed] || trimmed;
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

async function fetchSvgText(url) {
    if (!svgCache.has(url)) {
        svgCache.set(
            url,
            fetch(url).then(async (res) => {
                if (!res.ok) throw new Error(`${url}: ${res.status}`);
                return res.text();
            })
        );
    }
    return svgCache.get(url);
}

/**
 * 覆盖 slides/folio/*.svg 全部 19 件原稿中出现过的 14 个十六进制色值：
 * 金系（4 色）-> --meryu-folio-gold
 * 主亮银冰系（3 色）-> --meryu-folio-ink
 * 辅助游丝银蓝系（6 色）-> --meryu-folio-guide
 * 星核冰青（1 色）-> --meryu-folio-optic
 */
function remapFolioColors(rawSvg) {
    return rawSvg
        .replace(/#(?:e2b268|ebcb94|f3d59b|755633)\b/gi, 'var(--meryu-folio-gold)')
        .replace(/#(?:c9dfef|cde4f3|dcecf8)\b/gi, 'var(--meryu-folio-ink)')
        .replace(/#(?:8ba7bf|8ba9c7|8eabc9|90b0c8|91b1d0|b8d4e8)\b/gi, 'var(--meryu-folio-guide)')
        .replace(/#a9eef4\b/gi, 'var(--meryu-folio-optic)');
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
 * M01 书页铜版套印角与不封口压缘（单一 SVG 矢量坐标系，零伪元素重影）：
 * 1. viewBox="0 0 1548 860"（与 inset: 20px 26px 1:1 对齐），左右竖边中段开放不封口，仅在赤道中位留对称分划微标；
 * 2. 四角采用 8px 宽裕净距的平行双轨 45 度微倒角（外轨 M=6 线宽 1.38px，内轨 inM=14 线宽 0.80px，零交叉挤角），配两枚对位短刻度；
 * 3. 天头横轨与角臂严格分段不重叠（角臂止于 176px 渐隐至 0，天头中丝自 184px 由 0 渐现），彻底杜绝接缝重影。
 */
function createSheetFrameSvg({ skipTopLeft = false, skipLeftWing = false, hasFooter = false } = {}) {
    const W = 1548;
    const H = 860;
    const uid = nextSvgUid();
    const M = 6;
    const C = 4.5;
    const outerTurn = M + C;
    const armX = 176;
    const armY = 144;

    const inM = 14;
    const inC = 3;
    const innerTurn = inM + inC;
    const inEndX = 108;
    const inEndY = 82;

    const railLeft = skipLeftWing ? 724 : 184;
    const railRight = W - 184;

    const gradDefs = [];
    const corners = [];

    const addCorner = (tag, sideX, sideY, lit, extraAttr = '') => {
        const px = (x) => (sideX === 1 ? x : W - x);
        const py = (y) => (sideY === 1 ? y : H - y);
        const gH = `mfCH-${tag}-${uid}`;
        const gV = `mfCV-${tag}-${uid}`;
        const gIH = `mfIH-${tag}-${uid}`;
        const gIV = `mfIV-${tag}-${uid}`;

        // hasFooter=true 时底角横臂收至 x_svg=48（页面 74px），与 80px 版心页脚留出干净间距
        const compactBottom = sideY === -1 && hasFooter;
        const curArmX = compactBottom ? 48 : armX;
        const curInEndX = compactBottom ? 34 : inEndX;

        const startColor = lit ? 'var(--meryu-gold-pin)' : 'var(--meryu-silver)';
        const midColor = 'var(--meryu-silver)';
        const innerColor = lit ? 'var(--meryu-gold-pin)' : 'var(--meryu-silver-soft)';
        const startOpacity = lit ? '0.84' : '0.66';
        const midOpacity = lit ? '0.46' : '0.38';
        const innerOpacity = lit ? '0.52' : '0.40';

        gradDefs.push(`
            <linearGradient id="${gH}" x1="${px(outerTurn)}" y1="0" x2="${px(curArmX)}" y2="0" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="${startColor}" stop-opacity="${startOpacity}"/>
                <stop offset="0.38" stop-color="${midColor}" stop-opacity="${midOpacity}"/>
                <stop offset="1" stop-color="${midColor}" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gV}" x1="0" y1="${py(outerTurn)}" x2="0" y2="${py(armY)}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="${startColor}" stop-opacity="${startOpacity}"/>
                <stop offset="0.42" stop-color="${midColor}" stop-opacity="${midOpacity}"/>
                <stop offset="1" stop-color="${midColor}" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gIH}" x1="${px(innerTurn)}" y1="0" x2="${px(curInEndX)}" y2="0" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="${innerColor}" stop-opacity="${innerOpacity}"/>
                <stop offset="1" stop-color="${innerColor}" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gIV}" x1="0" y1="${py(innerTurn)}" x2="0" y2="${py(inEndY)}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="${innerColor}" stop-opacity="${innerOpacity}"/>
                <stop offset="1" stop-color="${innerColor}" stop-opacity="0"/>
            </linearGradient>`);

        const outerChamfer = `M${px(M)} ${py(outerTurn)}L${px(outerTurn)} ${py(M)}`;
        const innerChamfer = `M${px(inM)} ${py(innerTurn)}L${px(innerTurn)} ${py(inM)}`;
        const tickPos = 36;
        const ticks = compactBottom
            ? ''
            : `<line x1="${px(tickPos)}" y1="${py(M)}" x2="${px(tickPos)}" y2="${py(M + 4.2)}" stroke="${innerColor}" stroke-width="0.82" stroke-opacity="${innerOpacity}"/>
               <line x1="${px(M)}" y1="${py(tickPos)}" x2="${px(M + 4.2)}" y2="${py(tickPos)}" stroke="${innerColor}" stroke-width="0.82" stroke-opacity="${innerOpacity}"/>`;

        corners.push(`
        <g${extraAttr}>
            <path d="${outerChamfer}" stroke="${startColor}" stroke-width="1.38" stroke-opacity="${startOpacity}"/>
            <line x1="${px(outerTurn)}" y1="${py(M)}" x2="${px(curArmX)}" y2="${py(M)}" stroke="url(#${gH})" stroke-width="1.38"/>
            <line x1="${px(M)}" y1="${py(outerTurn)}" x2="${px(M)}" y2="${py(armY)}" stroke="url(#${gV})" stroke-width="1.38"/>
            <path d="${innerChamfer}" stroke="${innerColor}" stroke-width="0.8" stroke-opacity="${innerOpacity}"/>
            <line x1="${px(innerTurn)}" y1="${py(inM)}" x2="${px(curInEndX)}" y2="${py(inM)}" stroke="url(#${gIH})" stroke-width="0.8"/>
            <line x1="${px(inM)}" y1="${py(innerTurn)}" x2="${px(inM)}" y2="${py(inEndY)}" stroke="url(#${gIV})" stroke-width="0.8"/>
            ${ticks}
        </g>`);
    };

    if (!skipLeftWing) {
        const tlAttr = ` class="meryu-sheet-tl"${skipTopLeft ? ' style="display:none"' : ''}`;
        addCorner('tl', 1, 1, true, tlAttr);
        addCorner('bl', 1, -1, false);
    }
    addCorner('tr', -1, 1, skipLeftWing);
    addCorner('br', -1, -1, false);

    const gTop = `mfTop-${uid}`;
    const gBot = `mfBot-${uid}`;
    gradDefs.push(`
        <linearGradient id="${gTop}" x1="${railLeft}" y1="0" x2="${railRight}" y2="0" gradientUnits="userSpaceOnUse">
            <stop offset="0" stop-color="var(--meryu-silver)" stop-opacity="0"/>
            <stop offset="0.18" stop-color="var(--meryu-silver)" stop-opacity="0.34"/>
            <stop offset="0.82" stop-color="var(--meryu-silver)" stop-opacity="0.30"/>
            <stop offset="1" stop-color="var(--meryu-silver)" stop-opacity="0"/>
        </linearGradient>
        <linearGradient id="${gBot}" x1="${railLeft}" y1="0" x2="${railRight}" y2="0" gradientUnits="userSpaceOnUse">
            <stop offset="0" stop-color="var(--meryu-silver)" stop-opacity="0"/>
            <stop offset="0.5" stop-color="var(--meryu-silver)" stop-opacity="0.30"/>
            <stop offset="1" stop-color="var(--meryu-silver)" stop-opacity="0"/>
        </linearGradient>`);

    const topRail = `<line x1="${railLeft}" y1="${M}" x2="${railRight}" y2="${M}" stroke="url(#${gTop})" stroke-width="0.88"/>`;
    const bottomRail = hasFooter
        ? ''
        : `<line x1="${railLeft}" y1="${H - M}" x2="${railRight}" y2="${H - M}" stroke="url(#${gBot})" stroke-width="0.85"/>`;

    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <defs>${gradDefs.join('')}</defs>
        ${corners.join('')}
        ${topRail}
        ${bottomRail}
    </svg>`;
    return parseSvgElement(svg);
}

/**
 * M03 扉页定制整页主视觉《同心浑天仪与 23.5° 正射黄道》（viewBox="0 0 1600 900"）：
 * 1. 所有圆环（外呼吸环 R=522、下侧五相月相轨 R=468、26px 黄铜分度双主环 R=424/398、48 齿擒纵轮 R=314、内环 R=290）
 *    100% 严格同心于右缘外枢轴 (1524, 436)，彻底杜绝微偏心造成的“圆心滑脱感”；
 * 2. 23.5 度倾斜黄道大圆采用严格球面正射投影椭圆（同心于 (1524, 436)，rx=424, ry=424*sin(23.5°)=169，旋转 +23.5°），
 *    其长轴顶点与 R=424 主环及 23.5 度径向照准线在焦点 F=(1135.2, 266.9) 达到 0.00px 数学三线共点相切；
 * 3. 五相月相安静排布在右下方 140°..166° 独立扇区（y=550..750），与右上方焦点结相距 280px 互不干扰；所有光带均在端点自然渐隐至 0。
 */
function createAstrolabeSvg() {
    const uid = nextSvgUid();
    const cx = 1524;
    const cy = 436;
    const limbR = 424;
    const limbInR = 398;
    const focusDeg = 203.5; // 180° + 23.5°：正上方偏左黄金观测位

    const ptOnArc = (ox, oy, r, deg) => {
        const rad = (deg * Math.PI) / 180;
        return [ox + r * Math.cos(rad), oy + r * Math.sin(rad)];
    };
    const fmt = (n) => n.toFixed(1);
    const arcD = (ox, oy, r, startDeg, endDeg, sweep = 1) => {
        const [x1, y1] = ptOnArc(ox, oy, r, startDeg);
        const [x2, y2] = ptOnArc(ox, oy, r, endDeg);
        const largeArc = Math.abs(endDeg - startDeg) > 180 ? 1 : 0;
        return `M${fmt(x1)} ${fmt(y1)}A${fmt(r)} ${fmt(r)} 0 ${largeArc} ${sweep} ${fmt(x2)} ${fmt(y2)}`;
    };

    const [Fx, Fy] = ptOnArc(cx, cy, limbR, focusDeg);

    // 旋转椭圆弧参数采样（生成两端自然渐隐的正射投影黄道大圆前侧弧，避免整圈闭合硬边）
    const rotRad = (23.5 * Math.PI) / 180;
    const ecRx = limbR;
    const ecRy = Number((limbR * Math.sin(rotRad)).toFixed(1));
    const ellipsePt = (tDeg) => {
        const tr = (tDeg * Math.PI) / 180;
        const lx = ecRx * Math.cos(tr);
        const ly = ecRy * Math.sin(tr);
        return [
            cx + lx * Math.cos(rotRad) - ly * Math.sin(rotRad),
            cy + lx * Math.sin(rotRad) + ly * Math.cos(rotRad),
        ];
    };
    const ecPts = [];
    for (let t = 112; t <= 248; t += 2) {
        const [ex, ey] = ellipsePt(t);
        ecPts.push(`${ecPts.length === 0 ? 'M' : 'L'}${fmt(ex)} ${fmt(ey)}`);
    }
    const eclipticFrontD = ecPts.join(' ');
    const [ecStartX, ecStartY] = ellipsePt(112);
    const [ecEndX, ecEndY] = ellipsePt(248);

    // 同心主分度环刻度（124°..238°，在焦点 203.5° 左右 ±4.8° 留空避让）
    let limbTicks = '';
    for (let deg = 124; deg <= 238; deg += 2) {
        if (Math.abs(deg - focusDeg) < 4.8) continue;
        const isCardinal = deg % 30 === 0;
        const isMid = deg % 10 === 0;
        const inner = isCardinal ? limbInR : (limbR - (isMid ? 11 : 5.5));
        const [x1, y1] = ptOnArc(cx, cy, limbR, deg);
        const [x2, y2] = ptOnArc(cx, cy, inner, deg);
        const edgeFade = Math.min((deg - 120) / 24, (242 - deg) / 24, 1);
        const op = (edgeFade * (isCardinal ? 0.72 : (isMid ? 0.52 : 0.32))).toFixed(2);
        const sw = isCardinal ? '1.1' : (isMid ? '0.9' : '0.68');
        limbTicks += `<line x1="${fmt(x1)}" y1="${fmt(y1)}" x2="${fmt(x2)}" y2="${fmt(y2)}" stroke-width="${sw}" stroke-opacity="${op}"/>`;
    }

    // 150° 与 180°（赤道基准）两枚同心游标准星，远离 203.5° 焦点
    const limbPointers = [150, 180].map((deg) => {
        const [bx1, by1] = ptOnArc(cx, cy, limbInR, deg - 1.2);
        const [bx2, by2] = ptOnArc(cx, cy, limbInR, deg + 1.2);
        const [tx, ty] = ptOnArc(cx, cy, limbInR - 14, deg);
        const [gx, gy] = ptOnArc(cx, cy, (limbR + limbInR) / 2, deg);
        return `<g>
            <path d="M${fmt(bx1)} ${fmt(by1)}L${fmt(tx)} ${fmt(ty)}L${fmt(bx2)} ${fmt(by2)}Z" fill="var(--meryu-gold-pin)" fill-opacity="0.70"/>
            <circle cx="${fmt(gx)}" cy="${fmt(gy)}" r="1.6" fill="var(--meryu-optic)" fill-opacity="0.90"/>
        </g>`;
    }).join('');

    // 同心 48 齿机械擒纵轮弧（R = 314 / 306，扇区 130°..232°）
    const gearOuter = 314;
    const gearInner = 306;
    const tooth = 360 / 48;
    let gearD = '';
    for (let a = 130; a < 232; a += tooth) {
        const m = a + tooth / 2;
        const e = a + tooth;
        const [p0x, p0y] = ptOnArc(cx, cy, gearOuter, a);
        const [p1x, p1y] = ptOnArc(cx, cy, gearOuter, m);
        const [p2x, p2y] = ptOnArc(cx, cy, gearInner, m);
        const [p3x, p3y] = ptOnArc(cx, cy, gearInner, e);
        const [p4x, p4y] = ptOnArc(cx, cy, gearOuter, e);
        gearD += `${gearD ? 'L' : 'M'}${fmt(p0x)} ${fmt(p0y)}A${gearOuter} ${gearOuter} 0 0 1 ${fmt(p1x)} ${fmt(p1y)}L${fmt(p2x)} ${fmt(p2y)}A${gearInner} ${gearInner} 0 0 1 ${fmt(p3x)} ${fmt(p3y)}L${fmt(p4x)} ${fmt(p4y)}`;
    }

    // 右下方安静扇区（140°..168°，y=530..736）的同心五相月相序列，沿轨道切向自然排布
    const moonR = 6.5;
    const moonOrbitR = 468;
    const moonPhases = [-2, -1, 0, 1, 2].map((step) => {
        const deg = 154 + step * 6.8;
        const [mx, my] = ptOnArc(cx, cy, moonOrbitR, deg);
        const rot = deg - 180;
        if (step === 0) {
            return `<g transform="translate(${fmt(mx)} ${fmt(my)}) rotate(${fmt(rot)})">
                <circle r="${moonR}" fill="var(--meryu-gold-pin)" fill-opacity="0.28" stroke="var(--meryu-gold-pin)" stroke-width="1.05" stroke-opacity="0.86"/>
                <circle r="${(moonR + 3.4).toFixed(1)}" stroke="var(--meryu-optic)" stroke-width="0.72" stroke-opacity="0.52"/>
            </g>`;
        }
        const mirror = step < 0 ? 1 : -1;
        const edge = Math.abs(step) === 1
            ? `A3.6 ${moonR} 0 0 0 0 -${moonR}`
            : `A3.6 ${moonR} 0 0 1 0 -${moonR}`;
        return `<g transform="translate(${fmt(mx)} ${fmt(my)}) rotate(${fmt(rot)}) scale(${mirror} 1)">
            <circle r="${moonR}" stroke="var(--meryu-silver)" stroke-width="0.9" stroke-opacity="0.68"/>
            <path d="M0 -${moonR}A${moonR} ${moonR} 0 0 1 0 ${moonR}${edge}Z" fill="var(--meryu-gold-pin)" fill-opacity="0.46" stroke="none"/>
        </g>`;
    }).join('');

    // 严格通过圆心 (1524, 436) 与切点 F=(1135.2, 266.9) 的 23.5° 径向照准丝（在焦点外延 104px 处平滑渐隐至 0）
    const [alideInX, alideInY] = ptOnArc(cx, cy, 196, focusDeg);
    const [alideOutX, alideOutY] = ptOnArc(cx, cy, limbR + 108, focusDeg);

    // 伴随正射黄道弧轻轻托起焦点结的《星野博物志》银青有机双羽脉（与黄道切线同向收束，不劈叉）
    const [wStart1X, wStart1Y] = ptOnArc(cx, cy, limbR + 42, 232);
    const [wEnd1X, wEnd1Y] = ptOnArc(cx, cy, limbR + 36, 178);
    const wingArcOuter = `M ${fmt(wStart1X)} ${fmt(wStart1Y)} Q ${fmt(Fx - 18)} ${fmt(Fy - 10)} ${fmt(Fx)} ${fmt(Fy)} Q ${fmt(Fx - 12)} ${fmt(Fy + 62)} ${fmt(wEnd1X)} ${fmt(wEnd1Y)}`;
    const wingArcInner = `M ${fmt(wStart1X + 10)} ${fmt(wStart1Y + 8)} Q ${fmt(Fx - 10)} ${fmt(Fy - 4)} ${fmt(Fx + 4)} ${fmt(Fy + 6)} Q ${fmt(Fx - 4)} ${fmt(Fy + 64)} ${fmt(wEnd1X + 12)} ${fmt(wEnd1Y - 4)}`;

    // 焦点处棱镜微错位弦月包天球星核
    const moonMainD = arcD(Fx, Fy, 24, -22, 266, 1);
    const moonPrismAD = arcD(Fx - 1.7, Fy - 1.1, 25.5, -18, 260, 1);
    const moonPrismBD = arcD(Fx + 1.7, Fy + 1.1, 22.5, -24, 270, 1);

    const gAura = `mfCovAura-${uid}`;
    const gBand = `mfCovBand-${uid}`;
    const gLimb = `mfCovLimb-${uid}`;
    const gEc = `mfCovEc-${uid}`;
    const gAlide = `mfCovAlide-${uid}`;
    const gFocus = `mfCovFocus-${uid}`;
    const gSweep = `mfCovSweep-${uid}`;
    const gWing = `mfCovWing-${uid}`;
    const gAurora = `mfCovAurora-${uid}`;
    const fAurora = `mfCovAuroraBlur-${uid}`;
    const gRibA = `mfCovRibA-${uid}`;
    const gRibB = `mfCovRibB-${uid}`;

    const [bX1, bY1] = ptOnArc(cx, cy, 411, 118);
    const [bX2, bY2] = ptOnArc(cx, cy, 411, 244);
    const [swX1, swY1] = ptOnArc(cx, cy, 522, 126);
    const [swX2, swY2] = ptOnArc(cx, cy, 522, 236);

    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <defs>
            <radialGradient id="${gAura}" cx="${cx}" cy="${cy}" r="560" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-optic)" stop-opacity="0.11"/>
                <stop offset="0.50" stop-color="var(--meryu-gold-pin)" stop-opacity="0.06"/>
                <stop offset="1" stop-color="var(--meryu-gold-pin)" stop-opacity="0"/>
            </radialGradient>
            <linearGradient id="${gBand}" x1="${fmt(bX1)}" y1="${fmt(bY1)}" x2="${fmt(bX2)}" y2="${fmt(bY2)}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-gold-pin)" stop-opacity="0"/>
                <stop offset="0.22" stop-color="var(--meryu-gold-pin)" stop-opacity="0.09"/>
                <stop offset="0.58" stop-color="var(--meryu-optic)" stop-opacity="0.09"/>
                <stop offset="0.84" stop-color="var(--meryu-prism-a)" stop-opacity="0.07"/>
                <stop offset="1" stop-color="var(--meryu-prism-a)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gLimb}" x1="${fmt(bX1)}" y1="${fmt(bY1)}" x2="${fmt(bX2)}" y2="${fmt(bY2)}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-gold-pin)" stop-opacity="0"/>
                <stop offset="0.16" stop-color="var(--meryu-gold-pin)" stop-opacity="0.72"/>
                <stop offset="0.62" stop-color="var(--meryu-gold-pin)" stop-opacity="0.84"/>
                <stop offset="0.88" stop-color="var(--meryu-gold-pin)" stop-opacity="0.52"/>
                <stop offset="1" stop-color="var(--meryu-gold-pin)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gEc}" x1="${fmt(ecStartX)}" y1="${fmt(ecStartY)}" x2="${fmt(ecEndX)}" y2="${fmt(ecEndY)}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-silver)" stop-opacity="0"/>
                <stop offset="0.24" stop-color="var(--meryu-silver)" stop-opacity="0.46"/>
                <stop offset="0.52" stop-color="var(--meryu-gold-pin)" stop-opacity="0.78"/>
                <stop offset="0.80" stop-color="var(--meryu-silver)" stop-opacity="0.44"/>
                <stop offset="1" stop-color="var(--meryu-silver)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gAlide}" x1="${fmt(alideInX)}" y1="${fmt(alideInY)}" x2="${fmt(alideOutX)}" y2="${fmt(alideOutY)}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-gold-pin)" stop-opacity="0"/>
                <stop offset="0.32" stop-color="var(--meryu-gold-pin)" stop-opacity="0.44"/>
                <stop offset="0.68" stop-color="var(--meryu-gold-pin)" stop-opacity="0.76"/>
                <stop offset="1" stop-color="var(--meryu-optic)" stop-opacity="0"/>
            </linearGradient>
            <radialGradient id="${gFocus}" cx="${fmt(Fx)}" cy="${fmt(Fy)}" r="92" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-gold-pin)" stop-opacity="0.22"/>
                <stop offset="0.42" stop-color="var(--meryu-optic)" stop-opacity="0.09"/>
                <stop offset="1" stop-color="var(--meryu-gold-pin)" stop-opacity="0"/>
            </radialGradient>
            <linearGradient id="${gSweep}" x1="${fmt(swX1)}" y1="${fmt(swY1)}" x2="${fmt(swX2)}" y2="${fmt(swY2)}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-silver)" stop-opacity="0"/>
                <stop offset="0.24" stop-color="var(--meryu-silver)" stop-opacity="0.44"/>
                <stop offset="0.66" stop-color="var(--meryu-silver)" stop-opacity="0.58"/>
                <stop offset="1" stop-color="var(--meryu-silver)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gWing}" x1="${fmt(wStart1X)}" y1="${fmt(wStart1Y)}" x2="${fmt(wEnd1X)}" y2="${fmt(wEnd1Y)}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-silver)" stop-opacity="0"/>
                <stop offset="0.45" stop-color="var(--meryu-silver)" stop-opacity="0.82"/>
                <stop offset="1" stop-color="var(--meryu-silver-soft)" stop-opacity="0"/>
            </linearGradient>
            <filter id="${fAurora}" x="-15%" y="-15%" width="130%" height="130%">
                <feGaussianBlur stdDeviation="24"/>
            </filter>
            <linearGradient id="${gAurora}" x1="1580" y1="20" x2="820" y2="740" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-sky-tint)" stop-opacity="var(--meryu-aurora-op-a)"/>
                <stop offset="0.44" stop-color="var(--meryu-dream-mist)" stop-opacity="var(--meryu-aurora-op-b)"/>
                <stop offset="0.78" stop-color="var(--meryu-sky-tint)" stop-opacity="0.05"/>
                <stop offset="1" stop-color="var(--meryu-sky-tint)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gRibA}" x1="1490" y1="68" x2="980" y2="660" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-sky-tint)" stop-opacity="0"/>
                <stop offset="0.28" stop-color="var(--meryu-sky-tint)" stop-opacity="var(--meryu-astro-ribbon-a)"/>
                <stop offset="0.64" stop-color="var(--meryu-dream-mist)" stop-opacity="var(--meryu-astro-ribbon-b)"/>
                <stop offset="1" stop-color="var(--meryu-dream-mist)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gRibB}" x1="1010" y1="220" x2="1520" y2="740" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="#FFCA7C" stop-opacity="0"/>
                <stop offset="0.34" stop-color="#FFCA7C" stop-opacity="var(--meryu-astro-ribbon-b)"/>
                <stop offset="0.72" stop-color="var(--meryu-sky-tint)" stop-opacity="var(--meryu-astro-ribbon-a)"/>
                <stop offset="1" stop-color="var(--meryu-sky-tint)" stop-opacity="0"/>
            </linearGradient>
        </defs>

        <!-- 第一层：星海极光薄纱柔雾、同心天球柔晕、26px 渐隐釉带与悬垂星坠（避开左侧标题区） -->
        <path d="M1630 -40 C1410 110, 1260 250, 1080 390 C965 480, 885 570, 815 720 C915 600, 1045 510, 1210 420 C1420 305, 1545 170, 1650 75 Z"
              fill="url(#${gAurora})" filter="url(#${fAurora})"/>
        <!-- 随星盘外弧与黄道切点流转的两道尖锋彩绣水色纱带（让“彩”贴着仪器走，不再仅靠喷雾圆晕） -->
        <path d="M1386 38 C1130 132, 996 346, 1044 634 C1030 374, 1172 178, 1438 92 Z"
              fill="url(#${gRibA})"/>
        <path d="M1076 238 C1168 416, 1264 560, 1468 726 C1288 532, 1206 392, 1138 242 Z"
              fill="url(#${gRibB})"/>
        <circle cx="${cx}" cy="${cy}" r="560" fill="url(#${gAura})"/>
        <path d="${arcD(cx, cy, 411, 118, 244, 1)}" stroke="url(#${gBand})" stroke-width="26" stroke-linecap="butt"/>
        <path d="${arcD(cx, cy, 422, 124, 238, 1)}" stroke="var(--meryu-specular)" stroke-width="1.35" stroke-opacity="0.72"/>
        <circle cx="${fmt(Fx)}" cy="${fmt(Fy)}" r="92" fill="url(#${gFocus})"/>
        <g stroke="var(--meryu-gold-pin)" opacity="0.52">
            <line x1="1478" y1="0" x2="1478" y2="156" stroke-width="0.75"/>
            <circle cx="1478" cy="163" r="5.4" stroke-width="0.9"/>
            <circle cx="1478" cy="163" r="1.7" fill="var(--meryu-optic)" stroke="none"/>
            <line x1="1532" y1="0" x2="1532" y2="96" stroke-width="0.65" opacity="0.72"/>
            <path d="${needleStar(1532, 102, 4.8, 3.0)}" fill="var(--meryu-gold-pin)" stroke="none"/>
        </g>

        <!-- 第二层：100% 同心精密环系 + 右下方独立扇区五相月相 -->
        <path d="${arcD(cx, cy, 522, 126, 236, 1)}" stroke="url(#${gSweep})" stroke-width="1.35"/>
        <path d="${arcD(cx, cy, 508, 130, 232, 1)}" stroke="var(--meryu-silver-soft)" stroke-width="0.75" stroke-opacity="0.38" stroke-dasharray="1.6 5.6"/>
        <path d="${arcD(cx, cy, moonOrbitR, 134, 174, 1)}" stroke="var(--meryu-silver-soft)" stroke-width="0.75" stroke-opacity="0.32"/>
        ${moonPhases}

        <path d="${arcD(cx, cy, limbR, 118, 244, 1)}" stroke="url(#${gLimb})" stroke-width="1.7"/>
        <path d="${arcD(cx, cy, limbInR, 120, 242, 1)}" stroke="url(#${gLimb})" stroke-width="0.95" opacity="0.72"/>
        <path d="${arcD(cx, cy, 388, 124, 238, 1)}" stroke="var(--meryu-gold-pin)" stroke-width="0.7" stroke-opacity="0.34" stroke-dasharray="1.4 4.8"/>
        <g stroke="var(--meryu-gold-pin)">${limbTicks}</g>
        ${limbPointers}

        <path d="${gearD}" stroke="var(--meryu-gold-pin)" stroke-width="0.82" stroke-opacity="0.38"/>
        <path d="${arcD(cx, cy, 290, 126, 236, 1)}" stroke="var(--meryu-silver)" stroke-width="1.0" stroke-opacity="0.44"/>
        <path d="${arcD(cx, cy, 224, 124, 238, 1)}" stroke="var(--meryu-optic)" stroke-width="0.75" stroke-opacity="0.34" stroke-dasharray="2 5.2"/>

        <!-- 正射投影 23.5 度倾斜黄道大圆 + 过圆心径向照准丝 + 银青有机伴行羽弧（三者在 F 精确相切共点） -->
        <path d="${eclipticFrontD}" stroke="url(#${gEc})" stroke-width="1.35"/>
        <line x1="${fmt(alideInX)}" y1="${fmt(alideInY)}" x2="${fmt(alideOutX)}" y2="${fmt(alideOutY)}" stroke="url(#${gAlide})" stroke-width="0.95" stroke-dasharray="9 5 1.6 5"/>
        <path d="${wingArcOuter}" stroke="url(#${gWing})" stroke-width="1.65"/>
        <path d="${wingArcInner}" stroke="url(#${gWing})" stroke-width="0.92" opacity="0.62"/>

        <!-- 第三层：三线切点 F=(1135.2, 266.9) 唯一醒灯焦点 -->
        <g>
            <path d="${moonPrismAD}" stroke="var(--meryu-prism-a)" stroke-width="0.85" stroke-opacity="0.58"/>
            <path d="${moonPrismBD}" stroke="var(--meryu-prism-b)" stroke-width="0.8" stroke-opacity="0.50"/>
            <path d="${moonMainD}" stroke="var(--meryu-gold-pin)" stroke-width="1.52" stroke-opacity="0.94"/>
            <ellipse cx="${fmt(Fx)}" cy="${fmt(Fy)}" rx="15.5" ry="6.8" transform="rotate(-23.5 ${fmt(Fx)} ${fmt(Fy)})" stroke="var(--meryu-silver)" stroke-width="0.9" stroke-opacity="0.78"/>
            <circle cx="${fmt(Fx)}" cy="${fmt(Fy)}" r="10.2" stroke="var(--meryu-gold-pin)" stroke-width="0.78" stroke-opacity="0.52" stroke-dasharray="2.2 3.2"/>
            <path d="${needleStar(Number(fmt(Fx)), Number(fmt(Fy)), 13.5, 9.0)}" fill="var(--meryu-gold-pin)" fill-opacity="0.96"/>
            <circle cx="${fmt(Fx)}" cy="${fmt(Fy)}" r="2.3" fill="var(--meryu-optic)" fill-opacity="0.98"/>
        </g>
    </svg>`;
    return parseSvgElement(svg);
}

/**
 * M04 目录右栏竖幅场景专属插画《子午悬仪 · 银羽星钟》（viewBox="0 0 340 480"）：
 * 专为目录页高挑右栏手绘的竖构图（取代横幅图硬塞竖框造成的上下空洞）：
 * 纵向子午悬垂轴贯穿全高，中段暖金 23.5 度浑天分度环与斜掠的银青双线星羽交织，下悬三相月坠。
 */
function createTocSceneSvg() {
    let ticks = '';
    for (let deg = -56; deg <= 64; deg += 4) {
        const rad = (deg * Math.PI) / 180;
        const major = deg % 16 === 0;
        const rOut = 96;
        const rIn = rOut - (major ? 10 : 4.5);
        const x1 = (176 + rOut * Math.cos(rad)).toFixed(1);
        const y1 = (224 + rOut * Math.sin(rad)).toFixed(1);
        const x2 = (176 + rIn * Math.cos(rad)).toFixed(1);
        const y2 = (224 + rIn * Math.sin(rad)).toFixed(1);
        ticks += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke-width="${major ? '1.05' : '0.78'}" stroke-opacity="${major ? '0.82' : '0.52'}"/>`;
    }

    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 480" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <!-- 纵向子午铅垂基准轴与上下游标齿 -->
        <g stroke="var(--meryu-folio-guide)">
            <line x1="176" y1="36" x2="176" y2="198" stroke-width="1.0" stroke-opacity="0.62"/>
            <line x1="176" y1="250" x2="176" y2="412" stroke-width="1.0" stroke-opacity="0.62"/>
            <path d="M170 58H182M172 68H180M172 78H180M170 88H182M170 360H182M172 370H180M170 380H182" stroke-width="0.9" stroke-opacity="0.56"/>
            <circle cx="176" cy="126" r="134" stroke-width="0.8" stroke-opacity="0.22" stroke-dasharray="1.8 6"/>
            <path d="M58 286L102 258L134 272L176 224L228 192L264 148" stroke-width="0.85" stroke-opacity="0.46" stroke-dasharray="4 4"/>
        </g>

        <!-- 顶部悬环与底部三相月坠摆锤 -->
        <g stroke="var(--meryu-folio-gold)">
            <circle cx="176" cy="28" r="7.5" stroke-width="1.25" stroke-opacity="0.85"/>
            <circle cx="176" cy="28" r="2.2" fill="var(--meryu-folio-optic)" stroke="none"/>
            <circle cx="176" cy="112" r="4.2" stroke-width="1.1" stroke-opacity="0.78"/>
            <circle cx="176" cy="336" r="4.2" stroke-width="1.1" stroke-opacity="0.78"/>
            <path d="M167 420A11 11 0 1 0 185 420A8.5 8.5 0 1 1 167 420Z" stroke-width="1.2" stroke-opacity="0.88"/>
            <path d="M176 435L171.5 446L176 458L180.5 446Z" stroke-width="1.15" stroke-opacity="0.86"/>
        </g>

        <!-- 中央暖金浑天分度环、23.5 度斜黄道椭圆与照准指针 -->
        <g stroke="var(--meryu-folio-gold)">
            <path d="M176 116A108 108 0 0 1 284 224A108 108 0 0 1 176 332" stroke-width="1.45" stroke-opacity="0.88"/>
            <path d="M176 332A108 108 0 0 1 74 260M76 184A108 108 0 0 1 176 116" stroke-width="1.05" stroke-opacity="0.48" stroke-dasharray="8 5 1.5 5"/>
            <path d="M176 128A96 96 0 0 1 272 224A96 96 0 0 1 176 320" stroke-width="0.9" stroke-opacity="0.68"/>
            ${ticks}
            <ellipse cx="176" cy="224" rx="126" ry="44" transform="rotate(-23.5 176 224)" stroke-width="1.15" stroke-opacity="0.76"/>
            <line x1="106" y1="254.4" x2="278" y2="179.6" stroke-width="1.05" stroke-opacity="0.68"/>
            <circle cx="282" cy="178" r="5.2" stroke-width="1.15"/>
            <circle cx="282" cy="178" r="1.8" fill="var(--meryu-folio-optic)" stroke="none"/>
        </g>

        <!-- 纯抽象银青偏心星轨弧与光学折射光丝（纵向贯通中央星核，无具象叶片） -->
        <g stroke="var(--meryu-folio-ink)">
            <path d="M108 378C130 318, 153 271, 176 224C199 177, 220 126, 236 74" stroke-width="1.55" stroke-opacity="0.92"/>
            <path d="M116 382C138 322, 160 275, 182 228C204 181, 225 131, 241 80" stroke-width="0.82" stroke-opacity="0.54"/>
            <!-- 大曲率掠过星核的偏心折射双弧 -->
            <path d="M68 178A158 158 0 0 0 248 296" stroke-width="1.15" stroke-opacity="0.78"/>
            <path d="M78 164A172 172 0 0 0 256 284" stroke-width="0.75" stroke-opacity="0.42" stroke-dasharray="10 6 2 6"/>
            <path d="M96 312A138 138 0 0 1 258 136" stroke-width="1.05" stroke-opacity="0.68"/>
            <circle cx="96" cy="312" r="3.2" stroke-width="0.95" stroke-opacity="0.76"/>
            <circle cx="248" cy="296" r="2.6" stroke-width="0.95" stroke-opacity="0.72"/>
            <circle cx="68" cy="178" r="2.4" fill="var(--meryu-folio-optic)" stroke="none"/>
        </g>

        <!-- 中央枢轴天球星核与星宿微点 -->
        <circle cx="176" cy="224" r="14" stroke="var(--meryu-folio-ink)" stroke-width="1.1"/>
        <circle cx="176" cy="224" r="9.5" stroke="var(--meryu-folio-gold)" stroke-width="1.15"/>
        <path d="${needleStar(176, 224, 9.2, 6.0)}" fill="var(--meryu-folio-optic)"/>
        <circle cx="102" cy="258" r="2.2" fill="var(--meryu-folio-optic)"/>
        <circle cx="228" cy="192" r="2.4" fill="var(--meryu-folio-optic)"/>
        <circle cx="264" cy="148" r="1.9" fill="var(--meryu-folio-gold)"/>
        <path d="${needleStar(176, 418, 5.6, 3.8)}" fill="var(--meryu-folio-optic)"/>
    </svg>`;
    return parseSvgElement(svg, 'meryu-folio-svg');
}

/**
 * M05 章回左翼中尺度场景专属插画《斜襟燕尾 · 二十三度半星仪》（viewBox="0 0 260 156"）：
 * 遵循 origin.js「小尺寸另画疏朗轮廓，不直接缩放繁密大图」：按 ~1:1 实显线宽绘制，
 * 左侧为疏朗通透的银青双线燕尾蝶翼，右侧为共享 23.5 度斜轴的暖金六分仪游标弧，在靛蓝丝绒底上根根清晰。
 */
function createSectionSceneSvg() {
    let ticks = '';
    for (let deg = -54; deg <= 54; deg += 9) {
        const rad = (deg * Math.PI) / 180;
        const major = deg % 27 === 0;
        const rOut = 58;
        const rIn = rOut - (major ? 8.5 : 4.2);
        const x1 = (rOut * Math.cos(rad)).toFixed(1);
        const y1 = (rOut * Math.sin(rad)).toFixed(1);
        const x2 = (rIn * Math.cos(rad)).toFixed(1);
        const y2 = (rIn * Math.sin(rad)).toFixed(1);
        ticks += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke-width="${major ? '1.15' : '0.88'}" stroke-opacity="${major ? '0.90' : '0.62'}"/>`;
    }

    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 156" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <line x1="14" y1="84" x2="246" y2="84" stroke="var(--meryu-folio-guide)" stroke-width="0.9" stroke-opacity="0.38" stroke-dasharray="8 5 1.5 5"/>
        <g transform="translate(132 82) rotate(14)">
            <!-- 左侧纯抽象银青折射双曲光弧（共享 23.5 度斜轴，大曲率收尖，无具象蝶翼） -->
            <g stroke="var(--meryu-folio-ink)">
                <path d="M-8 -4A92 92 0 0 0 -108 -54" stroke-width="1.45" stroke-opacity="0.90"/>
                <path d="M-8 -1A116 116 0 0 0 -98 -28" stroke-width="0.92" stroke-opacity="0.62"/>
                <path d="M-8 4A86 86 0 0 1 -92 52" stroke-width="1.35" stroke-opacity="0.86"/>
                <path d="M-8 6A66 66 0 0 1 -64 64" stroke-width="0.88" stroke-opacity="0.54" stroke-dasharray="8 5"/>
                <path d="M-108 -54A82 82 0 0 0 -92 52" stroke-width="0.85" stroke-opacity="0.38" stroke-dasharray="3 5"/>
                <circle cx="-108" cy="-54" r="2.6" fill="var(--meryu-folio-optic)" stroke="none"/>
                <circle cx="-92" cy="52" r="3.2" stroke-width="1.0" stroke-opacity="0.78"/>
            </g>

            <!-- 右侧暖金六分仪分度双弧与照准游标针 -->
            <g stroke="var(--meryu-folio-gold)">
                <path d="M22 -56A62 62 0 0 1 22 56" stroke-width="1.5" stroke-opacity="0.92"/>
                <path d="M18 -47A50 50 0 0 1 18 47" stroke-width="0.95" stroke-opacity="0.66"/>
                ${ticks}
                <line x1="6" y1="-2" x2="76" y2="-34" stroke-width="1.2" stroke-opacity="0.86"/>
                <circle cx="80" cy="-36" r="4.4" stroke-width="1.2"/>
                <circle cx="80" cy="-36" r="1.6" fill="var(--meryu-folio-optic)" stroke="none"/>
                <path d="M6 4Q34 42 62 24" stroke-width="1.1" stroke-opacity="0.72"/>
            </g>

            <!-- 共用斜轴与中心星核 -->
            <line x1="0" y1="-70" x2="0" y2="66" stroke="var(--meryu-folio-guide)" stroke-width="1.05" stroke-opacity="0.58"/>
            <circle cx="0" cy="0" r="8.5" stroke="var(--meryu-folio-ink)" stroke-width="1.15"/>
            <circle cx="0" cy="0" r="5.5" stroke="var(--meryu-folio-gold)" stroke-width="1.15"/>
            <path d="${needleStar(0, 0, 6.2, 4.2)}" fill="var(--meryu-folio-optic)"/>
        </g>
    </svg>`;
    return parseSvgElement(svg, 'meryu-folio-svg');
}

/**
 * M05 章节页「开襟」双折弧面薄纱露衬 + 左翼暗纹星环 + 跨襟平滑双轨托线（viewBox="0 0 1600 900"）：
 * 1. 左翼靛蓝丝绒内嵌裁切星轨暗纹；
 * 2. 沿 23.5 度斜襟向右翻开如书页/裙衬般自然舒展的双层冰蓝珠光薄纱弧面，配细金滚边刺绣；
 * 3. 主斜襟双金线在 ym=396 处真正几何断开 30px 缺口，中央悬空心弦月天球扣；
 * 4. 伴行短副轨与三齿微刻度直接自黄金扣点右侧起笔（x = xm + 20..xm + 280），跨襟主托线一气呵成滑入右栏，中段零突兀圆点。
 */
function createSectionSeamSvg() {
    const uid = nextSvgUid();
    const slope = Math.tan((23.5 * Math.PI) / 180);
    const xTop = 1600 * 0.45;
    const xBot = xTop - 900 * slope;
    const ym = 396;
    const xm = xTop - ym * slope;

    const len = Math.hypot(-slope, 1);
    const ux = -slope / len;
    const uy = 1 / len;
    const halfGap = 15;
    const xGapTop = xm - ux * halfGap;
    const yGapTop = ym - uy * halfGap;
    const xGapBot = xm + ux * halfGap;
    const yGapBot = ym + uy * halfGap;

    const outerHemD = `M ${(xTop + 18).toFixed(1)} 0 C ${(xTop - 106).toFixed(1)} 292, ${(xBot + 150).toFixed(1)} 612, ${(xBot + 94).toFixed(1)} 900`;
    const outerLiningPoly = `M ${xTop.toFixed(1)} 0 L ${(xTop + 18).toFixed(1)} 0 C ${(xTop - 106).toFixed(1)} 292, ${(xBot + 150).toFixed(1)} 612, ${(xBot + 94).toFixed(1)} 900 L ${xBot.toFixed(1)} 900 Z`;
    const innerPleatPoly = `M ${xTop.toFixed(1)} 0 L ${(xTop + 9).toFixed(1)} 0 C ${(xTop - 126).toFixed(1)} 292, ${(xBot + 92).toFixed(1)} 612, ${(xBot + 50).toFixed(1)} 900 L ${xBot.toFixed(1)} 900 Z`;
    const stitchHemD = `M ${(xTop + 13).toFixed(1)} 0 C ${(xTop - 112).toFixed(1)} 292, ${(xBot + 142).toFixed(1)} 612, ${(xBot + 86).toFixed(1)} 900`;

    const arcR = 13;
    const arcPt = (ox, oy, r, deg) => {
        const rad = (deg * Math.PI) / 180;
        return `${(ox + r * Math.cos(rad)).toFixed(1)} ${(oy + r * Math.sin(rad)).toFixed(1)}`;
    };
    const claspArc = `M${arcPt(xm, ym, arcR, 34)}A${arcR} ${arcR} 0 1 1 ${arcPt(xm, ym, arcR, -34)}`;
    const claspPrismA = `M${arcPt(xm - 1.4, ym - 0.9, arcR + 1.4, 38)}A${(arcR + 1.4).toFixed(1)} ${(arcR + 1.4).toFixed(1)} 0 1 1 ${arcPt(xm - 1.4, ym - 0.9, arcR + 1.4, -38)}`;

    const railStart = xm + 18;
    const railEnd = 1410;
    const subStart = xm + 20;
    const subEnd = xm + 296;

    const stitchStars = [
        [xm + 34, ym + 118, 4.8, 3.2, '0.58'],
        [xm - 8, ym + 224, 5.8, 3.8, '0.66'],
        [xm - 54, ym + 332, 4.4, 2.9, '0.48'],
    ].map(([sx, sy, ry, rx, op]) =>
        `<path d="${needleStar(Number(sx.toFixed(1)), sy, ry, rx)}" fill="var(--meryu-gold-pin)" fill-opacity="${op}"/>`
    ).join('');

    const clipWing = `mfWingClip-${uid}`;
    const gLiningA = `mfSecLinA-${uid}`;
    const gLiningB = `mfSecLinB-${uid}`;
    const gEdge = `mfSecEdge-${uid}`;
    const gRail = `mfSecRail-${uid}`;
    const gSubRail = `mfSecSub-${uid}`;
    const gWingWashA = `mfSecWa-${uid}`;
    const gWingWashB = `mfSecWb-${uid}`;

    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <defs>
            <clipPath id="${clipWing}">
                <polygon points="0,0 ${xTop.toFixed(1)},0 ${xBot.toFixed(1)},900 0,900"/>
            </clipPath>
            <linearGradient id="${gLiningA}" x1="${xTop.toFixed(1)}" y1="0" x2="${(xBot + 94).toFixed(1)}" y2="900" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-lining-a)" stop-opacity="0.65"/>
                <stop offset="0.46" stop-color="var(--meryu-lining-b)" stop-opacity="1"/>
                <stop offset="0.82" stop-color="var(--meryu-lining-a)" stop-opacity="0.88"/>
                <stop offset="1" stop-color="var(--meryu-lining-b)" stop-opacity="0.52"/>
            </linearGradient>
            <linearGradient id="${gLiningB}" x1="${xTop.toFixed(1)}" y1="120" x2="${(xBot + 50).toFixed(1)}" y2="860" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-lining-b)" stop-opacity="0.35"/>
                <stop offset="0.52" stop-color="var(--meryu-lining-a)" stop-opacity="0.85"/>
                <stop offset="1" stop-color="var(--meryu-lining-b)" stop-opacity="0.25"/>
            </linearGradient>
            <linearGradient id="${gEdge}" x1="${(xTop + 18).toFixed(1)}" y1="0" x2="${(xBot + 94).toFixed(1)}" y2="900" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-lining-edge)" stop-opacity="0.22"/>
                <stop offset="0.48" stop-color="var(--meryu-lining-edge)" stop-opacity="0.58"/>
                <stop offset="1" stop-color="var(--meryu-lining-edge)" stop-opacity="0.28"/>
            </linearGradient>
            <linearGradient id="${gRail}" x1="${railStart.toFixed(1)}" y1="${ym}" x2="${railEnd}" y2="${ym}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-gold-pin)" stop-opacity="0.92"/>
                <stop offset="0.22" stop-color="var(--meryu-gold-pin)" stop-opacity="0.72"/>
                <stop offset="0.54" stop-color="var(--meryu-silver)" stop-opacity="0.44"/>
                <stop offset="1" stop-color="var(--meryu-silver)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gSubRail}" x1="${subStart.toFixed(1)}" y1="${ym}" x2="${subEnd.toFixed(1)}" y2="${ym}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-gold-pin)" stop-opacity="0.62"/>
                <stop offset="0.52" stop-color="var(--meryu-silver-soft)" stop-opacity="0.34"/>
                <stop offset="1" stop-color="var(--meryu-silver-soft)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gWingWashA}" x1="0" y1="88" x2="496" y2="210" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-sky-tint)" stop-opacity="0"/>
                <stop offset="0.32" stop-color="var(--meryu-sky-tint)" stop-opacity="var(--meryu-wing-wash-a)"/>
                <stop offset="0.70" stop-color="var(--meryu-dream-mist)" stop-opacity="var(--meryu-wing-wash-b)"/>
                <stop offset="1" stop-color="var(--meryu-dream-mist)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gWingWashB}" x1="0" y1="268" x2="446" y2="396" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-dream-mist)" stop-opacity="0"/>
                <stop offset="0.40" stop-color="var(--meryu-dream-mist)" stop-opacity="var(--meryu-wing-wash-b)"/>
                <stop offset="0.76" stop-color="var(--meryu-sky-tint)" stop-opacity="var(--meryu-wing-wash-b)"/>
                <stop offset="1" stop-color="var(--meryu-sky-tint)" stop-opacity="0"/>
            </linearGradient>
        </defs>

        <!-- 左翼内部彩绣/暗绣天球游丝骨架（错开断口、变宽收锋丝与淡金点线，关掉淡染也独立成立） -->
        <g clip-path="url(#${clipWing})" stroke="var(--meryu-wing-ring)">
            <path fill="url(#${gWingWashA})" stroke="none" d="M-24 102Q164 176 472 114Q216 218 -24 152Z"/>
            <path fill="url(#${gWingWashB})" stroke="none" d="M-16 254Q178 198 442 276Q204 264 -16 298Z"/>
            <path d="M-42 162A278 278 0 0 1 416 196M442 418A278 278 0 0 1 68 592" stroke-width="1.2" stroke-opacity="0.68"/>
            <circle cx="176" cy="336" r="262" stroke-width="0.82" stroke-opacity="0.48" stroke-dasharray="1.4 5.4"/>
            <path d="M44 218A196 196 0 0 1 364 282M336 452A196 196 0 0 1 28 468" stroke-width="0.98" stroke-opacity="0.54"/>
            <ellipse cx="176" cy="336" rx="278" ry="111" transform="rotate(-23.5 176 336)" stroke="var(--meryu-gold-pin)" stroke-width="0.88" stroke-opacity="0.44" stroke-dasharray="10 6 1.4 6"/>
            <path fill="var(--meryu-wing-ring)" stroke="none" fill-opacity="0.56" d="M-8 258Q156 122 392 178Q162 128 -8 258ZM32 544Q198 592 388 466Q202 586 32 544Z"/>
            <path fill="var(--meryu-gold-pin)" stroke="none" fill-opacity="0.48" d="M18 198Q198 144 374 236Q194 150 18 198Z"/>
            <path fill="var(--meryu-gold-pin)" stroke="none" fill-opacity="0.72" d="${needleStar(326, 178, 6.2, 4.0)}"/>
            <path fill="var(--meryu-wing-ring)" stroke="none" fill-opacity="0.74" d="${needleStar(82, 548, 4.8, 3.2)}"/>
        </g>

        <!-- 开襟翻页双折冰蓝/珠光薄纱内衬 + 细金滚边刺绣 -->
        <path d="${outerLiningPoly}" fill="url(#${gLiningA})"/>
        <path d="${innerPleatPoly}" fill="url(#${gLiningB})"/>
        <path d="${outerHemD}" stroke="url(#${gEdge})" stroke-width="1.05"/>
        <path d="${stitchHemD}" stroke="var(--meryu-gold-pin)" stroke-width="0.8" stroke-opacity="0.46" stroke-dasharray="9 5.5 1.6 5.5"/>
        ${stitchStars}

        <!-- 23.5 度主斜襟外粗内细双金滚边（在 ym=396 真正断开 30px 缺口） -->
        <line x1="${(xTop - 4.5).toFixed(1)}" y1="0" x2="${(xGapTop - 4.5).toFixed(1)}" y2="${yGapTop.toFixed(1)}" stroke="var(--meryu-wing-seam-a)" stroke-width="0.78" stroke-opacity="0.42"/>
        <line x1="${(xGapBot - 4.5).toFixed(1)}" y1="${yGapBot.toFixed(1)}" x2="${(xBot - 4.5).toFixed(1)}" y2="900" stroke="var(--meryu-wing-seam-a)" stroke-width="0.78" stroke-opacity="0.42"/>
        <line x1="${(xTop + 2.2).toFixed(1)}" y1="0" x2="${(xGapTop + 2.2).toFixed(1)}" y2="${yGapTop.toFixed(1)}" stroke="var(--meryu-wing-seam-hi)" stroke-width="1.5"/>
        <line x1="${(xGapBot + 2.2).toFixed(1)}" y1="${yGapBot.toFixed(1)}" x2="${(xBot + 2.2).toFixed(1)}" y2="900" stroke="var(--meryu-wing-seam-hi)" stroke-width="1.5"/>
        <line x1="${xTop.toFixed(1)}" y1="0" x2="${xGapTop.toFixed(1)}" y2="${yGapTop.toFixed(1)}" stroke="var(--meryu-wing-seam-a)" stroke-width="1.65" stroke-opacity="0.88"/>
        <line x1="${xGapBot.toFixed(1)}" y1="${yGapBot.toFixed(1)}" x2="${xBot.toFixed(1)}" y2="900" stroke="var(--meryu-wing-seam-a)" stroke-width="1.65" stroke-opacity="0.88"/>

        <!-- 黄金扣点：棱镜微散空心弦月 + 斜椭圆星轨 + 针星核 -->
        <path d="${claspPrismA}" stroke="var(--meryu-prism-a)" stroke-width="0.78" stroke-opacity="0.52"/>
        <path d="${claspArc}" stroke="var(--meryu-gold-pin)" stroke-width="1.35" stroke-opacity="0.92"/>
        <ellipse cx="${xm.toFixed(1)}" cy="${ym}" rx="10.2" ry="4.4" transform="rotate(-23.5 ${xm.toFixed(1)} ${ym})" stroke="var(--meryu-silver)" stroke-width="0.8" stroke-opacity="0.72"/>
        <path d="${needleStar(Number(xm.toFixed(1)), ym, 9.2, 6.0)}" fill="var(--meryu-gold-pin)" fill-opacity="0.96"/>
        <circle cx="${xm.toFixed(1)}" cy="${ym}" r="1.7" fill="var(--meryu-optic)"/>

        <!-- 跨襟水平平滑双声部托线（紧随扣点起笔，无中段凸点） -->
        <line x1="${railStart.toFixed(1)}" y1="${ym}" x2="${railEnd}" y2="${ym}" stroke="url(#${gRail})" stroke-width="1.35"/>
        <line x1="${subStart.toFixed(1)}" y1="${ym + 4.8}" x2="${subEnd.toFixed(1)}" y2="${ym + 4.8}" stroke="url(#${gSubRail})" stroke-width="0.8"/>
        <path d="M${(xm + 36).toFixed(1)} ${ym + 0.4}V${ym + 4.5}M${(xm + 50).toFixed(1)} ${ym + 0.4}V${ym + 3.2}M${(xm + 64).toFixed(1)} ${ym + 0.4}V${ym + 4.5}" stroke="var(--meryu-gold-pin)" stroke-width="0.82" stroke-opacity="0.58"/>
    </svg>`;
    return parseSvgElement(svg, 'meryu-section-seam');
}

/**
 * M09 牌记尾页专属藏书印尾花 SVG《星回牌记 · 双羽浑仪藏书印》（viewBox="0 0 320 112"）：
 * 专为牌记尾页居中收束手绘，左右以 scale(-1 1) 严格镜像对称展开银青双线星羽与水平针尖菱形导丝，
 * 正中为上下分度浑天金环、-23.5 度斜黄道椭圆与弦月包冰青星核。
 */
function createColophonSceneSvg() {
    let ticks = '';
    for (const base of [-90, 90]) {
        for (let off = -48; off <= 48; off += 12) {
            const deg = base + off;
            const rad = (deg * Math.PI) / 180;
            const major = off % 24 === 0;
            const rOut = 29;
            const rIn = rOut - (major ? 5.2 : 2.8);
            const x1 = (160 + rOut * Math.cos(rad)).toFixed(1);
            const y1 = (56 + rOut * Math.sin(rad)).toFixed(1);
            const x2 = (160 + rIn * Math.cos(rad)).toFixed(1);
            const y2 = (56 + rIn * Math.sin(rad)).toFixed(1);
            ticks += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke-width="${major ? '1.0' : '0.78'}" stroke-opacity="${major ? '0.86' : '0.56'}"/>`;
        }
    }

    const wingHalf = `
        <line x1="40" y1="0" x2="128" y2="0" stroke="var(--meryu-folio-guide)" stroke-width="0.95" stroke-opacity="0.62"/>
        <path d="M131 0L138.5 -3L146 0L138.5 3Z" stroke="var(--meryu-folio-gold)" stroke-width="1.15" stroke-opacity="0.90"/>
        <circle cx="138.5" cy="0" r="1.2" fill="var(--meryu-folio-optic)"/>
        <g stroke="var(--meryu-folio-ink)">
            <path d="M38 -6Q76 -26 122 -14" stroke-width="1.35" stroke-opacity="0.88"/>
            <path d="M44 -12Q80 -34 114 -24" stroke-width="0.85" stroke-opacity="0.52" stroke-dasharray="8 5"/>
            <path d="M38 6Q76 24 118 13" stroke-width="1.22" stroke-opacity="0.82"/>
            <circle cx="122" cy="-14" r="2.1" fill="var(--meryu-folio-optic)" stroke="none"/>
            <circle cx="118" cy="13" r="2.4" stroke-width="0.95" stroke-opacity="0.76"/>
        </g>
        <path d="M58 8Q74 25 92 24" stroke="var(--meryu-folio-gold)" stroke-width="0.95" stroke-opacity="0.72"/>
        <circle cx="95" cy="24" r="2.3" stroke="var(--meryu-folio-gold)" stroke-width="1.05" stroke-opacity="0.82"/>`;

    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 112" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <g transform="translate(160 56)">${wingHalf}</g>
        <g transform="translate(160 56) scale(-1 1)">${wingHalf}</g>

        <!-- 中央浑天双分度环与 -23.5 度斜黄道椭圆 -->
        <g stroke="var(--meryu-folio-gold)">
            <path d="M126.4 46.2A35 35 0 0 1 193.6 46.2M193.6 65.8A35 35 0 0 1 126.4 65.8" stroke-width="1.42" stroke-opacity="0.90"/>
            <path d="M133.2 48.2A28 28 0 0 1 186.8 48.2M186.8 63.8A28 28 0 0 1 133.2 63.8" stroke-width="0.88" stroke-opacity="0.68"/>
            ${ticks}
        </g>
        <ellipse cx="160" cy="56" rx="45" ry="16.5" transform="rotate(-23.5 160 56)" stroke="var(--meryu-folio-guide)" stroke-width="1.05" stroke-opacity="0.76"/>

        <!-- 中心弦月包冰青星核 -->
        <path d="M167.8 47.8A11.3 11.3 0 1 0 167.8 64.2" stroke="var(--meryu-folio-gold)" stroke-width="1.38" stroke-opacity="0.94"/>
        <path d="${needleStar(160, 56, 8.6, 5.6)}" fill="var(--meryu-folio-optic)"/>
    </svg>`;
    return parseSvgElement(svg, 'meryu-folio-svg');
}

/**
 * M09 牌记尾页底部奇观画幅《诸天加冕 · 回弦》（回弦扉页）：
 * 纯矢量 ~4.8KB，靠自带 dissolve 渐变遮罩与 CSS 变量自然融入黑曜极光夜 / 星尘晨霞昼底面。
 */
function createColophonVesperSvg() {
    const uid = nextSvgUid();
    const gThread = `mfVspTh-${uid}`;
    const gShore = `mfVspSh-${uid}`;
    const gAir = `mfVspAir-${uid}`;
    const gOrb = `mfVspOrb-${uid}`;
    const gMist = `mfVspMist-${uid}`;
    const gDis = `mfVspDis-${uid}`;
    const mEdge = `mfVspMask-${uid}`;
    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 200" fill="none">
        <defs>
            <linearGradient id="${gThread}" x2=".75" y2=".6">
                <stop stop-color="var(--meryu-vesper-thread)" stop-opacity="0"/>
                <stop offset=".45" stop-color="var(--meryu-vesper-thread)"/>
                <stop offset=".8" stop-color="var(--meryu-vesper-gold)"/>
                <stop offset="1" stop-color="var(--meryu-vesper-gold)" stop-opacity=".1"/>
            </linearGradient>
            <linearGradient id="${gShore}">
                <stop stop-color="var(--meryu-vesper-thread)" stop-opacity="0"/>
                <stop offset=".28" stop-color="var(--meryu-vesper-thread)"/>
                <stop offset=".45" stop-color="var(--meryu-vesper-gold)"/>
                <stop offset=".76" stop-color="var(--meryu-vesper-thread)"/>
                <stop offset="1" stop-color="var(--meryu-vesper-thread)" stop-opacity="0"/>
            </linearGradient>
            <radialGradient id="${gAir}">
                <stop stop-color="var(--meryu-vesper-air-a)"/>
                <stop offset=".42" stop-color="var(--meryu-vesper-air-b)" stop-opacity=".5"/>
                <stop offset="1" stop-color="var(--meryu-vesper-orb-b)" stop-opacity="0"/>
            </radialGradient>
            <linearGradient id="${gOrb}" x1=".75" y1="1" x2=".3" y2="0">
                <stop stop-color="var(--meryu-vesper-orb-a)"/>
                <stop offset=".48" stop-color="var(--meryu-vesper-orb-b)"/>
                <stop offset="1" stop-color="var(--meryu-vesper-orb-b)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gMist}" x2="0" y2="1">
                <stop stop-color="var(--meryu-vesper-mist)" stop-opacity="0"/>
                <stop offset=".57" stop-color="var(--meryu-vesper-mist)" stop-opacity=".22"/>
                <stop offset="1" stop-color="var(--meryu-vesper-mist)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gDis}" x2="0" y2="1">
                <stop stop-color="white" stop-opacity="0"/>
                <stop offset=".34" stop-color="white"/>
            </linearGradient>
            <mask id="${mEdge}"><rect width="240" height="130" fill="url(#${gDis})"/></mask>
        </defs>
        <g fill="none" stroke-width=".66" stroke-linecap="round" stroke-linejoin="round">
            <ellipse cx="95" cy="106" rx="88" ry="40" fill="url(#${gAir})" opacity="var(--meryu-vesper-air-op)"/>
            <g mask="url(#${mEdge})">
                <path fill="url(#${gOrb})" opacity="var(--meryu-vesper-orb-op)" d="M8 36C41 143 190 129 211 4C188 124 45 141 8 36"/>
                <path stroke="url(#${gThread})" d="M8 36C41 143 190 129 211 4M29 31Q63 60 95 104M82 3C83 59 117 56 95 104M154 8C148 55 96 42 95 104M229 30C167 35 190 101 95 104M243 50C166 57 194 104 95 104M240 73C181 73 163 129 95 104M95 104Q156 126 191 70M4 72Q62 76 95 104M18 58C35 59 63 113 95 104"/>
                <path fill="url(#${gShore})" d="M0 20C44 21 47 96 95 104C44 99 46 24 0 20M95 104C139 102 147 12 238 12C150 14 142 102 95 104M95 104C96 64 64 47 64 7C61 50 94 63 95 104"/>
                <path stroke="var(--meryu-vesper-thread)" opacity=".72" d="M95 104C106 66 134 71 156 47S195 16 203 16M136 71Q157 61 170 40M49 57Q63 66 68 83M96 93Q115 62 138 59"/>
                <path stroke="var(--meryu-vesper-gold)" stroke-width="1.1" stroke-dasharray=".1 5 .3 7 .1 3" d="M34 29Q45 32 70 73M131 79Q165 58 181 31M85 55Q95 70 95 95M164 94Q199 62 215 64"/>
                <circle cx="153" cy="57" r="9" fill="url(#${gOrb})" stroke="var(--meryu-vesper-thread)"/>
                <ellipse cx="153" cy="57" rx="18" ry="4" transform="rotate(-33 153 57)" stroke="var(--meryu-vesper-gold)"/>
                <circle cx="54" cy="68" r="5.4" fill="url(#${gOrb})"/>
                <circle cx="189" cy="60" r="2.4" fill="var(--meryu-vesper-gold)"/>
                <path fill="var(--meryu-vesper-gold)" d="M122 29Q122 35 126 35Q122 35 122 41Q122 35 118 35Q122 35 122 29M38 83Q38 87 41 87Q38 87 38 91Q38 87 35 87Q38 87 38 83"/>
            </g>
            <path fill="url(#${gMist})" d="M0 143Q30 133 45 117L62 127L77 125 91 136C142 140 163 118 184 96Q199 114 240 130V147H0Z"/>
            <path stroke="url(#${gShore})" d="M1 136Q22 130 38 117L46 122 55 119Q70 134 83 132M119 134Q130 128 138 118L148 123Q170 111 184 96Q192 109 204 115L212 112Q221 122 241 127M167 114L181 102 174 114 182 110M194 111Q212 126 227 126"/>
            <path fill="var(--meryu-vesper-peak)" opacity="var(--meryu-vesper-peak-op)" d="M146 126Q169 112 184 96L178 108 180 102 168 114 163 115ZM184 96Q190 106 198 111L189 106 190 110Z"/>
            <g opacity="var(--meryu-vesper-day-cloud-op)">
                <path fill="url(#${gMist})" d="M23 146Q82 130 95 108Q113 143 181 120Q209 113 240 134Q176 141 143 138L62 150Z"/>
                <path fill="#ffffff" opacity=".72" d="M99 115Q127 143 220 122Q136 148 99 115M69 138Q42 138 8 148Q30 138 69 138"/>
            </g>
            <path stroke="url(#${gShore})" d="M0 143Q50 142 82 130Q95 122 95 104Q95 122 108 130Q137 141 240 130M2 149Q43 148 82 135Q95 128 108 135Q154 148 239 134M4 151Q48 152 82 143V134M108 134V143Q158 153 240 139M89 145V139Q95 129 101 139V145M0 149H240M19 154Q67 150 89 152M115 152Q180 155 232 149M70 159Q114 157 159 157M9 166Q50 157 80 162M133 161Q172 164 234 156"/>
            <path stroke="var(--meryu-vesper-thread)" d="M52 137V128Q59 125 59 115Q60 125 66 128V133M55 130H64M59 131V135M74 132L76 115 78 131M84 128V122Q95 118 95 104Q96 119 105 122V128M90 124Q95 120 95 110M101 124Q96 120 95 110M115 132L118 114 120 133M149 134V125Q160 122 160 110Q161 121 171 125V132M154 125Q160 122 160 115M157 128V131M164 127V131M188 133V119L190 109 192 119V132"/>
            <path stroke="var(--meryu-vesper-gold)" stroke-width="1.25" stroke-dasharray=".2 3 .5 5" d="M49 142Q61 141 81 134M108 135Q144 144 187 138M87 130Q95 125 103 130"/>
            <path fill="var(--meryu-vesper-gold-hi)" d="M51 104Q93 104 94 103L95 90 96 103 138 104 96 105 95 115 94 105Z"/>
            <ellipse cx="95" cy="162" rx="35" ry="28" fill="url(#${gAir})" opacity=".30"/>
            <path fill="var(--meryu-vesper-gold)" opacity=".75" d="M76 152L115 151 92 153M84 156L105 155 91 157M67 162L120 159 95 162M83 167L110 165 101 167M72 172L104 170 91 172M93 177L114 175 103 177"/>
            <path stroke="url(#${gShore})" d="M10 185Q60 165 90 175M102 174C132 170 148 188 187 183M149 173Q177 180 219 169M42 191Q72 184 107 184M116 180Q132 183 148 190"/>
        </g>
    </svg>`;
    return parseSvgElement(svg);
}

/**
 * M08 专属双态三尺度套件《星历悬穹 · 浑仪观测台》（celestial-vault）—— 页角（160 x 160）：
 * 与 M01 外框 (32px, 26px) -> SVG (12.3, 11.3) 及内框 (40px, 34px) -> SVG (20.5, 19.5) 0.1px 级无缝续接；
 * 四分仪双黄铜分度弧 + 45 度角平分线斜环星结 + 银青有机薄纱羽卷 + 计时星摆。
 */
function createVaultCornerSvg() {
    const uid = nextSvgUid();
    const gOutH = `mfVcOH-${uid}`;
    const gOutV = `mfVcOV-${uid}`;
    const gInH = `mfVcIH-${uid}`;
    const gInV = `mfVcIV-${uid}`;
    const gLace = `mfVcLc-${uid}`;
    const ox = 12.3;
    const oy = 11.3;

    const tickPaths = [];
    for (let deg = 12; deg <= 78; deg += 6) {
        const rad = (deg * Math.PI) / 180;
        const major = deg % 18 === 0;
        const r0 = major ? 64.2 : 67.6;
        const r1 = 72.0;
        const x0 = (ox + r0 * Math.cos(rad)).toFixed(2);
        const y0 = (oy + r0 * Math.sin(rad)).toFixed(2);
        const x1 = (ox + r1 * Math.cos(rad)).toFixed(2);
        const y1 = (oy + r1 * Math.sin(rad)).toFixed(2);
        tickPaths.push(`M${x0} ${y0}L${x1} ${y1}`);
    }
    const arcPt = (r, deg) => {
        const rad = (deg * Math.PI) / 180;
        return `${(ox + r * Math.cos(rad)).toFixed(2)} ${(oy + r * Math.sin(rad)).toFixed(2)}`;
    };

    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 160" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <defs>
            <linearGradient id="${gOutH}" x1="16.9" y1="${oy}" x2="152" y2="${oy}" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-gold)" stop-opacity="0.95"/>
                <stop offset="0.52" stop-color="var(--meryu-folio-ink)" stop-opacity="0.72"/>
                <stop offset="1" stop-color="var(--meryu-folio-ink)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gOutV}" x1="${ox}" y1="15.9" x2="${ox}" y2="148" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-gold)" stop-opacity="0.95"/>
                <stop offset="0.52" stop-color="var(--meryu-folio-ink)" stop-opacity="0.72"/>
                <stop offset="1" stop-color="var(--meryu-folio-ink)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gInH}" x1="23.6" y1="19.5" x2="116" y2="19.5" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-guide)" stop-opacity="0.76"/>
                <stop offset="1" stop-color="var(--meryu-folio-guide)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gInV}" x1="20.5" y1="22.6" x2="20.5" y2="112" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-guide)" stop-opacity="0.76"/>
                <stop offset="1" stop-color="var(--meryu-folio-guide)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gLace}" x1="18" y1="18" x2="110" y2="110" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-optic)" stop-opacity="0.18"/>
                <stop offset="0.55" stop-color="var(--meryu-dream)" stop-opacity="0.08"/>
                <stop offset="1" stop-color="var(--meryu-folio-guide)" stop-opacity="0.03"/>
            </linearGradient>
        </defs>

        <!-- 与 M01 外内双轨无缝续接的 45 度倒角角臂 -->
        <path d="M${ox} 15.9L16.9 ${oy}" stroke="var(--meryu-folio-gold)" stroke-width="1.44"/>
        <line x1="16.9" y1="${oy}" x2="152" y2="${oy}" stroke="url(#${gOutH})" stroke-width="1.42"/>
        <line x1="${ox}" y1="15.9" x2="${ox}" y2="148" stroke="url(#${gOutV})" stroke-width="1.42"/>
        <path d="M20.5 22.6L23.6 19.5" stroke="var(--meryu-folio-guide)" stroke-width="0.86" stroke-opacity="0.78"/>
        <line x1="23.6" y1="19.5" x2="116" y2="19.5" stroke="url(#${gInH})" stroke-width="0.84"/>
        <line x1="20.5" y1="22.6" x2="20.5" y2="112" stroke="url(#${gInV})" stroke-width="0.84"/>

        <!-- 银青有机薄纱羽翼卷草 -->
        <path d="M31 20.5C54 20.5, 76 31, 108 26.5C86 35, 66 37, 44 30.5Z" fill="url(#${gLace})" stroke="var(--meryu-folio-ink)" stroke-width="1.18" stroke-opacity="0.84"/>
        <path d="M40 23.5Q72 31 98 27.5" stroke="var(--meryu-folio-guide)" stroke-width="0.68" stroke-opacity="0.62"/>
        <path d="M21.5 31C21.5 54, 32 76, 27.5 106C36 85, 38 65, 31.5 43Z" fill="url(#${gLace})" stroke="var(--meryu-folio-ink)" stroke-width="1.18" stroke-opacity="0.84"/>
        <path d="M24.5 40Q32 71 28.5 96" stroke="var(--meryu-folio-guide)" stroke-width="0.68" stroke-opacity="0.62"/>

        <!-- 四分仪双黄铜分度弧与外参考点轨 -->
        <path d="M${arcPt(84, 14)}A84 84 0 0 1 ${arcPt(84, 76)}" stroke="var(--meryu-folio-guide)" stroke-width="0.72" stroke-opacity="0.52" stroke-dasharray="1.4 4.8"/>
        <path d="M${arcPt(72, 7)}A72 72 0 0 1 ${arcPt(72, 83)}" stroke="var(--meryu-folio-gold)" stroke-width="1.28" stroke-opacity="0.90"/>
        <path d="M${arcPt(64, 9)}A64 64 0 0 1 ${arcPt(64, 81)}" stroke="var(--meryu-folio-gold)" stroke-width="0.76" stroke-opacity="0.64"/>
        <path d="${tickPaths.join('')}" stroke="var(--meryu-folio-gold)" stroke-width="0.78" stroke-opacity="0.74"/>

        <!-- 计时垂摆 -->
        <path d="M39.5 78.5Q37.5 96 39.5 114" stroke="var(--meryu-folio-gold)" stroke-width="0.82" stroke-opacity="0.76"/>
        <circle cx="39.5" cy="116.5" r="2.6" fill="var(--meryu-card)" stroke="var(--meryu-folio-gold)" stroke-width="0.95"/>
        <path d="${needleStar(39.5, 125.5, 4.8, 3.0)}" fill="var(--meryu-folio-gold)" fill-opacity="0.88"/>

        <!-- 45 度角平分线穿插星结 (63.2, 62.2) -->
        <line x1="21.5" y1="20.5" x2="77.5" y2="76.5" stroke="var(--meryu-folio-guide)" stroke-width="0.72" stroke-opacity="0.46"/>
        <circle cx="63.2" cy="62.2" r="8.2" fill="var(--meryu-card)" stroke="var(--meryu-folio-gold)" stroke-width="1.15"/>
        <ellipse cx="63.2" cy="62.2" rx="15.5" ry="5.4" transform="rotate(-26.5 63.2 62.2)" stroke="var(--meryu-folio-ink)" stroke-width="0.95" stroke-opacity="0.88"/>
        <path d="M60.2 62.2L63.2 57.6L66.2 62.2L63.2 66.8Z" stroke="var(--meryu-folio-gold)" stroke-width="1.05"/>
        <circle cx="63.2" cy="62.2" r="1.55" fill="var(--meryu-folio-optic)"/>
    </svg>`;
    return parseSvgElement(svg, 'meryu-folio-svg');
}

/**
 * M08 专属双态三尺度套件《星历悬穹 · 浑仪观测台》（celestial-vault）—— 标题分隔尺（480 x 48）：
 * 左锚定前后破环小浑仪徽章 + 水平黄铜游标尺与有机薄纱潮波交织向右渐隐。
 */
function createVaultRuleSvg() {
    const uid = nextSvgUid();
    const gRail = `mfVrRl-${uid}`;
    const gLace = `mfVrLc-${uid}`;
    const cx = 36;
    const cy = 24;
    const ticks = [];
    for (let deg = -132; deg <= 132; deg += 22) {
        const rad = (deg * Math.PI) / 180;
        const r0 = deg % 44 === 0 ? 11.4 : 12.6;
        const r1 = 14.8;
        ticks.push(
            `M${(cx + r0 * Math.cos(rad)).toFixed(2)} ${(cy + r0 * Math.sin(rad)).toFixed(2)}L${(cx + r1 * Math.cos(rad)).toFixed(2)} ${(cy + r1 * Math.sin(rad)).toFixed(2)}`
        );
    }

    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 48" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <defs>
            <linearGradient id="${gRail}" x1="60" y1="24" x2="468" y2="24" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-gold)" stop-opacity="0.92"/>
                <stop offset="0.36" stop-color="var(--meryu-folio-ink)" stop-opacity="0.72"/>
                <stop offset="0.78" stop-color="var(--meryu-folio-guide)" stop-opacity="0.34"/>
                <stop offset="1" stop-color="var(--meryu-folio-guide)" stop-opacity="0"/>
            </linearGradient>
            <linearGradient id="${gLace}" x1="62" y1="14" x2="256" y2="34" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-folio-optic)" stop-opacity="0.18"/>
                <stop offset="0.6" stop-color="var(--meryu-dream)" stop-opacity="0.08"/>
                <stop offset="1" stop-color="var(--meryu-folio-guide)" stop-opacity="0"/>
            </linearGradient>
        </defs>

        <!-- 左端破环小浑仪后半斜环 -->
        <g transform="translate(${cx} ${cy}) rotate(-25)">
            <path d="M-23 0A23 7.6 0 0 1 23 0" stroke="var(--meryu-folio-guide)" stroke-width="0.92" stroke-opacity="0.68"/>
        </g>

        <!-- 外分度圆弧与遮挡画芯 -->
        <circle cx="${cx}" cy="${cy}" r="14.8" stroke="var(--meryu-folio-gold)" stroke-width="1.22" stroke-opacity="0.88"/>
        <path d="${ticks.join('')}" stroke="var(--meryu-folio-gold)" stroke-width="0.76" stroke-opacity="0.72"/>
        <circle cx="${cx}" cy="${cy}" r="10.2" fill="var(--meryu-card)" stroke="var(--meryu-folio-ink)" stroke-width="1.08"/>
        <path d="M41.5 18.6A7.2 7.2 0 1 0 41.5 29.4" stroke="var(--meryu-folio-gold)" stroke-width="1.22"/>
        <path d="${needleStar(cx, cy, 6.4, 4.0)}" fill="var(--meryu-folio-optic)"/>

        <!-- 左端破环小浑仪前半斜环（跨过中心画芯前方） -->
        <g transform="translate(${cx} ${cy}) rotate(-25)">
            <path d="M-23 0A23 7.6 0 0 0 23 0" stroke="var(--meryu-folio-ink)" stroke-width="1.32" stroke-opacity="0.94"/>
        </g>

        <!-- 有机薄纱羽波与直线游标尺双声部咬合 -->
        <path d="M60 25.5C112 36, 168 13, 236 23.5C178 19, 124 31, 60 25.5Z" fill="url(#${gLace})"/>
        <path d="M60 26.2C112 36.2, 168 13.4, 238 23.8S358 30.5, 438 24" stroke="var(--meryu-folio-guide)" stroke-width="0.88" stroke-opacity="0.68"/>
        <path d="M66 28.4C112 34.4, 164 17.2, 226 24" stroke="var(--meryu-folio-guide)" stroke-width="0.62" stroke-opacity="0.44"/>
        <line x1="60" y1="24" x2="468" y2="24" stroke="url(#${gRail})" stroke-width="1.3"/>
        <line x1="68" y1="29.4" x2="232" y2="29.4" stroke="var(--meryu-folio-guide)" stroke-width="0.76" stroke-opacity="0.48"/>
        <path d="M96 24.4V29.1M118 24.4V27.6M140 24.4V29.1M162 24.4V27.6M184 24.4V29.1M206 24.4V27.6M228 24.4V29.1" stroke="var(--meryu-folio-gold)" stroke-width="0.8" stroke-opacity="0.64"/>

        <!-- 中段空心针尖菱形游标滑块 -->
        <path d="M242 24L250 20.4L258 24L250 27.6Z" fill="var(--meryu-card)" stroke="var(--meryu-folio-gold)" stroke-width="1.15"/>
        <circle cx="250" cy="24" r="1.35" fill="var(--meryu-folio-optic)"/>
    </svg>`;
    return parseSvgElement(svg, 'meryu-folio-svg');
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

/**
 * M07 聚焦页非对称上下游丝轨（消除上下双四芒星重复贴纸）：
 * - position === 'top'：微拱天球地平双弧托举全场唯一一盏棱镜弦月醒灯（680 x 34）；
 * - position === 'bottom'：无星水平同轴 Art Deco 空心针尖菱形 + 双 V 领口 + 平行双声部止尺（560 x 18）。
 */
function createFocusRailSvg(position = 'top') {
    const uid = nextSvgUid();
    if (position === 'bottom') {
        const gL = `mfFocBL-${uid}`;
        const gR = `mfFocBR-${uid}`;
        const svg = `
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 18" preserveAspectRatio="xMidYMid meet" fill="none" stroke-linecap="round" stroke-linejoin="round">
            <defs>
                <linearGradient id="${gL}" x1="36" y1="7.5" x2="260" y2="7.5" gradientUnits="userSpaceOnUse">
                    <stop offset="0" stop-color="var(--meryu-silver)" stop-opacity="0"/>
                    <stop offset="0.45" stop-color="var(--meryu-silver)" stop-opacity="0.42"/>
                    <stop offset="1" stop-color="var(--meryu-gold-pin)" stop-opacity="0.78"/>
                </linearGradient>
                <linearGradient id="${gR}" x1="300" y1="7.5" x2="524" y2="7.5" gradientUnits="userSpaceOnUse">
                    <stop offset="0" stop-color="var(--meryu-gold-pin)" stop-opacity="0.78"/>
                    <stop offset="0.55" stop-color="var(--meryu-silver)" stop-opacity="0.42"/>
                    <stop offset="1" stop-color="var(--meryu-silver)" stop-opacity="0"/>
                </linearGradient>
            </defs>
            <line x1="36" y1="7.5" x2="260" y2="7.5" stroke="url(#${gL})" stroke-width="1.15"/>
            <line x1="300" y1="7.5" x2="524" y2="7.5" stroke="url(#${gR})" stroke-width="1.15"/>
            <path d="M148 12.5H258M302 12.5H412" stroke="var(--meryu-silver-soft)" stroke-width="0.76" stroke-opacity="0.42"/>
            <path d="M232 7.9V12.1M246 7.9V10.6M314 7.9V10.6M328 7.9V12.1" stroke="var(--meryu-gold-pin)" stroke-width="0.8" stroke-opacity="0.56"/>
            <path d="M267 5.1L263 7.5L267 9.9M293 5.1L297 7.5L293 9.9" stroke="var(--meryu-gold-pin)" stroke-width="0.95" stroke-opacity="0.72"/>
            <path d="M271 7.5L280 4.2L289 7.5L280 10.8Z" stroke="var(--meryu-gold-pin)" stroke-width="1.15" stroke-opacity="0.90"/>
            <circle cx="280" cy="7.5" r="1.25" fill="var(--meryu-optic)" fill-opacity="0.96"/>
        </svg>`;
        const svgEl = parseSvgElement(svg, 'meryu-focus-rail-svg');
        svgEl.style.display = 'block';
        svgEl.style.width = '100%';
        svgEl.style.maxWidth = '560px';
        svgEl.style.height = '18px';
        svgEl.style.margin = '0 auto';
        return svgEl;
    }

    const leftGradId = `mfFocusTL-${uid}`;
    const rightGradId = `mfFocusTR-${uid}`;
    const svg = `
    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 680 34" preserveAspectRatio="xMidYMid meet" fill="none" stroke-linecap="round" stroke-linejoin="round">
        <defs>
            <linearGradient id="${leftGradId}" x1="28" y1="22" x2="314" y2="17.5" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-silver)" stop-opacity="0"/>
                <stop offset="0.38" stop-color="var(--meryu-silver)" stop-opacity="0.46"/>
                <stop offset="1" stop-color="var(--meryu-gold-pin)" stop-opacity="0.86"/>
            </linearGradient>
            <linearGradient id="${rightGradId}" x1="366" y1="17.5" x2="652" y2="22" gradientUnits="userSpaceOnUse">
                <stop offset="0" stop-color="var(--meryu-gold-pin)" stop-opacity="0.86"/>
                <stop offset="0.62" stop-color="var(--meryu-silver)" stop-opacity="0.46"/>
                <stop offset="1" stop-color="var(--meryu-silver)" stop-opacity="0"/>
            </linearGradient>
        </defs>
        <path d="M28 26Q178 18 314 17.5" stroke="url(#${leftGradId})" stroke-width="1.28"/>
        <path d="M366 17.5Q502 18 652 26" stroke="url(#${rightGradId})" stroke-width="1.28"/>
        <path d="M152 25.2Q232 22.8 310 22.5M370 22.5Q448 22.8 528 25.2" stroke="var(--meryu-silver-soft)" stroke-width="0.78" stroke-opacity="0.44"/>
        <path d="M268 18.2V22.4M282 18.0V20.8M296 17.8V22.2M384 17.8V22.2M398 18.0V20.8M412 18.2V22.4" stroke="var(--meryu-gold-pin)" stroke-width="0.8" stroke-opacity="0.58"/>
        <path d="M328.8 11.4A12.2 12.2 0 1 0 351.2 11.4" stroke="var(--meryu-prism-a)" stroke-width="0.78" stroke-opacity="0.50"/>
        <path d="M330.2 12.2A11 11 0 1 0 349.8 12.2" stroke="var(--meryu-gold-pin)" stroke-width="1.38" stroke-opacity="0.92"/>
        <ellipse cx="340" cy="17" rx="15.5" ry="5.5" transform="rotate(-23.5 340 17)" stroke="var(--meryu-silver)" stroke-width="0.85" stroke-opacity="0.74"/>
        <path d="${needleStar(340, 17, 9.2, 6.0)}" fill="var(--meryu-gold-pin)" fill-opacity="0.96"/>
        <circle cx="340" cy="17" r="1.65" fill="var(--meryu-optic)"/>
    </svg>`;
    const svgEl = parseSvgElement(svg, 'meryu-focus-rail-svg');
    svgEl.style.display = 'block';
    svgEl.style.width = '100%';
    svgEl.style.maxWidth = '680px';
    svgEl.style.height = '34px';
    svgEl.style.margin = '0 auto';
    return svgEl;
}

function getLeafSlides(revealEl) {
    if (!revealEl) return [];
    const topSections = [...revealEl.querySelectorAll('.slides > section')];
    return topSections.flatMap((section) => {
        const nested = [...section.querySelectorAll(':scope > section')];
        return nested.length > 0 ? nested : [section];
    });
}

function hasVisibleFolioCorner(slide) {
    const corners = slide.querySelectorAll('[data-folio-corner]');
    for (const el of corners) {
        if (!el.hidden && el.childElementCount > 0) return true;
    }
    return false;
}

/** 同步所有书页框左上直角刻度：左上角花可见时隐藏避让，角花撤去（如 suite === 'none'）时恢复显示。 */
function syncSheetFrameCorners(root = document) {
    if (!root) return;
    const reveals = root.classList?.contains('reveal')
        ? [root]
        : (typeof root.querySelectorAll === 'function' ? [...root.querySelectorAll('.reveal')] : []);

    for (const revealEl of reveals) {
        for (const slide of getLeafSlides(revealEl)) {
            if (slide.dataset.variant === 'section') continue;
            const frame = slide.querySelector(':scope > .meryu-sheet-frame');
            if (!frame) continue;
            const skipTopLeft = hasVisibleFolioCorner(slide);
            frame.dataset.skipTopLeft = String(skipTopLeft);
            const tlPath = frame.querySelector('.meryu-sheet-tl');
            if (tlPath) {
                tlPath.style.display = skipTopLeft ? 'none' : '';
            }
        }
    }
}

async function mountBrandLockups(mode) {
    const wordName = mode === 'dark' ? 'type-perihelion' : 'type-culmination';
    const [markXml, wordXml] = await Promise.all([
        fetchSvgText(`${BRAND_DIR}/mark-md.svg`),
        fetchSvgText(`${BRAND_DIR}/${wordName}.svg`),
    ]);

    for (const host of document.querySelectorAll('[data-meryu-brand]')) {
        host.replaceChildren(
            parseSvgElement(markXml, 'meryu-brand-mark'),
            parseSvgElement(wordXml, 'meryu-brand-word')
        );
        host.classList.add('meryu-brand-lockup');
    }
}

const BUILTIN_FOLIO_SUITES = {
    'celestial-vault': {
        label: '悬穹星录',
        corner: createVaultCornerSvg,
        rule: createVaultRuleSvg,
        plate: createVaultPlateSvg,
    },
};

const BUILTIN_SCENE_SVGS = {
    'toc-meridian': createTocSceneSvg,
    'section-crest': createSectionSceneSvg,
    'colophon-seal': createColophonSceneSvg,
};

function syncIntrinsicPlateAspect(host, role, svgEl) {
    if (role !== 'plate' || !host.classList.contains('meryu-folio-plate')) return;
    const vb = (svgEl.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
    if (vb.length === 4 && vb[2] > 0 && vb[3] > 0) {
        host.style.aspectRatio = `${vb[2]} / ${vb[3]}`;
    }
}

async function mountFolioNode(host, role, id) {
    host.classList.remove('is-glazed-plate', 'is-glazed-fullbleed');
    host.style.removeProperty('aspect-ratio');
    delete host.dataset.glazedPlate;

    const resolvedId = normalizeSuiteId(id);
    if (!resolvedId || resolvedId === 'none') {
        host.replaceChildren();
        host.hidden = true;
        return;
    }
    if (Object.hasOwn(BUILTIN_FOLIO_SUITES, resolvedId)) {
        const suiteBuilders = BUILTIN_FOLIO_SUITES[resolvedId];
        const builder = suiteBuilders[role] || suiteBuilders.plate;
        const svgEl = builder();
        svgEl.style.display = 'block';
        svgEl.style.width = '100%';
        svgEl.style.height = '100%';
        syncIntrinsicPlateAspect(host, role, svgEl);
        host.hidden = false;
        host.replaceChildren(svgEl);
        return;
    }
    if (Object.hasOwn(BUILTIN_SCENE_SVGS, resolvedId)) {
        const svgEl = BUILTIN_SCENE_SVGS[resolvedId]();
        svgEl.style.display = 'block';
        svgEl.style.width = '100%';
        svgEl.style.height = '100%';
        syncIntrinsicPlateAspect(host, role, svgEl);
        host.hidden = false;
        host.replaceChildren(svgEl);
        return;
    }
    const safeId = role !== 'plate'
        ? (FOLIO_SUITES[resolvedId] ? resolvedId : 'butterfly')
        : (FOLIO_PLATES.has(resolvedId) ? resolvedId : 'butterfly');
    const suffix = role === 'plate' ? '' : `-${role}`;
    try {
        const raw = await fetchSvgText(`${FOLIO_DIR}/${safeId}${suffix}.svg`);
        const isGlazed = role === 'plate' && RICH_GLAZED_PLATES.has(safeId);
        const prepared = namespaceSvgIds(isGlazed ? raw : remapFolioColors(raw), nextSvgUid());
        const svgEl = parseSvgElement(prepared, 'meryu-folio-svg');
        svgEl.style.display = 'block';
        svgEl.style.width = '100%';
        svgEl.style.height = '100%';
        if (isGlazed) {
            host.classList.add('is-glazed-plate');
            if (FULLBLEED_GLAZED_PLATES.has(safeId)) {
                host.classList.add('is-glazed-fullbleed');
            }
            host.dataset.glazedPlate = safeId;
        }
        syncIntrinsicPlateAspect(host, role, svgEl);
        host.hidden = false;
        host.replaceChildren(svgEl);
    } catch (err) {
        console.warn(`[meryu-slides] 博物志挂点加载失败 (${safeId}${suffix}):`, err);
        host.replaceChildren();
        host.hidden = true;
    }
}

function resolveFolioTarget(rawAttr, { fixed = false, suite = '', defaultSuite = '' } = {}) {
    const attrId = normalizeSuiteId(rawAttr);
    if (fixed) return attrId || defaultSuite;
    if (suite === 'none') return 'none';
    if (suite && (FOLIO_SUITES[suite] || Object.hasOwn(BUILTIN_FOLIO_SUITES, suite))) return suite;
    return attrId || defaultSuite;
}

export async function applyFolioSuite(suiteId) {
    const normalizedSuite = normalizeSuiteId(suiteId);
    activeFolioSuite = normalizedSuite;
    const tasks = [];

    for (const el of document.querySelectorAll('[data-folio-corner]')) {
        const id = resolveFolioTarget(el.dataset.folioCorner, {
            fixed: Boolean(el.dataset.folioFixed),
            suite: normalizedSuite,
        });
        el.classList.add('meryu-folio-corner');
        tasks.push(mountFolioNode(el, 'corner', id));
    }

    for (const el of document.querySelectorAll('[data-folio-rule]')) {
        const id = resolveFolioTarget(el.dataset.folioRule, {
            fixed: Boolean(el.dataset.folioFixed),
            suite: normalizedSuite,
        });
        el.classList.add('meryu-folio-rule');
        tasks.push(mountFolioNode(el, 'rule', id));
    }

    for (const el of document.querySelectorAll('[data-folio-plate]')) {
        const id = resolveFolioTarget(el.dataset.folioPlate, {
            fixed: Boolean(el.dataset.folioFixed),
            suite: normalizedSuite,
        });
        el.classList.add('meryu-folio-plate');
        tasks.push(mountFolioNode(el, 'plate', id));
    }

    for (const el of document.querySelectorAll('[data-section-folio]')) {
        const id = resolveFolioTarget(el.dataset.sectionFolio, {
            fixed: Boolean(el.dataset.folioFixed),
            suite: normalizedSuite,
            defaultSuite: 'section-crest',
        });
        el.classList.add('meryu-section-ornament');
        tasks.push(mountFolioNode(el, 'plate', id));
    }

    for (const el of document.querySelectorAll('[data-toc-folio]')) {
        const id = resolveFolioTarget(el.dataset.tocFolio, {
            fixed: Boolean(el.dataset.folioFixed),
            suite: normalizedSuite,
            defaultSuite: 'toc-meridian',
        });
        el.classList.add('meryu-toc-folio');
        tasks.push(mountFolioNode(el, 'plate', id));
    }

    for (const el of document.querySelectorAll('[data-colophon-folio]')) {
        const rawRole = (el.dataset.folioRole || 'plate').trim();
        const role = VALID_FOLIO_ROLES.has(rawRole) ? rawRole : 'plate';
        const id = resolveFolioTarget(el.dataset.colophonFolio, {
            fixed: Boolean(el.dataset.folioFixed),
            suite: normalizedSuite,
            defaultSuite: 'colophon-seal',
        });
        el.dataset.mountedFolioRole = role;
        el.classList.add('meryu-colophon-folio');
        tasks.push(mountFolioNode(el, role, id));
    }

    await Promise.all(tasks);
    syncSheetFrameCorners();
}

const papers = { ivory: '晨星象牙', glacier: '冰川彩绣', prism: '极光棱镜' };
function initPaper(url) {
    const style=url.searchParams.get('binding'); document.documentElement.dataset.binding=['voyage','academic'].includes(style)?style:'folio';
    const requested = url.searchParams.get('paper');
    document.documentElement.dataset.paper = Object.hasOwn(papers, requested) ? requested : 'ivory';
}

function syncModeControls(mode) {
    const radio = document.querySelector(`[data-meryu-pill] input[name="meryu-mode"][value="${mode}"]`);
    if (radio) radio.checked = true;
    const url = new URL(location.href);
    url.searchParams.set('mode', mode);
    url.searchParams.set('binding', document.documentElement.dataset.binding);
    url.searchParams.set('paper', document.documentElement.dataset.paper || 'ivory');
    history.replaceState(null, '', url);
    const printLink = document.querySelector('[data-action="print-pdf"]');
    if (printLink) {
        const printUrl = new URL(url.href);
        printUrl.searchParams.set('print-pdf', '');
        printLink.href = printUrl.toString();
    }
}

export async function applyMeryuMode(mode) {
    const resolved = mode === 'light' ? 'light' : 'dark';
    document.documentElement.dataset.mode = resolved;
    await mountBrandLockups(resolved);
    syncModeControls(resolved);
    return resolved;
}

export function decorateSlideStructure(revealEl) {
    if (!revealEl) return;
    const deckTitle = revealEl.dataset.deckTitle || 'Meryu';
    const leafSlides = getLeafSlides(revealEl);
    const mainSlides = leafSlides.filter((s) => !s.hasAttribute('data-backup'));
    const totalMain = mainSlides.length;

    let currentSectionTitle = '';
    let mainIndex = 0;
    let backupIndex = 0;

    for (const slide of leafSlides) {
        const variant = slide.dataset.variant || 'content';
        const isBackup = slide.hasAttribute('data-backup');
        if (isBackup) backupIndex += 1;
        else mainIndex += 1;

        const skipLeftWing = variant === 'section';
        const skipTopLeft = !skipLeftWing && Boolean(slide.querySelector('[data-folio-corner]'));
        const willHaveFooter = variant !== 'cover' && variant !== 'section' && slide.dataset.footer !== 'none';
        const hasFooter = willHaveFooter || Boolean(slide.querySelector(':scope > .meryu-footer'));

        if (!slide.querySelector(':scope > .meryu-sheet-frame')) {
            const frame = document.createElement('div');
            frame.className = 'meryu-sheet-frame';
            frame.dataset.skipTopLeft = String(skipTopLeft);
            frame.dataset.hasFooter = String(hasFooter);
            frame.append(
                createSheetFrameSvg({
                    skipTopLeft,
                    skipLeftWing,
                    hasFooter,
                })
            );
            slide.prepend(frame);
        }

        if (variant === 'cover') {
            if (!slide.querySelector(':scope > .meryu-cover-astrolabe')) {
                const holder = document.createElement('div');
                holder.className = 'meryu-cover-astrolabe';
                const arcs=Array.from({length:27},(_,i)=>`<path opacity="${.26+i*.022}" d="M670 ${80+i*7} C${310+i*9} 280 ${130+i*12} ${395-i*3} 305 450 S${388-i*8} ${812-i*6} 660 ${910-i*10}"/>`).join('');
                const ticks=Array.from({length:99},(_,i)=>`<path transform="rotate(${i*.9-44} 748 450)" d="M186 450 h${i%7?6:19}"/>`).join('');
                slide.insertAdjacentHTML('beforeend',`<svg class="binding-plate" aria-hidden="true" viewBox="0 0 640 900" fill="none" stroke="currentColor">${arcs}<g stroke="var(--meryu-gold-pin)">${ticks}<circle cx="748" cy="450" r="565"/><path d="M60 450H640M305 368V532"/><circle cx="305" cy="450" r="24"/><path fill="var(--meryu-gold-pin)" d="M305 428Q307 450 318 450Q306 452 305 472Q303 450 292 450Q304 448 305 428"/></g></svg>`);
                holder.append(createAstrolabeSvg());
                slide.prepend(holder);
            }
            continue;
        }

        if (variant === 'section') {
            const h2 = slide.querySelector('h2');
            if (h2) currentSectionTitle = h2.textContent.trim();
            if (!slide.querySelector(':scope > .meryu-section-wing')) {
                const wing = document.createElement('div');
                wing.className = 'meryu-section-wing';
                slide.prepend(wing);
            }
            if (!slide.querySelector(':scope > .meryu-section-seam')) {
                const wing = slide.querySelector(':scope > .meryu-section-wing');
                const seam = createSectionSeamSvg();
                if (wing) wing.after(seam);
                else slide.prepend(seam);
            }
            continue;
        }

        if (variant === 'toc') {
            for (const item of slide.querySelectorAll('.toc-item[data-plates]')) {
                const platesText = (item.dataset.plates || '').trim();
                const titleEl = item.querySelector('.toc-title');
                if (!platesText || !titleEl || titleEl.querySelector('.toc-plates')) continue;
                const leader = document.createElement('span');
                leader.className = 'toc-leader';
                leader.setAttribute('aria-hidden', 'true');
                const plates = document.createElement('span');
                plates.className = 'toc-plates';
                plates.textContent = platesText;
                titleEl.append(leader, plates);
            }
        }

        if (variant === 'focus') {
            const focusWrap = slide.querySelector('.focus-wrap');
            if (focusWrap && !focusWrap.querySelector('.focus-rail')) {
                const topRail = document.createElement('div');
                topRail.className = 'focus-rail is-top meryu-focus-rail-auto';
                topRail.setAttribute('aria-hidden', 'true');
                topRail.append(createFocusRailSvg('top'));

                const bottomRail = document.createElement('div');
                bottomRail.className = 'focus-rail is-bottom meryu-focus-rail-auto';
                bottomRail.setAttribute('aria-hidden', 'true');
                bottomRail.append(createFocusRailSvg('bottom'));

                focusWrap.prepend(topRail);
                focusWrap.append(bottomRail);
            }
        }

        if (variant === 'colophon' && slide.dataset.vesper !== 'none') {
            if (!slide.querySelector(':scope > .meryu-colophon-vesper')) {
                const vesper = document.createElement('div');
                vesper.className = 'meryu-colophon-vesper';
                vesper.setAttribute('aria-hidden', 'true');
                vesper.append(createColophonVesperSvg());
                slide.prepend(vesper);
            }
        }

        if (slide.dataset.footer !== 'none') {
            const chapterLabel = isBackup
                ? (slide.dataset.sectionTitle || '').trim()
                : (slide.dataset.sectionTitle || currentSectionTitle || '').trim();
            const pagePrefix = isBackup ? '附录' : '图版';
            const pageNum = isBackup ? `B${backupIndex}` : toRoman(mainIndex);
            const pageTotal = isBackup ? '' : `/ ${toRoman(totalMain)}`;

            let footer = slide.querySelector(':scope > .meryu-footer');
            if (!footer) {
                footer = document.createElement('footer');
                footer.className = 'meryu-footer';
                footer.dataset.meryuAuto = 'true';

                const left = document.createElement('span');
                left.className = 'meryu-footer-left';
                const deckSpan = document.createElement('span');
                deckSpan.className = 'meryu-footer-deck';
                left.append(deckSpan);

                const rail = document.createElement('span');
                rail.className = 'meryu-footer-rail';
                rail.setAttribute('aria-hidden', 'true');

                const right = document.createElement('span');
                right.className = 'meryu-footer-right';
                const prefixSpan = document.createElement('span');
                prefixSpan.className = 'meryu-page-prefix';
                const numSpan = document.createElement('span');
                numSpan.className = 'meryu-page-num';
                right.append(prefixSpan, numSpan);

                footer.append(left, rail, right);
                slide.append(footer);
            }

            if (footer.dataset.meryuAuto === 'true') {
                const left = footer.querySelector('.meryu-footer-left');
                const deckSpan = left?.querySelector('.meryu-footer-deck');
                if (deckSpan) deckSpan.textContent = deckTitle;

                if (left) {
                    let sep = left.querySelector('.meryu-footer-sep');
                    let chapterSpan = left.querySelector('.meryu-footer-chapter');
                    if (chapterLabel) {
                        if (!sep) {
                            sep = document.createElement('span');
                            sep.className = 'meryu-footer-sep';
                            sep.setAttribute('aria-hidden', 'true');
                            left.append(sep);
                        }
                        if (!chapterSpan) {
                            chapterSpan = document.createElement('span');
                            chapterSpan.className = 'meryu-footer-chapter';
                            left.append(chapterSpan);
                        }
                        chapterSpan.textContent = chapterLabel;
                    } else {
                        if (sep && typeof sep.remove === 'function') sep.remove();
                        if (chapterSpan && typeof chapterSpan.remove === 'function') chapterSpan.remove();
                    }
                }

                const right = footer.querySelector('.meryu-footer-right');
                if (right) {
                    if (isBackup) right.classList.add('is-appendix');
                    else right.classList.remove('is-appendix');

                    const prefixSpan = right.querySelector('.meryu-page-prefix');
                    const numSpan = right.querySelector('.meryu-page-num');
                    if (prefixSpan) prefixSpan.textContent = pagePrefix;
                    if (numSpan) numSpan.textContent = pageNum;

                    let totalSpan = right.querySelector('.meryu-page-total');
                    if (pageTotal) {
                        if (!totalSpan) {
                            totalSpan = document.createElement('span');
                            totalSpan.className = 'meryu-page-total';
                            right.append(totalSpan);
                        }
                        totalSpan.textContent = pageTotal;
                    } else if (totalSpan && typeof totalSpan.remove === 'function') {
                        totalSpan.remove();
                    }
                }
            }
        }
    }
}

/** 拦截正文与附录的 a.backup-ref 锚点点击，借助 Reveal.slide 平滑跳转并维持标准 #/id 哈希。 */
function bindBackupRefs(revealEl, revealInstance) {
    if (!revealEl || !revealInstance || revealEl.dataset.meryuBackupBound === 'true') return;
    revealEl.dataset.meryuBackupBound = 'true';

    revealEl.addEventListener('click', (event) => {
        if (event.defaultPrevented || event.button !== 0) return;
        if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;

        const link = event.target.closest('a.backup-ref');
        if (!link) return;

        const rawHref = (link.getAttribute('href') || '').trim();
        if (!rawHref.startsWith('#')) return;

        const targetId = rawHref.replace(/^#\/?/, '').split(/[?#]/)[0].trim();
        if (!targetId) return;

        const byId = document.getElementById(targetId);
        const targetSlide = byId && revealEl.contains(byId)
            ? (byId.tagName === 'SECTION' ? byId : byId.closest('section'))
            : null;
        if (!targetSlide || typeof revealInstance.getIndices !== 'function') return;

        const indices = revealInstance.getIndices(targetSlide);
        if (!indices || typeof indices.h !== 'number') return;

        event.preventDefault();
        revealInstance.slide(indices.h, indices.v || 0);

        const expectedHash = `#/${targetId}`;
        if (location.hash !== expectedHash) {
            const url = new URL(location.href);
            url.hash = expectedHash;
            history.replaceState(null, '', url);
        }
    });
}

function mountLabPill(initialMode, initialSuite) {
    const pill = document.querySelector('[data-meryu-pill]');
    if (!pill) return;

    if (pill.dataset.meryuPillBound !== 'true') {
        pill.dataset.meryuPillBound = 'true';

        for (const radio of pill.querySelectorAll('input[name="meryu-mode"]')) {
            radio.checked = radio.value === initialMode;
            radio.addEventListener('change', async () => {
                if (radio.checked) await applyMeryuMode(radio.value);
            });
        }

        const choice = document.createElement('select');
        choice.dataset.action = 'paper';
        choice.setAttribute('aria-label', '昼色配色');
        for (const [value, name] of Object.entries(papers)) choice.add(new Option(name, value));
        choice.value = document.documentElement.dataset.paper;
        choice.addEventListener('change', () => {
            document.documentElement.dataset.paper = choice.value;
            syncModeControls('light');
            choice.blur();
        });
        pill.querySelector('.meryu-seg')?.after(choice);
        const binding=document.createElement('select');
        binding.setAttribute('aria-label','装帧');
        binding.add(new Option('博物志','folio'));
        binding.add(new Option('学术版','academic'));
        binding.add(new Option('星野长卷','voyage'));
        binding.value=document.documentElement.dataset.binding;
        binding.onchange=()=>{
            document.documentElement.dataset.binding=binding.value;
            syncModeControls(document.documentElement.dataset.mode);
            binding.blur();
        };
        choice.after(binding);
        const suiteSelect = pill.querySelector('[data-action="select-suite"]');
        if (suiteSelect) {
            if (initialSuite) {
                const hasDirect = [...suiteSelect.options].some((o) => o.value === initialSuite);
                if (hasDirect) suiteSelect.value = initialSuite;
            }
            suiteSelect.addEventListener('change', async () => {
                const suite = normalizeSuiteId(suiteSelect.value);
                await applyFolioSuite(suite);
                const url = new URL(location.href);
                if (suite) url.searchParams.set('folio', suite);
                else url.searchParams.delete('folio');
                history.replaceState(null, '', url);
                syncModeControls(document.documentElement.dataset.mode || 'dark');
            });
        }
    }

    syncModeControls(initialMode);
}

function isEditableTarget(target) {
    if (!target || typeof target !== 'object') return false;
    const tag = String(target.tagName || '').toUpperCase();
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return true;
    if (target.isContentEditable) return true;
    return typeof target.closest === 'function' && Boolean(target.closest('[contenteditable="true"]'));
}

let plateSerial = 0;
// Optical plates: keep original anchor coordinates and fragment ownership.
function engraveDiagrams(root) {
    for (const svg of root.querySelectorAll('svg.meryu-diagram:not([data-engraved])')) {
        svg.dataset.engraved = 'true';
        const key = `etched-${++plateSerial}`;
        const layer = (parent, name, attrs = {}) => {
            const el = document.createElementNS(svg.namespaceURI, name);
            for (const [k,v] of Object.entries(attrs)) el.setAttribute(k, v);
            parent.append(el);
            return el;
        };
        const defs = layer(svg, 'defs');
        const wash = layer(defs, 'linearGradient', {id:key, x1:0, y1:0, x2:1, y2:0.23});
        for (const [offset, color, alpha] of [[0,'gold-pin',.19],[.15,'optic',.14],[.52,'optic',.035],[.86,'line',.1],[1,'optic',.2]]) {
            layer(wash, 'stop', {offset, 'stop-color':`var(--meryu-${color})`, 'stop-opacity':alpha});
        }
        for (const rect of svg.querySelectorAll('g.diag-node.is-ours > rect:first-of-type')) {
            const x = rect.x.baseVal.value, y = rect.y.baseVal.value;
            const w = rect.width.baseVal.value, h = rect.height.baseVal.value;
            if (w < 90 || h < 30) continue;
            const plate = layer(rect.parentNode, 'g', {class:'optic-leaf','aria-hidden':'true',transform:`translate(${x} ${y}) scale(${w/248} ${h/64})`});
            rect.before(plate);
            layer(plate,'path',{d:'M0 32 Q12 16 15 3 Q97 -2 124 0 Q208 0 233 3 Q238 20 248 32 Q237 44 233 61 Q124 67 15 61 Q9 42 0 32Z',fill:`url(#${key})`});
            for (const side of ['', 'translate(248 0) scale(-1 1)']) {
                const rim = layer(plate,'g',{transform:side,fill:'var(--meryu-line)'});
                layer(rim,'path',{d:'M-3 23 Q26 1 124 0 Q32 3 12 16Z M-3 49 Q26 63 124 64 Q20 64 -3 49'});
                layer(rim,'path',{d:'M4 12 Q22 3 54 3 M8 58 Q20 63 38 64',fill:'none',stroke:'var(--meryu-gold-pin)','stroke-width':1});
                layer(rim,'path',{d:'M4 30L15 17M8 31L17 20M12 32L19 23M16 33L21 26',fill:'none',stroke:'currentColor',opacity:.45,'stroke-width':.9});
            }
        }
    }
    // Measure only laid-out SVGs, including slides that start hidden.
    const observer = new ResizeObserver(entries => {
        for (const {target, contentRect} of entries) {
            if (!contentRect.width) continue;
            observer.unobserve(target);
            document.fonts.ready.then(() => {
                if (!target.clientWidth) { observer.observe(target); return; }
                if (target.matches('.meryu-diagram')) {
                    for (const rect of target.querySelectorAll('.optic-leaf + rect')) {
                        const label = rect.parentNode.querySelector('.diag-label:not([textLength])');
                        const width = rect.width.baseVal.value - 20;
                        if (label && label.getComputedTextLength() > width) {
                            label.setAttribute('lengthAdjust','spacingAndGlyphs');
                            label.setAttribute('textLength', width);
                        }
                    }
                } else placePlotLabels(target);
            });
        }
    });
    for (const svg of root.querySelectorAll('svg.meryu-diagram, .plate-sub > svg[viewBox]')) {
        if (svg.dataset.observed) continue;
        svg.dataset.observed = 'true';
        observer.observe(svg);
    }
}

// Inline chart annotations share the plot's coordinate system. Never move axes or data.
function placePlotLabels(svg) {
    const labels = [...svg.querySelectorAll(':scope > text[font-family][font-size]:not([transform],[dy])')];
    if (!labels.length) return;
    const curves = svg.querySelectorAll(':scope > path[stroke][fill="none"]:not([transform])');
    const points = [];
    for (const curve of curves) {
        const length = curve.getTotalLength();
        const steps = Math.min(600, Math.ceil(length/2));
        for (let i=0; i<steps; i++) points.push(curve.getPointAtLength(length*i/steps));
        points.push(curve.getPointAtLength(length));
    }
    const view = svg.viewBox.baseVal;
    const occupied = labels.map(label => label.getBBox());
    labels.forEach((label, index) => {
        const box = occupied[index];
        const nearby = points.filter(p => p.x >= box.x-4 && p.x <= box.x+box.width+4);
        const free = y => y >= view.y+3 && y+box.height <= view.y+view.height-3 &&
            !nearby.some(p => p.y > y-6 && p.y < y+box.height+6) &&
            !occupied.some(b => b !== box && b.x < box.x+box.width && box.x < b.x+b.width && b.y < y+box.height+4 && y < b.y+b.height+4);
        if (free(box.y)) return;
        for (let delta=2; delta<=box.height*2; delta+=2) {
            const shift = [-delta,delta].find(d => free(box.y+d));
            if (!shift) continue;
            label.setAttribute('dy',shift);
            box.y += shift;
            return;
        }
    });
}

export async function initMeryuCatalog() {
    engraveDiagrams(document);
    const url = new URL(location.href);
    initPaper(url);
    const initialMode = url.searchParams.get('mode') === 'light' ? 'light' : 'dark';
    const initialSuite = normalizeSuiteId(url.searchParams.get('folio') || '');

    for (const revealEl of document.querySelectorAll('.reveal')) {
        decorateSlideStructure(revealEl);
    }

    await Promise.all([
        applyMeryuMode(initialMode),
        applyFolioSuite(initialSuite),
    ]);
    mountLabPill(initialMode, initialSuite);

    if (typeof window !== 'undefined' && !catalogKeyBound) {
        catalogKeyBound = true;
        window.addEventListener('keydown', async (event) => {
            if (event.defaultPrevented) return;
            if (event.ctrlKey || event.metaKey || event.altKey) return;
            if (event.key !== 'm' && event.key !== 'M') return;
            if (isEditableTarget(event.target)) return;
            const next = document.documentElement.dataset.mode === 'light' ? 'dark' : 'light';
            await applyMeryuMode(next);
        });
    }
}

export async function initMeryuSlides(revealInstance) {
    const url = new URL(location.href);
    initPaper(url);
    const initialMode = url.searchParams.get('mode') === 'light' ? 'light' : 'dark';
    const initialSuite = normalizeSuiteId(url.searchParams.get('folio') || '');

    const revealEl =
        (revealInstance && typeof revealInstance.getRevealElement === 'function' && revealInstance.getRevealElement())
        || document.querySelector('.reveal');

    const syncDeckRuntime = async (suite) => {
        decorateSlideStructure(revealEl);
        engraveDiagrams(revealEl);
        // 引线长度各异，用归一化弧长让同组路径同步抵达，无需布局测量。
        for (const edge of revealEl.querySelectorAll('.meryu-diagram :is(.diag-edge, .diag-edge-active):is(.fragment, .fragment *)')) {
            edge.setAttribute('pathLength', '100');
        }
        await applyFolioSuite(suite);
        bindBackupRefs(revealEl, revealInstance);
    };

    await Promise.all([
        applyMeryuMode(initialMode),
        syncDeckRuntime(initialSuite),
    ]);
    mountLabPill(initialMode, initialSuite);

    if (revealInstance) {
        if (typeof revealInstance.isReady === 'function' && !revealInstance.isReady()) {
            const onReady = async () => {
                if (typeof revealInstance.off === 'function') {
                    revealInstance.off('ready', onReady);
                }
                await syncDeckRuntime(activeFolioSuite);
            };
            revealInstance.on('ready', onReady);
        }

        if (revealEl && revealEl.dataset.meryuKeysBound !== 'true') {
            revealEl.dataset.meryuKeysBound = 'true';
            revealInstance.addKeyBinding(
                { keyCode: 77, key: 'M', description: '切换昼夜 (Nocturne / Glacier)' },
                async () => {
                    const next = document.documentElement.dataset.mode === 'light' ? 'dark' : 'light';
                    await applyMeryuMode(next);
                }
            );
        }
    }
}
