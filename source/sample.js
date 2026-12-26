const fs=require('fs'),data=require('./response.json'),model=require('./price.js')(data);
const samples=Array.from({length:10000},(_,i)=>model.draw(i)),modes=['redrawn','parent'],names=['labyrinth','mixing','transfer'];
const rows=['index,'+Object.keys(samples[0]).join(',')+','+modes.flatMap(k=>names.map(n=>k+'_'+n+'_K')).join(',')+',geometry'];
samples.forEach((p,i)=>rows.push([i,...Object.values(p),...modes.flatMap(k=>model.pair(k,model.datum+model.hair,p)),data.geometry].join(',')));
fs.writeFileSync(__dirname+'/engines.csv',rows.join('\n')+'\n');
const csv=['constraint,gap_mm,model,nominal_delta_K,minimum_K,p05_K,p95_K,maximum_K,geometry'];
const bands={};
function bounds(seed){
 let a=seed.sort((a,b)=>a-b);return [a[0],a[499],a[9499],a[9999]];
}
for(let k of modes){
 const rows=bands[k]=[];
 for(let g of [.08,.16,.24,.32,.4]){
  let q=model.pair(k,g),all=samples.map(p=>model.pair(k,g,p)),values=[];
  for(let i=0;i<3;i++){
   let b=bounds(all.map(a=>a[i]));values.push([q[i],...b]);
   csv.push([k,g,names[i],q[i],...b,data.geometry].join(','))
  }
  rows.push({g,values});
  if(g==.32)console.log(k,values);
 }
 let extras={};
 for(let [label,loss] of Object.entries({roughness:p=>p.rough,edge:p=>p.edge,housing:p=>.78*.01/.985})){
   extras[label]=bounds(samples.map(p=>model.balance(k,p.base+loss(p))-model.balance(k,p.base)))
 }
 bands[k+'extra']=extras
}
fs.writeFileSync(__dirname+'/bands.json',JSON.stringify(bands,null,1));
fs.writeFileSync(__dirname+'/hair.csv',csv.join('\n')+'\n');
