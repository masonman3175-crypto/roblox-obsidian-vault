// Makes CityPalette_1..5.png from CityPalette.png: same swatch sheet, other wall and awning colours.
// node palettes.js <out folder>. A building changes colour by swapping its TextureID.
const fs = require('fs'), zlib = require('zlib'), path = require('path');
const N = 512, src = fs.readFileSync(path.join(__dirname, 'CityPalette.png')), bpp = src[25] === 6 ? 4 : 3;
let o = 8, idat = [];
while (o < src.length) { const n = src.readUInt32BE(o), t = src.toString('latin1', o + 4, o + 8); if (t === 'IDAT') idat.push(src.subarray(o + 8, o + 8 + n)); o += n + 12; }
const raw = zlib.inflateSync(Buffer.concat(idat)), px = Buffer.alloc(N * N * 3), st = N * bpp, cur = Buffer.alloc(st), prev = Buffer.alloc(st);
for (let y = 0; y < N; y++) {
  const f = raw[y * (st + 1)];
  for (let i = 0; i < st; i++) {
    const a = i >= bpp ? cur[i - bpp] : 0, b = prev[i], c = i >= bpp ? prev[i - bpp] : 0, p = a + b - c;
    const pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
    cur[i] = raw[y * (st + 1) + 1 + i] + [0, a, b, (a + b) >> 1, pa <= pb && pa <= pc ? a : pb <= pc ? b : c][f];
  }
  for (let x = 0; x < N; x++) cur.copy(px, (y * N + x) * 3, x * bpp, x * bpp + 3);
  cur.copy(prev);
}
const rgb = h => [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16)), hex = c => c.map(v => Math.round(v).toString(16).padStart(2, '0')).join('').toUpperCase();
const dark = h => hex(rgb(h).map(v => v * .8)), light = h => hex(rgb(h).map(v => v + (255 - v) * .18));
// wall slots of the kit: [wall, its dark, its light]
const WALLS = [['9A6A4C'], ['B4513C', '96402F', 'C96A50'], ['F0DFC0', 'D8C3A0'], ['1B6E78'], ['F4B6B0', 'BD7265'], ['DDB47E', 'C39A66', 'EBC896'], ['8E4A4F', '733B42', 'A65F62'], ['A8BFA0'], ['9FE3DC'], ['C98A62', 'AE724D']];
const TRIMS = ['1F6A50', 'C8393B', '2C9C98', 'D98C7C', 'FF8F5E', '164C3B', '25264E', '46566B'];
const GLASS = [['2E7F86', '4FA7A6', '8FD0C6'], ['2F5F86', '4A86AE', '86BBD3']];
const SHEETS = [
  { w: ['7A4B3A', 'C9714E', 'CFC6B4', '5F7C96', 'D6A24C', 'EAE4D8', '5B6474', 'E0C08F', 'E9B08C', 'A6453A'], t: ['23456F', '1F6A50', 'C8393B', '7A4A63', '3FA7A0', '5E2B2B', '164C3B', '6B4A36'], g: ['5F6F96', '3F6B70'] },
  { w: ['A6453A', 'D9B98A', 'A9BFCB', '7A4A46', 'CFC6B4', '8C6A52', '3F6B58', 'CF8F86', 'EAD9A8', 'D8CFC0'], t: ['C8393B', '23456F', 'E08A3C', '1F6A50', 'F0B23C', '25264E', '6B2F3A', '1B4B55'], g: ['7B6A8E', '6D8E86'] },
  { w: ['CDB79C', '8C4A3E', 'E9C9A6', 'B4513C', '8FAE94', 'A6695A', 'C99A5C', 'EAE4D8', 'F0CFC4', '5F7C96'], t: ['E08A3C', '27909A', '23456F', 'C8393B', '7A4A93', '3B2F2A', '1B4B55', '2F4A3A'], g: ['4A86AE', '9A6B3E'] },
  { w: ['5B5F6B', 'E3D3B8', 'D79C84', '8E4A4F', 'A9C7D6', 'B65A44', 'B98F63', '7C8F6E', 'E8DCC4', '7A4B3A'], t: ['7A4A63', 'E0A03C', '1F6A50', '27909A', 'C8393B', '23364F', '5E2B2B', '3A3550'], g: ['3F6B70', '7F7AA0'] },
  { w: ['B9826A', '6E3F39', 'BFC7B0', 'D6A24C', 'D9B7A2', '8B8F98', 'D8CFC0', '7A4B3A', 'C3D3DA', '9C6B4A'], t: ['27909A', '7A4A93', '6B2F3A', '23456F', '1F6A50', '2F4A3A', '3B2F2A', '5E2B2B'], g: ['6D8E86', '5F6F96'] },
];
const crc = b => { let c = ~0; for (const v of b) { c ^= v; for (let k = 0; k < 8; k++) c = c >>> 1 ^ (c & 1 ? 0xEDB88320 : 0); } return ~c >>> 0; };
const chunk = (t, d) => { const b = Buffer.alloc(d.length + 12); b.writeUInt32BE(d.length); b.write(t, 4, 'latin1'); d.copy(b, 8); b.writeUInt32BE(crc(b.subarray(4, d.length + 8)), d.length + 8); return b; };
SHEETS.forEach((s, k) => {
  const map = {};
  WALLS.forEach((w, i) => { const c = s.w[i]; map[w[0]] = c; if (w[1]) map[w[1]] = dark(c); if (w[2]) map[w[2]] = light(c); });
  TRIMS.forEach((t, i) => map[t] = s.t[i]);
  GLASS.forEach((g, i) => { map[g[0]] = dark(s.g[i]); map[g[1]] = s.g[i]; map[g[2]] = light(light(s.g[i])); });
  // Blender saved some swatches one step off, so match within 2
  const all = Object.keys(map).map(h => [h, ...rgb(h)]), seen = {};
  const near = (r, g, b) => seen[r << 16 | g << 8 | b] ??= (all.find(k => Math.abs(k[1] - r) < 3 && Math.abs(k[2] - g) < 3 && Math.abs(k[3] - b) < 3) || ['-'])[0];
  const hit = new Set(), out = Buffer.alloc(N * (N * 3 + 1));
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const p = (y * N + x) * 3, h = near(px[p], px[p + 1], px[p + 2]), m = map[h];
    if (m) hit.add(h); const c = m ? rgb(m) : [px[p], px[p + 1], px[p + 2]];
    c.forEach((v, i) => out[y * (N * 3 + 1) + 1 + x * 3 + i] = v);
  }
  if (hit.size !== Object.keys(map).length) throw Error('swatches not found: ' + Object.keys(map).filter(h => !hit.has(h)));
  const head = Buffer.alloc(13); head.writeUInt32BE(N); head.writeUInt32BE(N, 4); head[8] = 8; head[9] = 2;
  fs.writeFileSync(path.join(process.argv[2], `CityPalette_${k + 1}.png`), Buffer.concat([src.subarray(0, 8), chunk('IHDR', head), chunk('IDAT', zlib.deflateSync(out)), chunk('IEND', Buffer.alloc(0))]));
});
