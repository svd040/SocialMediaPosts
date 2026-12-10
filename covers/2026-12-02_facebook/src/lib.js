const W = 1080, H = 1920;
const C = { ink:'#0F2D1F', hatch:'#C25A24', orange:'#FF8234', orangeL:'#FFB48A', sage:'#A3BF6F', sageL:'#CFE0AE',
  cream:'#FAE6D8', creamD:'#EBCDB6', paper:'#F4EFE5', red:'#E5483B', yellow:'#F2C24F', yellowD:'#B8962E', pencil:'#9a948a' };
const R2 = n => Math.round(n * 100) / 100;
function mulberry(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function resample(pts, closed, step) {
  const out = [], n = pts.length, segs = closed ? n : n - 1;
  for (let i = 0; i < segs; i++) {
    const a = pts[i], b = pts[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]), k = Math.max(1, Math.round(L / step));
    for (let j = 0; j < k; j++) out.push([a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k]);
  }
  if (!closed) out.push(pts[n - 1]);
  return out;
}
function wobble(pts, closed, amp, seed) {
  const r = mulberry(seed), n = pts.length; if (n < 3 || !amp) return pts;
  let nz = pts.map(() => r() * 2 - 1);
  const at = (arr, i) => closed ? arr[(i + n) % n] : arr[Math.max(0, Math.min(n - 1, i))];
  for (let k = 0; k < 3; k++) nz = nz.map((v, i) => (at(nz, i - 1) + 2 * v + at(nz, i + 1)) / 4);
  const mx = Math.max(...nz.map(Math.abs)) || 1;
  return pts.map((p, i) => {
    const a = at(pts, i - 1), b = at(pts, i + 1); let nx = -(b[1] - a[1]), ny = b[0] - a[0]; const l = Math.hypot(nx, ny) || 1;
    const k = nz[i] / mx * amp; return [p[0] + nx / l * k, p[1] + ny / l * k];
  });
}
function curve(pts, closed) {
  const n = pts.length, get = i => closed ? pts[(i + n) % n] : pts[Math.max(0, Math.min(n - 1, i))];
  let d = `M${R2(pts[0][0])},${R2(pts[0][1])}`; const last = closed ? n : n - 1;
  for (let i = 0; i < last; i++) {
    const p0 = get(i - 1), p1 = get(i), p2 = get(i + 1), p3 = get(i + 2);
    d += `C${R2(p1[0] + (p2[0] - p0[0]) / 6)},${R2(p1[1] + (p2[1] - p0[1]) / 6)} ${R2(p2[0] - (p3[0] - p1[0]) / 6)},${R2(p2[1] - (p3[1] - p1[1]) / 6)} ${R2(p2[0])},${R2(p2[1])}`;
  }
  return d + (closed ? 'Z' : '');
}
function rrPts(x, y, w, h, r, step = 12) {
  r = Math.min(r, w / 2, h / 2); const pts = [];
  const seg = (x1, y1, x2, y2) => { const L = Math.hypot(x2 - x1, y2 - y1), k = Math.max(1, Math.round(L / step)); for (let i = 0; i < k; i++) pts.push([x1 + (x2 - x1) * i / k, y1 + (y2 - y1) * i / k]); };
  const arc = (cx, cy, a0, a1) => { const k = Math.max(2, Math.round(Math.abs(a1 - a0) * r / step)); for (let i = 0; i < k; i++) { const a = a0 + (a1 - a0) * i / k; pts.push([cx + Math.cos(a) * r, cy + Math.sin(a) * r]); } };
  seg(x + r, y, x + w - r, y); arc(x + w - r, y + r, -Math.PI / 2, 0);
  seg(x + w, y + r, x + w, y + h - r); arc(x + w - r, y + h - r, 0, Math.PI / 2);
  seg(x + w - r, y + h, x + r, y + h); arc(x + r, y + h - r, Math.PI / 2, Math.PI);
  seg(x, y + h - r, x, y + r); arc(x + r, y + r, Math.PI, 1.5 * Math.PI);
  return pts;
}
const hrect = (x, y, w, h, r, seed, amp = 2) => curve(wobble(rrPts(x, y, w, h, r), true, amp, seed), true);
const hpoly = (pts, closed, seed, amp = 1.8, step = 12) => curve(wobble(resample(pts, closed, step), closed, amp, seed), closed);
const hline = (x1, y1, x2, y2, seed, amp = 1.4) => hpoly([[x1, y1], [x2, y2]], false, seed, amp, 16);
function ellPts(cx, cy, rx, ry, step = 10) { const n = Math.max(12, Math.round(Math.PI * (rx + ry) / step)); return Array.from({ length: n }, (_, i) => { const a = i / n * 2 * Math.PI; return [cx + Math.cos(a) * rx, cy + Math.sin(a) * ry]; }); }
const hell = (cx, cy, rx, ry, seed, amp = 1.5) => curve(wobble(ellPts(cx, cy, rx, ry), true, amp, seed), true);

function hatch(bx, by, bw, bh, o) {
  const r = mulberry(o.seed || 7), a0 = (o.ang ?? -55) * Math.PI / 180, len = o.len || [16, 44], n = o.n || 80;
  let d = '', got = 0;
  for (let i = 0; i < n * 6 && got < n; i++) {
    const u = r(), v = r(); if (!o.test(u, v, r)) continue;
    const cx = bx + u * bw, cy = by + v * bh, L = len[0] + r() * (len[1] - len[0]), a = a0 + (r() - 0.5) * (o.jit ?? 8) * Math.PI / 180;
    const dx = Math.cos(a) * L / 2, dy = Math.sin(a) * L / 2;
    d += `M${R2(cx - dx)},${R2(cy - dy)}L${R2(cx + dx)},${R2(cy + dy)}`; got++;
  }
  return d;
}
const DARK = (u, v, r) => (u + v - 1.0) > r() * 0.55;
const DARKER = (u, v, r) => (u * 0.8 + v - 1.15) > r() * 0.35;
const LIGHT = (u, v, r) => (0.72 - u - v) > r() * 0.45;
let UID = 0;
function shp(d, fill, o = {}) {
  const id = 'k' + (UID++); let s = '';
  const dash = o.dash ? ` pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"` : '';
  s += `<g class="fillg"${o.fillOp !== undefined ? ` opacity="${o.fillOp}"` : ''}>`;
  if (fill !== 'none') s += `<path d="${d}" fill="${fill}"/>`;
  const hs = [];
  if (o.hatch) hs.push(o.hatch);
  if (o.light) hs.push(o.light);
  if (hs.length) {
    s += `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})">`;
    for (const h of hs) {
      const [x, y, w, hh] = h.box;
      s += `<path d="${hatch(x, y, w, hh, h)}" stroke="${h.color}" stroke-width="${h.w || 2}" stroke-linecap="round" fill="none" opacity="${h.op ?? 0.8}"/>`;
      if (h.cross) s += `<path d="${hatch(x, y, w, hh, { ...h, ang: (h.ang ?? -55) + 100, n: Math.round((h.n || 80) * 0.45), test: DARKER, seed: (h.seed || 7) + 99 })}" stroke="${h.color}" stroke-width="${(h.w || 2) * 0.85}" stroke-linecap="round" fill="none" opacity="${(h.op ?? .8) * 0.85}"/>`;
    }
    s += '</g>';
  }
  s += '</g>';
  if (o.ink !== 0) s += `<path class="inkp" d="${d}" fill="none" stroke="${o.inkColor || C.ink}" stroke-width="${o.ink || 5}" stroke-linejoin="round" stroke-linecap="round"${dash}/>`;
  return s;
}
const HT = (box, n, seed, extra = {}) => ({ box, n, seed, color: C.hatch, w: 2, op: .78, ang: -55, len: [14, 40], test: DARK, cross: true, ...extra });
const Lt = (box, n, seed, color, extra = {}) => ({ box, n, seed, color, w: 2.6, op: .85, ang: -12, len: [9, 24], test: LIGHT, ...extra });
function check(x, y, s, seed, col = C.yellow) { // рукописная галочка (ink + цвет)
  const d = hpoly([[x, y + s * 0.5], [x + s * 0.35, y + s * 0.85], [x + s, y]], false, seed, 1.2, 8);
  return `<path class="ck-ink" d="${d}" fill="none" stroke="${C.ink}" stroke-width="${s * 0.26}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>` +
    `<path class="ck-col" d="${d}" fill="none" stroke="${col}" stroke-width="${s * 0.14}" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>`;
}

/* бумага и индиго с зерном и волокнами (детерминированно) */
function texture(seed, base, fib = 520, dark = false) {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d');
  const img = g.createImageData(W, H), d = img.data, r = mulberry(seed);
  const gx = 22, gy = 13, grid = []; for (let i = 0; i < (gx + 2) * (gy + 2); i++) grid.push(r() * 2 - 1);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const fx = x / W * gx, fy = y / H * gy, ix = fx | 0, iy = fy | 0, tx = fx - ix, ty = fy - iy, sx = tx * tx * (3 - 2 * tx), sy = ty * ty * (3 - 2 * ty);
    const q = gx + 1, a = grid[iy * q + ix], b = grid[iy * q + ix + 1], c = grid[(iy + 1) * q + ix], e = grid[(iy + 1) * q + ix + 1];
    const m = (a + (b - a) * sx) + ((c + (e - c) * sx) - (a + (b - a) * sx)) * sy;
    const n = (r() - 0.5) * (dark ? 7 : 9) + m * (dark ? 2.5 : 3.6), i = (y * W + x) * 4;
    d[i] = base[0] + n; d[i + 1] = base[1] + n; d[i + 2] = base[2] + n * 0.92; d[i + 3] = 255;
  }
  g.putImageData(img, 0, 0);
  for (let k = 0; k < fib; k++) {
    const x = r() * W, y = r() * H, L = 6 + r() * 26, a = r() * Math.PI;
    g.strokeStyle = dark ? (r() < .5 ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.12)') : (r() < 0.5 ? 'rgba(120,110,95,0.10)' : 'rgba(255,255,250,0.33)');
    g.lineWidth = 0.6 + r() * 0.8; g.beginPath(); g.moveTo(x, y);
    g.quadraticCurveTo(x + Math.cos(a) * L * .5 + (r() - .5) * 6, y + Math.sin(a) * L * .5 + (r() - .5) * 6, x + Math.cos(a) * L, y + Math.sin(a) * L); g.stroke();
  }
  for (let k = 0; k < 240; k++) { g.fillStyle = dark ? 'rgba(255,255,255,0.06)' : 'rgba(90,80,70,' + (0.07 + r() * 0.12) + ')'; g.fillRect(r() * W, r() * H, 1 + r() * 1.5, 1 + r() * 1.5); }
  return cv.toDataURL('image/jpeg', 0.92);
}




/* ───────────── DOM-каркас ───────────── */