// node verify.mjs [path to luau-web/src/index.js]
import fs from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'
const {LuauState}=await import(process.argv[2]?pathToFileURL(process.argv[2]).href:'luau-web')
const lua=await LuauState.createAsync()
const evaluate=lua.loadstring(fs.readFileSync('BayJudge.luau','utf8').replace('return Judge\n','return Judge.evaluate\n').replace(/return Judge\s*$/,'return Judge.evaluate'), 'BayJudge',true)
const [luau]=await evaluate()
const code=fs.readFileSync('Play.html','utf8').split('<script>')[1].split('</script>')[0]
const mock={getContext(){},className:'',textContent:''}
const sandbox={document:{getElementById:()=>mock},window:{},requestAnimationFrame(){}}
const {judge,simulate}=vm.runInNewContext(code+`
;({judge,simulate(k,i,delay=0){
 variant=k;stage=i;run()
 while(x< -1.06*level()[2]+delay)step(1/120)
 held=true;begin=x
 let frames=0
 while(phase==='drive'){
  if(check()[0]==='double')frames++
  step(1/120)
 }
 return frames/120
}})`,sandbox)
let n=0
async function compare(args,expected){
 const actual=await luau(...args), ref=judge(...args)
 assert.equal(actual[0],expected??ref[0])
 for(let i=0;i<3;i++)assert.equal(actual[i],ref[i])
 for(let i=3;i<5;i++)assert(Math.abs(actual[i]-ref[i])<1e-7)
 n++
}
const base=[0,0,0,100,58,210,160,106,24,1,true,true]
for(const [patch,expected] of [[{},'double'],[{2:Math.PI},'double'],[{0:25},'double'],[{0:26},'graze'],[{0:-60},'graze'],[{1:26},'graze'],[{1:54},'miss'],[{2:Math.PI/2},'miss'],[{8:0},'miss'],[{9:.44},'miss'],[{10:false},'graze'],[{10:false,11:false},'miss']])
 await compare(Object.assign([...base],patch),expected)
let seed=19
const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
for(let i=0;i<2000;i++){
 let k=i%2
 await compare([(rand()-.5)*200,(rand()-.5)*120,(rand()-.5)*1.5+(i%3===0?Math.PI:0),100+k*110,58,210+k*110,160+k*110,106,rand()*50,rand(),rand()>.14,rand()>.14])
}
console.log(n,'matching JS / Luau results')
for(const k of ['A','B'])for(let i=0;i<4;i++){
 const durations=[-10,0,10].map(d=>Math.round(1000*simulate(k,i,d)))
 console.log(k,i+1,'early / center / late (ms)',durations)
 assert(durations.every(t=>t>0))
}
lua.destroy()
