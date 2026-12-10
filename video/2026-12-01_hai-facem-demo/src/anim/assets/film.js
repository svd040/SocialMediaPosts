/* Hai Facem — «Video fără tine în cadru», 9:16, 20 с, лайн-бойл (стиль A, одобрен 01.12.2026).
   Сквозной образ: телефон с глазами. Голос — запись Джозефа (src/voice1.mp3), тайминги — src/words.json.
   Всё рисованное — в drawTL «через два» (12 к/с), камера телефона — в main плавно; кипение — seed от времени main.
   Кадр 4:5 для карусели — вырез y 260…1610: всё главное держим в нём. */
const DUR = 20;
const SMOOTH = !!window.SMOOTH;                     // для sfxcheck: drawTL вкладывается в main без ступенек
const WT = [[0.0,0.24],[0.24,0.4],[0.48,0.64],[0.64,0.96],[0.96,1.04],[1.04,1.68],[1.68,1.92],[2.0,2.72],[2.72,2.88],[2.88,3.44],[3.44,4.0],[4.0,4.32],[4.48,4.72],[4.72,5.12],[5.12,5.68],[5.84,6.0],[6.0,6.48],[6.48,6.72],[6.72,6.88],[7.04,7.28],[7.28,8.0],[8.0,8.4],[8.4,8.88],[9.2,9.6],[9.6,9.68],[9.68,9.84],[9.84,10.32],[10.55,11.03],[11.11,11.35],[11.51,11.83],[11.83,12.31],[12.31,12.55],[12.55,13.19],[13.19,13.35],[13.35,14.07],[14.26,15.22],[15.38,15.78],[15.78,15.94],[15.94,16.66],[16.66,17.06],[17.3,17.62],[17.86,18.02],[18.02,18.82]];
const A = i => WT[i][0] + 0.05;                     // распознавание опережает звук ≈0,05–0,1 с
const PAPERC = [244, 239, 229];
const CR = '#FFFBF4';

/* ───────── рисунки (строки SVG, координаты локальные) ───────── */
const ink = (d, w = 5, col = C.ink, extra = '') => `<path d="${d}" fill="none" stroke="${col}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${extra}/>`;
const dash = ' pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"';
function pencil(size, rot) {
  const k = size / 105;
  return `<g transform="rotate(${rot}) scale(${R2(k)})">
    <path d="${hpoly([[2, 0], [30, -11], [30, 11]], true, 5, .6, 6)}" fill="#E9D3A8" stroke="${C.ink}" stroke-width="3.5" stroke-linejoin="round"/>
    <path d="M2,0 L11,-3.6 L11,3.6Z" fill="${C.ink}"/>
    <path d="${hrect(30, -12, 150, 24, 3, 6, .8)}" fill="${C.yellow}" stroke="${C.ink}" stroke-width="3.5"/>
    <path d="M36,-4 L174,-4" stroke="${C.yellowD}" stroke-width="2.5" opacity=".7"/>
    <path d="${hrect(180, -12, 16, 24, 2, 7, .5)}" fill="${C.pencil}" stroke="${C.ink}" stroke-width="3.5"/>
    <path d="${hrect(196, -12, 22, 24, 7, 8, .6)}" fill="${C.orange}" stroke="${C.ink}" stroke-width="3.5"/></g>`;
}
function star(cx, cy, r, seed, col = C.sage) { const p = []; for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, rr = i % 2 ? r * .45 : r; p.push([cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]); } return shp(hpoly(p, true, seed, 1.2, 8), col, { ink: 4 }); }
function heart(cx, cy, s, seed, col = C.red) { const p = []; for (let i = 0; i < 40; i++) { const t = i / 40 * 2 * Math.PI; p.push([cx + s * 16 * Math.pow(Math.sin(t), 3) / 17, cy - s * (13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)) / 17]); } return shp(hpoly(p, true, seed, 1, 8), col, { ink: 4 }); }
function cup(cx, cy, s, seed, steamId = '') {
  let o = '';
  o += shp(hell(cx, cy + .78 * s, 1.05 * s, .2 * s, seed, 1.2), C.cream, { ink: 4 });
  o += shp(hpoly([[cx - .72 * s, cy - .35 * s], [cx + .72 * s, cy - .35 * s], [cx + .55 * s, cy + .68 * s], [cx - .55 * s, cy + .68 * s]], true, seed + 1, 1.4, 10), C.orange, { hatch: HT([cx - .8 * s, cy - .4 * s, 1.6 * s, 1.1 * s], 26, seed + 2), ink: 5 });
  o += `<path d="${hell(cx + .82 * s, cy + .05 * s, .26 * s, .24 * s, seed + 3, 1)}" fill="none" stroke="${C.ink}" stroke-width="${R2(.09 * s)}"/>`;
  o += shp(hell(cx, cy - .35 * s, .72 * s, .1 * s, seed + 4, .8), '#7A4A2A', { ink: 4 });
  o += `<g${steamId ? ` id="${steamId}"` : ''}>`;
  [-.3, 0, .3].forEach((dx, i) => { o += ink(hpoly([[cx + dx * s, cy - .55 * s], [cx + dx * s + .1 * s, cy - .75 * s], [cx + dx * s - .08 * s, cy - .95 * s], [cx + dx * s + .06 * s, cy - 1.15 * s]], false, seed + 5 + i, 1.2, 8), Math.max(3, R2(.05 * s)), C.pencil); });
  return o + '</g>';
}
const ringPts = (cx, cy, r, n = 56, wav = 0, k = 8) => Array.from({ length: n }, (_, i) => { const a = -Math.PI / 2 + i / n * 2 * Math.PI, rr = r + wav * Math.sin(k * a); return [cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]; });

/* телефон: центр в (0,0), 560×910, экран 480×720 */
function phoneSVG() {
  let s = '';
  s += shp(hrect(-280, -455, 560, 910, 80, 30, 2.2), C.cream, { hatch: HT([-280, -455, 560, 910], 120, 31), ink: 7 });
  s += shp(hrect(-240, -360, 480, 720, 30, 32, 1.6), CR, { ink: 5 });
  // экран (обрезка)
  s += `<g clip-path="url(#scrC)">`;
  // S1–S2: видоискатель с пустым стулом (№107)
  s += `<g id="vf">`;
  [[-200, -275, 1, 1], [200, -275, -1, 1], [-200, 322, 1, -1], [200, 322, -1, -1]].forEach(([x, y, sx, sy], i) => { s += ink(hpoly([[x, y + sy * 56], [x, y], [x + sx * 56, y]], false, 40 + i, 1, 8), 6); });
  s += `<g id="recDot">${shp(hell(-196, -312, 13, 13, 51), C.red, { ink: 3 })}</g>`;
  s += `<text x="-174" y="-296" font-family="Caveat" font-weight="700" font-size="46" fill="${C.red}">REC</text>`;
  s += `<text id="tmr" x="198" y="-296" text-anchor="end" font-family="Caveat" font-weight="700" font-size="46" fill="${C.ink}">00:01</text>`;
  s += ink(hline(-196, 332, 196, 334, 69, 2), 5, C.sage);
  s += `<g id="chair">`;
  s += shp(hrect(-95, -60, 190, 214, 26, 61), C.orange, { hatch: HT([-95, -60, 190, 214], 60, 62), ink: 6 });
  s += shp(hrect(-128, 146, 256, 48, 12, 63), C.orange, { hatch: HT([-128, 146, 256, 48], 26, 64), ink: 6 });
  s += ink(hline(-104, 194, -118, 330, 65), 8) + ink(hline(104, 194, 118, 330, 66), 8) + ink(hline(-62, 194, -66, 290, 67), 6) + ink(hline(62, 194, 66, 290, 68), 6);
  s += `</g>`;
  s += `<text id="q" x="0" y="-130" text-anchor="middle" font-family="Caveat" font-weight="700" font-size="128" fill="${C.sage}">?</text>`;
  s += `</g>`;
  s += `<g id="chk">${check(-112, -86, 224, 70, C.sage)}</g>`;
  // S3: ролик из материалов (№303)
  s += `<g id="reel"><g id="cupG">${cup(0, -84, 124, 90, 'steam')}</g>`;
  s += `<g id="plate">${shp(hrect(-205, 116, 410, 80, 20, 153, 1.2), C.ink, { ink: 0 })}<text x="0" y="172" text-anchor="middle" font-family="Caveat" font-weight="700" font-size="56" fill="${CR}">Cafea proaspătă</text></g>`;
  s += `<g id="play">${shp(hell(0, -84, 72, 72, 160), C.orange, { ink: 5 })}${shp(hpoly([[-22, -122], [38, -84], [-22, -46]], true, 161, 1, 8), CR, { ink: 4 })}</g>`;
  s += `<path d="${hrect(-200, 236, 400, 16, 8, 162, .8)}" fill="none" stroke="${C.ink}" stroke-width="3"/>`;
  s += `<rect id="progF" x="-196" y="240" width="392" height="8" rx="4" fill="${C.orange}"/>`;
  s += `</g>`;
  // S4: пончик «с нуля» (№476 / №397)
  s += `<g id="don"><g id="donG">`;
  const dO = hpoly(ringPts(0, -30, 150), true, 171, 1.6, 12), dI = hpoly(ringPts(0, -30, 55, 28), true, 172, 1.2, 10);
  s += `<g id="donF"><path d="${dO} ${dI}" fill="#E9C49A" fill-rule="evenodd"/>`;
  s += `<g id="icing"><path d="${hpoly(ringPts(0, -30, 126, 64, 9, 9), true, 173, 1.2, 10)} ${hpoly(ringPts(0, -30, 70, 32), true, 174, 1, 10)}" fill="${C.orange}" fill-rule="evenodd" stroke="${C.ink}" stroke-width="4"/>`;
  [[-88, -60, 30, C.cream], [-30, -128, -20, C.sage], [52, -112, 40, C.yellow], [96, -40, -50, CR], [70, 40, 20, C.sage], [-10, 66, -30, C.yellow], [-84, 22, 60, CR], [20, -150, 80, C.cream]].forEach(([x, y, r, c], i) => {
    s += `<g class="spr" transform="translate(${x},${y})"><rect x="-11" y="-4" width="22" height="8" rx="4" fill="${c}" stroke="${C.ink}" stroke-width="2.5" transform="rotate(${r})"/></g>`; });
  s += `</g></g>`;
  s += ink(dO, 7, C.ink, ' id="donO"' + dash) + ink(dI, 6, C.ink, ' id="donI"' + dash);
  s += `<g id="donE">`;
  [-46, 46].forEach((dx, i) => { s += shp(hell(dx, -126, 15, 17, 175 + i, .6), '#FFFFFF', { ink: 3.5 }) + shp(hell(dx + 2, -122, 7, 7, 177 + i, .3), C.ink, { ink: 0 }); });
  s += ink(hpoly([[-22, 66], [0, 78], [22, 66]], false, 179, .6, 6), 4);
  s += `</g></g></g>`;
  // S5: счётчик (№9), машина на мойке — услуга
  s += `<g id="ui5"><g id="hIco">${heart(-186, -300, 24, 180)}</g><text id="cnt" x="-150" y="-282" font-family="Caveat" font-weight="700" font-size="60" fill="${C.ink}">0</text></g>`;
  s += `<g id="car"><g id="carG">`;
  s += ink(hline(-230, 150, 230, 152, 190, 1.6), 5, C.pencil);
  s += `<g id="spd">${ink(hline(-320, 10, -230, 10, 191), 6, C.pencil)}${ink(hline(-340, 50, -240, 50, 192), 6, C.pencil)}${ink(hline(-310, 90, -232, 90, 193), 6, C.pencil)}</g>`;
  s += shp(hpoly([[-112, -6], [-78, -92], [72, -92], [112, -6]], true, 194, 1.4, 10), CR, { ink: 6 }) + ink(hline(-4, -88, -4, -10, 195), 5);
  s += shp(hrect(-172, -12, 344, 116, 32, 196), C.orange, { hatch: HT([-172, -12, 344, 116], 50, 197), ink: 6 });
  s += shp(hell(150, 26, 14, 10, 198), C.yellow, { ink: 3 });
  [-96, 96].forEach((x, i) => { s += `<g id="wh${i + 1}">${shp(hell(x, 104, 38, 38, 200 + i), C.ink, { ink: 0 })}${shp(hell(x, 104, 15, 15, 202 + i), C.cream, { ink: 0 })}${ink(hline(x, 72, x, 136, 204 + i), 5, C.cream)}</g>`; });
  [[-120, -150, 22], [-40, -190, 30], [50, -160, 18], [120, -205, 26], [0, -250, 16]].forEach(([x, y, r], i) => { s += `<g class="bub">${shp(hell(x, y, r, r, 210 + i, .8), C.sageL, { ink: 3.5 })}${ink(hpoly([[x - r * .45, y - r * .2], [x - r * .2, y - r * .5]], false, 216 + i, .3, 4), 3, '#FFFFFF')}</g>`; });
  s += `</g></g>`;
  for (let i = 0; i < 4; i++) s += `<g class="hrt">${heart(0, 0, 26, 220 + i)}</g>`;
  // S6: лампочка
  s += `<g id="bulb"><g id="rays">`;
  for (let i = 0; i < 9; i++) { const a = -Math.PI + i / 8 * Math.PI; s += ink(hline(Math.cos(a) * 140, -80 + Math.sin(a) * 140, Math.cos(a) * 182, -80 + Math.sin(a) * 182, 230 + i, .8), 7, C.yellowD); }
  s += `</g>${shp(hell(0, -80, 106, 112, 240, 1.4), '#FFF4D6', { ink: 6 })}<g id="bulbLit">${shp(hell(0, -80, 106, 112, 240, 1.4), C.yellow, { hatch: HT([-106, -192, 212, 224], 60, 241, { color: C.yellowD }), ink: 6 })}</g>`;
  s += ink(hpoly([[-30, 24], [-22, -64], [-8, -30], [8, -64], [22, -30], [30, 24]], false, 242, 1, 8), 4);
  s += shp(hrect(-50, 22, 100, 44, 8, 243), C.pencil, { ink: 5 }) + shp(hrect(-42, 64, 84, 32, 10, 244), C.pencil, { ink: 5 }) + ink(hline(-46, 44, 46, 44, 245), 3);
  s += `</g>`;
  s += `</g>`; // /экран
  // глаза и рот
  s += `<g id="eyes">`;
  [-48, 48].forEach((dx, i) => { s += `<g id="e${i ? 'R' : 'L'}">${shp(hell(dx, -408, 26, 22, 33 + i, 1), '#FFFFFF', { ink: 4 })}<g class="pup">${shp(hell(dx, -406, 11, 11, 35 + i, .5), C.ink, { ink: 0 })}${shp(hell(dx - 3.5, -410, 3.6, 3.6, 37 + i, .2), '#FFFFFF', { ink: 0 })}</g></g>`; });
  s += `</g><g id="happy">${ink(hpoly([[-72, -400], [-48, -424], [-24, -400]], false, 39, .8, 6), 6)}${ink(hpoly([[24, -400], [48, -424], [72, -400]], false, 40, .8, 6), 6)}${shp(hell(-84, -384, 14, 7, 41, .5), C.orangeL, { ink: 0 })}${shp(hell(84, -384, 14, 7, 42, .5), C.orangeL, { ink: 0 })}</g>`;
  s += `<g id="bar">${ink(hline(-62, 410, 62, 410, 43), 9)}</g><g id="smile">${ink(hpoly([[-62, 400], [-30, 420], [0, 426], [30, 420], [62, 400]], false, 44, .8, 8), 9)}</g>`;
  return s;
}
function card(id, seed, inner) {
  return `<g id="${id}">${shp(hrect(-110, -130, 220, 260, 10, seed), '#FFFDF8', { hatch: HT([-110, -130, 220, 260], 26, seed + 1, { op: .35 }), ink: 5 })}${shp(hrect(-92, -112, 184, 172, 6, seed + 2, 1.2), C.sageL, { ink: 4 })}${inner}${ink(hline(-70, 96, 30, 98, seed + 3), 4, C.pencil)}</g>`;
}
function bubble(id, text, tailRight, seed) {
  const t = tailRight ? [[52, 44], [92, 78], [76, 40]] : [[-52, 44], [-92, 78], [-76, 40]];
  return `<g id="${id}">${shp(hpoly(t, true, seed + 1, .8, 8), '#FFFFFF', { ink: 5 })}${shp(hrect(-98, -50, 196, 96, 30, seed), '#FFFFFF', { ink: 5 })}<path d="${hpoly([[t[0][0] + (tailRight ? -6 : 6), t[0][1] - 4], [t[2][0], t[2][1] - 4]], false, seed + 2, .3, 6)}" stroke="#FFFFFF" stroke-width="9"/><text x="0" y="16" text-anchor="middle" font-family="Caveat" font-weight="700" font-size="56" fill="${C.ink}">${text}</text></g>`;
}

/* ───────── сборка сцены ───────── */
document.getElementById('paper').style.background = `url(${texture(11, PAPERC)})`;
let S = `<defs><clipPath id="scrC"><rect x="-236" y="-356" width="472" height="712" rx="28"/></clipPath></defs>`;
// фон: линия земли и карандаш (только в 9:16, ниже выреза 4:5), звёздочки
S += ink(hline(60, 1780, 1020, 1786, 70, 2.4), 5) + `<g transform="translate(40,1886)">${pencil(170, -12)}</g>`;
S += star(150, 200, 22, 71) + star(930, 236, 16, 72, C.orange) + star(990, 150, 12, 73);
// карточки — за телефоном (влетают в него)
S += `<g id="cards">` + card('c1', 80, cup(0, -24, 62, 90)) +
  card('c2', 100, `${shp(hrect(-92, -112, 184, 172, 6, 102, 1.2), '#2E5A43', { ink: 4 })}${[-70, -30, 10, 50].map((x, i) => `<rect x="${x}" y="-104" width="18" height="12" rx="3" fill="${CR}"/><rect x="${x}" y="40" width="18" height="12" rx="3" fill="${CR}"/>`).join('')}${shp(hell(0, -26, 38, 38, 103), C.orange, { ink: 4 })}${shp(hpoly([[-12, -46], [20, -26], [-12, -6]], true, 104, .6, 6), CR, { ink: 3 })}`) +
  card('c3', 110, `${shp(hrect(-58, -100, 104, 138, 6, 112, 1), '#FFFFFF', { ink: 4 })}${[-74, -50, -26, -2].map((y, i) => ink(hline(-44, y, 30 - (i % 2) * 24, y + 1, 113 + i), 4, C.pencil)).join('')}${star(44, 18, 34, 118, C.orange)}`) + `</g>`;
S += `<g id="phO"><g id="phI">${phoneSVG()}</g></g>`;
// эффекты поверх
S += bubble('b1', 'Vreau!', true, 300) + bubble('b2', 'Unde?', false, 310) + bubble('b3', 'Wow!', true, 320);
S += `<g id="burst">`; for (let i = 0; i < 12; i++) { const a = i / 12 * 2 * Math.PI + .26, rx = 330, ry = 500; S += ink(hline(Math.cos(a) * rx, Math.sin(a) * ry, Math.cos(a) * (rx + 46), Math.sin(a) * (ry + 66), 330 + i, .8), 8, i % 2 ? C.orange : C.sage); } S += `</g>`;
S += `<g id="fld"><g id="fldF">${shp(hrect(140, 1300, 800, 112, 30, 340, 1.6), CR, { ink: 0 })}</g>${ink(hrect(140, 1300, 800, 112, 30, 340, 1.6), 6, C.ink, ' id="fldO"' + dash)}`;
S += `<g id="plus">${ink(hline(176, 1356, 244, 1356, 341, .8), 13, C.orange, ' id="plH"' + dash)}${ink(hline(210, 1322, 210, 1390, 342, .8), 13, C.orange, ' id="plV"' + dash)}</g>`;
S += `<g id="caret">${ink(hline(272, 1326, 272, 1388, 343, .3), 4)}</g>`;
S += `<g id="send">${shp(hpoly([[842, 1328], [918, 1356], [842, 1384], [856, 1356]], true, 344, .8, 6), C.orange, { ink: 4 })}</g></g>`;
S += `<g id="arw">${ink(hpoly([[540, 1442], [536, 1520], [540, 1592]], false, 350, 1, 10), 12, C.orange, ' id="arS"' + dash)}${ink(hpoly([[500, 1552], [540, 1598], [580, 1552]], false, 351, 1, 8), 12, C.orange, ' id="arH"' + dash)}</g>`;
S += `<g id="hp">${pencil(250, -42)}</g>`;
document.getElementById('sv').innerHTML = S;
document.getElementById('cr').innerHTML = `<g id="phOc"><g id="phIc"><g id="logoC"><image href="assets/img/logo-color.png" x="-200" y="-92" width="400" height="144"/></g></g></g>`;

/* рукописные фразы: слова проявляются в свой момент, карандаш едет по слову */
const PH = [
  { size: 146, lines: [[[0, 'Nu'], [1, 'vrei'], [2, 'să'], [3, 'apari']], [[4, 'în'], [5, 'cadru?', 1]]] },
  { size: 160, lines: [[[6, 'Nu-i'], [7, 'nevoie!', 1]]] },
  { size: 108, lines: [[[8, 'Ne'], [9, 'trimiți'], [10, 'poze,'], [11, 'video']], [[12, 'sau'], [13, 'alte'], [14, 'materiale', 1]]] },
  { size: 150, lines: [[[15, 'și'], [16, 'facem'], [17, 'din'], [18, 'ele']], [[19, 'un'], [20, 'video.', 1]]] },
  { size: 130, lines: [[[21, 'Sau'], [22, 'desenăm'], [23, 'totul']], [[24, 'de'], [25, 'la'], [26, 'zero.', 1]]] },
  { size: 112, lines: [[[27, 'Clienții'], [28, 'tăi'], [29, 'văd']], [[30, 'produsul'], [31, 'sau'], [32, 'serviciul']], [[33, 'în'], [34, 'mișcare.', 1]]] },
  { size: 160, lines: [[[35, 'Interesant?']]] },
  { size: 160, lines: [[[36, 'Hai'], [37, 's-o'], [38, 'facem!', 1]]] },
  { size: 156, lines: [[[39, 'Scrie'], [40, '«+»', 1]], [[41, 'în'], [42, 'comentarii!']]] },
];
const PEN = `<svg class="pen" viewBox="-10 -140 150 150" width="150" height="150">${pencil(62, -55)}</svg>`;
document.getElementById('hdr').innerHTML = PH.map((p, k) => `<div class="ph" id="ph${k}" style="font-size:${p.size}px">${p.lines.map(l => `<div class="ln">${l.map(([i, t, o]) => `<span class="w" id="w${i}"><span class="wt${o ? ' o' : ''}">${t}</span>${PEN}</span>`).join(' ')}</div>`).join('')}</div>`).join('');

/* ───────── таймлайны ───────── */
window.__timelines = window.__timelines || {};
const tl = gsap.timeline({ paused: true });
const dt = gsap.timeline({ paused: true });          // рисованное «через два»
const SO = (sel, o) => gsap.set(sel, { svgOrigin: o });
SO('#phO, #phOc', '0 0'); SO('#phI, #phIc', '0 455'); SO('#eL', '-48 -408'); SO('#eR', '48 -408');
gsap.set('#phO, #phOc', { x: 540, y: 1130, scale: .95 });
gsap.set(['#chk', '#reel', '#don', '#ui5', '#car', '#bulb', '.hrt', '#happy', '#smile', '#b1', '#b2', '#b3', '#burst', '#fld', '#arw', '#logoC', '#caret', '#send', '#donF', '#donE', '#bulbLit', '#rays', '#spd', '#play'], { autoAlpha: 0 });
gsap.set('#hp', { x: 1300, y: 760 });

// кипение: seed по кругу каждые 1/12 с от времени main
for (let k = 0; k <= DUR * 12; k++) tl.set('#turb', { attr: { seed: [3, 11, 23][k % 3] } }, k / 12);
const cam = (t, x, y, s, d = .45) => tl.to('#phO, #phOc', { x, y, scale: s, duration: d, ease: 'power3.inOut' }, t);
const look = (t, lx, ly, d = .12) => dt.to('.pup', { x: lx * 9, y: ly * 6, duration: d, ease: 'power2.out' }, t);
const blink = t => dt.to('#eL, #eR', { scaleY: .1, duration: .07, ease: 'power1.in', yoyo: true, repeat: 1 }, t);
const happy = (t, on) => { dt.set('#eyes, #bar', { autoAlpha: on ? 0 : 1 }, t); dt.set('#happy, #smile', { autoAlpha: on ? 1 : 0 }, t); };
const pop = (sel, t, origin, d = .3, ease = 'back.out(1.8)') => { if (origin) SO(sel, origin); dt.set(sel, { autoAlpha: 1 }, t); dt.fromTo(sel, { scale: 0 }, { scale: 1, duration: d, ease }, t); };
const drawP = (sel, t, d, ease = 'none') => dt.fromTo(sel, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease }, t);

// фразы
PH.forEach((p, k) => {
  const ids = p.lines.flat().map(w => w[0]);
  ids.forEach((i, j) => {
    const w = `#w${i}`, len = p.lines.flat()[j][1].length, d = Math.min(.3, Math.max(.12, .04 * len));
    const nxt = ids[j + 1], hide = nxt !== undefined && A(nxt) - (A(i) + d) < .7 ? A(nxt) : A(i) + d + .2;
    dt.fromTo(`${w} .wt`, { clipPath: 'inset(-30% 100% -45% -8%)' }, { clipPath: 'inset(-30% -8% -45% -8%)', duration: d, ease: 'none' }, A(i));
    dt.set(`${w} .pen`, { opacity: 1 }, A(i));
    dt.fromTo(`${w} .pen`, { left: '0%' }, { left: '100%', duration: d, ease: 'none' }, A(i));
    dt.set(`${w} .pen`, { opacity: 0 }, hide);
  });
  if (k < PH.length - 1) {
    const ex = A(PH[k + 1].lines[0][0][0]) - .16;
    dt.to(`#ph${k}`, { x: 220, y: -520, rotation: 6, duration: .3, ease: 'power2.in' }, ex);
    dt.set(`#ph${k}`, { autoAlpha: 0 }, ex + .31);
  }
});

/* S1 0–1.7 «Nu vrei să apari în cadru?» — телефон ищет человека, а в кадре пустой стул (№107) */
dt.set('.pup', { x: -9, y: 0 }, 0); look(.45, 1, 0, .14); look(.95, 0, .9, .14); blink(1.3);
dt.fromTo('#phI, #phIc', { rotation: -2.5 }, { rotation: 2.5, duration: .9, ease: 'sine.inOut' }, 0);
dt.to('#phI, #phIc', { rotation: 0, duration: .3, ease: 'sine.inOut' }, .9);
for (let k = 0; k < 6; k++) dt.set('#recDot', { autoAlpha: k % 2 ? 1 : 0 }, .5 + k * .5);
dt.set('#tmr', { textContent: '00:02' }, 1); dt.set('#tmr', { textContent: '00:03' }, 2);
SO('#q', '0 -170'); dt.fromTo('#q', { scale: 0 }, { scale: 1, duration: .3, ease: 'back.out(2)' }, .55);
dt.to('#q', { y: -10, duration: .25, ease: 'sine.inOut', yoyo: true, repeat: 3 }, .9);
/* S2 1.7–2.7 «Nu-i nevoie!» — стул вылетает из кадра, телефон рад, галочка (№548) */
blink(1.74);
dt.to('#q', { scale: 0, duration: .16, ease: 'back.in(2)', overwrite: false }, 1.98);
SO('#chair', '0 150'); dt.to('#chair', { x: 520, y: -40, rotation: 32, duration: .28, ease: 'power2.in' }, A(7));
happy(2.2, true); dt.set('#chk', { autoAlpha: 1 }, 2.22); drawP('#chk path', 2.22, .2, 'power1.out');
/* S3 2.7–8.0 «Ne trimiți poze, video sau alte materiale și facem din ele un video» — материалы влетают и падают в телефон (№251, №334), ролик готов (№303) */
dt.to('#vf, #chk', { y: -820, duration: .3, ease: 'power2.in' }, 2.72); dt.set('#vf, #chk', { autoAlpha: 0 }, 3.03);
happy(2.76, false); cam(2.72, 540, 1300, .64, .55); look(2.9, -1, -1);
const cin = (id, t, fx, fy, fr, x, y, r) => { dt.set(id, { autoAlpha: 1 }, t); dt.fromTo(id, { x: fx, y: fy, rotation: fr, scale: .8 }, { x, y, rotation: r, scale: 1, duration: .42, ease: 'expo.out' }, t); };
gsap.set('#c1, #c2, #c3', { autoAlpha: 0 });
cin('#c1', A(10), -260, 700, -35, 200, 830, -8); look(A(10) + .05, -1, -.6);
cin('#c2', A(11), 1340, 620, 30, 520, 808, 4); look(A(11) + .05, 0, -1);
cin('#c3', A(14), 1340, 1010, 40, 845, 836, 9); look(A(14) + .05, 1, -.7);
look(5.9, 0, -1);
['#c1', '#c2', '#c3'].forEach((id, k) => {
  const t = A(16) + k * .16;
  dt.to(id, { x: 540, y: 1130, rotation: 0, scale: .45, duration: .3, ease: 'power2.in' }, t);
  dt.set(id, { autoAlpha: 0 }, t + .31);
  dt.to('#phI, #phIc', { scaleY: .94, scaleX: 1.05, duration: .07, ease: 'power1.out', yoyo: true, repeat: 1 }, t + .3);
});
cam(A(18), 540, 1100, .8, .5);
dt.set('#reel', { autoAlpha: 1 }, 6.76); SO('#cupG', '0 -10'); dt.fromTo('#cupG', { scale: 0 }, { scale: 1, duration: .35, ease: 'back.out(1.7)' }, 6.78);
dt.fromTo('#steam', { y: 0 }, { y: -8, duration: .2, ease: 'sine.inOut', yoyo: true, repeat: 5 }, 6.9);
dt.fromTo('#plate', { x: -480 }, { x: 0, duration: .35, ease: 'expo.out' }, A(19));
pop('#play', A(20), '0 -84', .25); dt.to('#play', { scale: 0, duration: .18, ease: 'back.in(2)' }, 7.72);
SO('#progF', '-196 244'); dt.fromTo('#progF', { scaleX: 0 }, { scaleX: 1, duration: .55, ease: 'none' }, 7.45);
look(6.8, 0, .6); happy(A(20), true);
/* S4 8.0–10.3 «Sau desenăm totul de la zero» — карандаш рисует ноль, ноль становится пончиком (№476, №397) */
dt.to('#reel', { x: -560, duration: .28, ease: 'power2.in' }, 8.02); dt.set('#reel', { autoAlpha: 0 }, 8.31);
happy(8.05, false); cam(8.0, 540, 1180, .85);
dt.set('#don', { autoAlpha: 1 }, 8.3);
const G = (x, y) => [540 + .85 * x, 1180 + .85 * y];
const pathG = (r, n, seed, amp) => hpoly(ringPts(0, -30, r, n).map(([x, y]) => G(x, y)), true, seed, amp, 10);
dt.fromTo('#hp', { x: 1300, y: 760 }, { x: G(0, -180)[0], y: G(0, -180)[1], duration: .4, ease: 'expo.out' }, 8.05);
look(8.1, 1, -.3); look(8.5, 0, 1);
drawP('#donO', 8.47, .7); dt.to('#hp', { motionPath: { path: pathG(150, 56, 171, 1.4) }, duration: .7, ease: 'none' }, 8.47);
dt.to('#hp', { x: G(0, -85)[0], y: G(0, -85)[1], duration: .1, ease: 'power2.inOut' }, 9.17);
drawP('#donI', 9.27, .4); dt.to('#hp', { motionPath: { path: pathG(55, 28, 172, 1) }, duration: .4, ease: 'none' }, 9.27);
dt.to('#hp', { y: '-=26', duration: .16, ease: 'power2.out' }, 9.69);
dt.to('#hp', { x: 1320, y: 620, duration: .32, ease: 'power2.in' }, 9.92);
dt.set('#donF', { autoAlpha: 1 }, A(26)); SO('#icing', '0 -30'); dt.fromTo('#icing', { scale: .55 }, { scale: 1, duration: .3, ease: 'back.out(2)' }, A(26));
dt.fromTo('.spr', { scale: 0 }, { scale: 1, duration: .16, ease: 'back.out(3)', stagger: .03 }, A(26) + .06);
pop('#donE', 10.08, '0 -100', .22);
SO('#donG', '0 120'); dt.to('#donG', { y: -38, duration: .14, ease: 'power2.out', yoyo: true, repeat: 1 }, 10.16);
happy(10.0, true); happy(10.55, false);
/* S5 10.5–14.1 «Clienții tăi văd produsul sau serviciul în mișcare» — счётчик, комментарии (№9, №378), продукт и услуга в движении */
cam(10.45, 540, 1200, .75, .4); look(10.6, 0, 0);
dt.set('#ui5', { autoAlpha: 1 }, A(27)); SO('#hIco', '-186 -300'); dt.fromTo('#hIco', { scale: 0 }, { scale: 1, duration: .25, ease: 'back.out(2)' }, A(27));
dt.fromTo('#cnt', { textContent: 0 }, { textContent: 12400, duration: 1.7, ease: 'power1.inOut', modifiers: { textContent: v => { v = Math.round(+v); return v < 1000 ? String(v) : (Math.floor(v / 100) / 10).toFixed(1).replace('.', ',') + 'K'; } } }, A(27));
gsap.set('#b1', { x: 222, y: 952 }); gsap.set('#b2', { x: 846, y: 772 }); gsap.set('#b3', { x: 228, y: 1172 });
pop('#b1', A(29), '92 78'); look(A(29), -1, 0); pop('#b2', A(30) + .02, '-92 78'); look(A(30), 1, .2); pop('#b3', 12.27, '92 78'); look(12.3, -1, .4);
dt.to('#donG', { rotation: 360, duration: .55, ease: 'power2.inOut' }, A(30));
dt.to('#don', { x: -560, duration: .2, ease: 'power2.in' }, A(32) - .06); dt.set('#don', { autoAlpha: 0 }, A(32) + .15);
dt.set('#car', { autoAlpha: 1 }, A(32) + .12); dt.fromTo('#carG', { x: 560 }, { x: 0, duration: .35, ease: 'expo.out' }, A(32) + .12);
SO('#wh1', '-96 104'); SO('#wh2', '96 104');
dt.fromTo('#wh1, #wh2', { rotation: 0 }, { rotation: -540, duration: A(34) - A(32), ease: 'none' }, A(32));
dt.to('#wh1, #wh2', { rotation: -2160, duration: 1, ease: 'none' }, A(34));
document.querySelectorAll('.bub').forEach((b, i) => { SO(b, '0 -180'); dt.fromTo(b, { y: 0, scale: .9 }, { y: -46, scale: 1.12, duration: .48, ease: 'sine.inOut', yoyo: true, repeat: 3 }, A(32) + .1 + i * .08); });
dt.set('#spd', { autoAlpha: 1 }, A(34)); dt.fromTo('#spd', { x: 40 }, { x: 0, duration: .2, ease: 'power2.out' }, A(34));
dt.to('#carG', { x: 46, duration: .12, ease: 'power2.out' }, A(34)); dt.to('#carG', { x: 0, duration: .25, ease: 'power2.inOut' }, A(34) + .12);
document.querySelectorAll('.hrt').forEach((h, i) => {
  const t = 12.35 + i * .36; dt.set(h, { autoAlpha: 1 }, t);
  dt.fromTo(h, { x: 166, y: 270, scale: .45 }, { x: 150 + (i % 2) * 40, y: -230, scale: 1, duration: .78, ease: 'power1.out' }, t);
  dt.to(h, { scale: 0, duration: .12, ease: 'back.in(2)' }, t + .78);
});
/* S6 14.1–15.3 «Interesant?» — телефон наклоняется к зрителю, загорается идея */
dt.to('#b1, #b3', { x: '-=440', duration: .3, ease: 'power2.in' }, 14.1); dt.to('#b2', { x: '+=440', duration: .3, ease: 'power2.in' }, 14.1);
dt.to('#car', { x: -620, duration: .28, ease: 'power2.in' }, 14.12); dt.to('#ui5', { y: -160, duration: .25, ease: 'power2.in' }, 14.12);
cam(14.12, 540, 1150, .95);
dt.to('#phI, #phIc', { rotation: -7, duration: .25, ease: 'power2.out' }, A(35)); look(A(35), 0, 0);
dt.to('#eL, #eR', { scale: 1.25, duration: .2, ease: 'back.out(2)' }, A(35));
pop('#bulb', 14.36, '0 -60');
dt.set('#bulbLit', { autoAlpha: 1 }, 14.86); pop('#rays', 14.86, '0 -80', .25);
blink(15.05);
/* S7 15.3–16.6 «Hai s-o facem!» — логотип на экране, телефон подпрыгивает (№1, №118) */
dt.to('#phI, #phIc', { rotation: 0, duration: .2, ease: 'power2.inOut' }, 15.3); dt.to('#eL, #eR', { scale: 1, duration: .15 }, 15.3);
dt.to('#bulb', { y: 640, duration: .26, ease: 'power2.in' }, 15.25); dt.set('#bulb', { autoAlpha: 0 }, 15.52);
pop('#logoC', 15.52, '0 -20', .4, 'back.out(1.6)');
happy(A(38), true);
dt.to('#phI, #phIc', { y: -70, duration: .16, ease: 'power2.out' }, A(38));
dt.to('#phI, #phIc', { y: 0, duration: .14, ease: 'power2.in' }, A(38) + .16);
dt.to('#phI, #phIc', { scaleY: .9, scaleX: 1.07, duration: .08, ease: 'power1.out', yoyo: true, repeat: 1 }, A(38) + .3);
gsap.set('#burst', { x: 540, y: 1150 }); SO('#burst', '0 0');
dt.set('#burst', { autoAlpha: 1 }, A(38) + .3); dt.fromTo('#burst', { scale: .8 }, { scale: 1.12, duration: .22, ease: 'power3.out' }, A(38) + .3);
dt.to('#burst', { scale: 1.5, autoAlpha: 0, duration: .2, ease: 'power2.in' }, A(38) + .55);
/* S8 16.6–20 «Scrie «+» în comentarii!» — поле комментария, плюс, стрелка вниз (№12) */
cam(16.6, 540, 980, .62); happy(16.75, false); look(16.8, 0, 0);
dt.set('#fld', { autoAlpha: 1 }, 16.75); dt.set('#fldF', { autoAlpha: 0 }, 16.75); drawP('#fldO', 16.75, .3, 'power1.inOut'); dt.set('#fldF', { autoAlpha: 1 }, 16.98);
look(17.2, 0, 1);
drawP('#plH', A(40), .1); drawP('#plV', A(40) + .1, .1);
SO('#plus', '210 1356'); dt.fromTo('#plus', { scale: 1 }, { scale: 1.25, duration: .08, ease: 'power2.out', yoyo: true, repeat: 1 }, A(40) + .2);
for (let k = 0; k < 7; k++) dt.set('#caret', { autoAlpha: k % 2 ? 0 : 1 }, 17.6 + k * .35);
pop('#send', 17.67, '880 1356', .25);
dt.set('#arw', { autoAlpha: 1 }, A(42)); drawP('#arS', A(42), .3); drawP('#arH', A(42) + .3, .12);
look(18.1, 0, 1);
dt.to('#arw', { y: 16, duration: .32, ease: 'sine.inOut', yoyo: true, repeat: 3 }, 18.65);
dt.fromTo('#plus', { scale: 1 }, { scale: 1.15, duration: .15, ease: 'power2.out', yoyo: true, repeat: 1, immediateRender: false }, 19.0);
look(18.9, 0, 0); blink(19.3);
dt.to({}, { duration: .01 }, DUR - .01);

// drawTL «через два» внутри main
if (SMOOTH) tl.add(dt.paused(false), 0);
else tl.fromTo(dt, { time: 0 }, { time: DUR, duration: DUR, ease: p => Math.floor(p * DUR * 12) / (DUR * 12) }, 0);
tl.to({}, { duration: .01 }, DUR - .01);
window.__timelines['main'] = tl;
tl.seek(0);
