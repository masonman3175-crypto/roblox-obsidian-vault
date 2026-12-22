// Original procedural audio. Rebuild with Node and FFmpeg (libvorbis, libmp3lame).
const fs = require('node:fs'), run = require('node:child_process').execFileSync
process.chdir(__dirname)
const S=44100, tau=2*Math.PI, sin=Math.sin, exp=Math.exp
const buffer=t=>new Float32Array(Math.round(S*t))
let seed=5261
const noise=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/2147483648)-1
function band(lower, upper) {
  let a=0,b=0,c=0
  const l=1-exp(-tau*lower/S), h=1-exp(-tau*upper/S)
  return ()=>{a+=h*(noise()-a); b+=h*(a-b); c+=l*(b-c); return b-c}
}
function sound(out,start,dur,gen) {
  const offset=Math.round(start*S)
  for(let i=0;i<Math.round(dur*S)&&i+offset<out.length;i++)
    out[i+offset]+=gen(i/S,i/(dur*S))
}
function scale(out,level) {
  let peak=0
  for(const x of out)peak=Math.max(peak,Math.abs(x))
  if(!(peak>0))throw Error('Invalid audio')
  for(let i=0;i<out.length;i++)out[i]*=level/peak
  return out
}
function loop(dur,gen) {
  const a=buffer(dur+3), n=dur*S
  sound(a,0,dur+3,gen)
  for(let i=0;i<3*S;i++){
    let f=i/(3*S)*tau/4
    a[i]=Math.cos(f)*a[n+i]+sin(f)*a[i]
  }
  return a.slice(0,n)
}
function space(a) {
  for(const [delay,gain] of [[.031,.12],[.062,.08],[.111,.06],[.167,.038]]){
    let d=Math.round(delay*S)
    for(let i=d;i<a.length;i++)a[i]+=a[i-d]*gain
  }
  for(let i=0;i<.15*S;i++)a[a.length-1-i]*=i/(.15*S)
  return a
}
function exportFile(name,a,mp3=false) {
  run('ffmpeg',['-loglevel','error','-y','-f','f32le','-ar',String(S),'-ac','1','-i','pipe:0','-c:a',mp3?'libmp3lame':'libvorbis','-q:a',mp3?'2':'6',name+(mp3?'.mp3':'.ogg')],{input:Buffer.from(a.buffer,a.byteOffset,a.byteLength)})
}
const air=band(170,680),leaves=band(1800,5600),air2=band(550,1800),gust=band(.1,1.1)
const garden=scale(loop(37,t=>{
  let wind=.63+.15*sin(t*.79)+.12*sin(t*1.93)+.1*sin(t*.44)+.06*sin(t*4.09)
  return wind*air()+.2*wind*air2()+.21*leaves()*wind**3*(1+38*gust())
}),.27)
const road=band(65,300),tire=band(300,1430),low=band(45,110)
const city=loop(47,t=>.78*road()*(1+.15*sin(.44*t))+.095*tire()+.52*low())
for(const start of [2,9,18,22,32,39]){
  let p=0,f=74+noise()*16, duration=5+noise()*1.6
  sound(city,start,duration,(t,x)=>{
    p+=tau*f*(1.1-.18*x+.02*sin(4*t))/S
    return sin(x*Math.PI)**3*(.28*tire()+.85*road()+.014*(sin(p)+.4*sin(2*p)+.25*sin(3*p)))
  })
}
for(const [t,len] of [[13,.21],[13.32,.12],[36,.35]])
  sound(city,t,len,(t,x)=>.013*Math.min(1,12*x,9*(1-x))*(sin(tau*t*348)+.62*sin(tau*t*436)))
scale(city,.31)
function bird(phrases) {
  const a=buffer(2.6)
  for(const [at,dur,f,shift,arc,amp] of phrases){
    let p=0
    sound(a,at,dur,(t,x)=>{
      p+=tau*(f+x*shift+arc*sin(Math.PI*x)+38*sin(108*t))/S
      return amp*sin(Math.PI*x)**1.55*(sin(p+.08*sin(2*p))+.025*noise())
    })
  }
  return scale(space(a),.3)
}
const chirp=bird([[.04,.14,2240,620,410,1],[.24,.105,2320,-550,370,.65],[.48,.19,1800,770,480,.78],[1.19,.13,2580,-540,440,.38],[1.38,.12,2170,500,390,.27]])
const trill=bird([[.02,.21,1720,620,340,.85],[.31,.11,2400,-640,310,1],...[0,1,2,3,4].map(i=>[.51+i*.09,.077,2240-i*51,-430,240,.8-i*.1])])
function welcome(notes,wood) {
  const a=buffer(2.35)
  for(const [at,f,g] of notes){
    sound(a,at,1.8,(t,x)=>{
      const p=tau*f*t+.13*(1-exp(-90*t))
      return g*(1-exp(-t*320))*(1-x)**2*(sin(p)*exp(-t*(wood?4.3:2.2))+.31*sin(p*2.003)*exp(-6*t)+.16*sin(p*(wood?3.97:2.99))*exp(-14*t)+.08*sin(p*5.1)*exp(-31*t))
    })
  }
  return scale(space(a),.48)
}
const bell=welcome([[0,523.25,1],[.13,659.25,.78],[.285,987.77,.63],[.29,493.88,.28]],false)
const wood=welcome([[0,392,.9],[.09,523.25,.8],[.22,659.25,.72],[.33,784,.63]],true)
const assets={garden,city,chirp,trill,bell,wood}
for(const [key,a] of Object.entries(assets))exportFile(key,a)
const mix=buffer(29)
for(const [key,at,gain] of [['garden',0,.84],['city',0,.86],['bell',.45,.52],['chirp',4,.26],['trill',10,.23],['wood',16,.52],['chirp',22,.23]])
  sound(mix,at,assets[key].length/S,t=>gain*assets[key][Math.round(t*S)])
for(let i=0;i<mix.length;i++)mix[i]*=Math.min(1,i/S*3,(mix.length-i)/S/2)
exportFile('Listen',scale(mix,.82),true)
for(const key of Object.keys(assets)){
  const raw=run('ffmpeg',['-loglevel','error','-i',key+'.ogg','-f','f32le','pipe:1'],{maxBuffer:12000000})
  const a=new Float32Array(raw.buffer,raw.byteOffset,raw.length/4)
  let peak=0,rms=0,step=0
  for(let i=0;i<a.length;i++){
    peak=Math.max(peak,Math.abs(a[i]));rms+=a[i]**2
    if(i)step=Math.max(step,Math.abs(a[i]-a[i-1]))
  }
  const seam=Math.abs(a[0]-a.at(-1))
  console.log(key,a.length/S,peak,Math.sqrt(rms/a.length),seam,step)
  if(!(peak<1&&rms>0&&seam<step&&Math.abs(a.length-assets[key].length)<1024))throw Error(key)
}
