// Use the same Three.js implementation as the host engine.
const canvas=document.querySelector('#machine');
const Vec=A,Geom=en,Attr=be,Group=Jn,Mesh=ae,Material=Ns,TAU=2*Math.PI;
const clamp=(x,l=0,h=1)=>Math.max(l,Math.min(h,x)), mix=(a,b,t)=>a+(b-a)*t;
const ease=(a,b,t)=>{let u=clamp((t-a)/(b-a));return u*u*(3-2*u)};
const vec=(...args)=>new Vec(...args);
function solid(points,index) {
 const g=new Geom;
 g.setAttribute('position',new Attr(new Float32Array(points),3));
 g.setIndex(index);
 g.computeVertexNormals();
 return g;
}
function shape(parent,geometry,material) {
 const m=new Mesh(geometry,material);m.receiveShadow=m.castShadow=true;parent.add(m);return m;
}
function witness(){
 const body=new Group;
 const suit=new Ei({color:'#506471'}),visor=suit;
 function sweep(rings,mat=suit,sign=1){
  const points=[],ids=[],steps=24;
  rings.forEach(([y,x,z,rx,rz],i)=>{
   for(let j=0;j<steps;j++){
    let f=j/steps*TAU,k=i*steps+j,kn=i*steps+(j+1)%steps;
    points.push(sign*x+rx*Math.cos(f),y,z+rz*Math.sin(f));
    if(i)ids.push(k-steps,k,kn,kn,kn-steps,k-steps)
   }});
  return shape(body,solid(points,ids),mat);
 }
 for(let s of [-1,1]){
  let stride=s*67;
  sweep([[0,135,stride+57,52,136],[17,135,stride+57,60,136],[45,135,stride+52,57,134],[73,135,stride+19,53,95],[100,135,stride,49,70],[148,135,stride,53,70],[189,129,stride,58,80],[330,123,stride-7,79,91],[438,132,stride,80,87],[487,130,stride+13,73,84],[528,128,stride+7,73,81],[574,120,stride,82,87],[758,106,stride,94,106],[861,94,stride,104,116],[961,85,stride,92,109],[1002,80,stride,3,3]],suit,s);
  sweep([[762,227,54,4,7],[787,233,50,18,40],[843,245,48,30,54],[897,251,48,32,41],[927,251,37,37,44],[1002,255,-3,52,65],[1104,254,-28,62,62],[1158,249,-43,52,63],[1267,230,-22,57,66],[1401,200,0,67,72],[1453,195,4,57,67],[1479,189,6,32,39],[1492,182,8,4,6]],suit,s)
 }
 sweep([[814,0,0,3,3],[842,0,0,145,109],[899,0,-10,187,132],[966,0,-10,191,132],[1032,0,-7,173,120],[1091,0,0,162,125],[1260,0,10,183,137],[1350,0,6,199,144],[1425,0,2,207,118],[1460,0,2,193,98],[1492,0,1,149,88],[1512,0,5,87,77],[1517,0,5,74,73],[1572,0,20,59,53],[1586,0,21,2,2]]);
 sweep([[1556,0,40,4,4],[1576,0,54,51,78],[1591,0,42,59,99],[1625,0,30,74,112],[1656,0,17,84,121],[1665,0,15,84,108],[1697,0,14,89,112],[1747,0,12,80,107],[1773,0,11,59,84],[1792,0,11,38,56],[1800,0,11,.1,.1]],visor);
 return body;
}
async function exhibit(){
 const packed=parentData.pack,n=parentData.n;
 packed.ids??={length:n};const raw=await ph(packed);
 const facts={at:parentData.at,ex:Array.from({length:n},(_,i)=>parentData.ex.slice(3*i,3*i+3))};
 const engine=mh(canvas,raw,packed,facts,true),scene=engine.scene,cam=engine.cam;
 engine.floor.visible=false;
 const human=witness();scene.add(human);
 const bounds=engine.all.getSize(vec()),center=engine.C.clone(),personPos=vec(907,engine.all.min.y,-535);
 human.position.copy(personPos);
 human.rotation.y=-.65;
 const state={open:0,macro:0,gap:layout.datum_gap*1000,angle:0};
 let pending=0,cancel=0;
 function update(){
  pending=0;
  const s=state.open;
  const az=.54+state.angle+s*.53;
  const focus=center.clone().add(vec(cam.aspect<.96?215:-190,-80,20));
  const span=Math.max(bounds.y*1.27,2375/cam.aspect)*mix(1,2.75,s);
  const dist=span*.5/Math.tan(cam.fov*Math.PI/360);
  const view=vec(Math.sin(az),.22,Math.cos(az)).normalize();
  cam.position.copy(focus).addScaledVector(view,dist);cam.lookAt(focus);
  engine.U.uPull.value=s;engine.U.uSpread.value=1;
  human.visible=s<.44;human.position.copy(personPos).addScaledVector(vec(3800,0,-1200),s);
  engine.draw();
 }
 function refresh(){if(!pending)pending=requestAnimationFrame(update)}
 function set(obj){
  Object.assign(state,obj);
  state.open=clamp(state.open);state.macro=clamp(state.macro);state.gap=clamp(state.gap,0,.4);
  refresh();dispatchEvent(new CustomEvent('wheelchange',{detail:{...state}}));
 }
 function go(obj,ms=660){
  let before={...state},t=performance.now(),stamp=++cancel;
  function f(now){if(stamp!==cancel)return;let u=ease(0,ms,now-t);let out={};for(let k in obj)out[k]=mix(before[k],obj[k],u);set(out);if(u<1)requestAnimationFrame(f)}
  requestAnimationFrame(f);
 }
 let p;
 canvas.addEventListener('pointerdown',e=>{++cancel;canvas.setPointerCapture(e.pointerId);p=[e.clientX,e.clientY,{...state}]});
 canvas.addEventListener('pointermove',e=>{
  if(!p)return;
  let [x,y,q]=p,dx=e.clientX-x,dy=e.clientY-y;
  if(q.macro>.7)set({gap:q.gap-dy*.001});
  else set({open:q.open+(dx-dy)/Math.min(innerWidth*.47,innerHeight*.62)});
 });
 canvas.addEventListener('lostpointercapture',()=>{p=null});
 let lastSize;function size(){const k=canvas.clientWidth+":"+canvas.clientHeight;if(lastSize===k)return;lastSize=k;engine.size(canvas.clientWidth,canvas.clientHeight);refresh()}
 new ResizeObserver(size).observe(canvas);size();
 window.wheel={engine,state,set,goto:go,draw:update};
 dispatchEvent(new CustomEvent('wheelready'));
}
exhibit().catch(e=>{console.error(e);let f=document.querySelector('#machine_error');f.hidden=false;f.textContent='The engine needs WebGL2. '+e.message;dispatchEvent(new CustomEvent('wheelerror',{detail:e.message}))});
