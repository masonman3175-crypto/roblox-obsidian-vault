// Run after build.py with the path to a local three@0.160.1 package.
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib')
const lib=process.argv[2]
const js=fs.readFileSync(path.join(lib,'build/three.min.js'),'utf8')
const license=fs.readFileSync(path.join(lib,'LICENSE'),'utf8')
const data=fs.readFileSync(path.join(__dirname,'scene.gz'))
const html=fs.readFileSync(path.join(__dirname,'viewer.template.html'),'utf8')
const city=JSON.parse(zlib.gunzipSync(data))
if(!js.includes('160')||!license.includes('MIT License')||!city.meshes.truck)throw Error('Check Three.js or scene input')
city.nodes=city.nodes.filter(([k,x,y])=>k!=='dummy' && !(Math.abs(x-130)<28 && y>15&&y<85))
delete city.meshes['Building 130 130']
delete city.meshes.Crown
city.static=city.static.filter(k=>k in city.meshes)
city.walls=city.walls.filter(([x,y])=>x!==130||y!==130)
city.walls.push([130,163,110,37,0,400],[91.5,115,32,59,0,400],[168.5,115,32,59,0,400])
city.tower=JSON.parse(fs.readFileSync(path.join(__dirname,'../Apex/tower.json'))).filter(p=>/^(CurtainWall|Garage|SkyDeck)/.test(p[11])&&p[1]!=='UnionOperation'&&p[6]<.95)
fs.writeFileSync(path.join(__dirname,'Drive City.html'),html.replace('CITYDATA',()=>JSON.stringify(city).replaceAll('<','\\u003c')).replace('/*THREE*/',()=> '/*'+license+'*/\n'+js))
