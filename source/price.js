// SI internally. Public gap gesture and CSV column in mm.
function experiment(input){
 const L=input.layout,dim=input.stage;
 const evalP=(x,a)=>a.reduceRight((v,c)=>v*x+c,0);
 function balance(kind,loss){
  const {cf,center,data}=input[kind];
  if(loss<data[0][1]-1e-10 || loss>data.at(-1)[1]+1e-10)throw Error('Outside the solved range');
  const diff=cf.slice(1).map((v,i)=>v*(i+1));
  let x=0;
  for(let i=0;i<8;i++){
   let r=evalP(x,cf)-loss;
   if(Math.abs(r)<1e-11)return center+50*x;
   x-=r/evalP(x,diff)
  }
  throw Error('Balance failed');
 }
 function draw(index){
  let seed=(index+13)^0x6D2B79F5;
  function U(){seed=(seed+0x6D2B79F5)|0;let t=Math.imul(seed^seed>>>15,1|seed);t^=t+Math.imul(t^t>>>7,61|t);return ((t^t>>>14)>>>0)/4294967296}
  function vary(lo,hi){return lo+(hi-lo)*U()}
  return {fraction:vary(.15,.55),cd:vary(.50,.86),jet:vary(.52,.84),slip:vary(.25,.90),transfer:vary(.5,2),base:vary(-.015,.015),rough:vary(0,.03),edge:vary(.0006,.005),leak:vary(.004,.016)}
 }
 const nominal={fraction:.35,cd:.65,jet:.68,slip:.575,transfer:1,base:0,rough:.015,edge:.0028,leak:.01};
 const datum=+(L.datum_gap*1e3).toFixed(6),hair=L.hair*1e3;
 function losses(kind,g,p){
  const n=L.fin_count,[T,,r,m,rho,dh]=input[kind].data[4],dp=(r-1)*L.pout*p.fraction,P=L.pout+dp;
  const S=P/L.pout, U=2*Math.PI*L.seal_radius*L.rpm/60;
  const factor=2*Math.PI*L.seal_radius*.001;
  function lab(c){
   const mu=1/Math.sqrt(1-(n-1)/n*c/(c+.02*dim.fin_pitch));
   return factor*c*p.cd*mu*P*Math.sqrt((1-S**-2)/((n+Math.log(S))*263*T));
  }
  const db=(lab(g)-lab(datum))/m;
  const dj=factor*(g-datum)*p.jet*Math.sqrt(2*rho*dp/n)/m;
  const de=.0031*(g-datum)/(.01*L.blade_height*1000)*p.transfer;
  return [db*.78/.985,dj*(.78+.5*(p.slip*U)**2/dh)/.985,de];
 }
 function pair(kind,g,p=nominal){
  const t=balance(kind,p.base)
  return losses(kind,g,p).map(v=>balance(kind,p.base+v)-t)
 }
 return {pair,losses,balance,datum,hair,draw,nominal};
}
if(typeof module!=='undefined')module.exports=experiment;
