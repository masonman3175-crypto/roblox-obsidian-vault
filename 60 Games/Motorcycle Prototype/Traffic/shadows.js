// Bakes one soft ground shadow per vehicle from its own model: dark where tires touch, lighter under the body.
// Run from this folder: node shadows.js   Bottom of the picture = front of the car.
const fs = require('fs'), zlib = require('zlib'), path = require('path')
// [under the body, under the tires]. Astra's .35 and .7 could barely be seen on our dark road.
const DARK = { Suv: [.63, .9], Semi: [.58, .92] }, NORMAL = [.6, .88], CAB = .68
const EDGE = .3, CELL = .02 // m
const parts = {}
for (const f of ['Traffic.glb', 'Semi.glb']) {
  const b = fs.readFileSync(path.join(__dirname, 'exports', f)), n = b.readUInt32LE(12), g = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n)
  const read = (i) => {
    const a = g.accessors[i], v = g.bufferViews[a.bufferView], c = { SCALAR: 1, VEC3: 3 }[a.type]
    const T = { 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array }[a.componentType], o = (v.byteOffset || 0) + (a.byteOffset || 0)
    if (v.byteStride && v.byteStride !== c * T.BYTES_PER_ELEMENT) throw 'stride'
    return new T(bin.buffer.slice(bin.byteOffset + o, bin.byteOffset + o + a.count * c * T.BYTES_PER_ELEMENT))
  }
  for (const node of g.nodes) if (node.mesh != null) {
    if (node.rotation || node.scale || node.matrix) throw 'turned node ' + node.name
    const t = node.translation || [0, 0, 0], kind = node.name.split('_')[0]
    for (const p of g.meshes[node.mesh].primitives) {
      const v = read(p.attributes.POSITION)
      for (let i = 0; i < v.length; i++) v[i] += t[i % 3]
      ;(parts[kind] ||= []).push({ v, t: read(p.indices), cab: node.name === 'Semi_Cab' })
    }
  }
}
function blur(a, w, h, sigma) {
  const r = Math.ceil(sigma * 3), k = []; let s = 0
  for (let i = -r; i <= r; i++) s += k[i + r] = Math.exp(-i * i / 2 / sigma / sigma)
  for (const [dx, dy] of [[1, 0], [0, 1]]) {
    const o = new Float32Array(a.length)
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let q = 0; for (let i = -r; i <= r; i++) { const X = x + dx * i, Y = y + dy * i; if (X >= 0 && Y >= 0 && X < w && Y < h) q += a[Y * w + X] * k[i + r] } o[y * w + x] = q / s }
    a = o
  }
  return a
}
const crc = (b) => { const u = Buffer.alloc(4); u.writeUInt32BE(zlib.crc32(b)); return u }
function png(file, w, h, alpha) {
  const raw = Buffer.alloc(h * (w * 4 + 1))
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) raw[y * (w * 4 + 1) + 1 + x * 4 + 3] = Math.round(alpha(x, y) * 255)
  const head = Buffer.alloc(13); head.writeUInt32BE(w, 0); head.writeUInt32BE(h, 4); head.set([8, 6], 8)
  const chunk = (t, d) => { const l = Buffer.alloc(4); l.writeUInt32BE(d.length); const x = Buffer.concat([Buffer.from(t), d]); return Buffer.concat([l, x, crc(x)]) }
  fs.writeFileSync(file, Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk('IHDR', head), chunk('IDAT', zlib.deflateSync(raw)), chunk('IEND', Buffer.alloc(0))]))
}
for (const kind in parts) {
  let X = 0, Z = 0
  for (const { v } of parts[kind]) for (let i = 0; i < v.length; i += 3) if (v[i + 1] < .9) { X = Math.max(X, Math.abs(v[i])); Z = Math.max(Z, Math.abs(v[i + 2])) }
  X += EDGE; Z += EDGE
  const w = Math.ceil(2 * X / CELL), h = Math.ceil(2 * Z / CELL), body = new Float32Array(w * h), tire = new Float32Array(w * h), cab = new Float32Array(w * h)
  let low = 9
  for (const { v } of parts[kind]) for (let i = 1; i < v.length; i += 3) low = Math.min(low, v[i])
  for (const { v, t, cab: isCab } of parts[kind]) for (let i = 0; i < t.length; i += 3) {
    const p = [0, 1, 2].map((k) => [v[t[i + k] * 3], v[t[i + k] * 3 + 1], v[t[i + k] * 3 + 2]])
    const steps = Math.min(400, Math.ceil(Math.max(...[0, 1, 2].map((k) => Math.hypot(p[k][0] - p[(k + 1) % 3][0], p[k][2] - p[(k + 1) % 3][2]))) / CELL) + 1)
    for (let a = 0; a <= steps; a++) for (let b = 0; b <= steps - a; b++) {
      const q = [0, 1, 2].map((k) => (p[0][k] * a + p[1][k] * b + p[2][k] * (steps - a - b)) / steps)
      const x = Math.floor((q[0] + X) / CELL), y = Math.floor((q[2] + Z) / CELL)
      if (x < 0 || y < 0 || x >= w || y >= h) continue
      if (q[1] < 1.4) body[y * w + x] = 1
      if (q[1] < low + .045) tire[y * w + x] = 1
      if (isCab) cab[y * w + x] = 1
    }
  }
  const near = blur(body, w, h, .1 / CELL), wide = blur(body, w, h, .3 / CELL), feet = blur(tire, w, h, .035 / CELL), front = blur(cab, w, h, .2 / CELL)
  let most = 0; for (const f of feet) most = Math.max(most, f)
  const [under, dark] = DARK[kind] || NORMAL, W = 256, H = Z > 5 ? 1024 : 512
  png(path.join(__dirname, 'exports/shadows', kind + '.png'), W, H, (px, py) => {
    const x = (px + .5) / W * w, y = (py + .5) / H * h, i = Math.floor(y) * w + Math.floor(x)
    const edge = Math.min(1, Math.min(x, w - x, y, h - y) * CELL / .15) // always 0 at the border
    const b = (near[i] + wide[i]) / 2 * (under + (CAB - under) * (kind === 'Semi' ? front[i] : 0))
    return edge * (b + (dark - b) * Math.min(1, feet[i] / most * 1.3))
  })
  console.log(`${kind} = { long = ${(2 * Z).toFixed(2)}, wide = ${(2 * X).toFixed(2)} } low ${low.toFixed(3)}`)
}
