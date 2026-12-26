// Extract the original uncut cross sections at the stage's own sample locations.
import fs from 'node:fs';
import vm from 'node:vm';
const read=f=>fs.readFileSync(new URL(f,import.meta.url),'utf8');
let src=read('stage.js').replace('return solid(points,faces)','return {profile:p}')
 .replace('const base=parts.length/3;', 'return {rows:parts}; const base=parts.length/3;')
 .replace(/function metal\(.*?\n \}/s, 'function metal(){return {}}')
 .split(' const hairRadius')[0]+' return grabs; }';
const ctx={layout:JSON.parse(read('layout.json')),dim:JSON.parse(read('stage.json')),grabs:{}};
const shim=`const TAU=2*Math.PI,clamp=(x,l=0,h=1)=>Math.max(l,Math.min(h,x)),mix=(a,b,t)=>a+(b-a)*t;
class Group {add(){}}
function shape(g,geo,mat){const o={geo,rotation:{z:0},position:{z:0}};Object.defineProperty(o,'name',{set(n){grabs[n]=o}});return o}`;
const rows=vm.runInNewContext(shim+src+';sectionStage(dim)',ctx);
for(const key of Object.keys(rows))if(/^(Blade|Vane) /.test(key)&&!key.endsWith(' 1'))delete rows[key];
process.stdout.write(JSON.stringify(rows));
