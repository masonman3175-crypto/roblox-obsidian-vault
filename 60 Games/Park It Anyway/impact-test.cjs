// Offline listening test. Supply three trimmed, local one-shots you have rights to use.
// node impact-test.cjs crack.wav thump.wav rattle.wav NEW_OUTPUT_FOLDER
const fs = require('node:fs')
const path = require('node:path')
const { execFileSync } = require('node:child_process')
const { randomInt } = require('node:crypto')
const rate = 48000
const args = process.argv.slice(2)
if (args.length !== 4) throw Error('Expected crack, thump, rattle and a new output folder')
const dir = path.resolve(args.pop())
if (fs.existsSync(dir)) throw Error('Choose a fresh folder to preserve past tests')
function ffmpeg(options, input) {
  return execFileSync('ffmpeg', ['-v', 'error', '-nostdin', '-n', ...options], { input })
}
function decode(name) {
  const file = path.resolve(name)
  if (!fs.statSync(file).isFile() || !/\.(wav|flac|ogg|mp3)$/i.test(file)) throw Error('Expected a local audio file')
  const data = ffmpeg(['-protocol_whitelist','file','-i',file,'-t','1','-vn','-ac','1','-ar',String(rate),'-f','f32le','pipe:1'])
  const samples = Float32Array.from({length:data.length/4}, (_,i) => data.readFloatLE(i*4))
  return scale(samples, 1)
}
function scale(samples, level) {
  const peak = samples.reduce((v,x) => Math.max(v, Math.abs(x)), 0)
  if (!Number.isFinite(peak) || peak < 0.0001) throw Error('Silent or invalid audio. Trim leading silence first.')
  return samples.map(x => x * level / peak)
}
const [crack, thump, rattle] = args.map(decode)
function mix(layers) {
  const out = new Float32Array(rate)
  for (const [clip,gain,delayMs,lengthMs] of layers) {
    const n = Math.min(clip.length, lengthMs*48)
    for (let i=0; i<n; i++) out[delayMs*48+i] += clip[i]*gain*Math.min(1,(n-1-i)/720)
  }
  return scale(out, 0.63)
}
const hit = [crack,1,0,200]
const body = [thump,0.85,8,340]
const trim = [rattle,0.3,115,420]
const takes = [
  ['metal alone',mix([hit])],
  ['metal + body',mix([hit,body])],
  ['metal + body + loose trim',mix([hit,body,trim])]
]
for (let i=takes.length-1; i>0; i--) {
  const j = randomInt(i+1)
  const tmp = takes[i]
  takes[i] = takes[j]
  takes[j] = tmp
}
fs.mkdirSync(dir)
const key = []
for (const [i,[recipe,clip]] of takes.entries()) {
  const id = 'ABC'[i]
  const input = Buffer.from(clip.buffer)
  const base = ['-f','f32le','-ar',String(rate),'-ac','1','-i','pipe:0']
  ffmpeg([...base,path.join(dir,id+'.wav')],input)
  ffmpeg([...base,'-af','highpass=f=300,lowpass=f=4500',path.join(dir,id+'-small.wav')],input)
  key.push(id+' = '+recipe)
}
fs.writeFileSync(path.join(dir,'reveal.txt'),key.join('\n')+'\nInputs in order: '+args.map(x=>path.basename(x)).join(', ')+'\n')
console.log('Compare A/B/C, then the small versions. Score before reading reveal.txt.')
