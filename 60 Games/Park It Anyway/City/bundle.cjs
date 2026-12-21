// Run after build.py with the path to a local three@0.160.1 package.
const fs=require('node:fs'),path=require('node:path'),zlib=require('node:zlib')
const lib=process.argv[2]
const js=fs.readFileSync(path.join(lib,'build/three.min.js'),'utf8')
const license=fs.readFileSync(path.join(lib,'LICENSE'),'utf8')
const data=fs.readFileSync(path.join(__dirname,'scene.gz'))
const html=fs.readFileSync(path.join(__dirname,'viewer.template.html'),'utf8')
const city=JSON.parse(zlib.gunzipSync(data))
if(!js.includes('160')||!license.includes('MIT License')||!city.meshes.truck)throw Error('Check Three.js or scene input')
fs.writeFileSync(path.join(__dirname,'Drive City.html'),html.replace('CITYDATA',()=>data.toString('base64')).replace('/*THREE*/',()=> '/*'+license+'*/\n'+js))
