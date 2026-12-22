// Draws every plate and icon as SVG and renders transparent PNGs with headless Edge.
// Run: node source/draw.mjs [name ...]   (from the UI Kit folder)
import { execFileSync } from 'node:child_process'
import { mkdtempSync, writeFileSync, readFileSync, existsSync } from 'node:fs'
import { deflateSync, inflateSync, crc32 } from 'node:zlib'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'
const EDGE = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Google/Chrome/Application/chrome.exe'].find(existsSync)
const C = { ink: '#12172E', navy: '#22305F', navyHi: '#2C3D74', navyLip: '#141C3D', cream: '#FFF4DE', pink: '#FF4F93', pinkHi: '#FF6FA8', pinkLip: '#C92A69', yellow: '#FFC928', yellowHi: '#FFD95A', yellowLip: '#D98A12', sky: '#4FC3FF', skyLip: '#1F86C9', white: '#FFFFFF', shade: '#C9D3E6' }

// polygon with rounded corners
function poly(pts, r) {
  let d = ''
  pts.forEach((p, i) => {
    const a = pts[(i + pts.length - 1) % pts.length], b = pts[(i + 1) % pts.length]
    const step = (q) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]), k = Math.min(r, l / 2) / l; return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k] }
    const s = step(a), e = step(b)
    d += `${i ? 'L' : 'M'}${s.map(n => n.toFixed(2))} Q${p} ${e.map(n => n.toFixed(2))} `
  })
  return d + 'Z'
}
// street-sign rectangle: corners cut at 45 degrees, then softened
const sign = (x, y, w, h, c, r) => poly([[x + c, y], [x + w - c, y], [x + w, y + c], [x + w, y + h - c], [x + w - c, y + h], [x + c, y + h], [x, y + h - c], [x, y + c]], r)
// road sign with pointed ends
const pointed = (x, y, w, h, c, r) => poly([[x + c, y], [x + w - c, y], [x + w, y + h / 2], [x + w - c, y + h], [x + c, y + h], [x, y + h / 2]], r)
let clips = 0
function plate(shape, W, H, o) {
  const { face, hi, lip, rim, ol = 9, lh = 14, cut = 30, r = 20, gap = 9, rw = 5, drop = 0 } = o
  const fh = H - 2 * ol - lh - drop, id = 'c' + clips++
  const fx = ol, fy = ol + drop, fw = W - 2 * ol
  return `<path d="${shape(0, drop, W, H - drop, cut, r)}" fill="${C.ink}"/>
<path d="${shape(fx, fy, fw, H - 2 * ol - drop, cut - ol * .4, r - 4)}" fill="${lip}"/>
<clipPath id="${id}"><path d="${shape(fx, fy, fw, fh, cut - ol * .4, r - 4)}"/></clipPath>
<g clip-path="url(#${id})"><rect width="${W}" height="${H}" fill="${face}"/><rect width="${W}" height="${fy + fh / 2}" fill="${hi}"/></g>
${rim ? `<path d="${shape(fx + gap, fy + gap, fw - 2 * gap, fh - 2 * gap, cut - ol * .4 - gap * .42, r - 8)}" fill="none" stroke="${rim}" stroke-width="${rw}"/>` : `<path d="M${fx + cut * .55} ${fy + cut * .8} L${fx + cut * .95} ${fy + cut * .42} H${fx + cut + 26}" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>`}`
}
const NAVY = { face: C.navy, hi: C.navyHi, lip: C.navyLip, rim: C.cream }
const YEL = { face: C.yellow, hi: C.yellowHi, lip: C.yellowLip, rim: null }
const star = (cx, cy, n, R, q, r, turn = 0) => poly(Array.from({ length: n * 2 }, (_, i) => { const a = turn + i * Math.PI / n, k = i % 2 ? q : R; return [cx + Math.sin(a) * k, cy - Math.cos(a) * k] }), r)

function ticket(W, H, face, hi, lip) {
  const o = 9, n = 20, id = 'c' + clips++
  const t = (x, y, w, h, k) => `M${x + 18} ${y} H${x + w - 18} Q${x + w} ${y} ${x + w} ${y + 18} V${y + h / 2 - k} A${k} ${k} 0 0 0 ${x + w} ${y + h / 2 + k} V${y + h - 18} Q${x + w} ${y + h} ${x + w - 18} ${y + h} H${x + 18} Q${x} ${y + h} ${x} ${y + h - 18} V${y + h / 2 + k} A${k} ${k} 0 0 0 ${x} ${y + h / 2 - k} V${y + 18} Q${x} ${y} ${x + 18} ${y} Z`
  return `<path d="${t(0, 0, W, H, n - 6)}" fill="${C.ink}"/><path d="${t(o, o, W - 2 * o, H - 2 * o, n)}" fill="${lip}"/>
<clipPath id="${id}"><path d="${t(o, o, W - 2 * o, H - 2 * o - 12, n)}"/></clipPath><g clip-path="url(#${id})"><rect width="${W}" height="${H}" fill="${face}"/><rect width="${W}" height="${H / 2 - 2}" fill="${hi}"/></g>
<path d="M44 ${o + 14} V${H - o - 22}" stroke="${C.cream}" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 13"/><path d="M${W - 44} ${o + 14} V${H - o - 22}" stroke="${C.cream}" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 13"/>`
}
function burst(S) { // white face so ImageColor3 can colour it; ink stays ink
  const m = S / 2, id = 'c' + clips++
  return `<path d="${star(m, m, 14, m - 2, m * .8, 14)}" fill="${C.ink}"/><path d="${star(m, m, 14, m - 17, m * .8 - 11, 10)}" fill="#C4CBDC"/>
<clipPath id="${id}"><path d="${star(m, m, 14, m - 17, m * .8 - 11, 10)}"/></clipPath><g clip-path="url(#${id})"><path d="${star(m, m - 13, 14, m - 17, m * .8 - 11, 10)}" fill="#fff"/></g>
<circle cx="${m}" cy="${m - 8}" r="${m * .62}" fill="none" stroke="${C.ink}" stroke-opacity=".16" stroke-width="7"/>`
}
function awning(W, H) {
  const n = 9, o = 9, w = (W - 2 * o) / n, b = H - w / 2 - o - 2
  let edge = `M${o} ${o + 14} Q${o} ${o} ${o + 14} ${o} H${W - o - 14} Q${W - o} ${o} ${W - o} ${o + 14} V${b}`
  for (let i = 0; i < n; i++) edge += ` a${w / 2} ${w / 2} 0 0 1 ${-w} 0`
  edge += 'Z'
  const id = 'c' + clips++
  let s = `<path d="${edge}" fill="${C.ink}" stroke="${C.ink}" stroke-width="${o * 2}" stroke-linejoin="round"/><clipPath id="${id}"><path d="${edge}"/></clipPath><g clip-path="url(#${id})">`
  for (let i = 0; i < n; i++) s += `<rect x="${o + i * w - .5}" y="0" width="${w + 1}" height="${H}" fill="${i % 2 ? C.cream : C.pink}"/>`
  return s + `<rect y="${b - 5}" width="${W}" height="6" fill="${C.ink}" opacity=".18"/><rect y="${o}" width="${W}" height="12" fill="#fff" opacity=".35"/></g>`
}
// icons: 256 box, one ink outline drawn by stroking the silhouette first
const icon = (sil, art) => `<g fill="${C.ink}" stroke="${C.ink}" stroke-width="26" stroke-linejoin="round" stroke-linecap="round">${sil}</g>${art}`
const truck = `<path d="M-62 -52 H18 V34 H-62 Z M18 -30 H44 L64 2 V34 H18 Z"/>`
const I = {
  Clock: () => { const s = `<circle cx="128" cy="144" r="86"/><path d="M106 22 H150 V44 H142 V62 H114 V44 H106 Z"/><path d="M196 52 L218 74 L204 88 L182 66 Z"/>`
    return icon(s, `<g fill="${C.pink}">${s}</g><path d="M42 144 a86 86 0 0 0 172 0 a86 76 0 0 1 -172 0Z" fill="${C.pinkLip}"/><circle cx="128" cy="142" r="62" fill="${C.cream}"/><path d="M128 142 V80 A62 62 0 0 1 190 142 Z" fill="${C.yellow}"/><path d="M128 142 V98 M128 142 L156 142" stroke="${C.ink}" stroke-width="13" stroke-linecap="round"/><circle cx="128" cy="142" r="10" fill="${C.ink}"/>`) },
  Streak: () => { const cone = `<path d="M74 142 H182 L136 236 Q128 246 120 236 Z"/>`, f = `<path d="M126 14 C150 44 146 58 162 70 C170 60 172 50 170 40 C200 66 212 104 200 134 Q196 152 176 152 H80 Q60 152 56 134 C46 98 66 78 82 62 C86 78 92 84 100 86 C96 58 104 34 126 14 Z"/>`
    return icon(cone + f, `<g fill="#F2A33A">${cone}</g><path d="M128 243 Q124 242 120 236 L98 190 L150 146 H182 L136 236 Q132 242 128 243Z" fill="#D98222" opacity=".55"/><path d="M96 150 L150 205 M126 150 L162 186 M160 150 L106 205 M130 150 L94 186" stroke="#B9641A" stroke-width="6" stroke-linecap="round"/><g fill="${C.pink}">${f}</g><path d="M130 66 C146 88 142 96 156 108 C166 122 166 140 150 152 H108 C90 142 90 120 102 106 C110 112 112 112 116 110 C112 92 118 78 130 66Z" fill="${C.yellow}"/><path d="M76 92 Q66 108 70 124" stroke="#fff" stroke-width="9" stroke-linecap="round" fill="none"/>`) },
  Trophy: () => { const cup = `<path d="M72 34 H184 V92 Q184 146 128 152 Q72 146 72 92 Z"/>`, h = `<path d="M72 52 H40 Q36 108 84 116 M184 52 H216 Q220 108 172 116" fill="none"/>`, b = `<path d="M114 148 H142 V184 H114 Z M84 184 H172 V222 H84 Z"/>`
    return icon(cup + b, `<g stroke="${C.ink}" stroke-width="44" stroke-linejoin="round" stroke-linecap="round">${h}</g><g stroke="${C.yellowLip}" stroke-width="18" stroke-linejoin="round" stroke-linecap="round">${h}</g><g fill="${C.yellow}">${cup}</g><path d="M150 34 H184 V92 Q184 146 128 152 Q152 130 150 92 Z" fill="${C.yellowLip}" opacity=".6"/><path d="M114 148 H142 V184 H114 Z" fill="${C.yellowLip}"/><path d="M84 184 H172 V222 H84 Z" fill="${C.navyHi}"/><path d="M84 210 H172 V222 H84 Z" fill="${C.navyLip}"/><path d="M92 54 V92" stroke="#fff" stroke-width="12" stroke-linecap="round"/><path d="${star(128, 90, 5, 28, 13, 3)}" fill="${C.cream}"/>`) },
  Jump: () => { const r = `<path d="M22 226 H168 V168 Q112 218 22 214 Z"/>`, g = 'transform="translate(138 92) rotate(-24)"', wh = `<circle cx="-34" cy="38" r="19"/><circle cx="36" cy="38" r="19"/>`
    return icon(r + `<g ${g}>${truck}${wh}</g>`, `<g fill="${C.yellow}">${r}</g><path d="M22 226 H168 V206 H22Z" fill="${C.yellowLip}"/><g ${g}><g fill="${C.pink}">${truck}</g><path d="M-62 10 H64 V34 H-62Z" fill="${C.cream}"/><path d="M26 -20 H40 L54 4 H26 Z" fill="${C.sky}"/><path d="M-50 -38 H4" stroke="#fff" stroke-width="8" stroke-linecap="round"/><g fill="${C.ink}">${wh}</g><circle cx="-34" cy="38" r="9" fill="${C.cream}"/><circle cx="36" cy="38" r="9" fill="${C.cream}"/></g><path d="M40 150 L62 134 M28 116 L58 98" stroke="${C.ink}" stroke-width="22" stroke-linecap="round"/><path d="M40 150 L62 134 M28 116 L58 98" stroke="${C.cream}" stroke-width="10" stroke-linecap="round"/>`) },
  Parking: () => { const s = `<path d="${sign(30, 26, 196, 204, 44, 26)}"/>`
    return icon(s, `<path d="${sign(30, 30, 196, 200, 44, 26)}" fill="${C.skyLip}"/><path d="${sign(30, 26, 196, 184, 44, 26)}" fill="${C.sky}"/><path d="${sign(44, 40, 168, 156, 38, 22)}" fill="none" stroke="${C.cream}" stroke-width="8"/><path d="M102 158 V74 H136 A28 28 0 0 1 136 130 H116" fill="none" stroke="#fff" stroke-width="25" stroke-linejoin="round" stroke-linecap="round"/>`) },
  Garage: () => { const s = `<path d="M26 106 L128 28 L230 106 V224 H26 Z"/>`
    return icon(s, `<g fill="${C.pink}">${s}</g><path d="M26 106 L128 28 L230 106 V126 L128 50 L26 126Z" fill="${C.pinkHi}"/><path d="M58 130 H198 V224 H58Z" fill="${C.ink}"/><path d="M66 138 H190 V152 H66Z M66 160 H190 V174 H66Z M66 182 H190 V196 H66Z" fill="${C.cream}"/><circle cx="128" cy="92" r="15" fill="${C.yellow}"/>`) },
  Play: () => { const s = `<path d="M84 48 Q84 32 98 40 L206 118 Q216 128 206 138 L98 216 Q84 224 84 208 Z"/>`
    return icon(s, `<g fill="${C.white}">${s}</g><path d="M84 176 L212 128 Q212 134 206 138 L98 216 Q84 224 84 208Z" fill="${C.shade}"/>`) },
  Arrow: () => { const s = `<path d="M128 34 L222 192 Q228 208 210 206 L128 172 L46 206 Q28 208 34 192 Z"/>`
    return icon(s, `<g fill="#fff">${s}</g><path d="M128 34 L222 192 Q228 208 210 206 L128 172 Z" fill="#CBD3E2"/>`) },
  Coin: () => { const s = '<circle cx="128" cy="128" r="96"/>'
    return icon(s, `<circle cx="128" cy="128" r="96" fill="${C.yellowLip}"/><circle cx="128" cy="121" r="90" fill="${C.yellow}"/><circle cx="128" cy="121" r="68" fill="none" stroke="${C.yellowLip}" stroke-width="9"/><path d="M114 158 V88 H138 A22 22 0 0 1 138 132 H120" fill="none" stroke="${C.yellowLip}" stroke-width="20" stroke-linejoin="round" stroke-linecap="round"/><path d="M58 98 Q70 64 102 50" stroke="#fff" stroke-width="12" stroke-linecap="round" fill="none"/>`) },
  Shop: () => { const s = `<circle cx="84" cy="150" r="52"/><circle cx="168" cy="152" r="56"/><circle cx="124" cy="96" r="60"/><circle cx="206" cy="82" r="22"/>`
    return icon(s, `<g fill="${C.pink}">${s}</g><path d="M34 166 a52 52 0 0 0 86 22 a56 56 0 0 0 104 -34 a56 46 0 0 1 -104 16 a52 42 0 0 1 -86 -4Z" fill="${C.pinkLip}"/><circle cx="206" cy="82" r="22" fill="${C.yellow}"/><path d="M84 92 Q92 60 122 54" stroke="#fff" stroke-width="13" stroke-linecap="round" fill="none"/>`) },
  Settings: () => { const s = `<path d="${star(128, 128, 8, 104, 74, 14, Math.PI / 8)}"/>`
    return icon(s, `<g fill="${C.sky}">${s}</g><circle cx="128" cy="128" r="62" fill="${C.skyLip}"/><circle cx="128" cy="122" r="58" fill="${C.sky}"/><circle cx="128" cy="126" r="32" fill="${C.ink}"/><path d="M88 104 Q98 82 120 76" stroke="#fff" stroke-width="10" stroke-linecap="round" fill="none"/>`) },
}
const icons = Object.fromEntries(Object.entries(I).map(([k, f]) => ['Icons/' + k, [256, 256, f]]))
const pin = () => { const s = `<path d="M128 246 L84 196 H58 Q30 196 30 168 V42 Q30 14 58 14 H198 Q226 14 226 42 V168 Q226 196 198 196 H172 Z"/>`
  return `<g fill="${C.ink}">${s}</g><path d="M128 230 L90 184 H60 Q42 184 42 166 V46 Q42 26 60 26 H196 Q214 26 214 46 V166 Q214 184 196 184 H166 Z" fill="#C4CBDC"/><path d="M60 26 H196 Q214 26 214 46 V154 Q214 172 196 172 H60 Q42 172 42 154 V46 Q42 26 60 26 Z" fill="#fff"/><path d="M104 144 V56 H142 A29 29 0 0 1 142 114 H118" fill="none" stroke="${C.ink}" stroke-width="25" stroke-linejoin="round" stroke-linecap="round"/>` }
export const ASSETS = {
  'Plates/Sign': [256, 176, () => plate(sign, 256, 176, NAVY)],
  'Plates/Timer': [384, 176, () => plate(pointed, 384, 176, { ...NAVY, cut: 52, r: 26 })],
  'Plates/Ticket': [320, 144, () => ticket(320, 144, C.pink, C.pinkHi, C.pinkLip)],
  'Plates/Burst': [512, 512, () => burst(512)],
  'Plates/Awning': [1024, 176, () => awning(1024, 176)],
  'Plates/Button': [256, 144, () => plate(sign, 256, 144, { ...YEL, lh: 20 })],
  'Plates/ButtonPressed': [256, 144, () => plate(sign, 256, 144, { ...YEL, lh: 5, drop: 14 })],
  'Plates/ButtonNavy': [256, 144, () => plate(sign, 256, 144, { ...NAVY, lh: 20 })],
  'Plates/ButtonNavyPressed': [256, 144, () => plate(sign, 256, 144, { ...NAVY, lh: 5, drop: 14 })],
  'Plates/Pill': [192, 96, () => plate(sign, 192, 96, { ...NAVY, rim: null, lh: 9, ol: 8, cut: 26, r: 18 })],
  'Plates/Pin': [256, 256, pin],
  ...icons,
}
const dir = mkdtempSync(join(tmpdir(), 'kit-'))
function shot(html, w, h, out) {
  const f = join(dir, 'a.html')
  writeFileSync(f, `<body style="margin:0;background:transparent;overflow:hidden">${html}`)
  execFileSync(EDGE, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--default-background-color=00000000', `--user-data-dir=${dir}/p`, `--window-size=${w},${h}`, `--screenshot=${resolve(out)}`, pathToFileURL(f).href], { stdio: 'ignore' })
}
// keep the top-left w x h of an RGBA PNG and check it has real transparency
function crop(file, w, h) {
  const b = readFileSync(file), W = b.readUInt32BE(16), parts = []
  if (b[24] !== 8 || b[25] !== 6) throw new Error(file + ' is not RGBA')
  for (let i = 8; i < b.length;) { const n = b.readUInt32BE(i); if (b.toString('latin1', i + 4, i + 8) === 'IDAT') parts.push(b.subarray(i + 8, i + 8 + n)); i += n + 12 }
  const raw = inflateSync(Buffer.concat(parts)), L = W * 4, out = Buffer.alloc(h * (w * 4 + 1))
  let prev = Buffer.alloc(L), clear = 0, solid = 0
  for (let y = 0; y < h; y++) {
    const t = raw[y * (L + 1)], row = Buffer.from(raw.subarray(y * (L + 1) + 1, (y + 1) * (L + 1)))
    for (let x = 0; x < L; x++) {
      const a = x > 3 ? row[x - 4] : 0, u = prev[x], c = x > 3 ? prev[x - 4] : 0, p = a + u - c
      const pa = Math.abs(p - a), pb = Math.abs(p - u), pc = Math.abs(p - c)
      row[x] += t === 1 ? a : t === 2 ? u : t === 3 ? (a + u) >> 1 : t === 4 ? (pa <= pb && pa <= pc ? a : pb <= pc ? u : c) : 0
    }
    for (let x = 3; x < w * 4; x += 4) row[x] === 0 ? clear++ : row[x] === 255 && solid++
    row.copy(out, y * (w * 4 + 1) + 1, 0, w * 4)
    prev = row
  }
  if (!clear || !solid) throw new Error(file + ' has no real alpha')
  const chunk = (t, d) => { const o = Buffer.alloc(d.length + 12); o.writeUInt32BE(d.length); o.write(t, 4, 'latin1'); d.copy(o, 8); o.writeUInt32BE(crc32(o.subarray(4, d.length + 8)), d.length + 8); return o }
  const head = Buffer.from(b.subarray(16, 29)); head.writeUInt32BE(w); head.writeUInt32BE(h, 4)
  writeFileSync(file, Buffer.concat([b.subarray(0, 8), chunk('IHDR', head), chunk('IDAT', deflateSync(out, { level: 9 })), chunk('IEND', Buffer.alloc(0))]))
  console.log(name(file), w + 'x' + h, 'clear', Math.round(clear / w / h * 100) + '%')
}
const name = (f) => f.replace('.png', '')
const svg = (w, h, body, x) => `<svg xmlns="http://www.w3.org/2000/svg" width="${x || w}" height="${(x || w) * h / w}" viewBox="0 0 ${w} ${h}" style="display:block">${body}</svg>`
const only = process.argv.slice(2)
for (const [name, [w, h, f]] of Object.entries(ASSETS)) {
  if (only.length && !only.includes(name)) continue
  shot(svg(w, h, f()), Math.max(w, 500), Math.max(h, 500), name + '.png') // Edge clamps tiny windows, so draw big and crop
  crop(name + '.png', w, h)
}
const cells = Object.entries(ASSETS).map(([n, [w, h, f]]) => `<div style="margin:14px;text-align:center">${svg(w, h, f(), Math.min(w, 330))}<small>${n}</small></div>`).join('')
shot(`<div style="background:#A9D8F2;width:1400px;height:1720px;display:flex;flex-wrap:wrap;align-items:center;font:16px sans-serif">${cells}</div>`, 1400, 1720, 'Board.png')
