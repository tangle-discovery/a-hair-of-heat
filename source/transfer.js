// Whole efficiency losses from the matched reports. One debit per comparison.
const fs=require('fs'),m=require('./price.js')(require('./response.json'))
const record=name=>fs.readFileSync(__dirname+'/'+name+'/progress.md','utf8')
const h=x=>record(x).match(/SHA-256 is ([0-9a-f]{64})/)[1]
const log=['solver,input_generator_sha256,cells,loss_points,original_throat_K,redrawn_K']
function add(k,n,d){
 const v=['parent','redrawn'].map(a=>m.balance(a,d*.01)-m.balance(a,0))
 log.push([k,h(k),n,d,...v].join(','))
}
for(const row of record('stage').split('\n')){
 if(/^\|[0-9]+,[0-9]{3}\|/.test(row)&&row.includes('−')){
   const a=row.split('|')
   if(a[3].startsWith('−'))add('stage',a[1].replaceAll(',',''),+a[3].slice(1))
 }
}
for(const row of record('seal').split('\n')){
 const a=row.split('|')
 if(a.length===7&&['2525','5798','13191'].includes(a[1]))add('seal',a[1],+a[4])
}
if(log.length!==7)throw Error(log.join('\n'))
fs.writeFileSync(__dirname+'/transfer.csv',log.join('\n')+'\n')
const rows=record('seal').split('\n').map(v=>v.trim().split(/\s+/))
const flow=rows.filter(a=>/^g\d+n\d/.test(a[0])&&a.length===16&&+a[1]<50)
if(flow.length!==19)throw Error('Missing seal results '+flow.length)
const byName=Object.fromEntries(flow.map(x=>[x[0],x]))
const price=(k,a,b)=>m.balance(k,(b-a)/100)-m.balance(k,0)
const out=['case,baseline,gap_m,mass_kg_s,rotor_kW,points,extra_points,original_throat_K,redrawn_K,input_generator_sha256']
for(const row of flow){
 let [,micron,family]=row[0].match(/^g(\d+)(n.*)$/)
 let base=byName['g240'+family]
 const a=+base.at(-1),b=+row.at(-1)
 out.push([row[0],base[0],micron/1e6,row[1],row[5],b,b-a,price('parent',a,b),price('redrawn',a,b),h('seal')].join(','))
}
fs.writeFileSync(__dirname+'/seal/rematch.csv',out.join('\n')+'\n')
