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
 const suit=new Material({color:'#586369',roughness:.67,metalness:.63}),visor=suit;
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
 const cover=document.getElementById('machineCover');
 if(cover){
  // Allow a browser paint even when this page lives in a sealed local frame.
  await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
 }

 const packed=parentData.pack,n=parentData.n;
 packed.ids??={length:n};const raw=await ph(packed);
 const facts={at:parentData.at,ex:Array.from({length:n},(_,i)=>parentData.ex.slice(3*i,3*i+3))};
 const engine=mh(canvas,raw,packed,facts,true),scene=engine.scene,cam=engine.cam;
 engine.floor.visible=false;
 const human=witness();scene.add(human);
 const bounds=engine.all.getSize(vec()),center=engine.C.clone(),personPos=vec(1007,engine.all.min.y,-592);
 human.position.copy(personPos);
 human.rotation.y=-.29;human.scale.set(.9,1,.87);
 const state={open:window.skipEngine?1:0,macro:0,gap:layout.datum_gap*1000,angle:0};
 let pending=0,cancel=0;
 const stage=sectionStage(sectionDimensions);
 scene.add(stage.assembly);
 const origin=engine.all.getCenter(vec()),sun=engine.sun;
 const stageFocus=vec(0,0,-27);
 const project=(u,v,w)=>{let p=vec(u,v,w).project(cam);return [(1+p.x)*.5*canvas.clientWidth,(1-p.y)*.5*canvas.clientHeight]};
 // Each extent follows the same cubic schedule as the original geometry shader.
 // Compute the supporting planes of the perspective frustum at this exact pose.
 const hulls=Array.from({length:n},(_,i)=>engine.box(i));
 // Component 441 in the parent packing is the oxygen turbine wheel.
 const gl=engine.r.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');
 const software=ext&&/swiftshader|llvmpipe|software rasterizer/i.test(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL));
 const moving=document.createElement('div'),locator=document.createElement('button');
 moving.id='travel';moving.hidden=true;
 canvas.insertAdjacentElement('afterend',moving);
 locator.id='wheelSite';locator.hidden=true;locator.type='button';
 locator.setAttribute('aria-label','Open the oxygen turbine');
 locator.innerHTML='<i></i><span>Oxygen turbine</span>';
 moving.insertAdjacentElement('afterend',locator);
 locator.onclick=()=>{if(typeof change==='function')change('stage');else set({open:1})};
 const poses=software&&!window.captureFrames?previewFrames.map(([x,y,data])=>{
  const img=new Image();img.alt='';img.src='data:image/webp;base64,'+data;
  img.hidden=true;moving.append(img);return {img,x,y}
 }):[];
 let shown=null,quick=false;
 function pointLabel(x,y){
  locator.style.left=x+'px';locator.style.top=y+'px';
  locator.classList.toggle('left',x>innerWidth*.70);
  locator.classList.toggle('top',y<innerHeight*.30);
  locator.hidden=state.open<=.018||state.open>=.866||inspection.zoom!==1||window.captureFrames;
 }
 function previewPull(){
  const j=Math.round(clamp(state.open/.78)*24),a=poses[j];
  if(!a||!a.img.naturalWidth)return false;
  if(shown!==a){if(shown)shown.img.hidden=true;shown=a;a.img.hidden=false}
  const narrow=innerWidth<=innerHeight;
  const size=narrow?Math.min(innerWidth*.912,innerHeight*.607):Math.min(innerWidth*.612,innerHeight*.894);
  moving.hidden=false;
  pointLabel(innerWidth*(narrow ? .5 : .658)+size*a.x/640,innerHeight*(narrow ? .5635 : .495)+size*a.y/640);
  return true;
 }
 function locate(ex){
  const m=engine.move,k=441*4,v=hulls[441].getCenter(vec());
  const t=(1-m[k+3])*.69,f=ease(t,t+.31,ex);
  pointLabel(...project(v.x+f*m[k],v.y+f*m[k+1],v.z+f*m[k+2]));
 }
 const witnessBox=new Ie().setFromObject(human);
 const inspection={zoom:1,x:0,y:0};
 function limits(ex,image,portrait,width,height){
  const region=portrait?[.044,.956,.26,.867]:[.352,.964,.048,.942];
  const [left,right,top,bottom]=region;
  const tx=vec().crossVectors(vec(0,1,0),image).normalize();
  const ty=vec().crossVectors(image,tx);
  const slope=Math.tan(cam.fov*Math.PI/360);
  const kx=slope*(right-left)*width/height,ky=slope*(bottom-top);
  const planes=[tx.clone().addScaledVector(image,kx),tx.clone().negate().addScaledVector(image,kx),
   ty.clone().addScaledVector(image,ky),ty.clone().negate().addScaledVector(image,ky)];
  const high=[-Infinity,-Infinity,-Infinity,-Infinity];
  function support(box,dx,dy,dz){
   const lo=box.min,hi=box.max;
   for(let j=0;j<4;j++){
    const a=planes[j];
    const dot=a.x*((a.x>=0?hi.x:lo.x)+dx)+a.y*((a.y>=0?hi.y:lo.y)+dy)+a.z*((a.z>=0?hi.z:lo.z)+dz);
    high[j]=Math.max(high[j],dot);
   }
  }
  const motion=engine.move;
  for(let i=0;i<n;i++){
   const j=i*4,t=(1-motion[j+3])*.69,u=ease(t,t+.31,ex);
   support(hulls[i],motion[j]*u,motion[j+1]*u,motion[j+2]*u);
  }
  const fade=ease(.035,.28,ex);
  if(fade<1)support(witnessBox,-personPos.x*fade,0,-personPos.z*fade);
  const d=Math.max((high[0]+high[1])/(2*kx),(high[2]+high[3])/(2*ky))+2;
  return {look:tx.multiplyScalar((high[0]-high[1])*.5).addScaledVector(ty,(high[2]-high[3])*.5),
    dx:(left+right-1)*width*.5,dy:(top+bottom-1)*height*.5,span:2*d*slope,region};
 }
 let shadowMode=-1;
 function afterFirstFrame(){
  if(!cover)return;
  const gl=engine.r.getContext();
  const sync=gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE,0);
  gl.flush();
  function show(){
   if(sync&&gl.clientWaitSync(sync,0,0)===gl.TIMEOUT_EXPIRED){
    requestAnimationFrame(show);return;
   }
   if(sync)gl.deleteSync(sync);
   cover.style.opacity='0';
   cover.addEventListener('transitionend',()=>cover.remove(),{once:true});
  }
  requestAnimationFrame(show);
 }
 addEventListener('wheeldrawn',afterFirstFrame,{once:true});
 function update(){
  if(pending)cancelAnimationFrame(pending);
  pending=0;
  if(quick&&previewPull())return;
  const s=state.open,macro=state.macro,zoom=ease(.866,1,s),ex=clamp(s/.78);
  let onStage=s>=.866;
  let image,look,span,shiftX=0,shiftY=0;
  const aspect=cam.aspect,narrow=aspect<=1,az=.54+state.angle+ex*.39;
  const wheelView=vec(-.94,.4,1).normalize();
  engine.main.visible=!onStage;stage.assembly.visible=onStage;
  engine.U.uPull.value=ex;engine.U.uSpread.value=1;
  human.visible=ex<.035;
  if(!onStage){
   image=vec(Math.sin(az),.2,Math.cos(az)).normalize();
   const fit=limits(ex,image,narrow,canvas.clientWidth,canvas.clientHeight);
   look=fit.look;span=fit.span;shiftX=fit.dx;shiftY=fit.dy;
   inspection.frame=fit.region;
   engine.effect.rad.value=engine.L*.03;
   cam.near=engine.L*.01;cam.far=engine.L*30;
  }else{
   stage.stator.position.z=-58*(1-ease(.05,.65,macro));
   stage.setGap(state.gap);stage.hair.visible=stage.hair.visible&&macro>.35;
   image=wheelView.clone().lerp(vec(-1,.012,.35).normalize(),ease(0,.85,macro)).normalize();
   image.applyAxisAngle(vec(0,1,0),state.angle*(1-macro));
   const close=Math.max(.83,.78/aspect);
   const wide=Math.max(narrow?488:326,narrow?346/aspect:440/aspect)*mix(1.07,1,zoom);
   span=wide*Math.pow(close/wide,macro);
   const height=layout.seal_radius*1000+.137;
   const focus=stageFocus.clone().lerp(vec(0,height,0),1-Math.pow(1-macro,5.9));
   let side=vec().crossVectors(vec(0,1,0),image).normalize();
   look=focus.addScaledVector(side,narrow?0:-mix(.157,.095,ease(0,.42,macro))*span*aspect);
   inspection.frame=null;
   engine.effect.rad.value=span*.046;
   cam.near=span*.24;cam.far=Math.max(600,span*9);
  }
  canvas.style.maskImage=inspection.zoom<=1?'none':narrow?
   'linear-gradient(to bottom,transparent 24%,black 28%,black 85%,transparent 89%)':
   'linear-gradient(to right,transparent 34%,black 38%)';
  cam.zoom=inspection.zoom;engine.frame(shiftX+inspection.x,shiftY+inspection.y);
  const dist=span*.5/Math.tan(cam.fov*Math.PI/360);
  cam.position.copy(look).addScaledVector(image,dist);cam.lookAt(look);cam.updateProjectionMatrix();cam.updateMatrixWorld(true);
  let mode=onStage?macro>.68?2:1:s===0?0:3;
  if(mode!==shadowMode){
   const centerLight=mode===2?vec(0,126,0):onStage?stageFocus:origin;
   const radius=mode===2?9:onStage?260:engine.L*1.12;
   let camLight=sun.shadow.camera;
   camLight.left=camLight.bottom=-radius*.72;camLight.right=camLight.top=radius*.72;
   camLight.far=radius*3;camLight.near=radius*.05;camLight.updateProjectionMatrix();
   sun.position.copy(centerLight).addScaledVector(onStage?vec(-.73,.81,.58):vec(.42,1,.55),radius);
   sun.target.position.copy(centerLight);
   sun.shadow.normalBias=radius*.00042;sun.shadow.bias=-.00054;
   engine.r.shadowMap.needsUpdate=true;shadowMode=mode;
  }
  engine.draw();
  moving.hidden=true;locate(ex);
  dispatchEvent(new CustomEvent('wheeldrawn',{detail:{...state}}));
 }
 function refresh(){if(!pending)pending=requestAnimationFrame(update)}
 function set(obj){
  if(obj.open!==undefined||obj.macro!==undefined)resetZoom();
  Object.assign(state,obj);
  state.open=clamp(state.open);state.macro=clamp(state.macro);state.gap=clamp(state.gap,0,.4);
  refresh();dispatchEvent(new CustomEvent('wheelchange',{detail:{...state}}));
 }
 function go(obj,ms=660){
  let before={...state},t=performance.now(),stamp=++cancel;
  function f(now){if(stamp!==cancel)return;let u=ease(0,ms,now-t);let out={};for(let k in obj)out[k]=mix(before[k],obj[k],u);set(out);if(u<1)requestAnimationFrame(f)}
  requestAnimationFrame(f);
 }
 function gapPosition(mm){return project(0,layout.seal_radius*1000+mm,0)[1]}
 function gapValue(y){
  let l=0,r=.4;
  if(y<=gapPosition(r))return r;
  if(y>=gapPosition(0))return 0;
  for(let i=0;i<16;i++){
   let m=.5*(l+r);
   if(gapPosition(m)>y)l=m;
   else r=m;
  }
  return Math.round((l+r)*5000)/10000;
 }
 // Inspection is separate from the default framing. Magnify around the
 // pointer, then return to a complete view on double click or zoom-out.
 let p,pinch;
 const pointers=new Map();
 function zoomAt(scale,anchorX,anchorY,panX=0,panY=0){
  const factor=scale<1.001?1:clamp(scale,1,6),k=factor/inspection.zoom;
  const [cx,cy]=inspection.frame?(canvas.clientWidth>canvas.clientHeight?[.658,.495]:[.5,.5635]):[.5,.5];
  function axis(a,v,d,c,w){
   return clamp(d+(1-k)*(a-c*w)+v*k,-w*(factor-1)*.85,w*(factor-1)*.85);
  }
  inspection.x=axis(anchorX,inspection.x,panX,cx,canvas.clientWidth);
  inspection.y=axis(anchorY,inspection.y,panY,cy,canvas.clientHeight);
  inspection.zoom=factor;
  refresh();
 }
 function resetZoom(){
  inspection.zoom=1;inspection.x=inspection.y=0;
 }
 function gesture(){
  const [a,b]=Array.from(pointers.values());
  return {x:(a[0]+b[0])/2,y:(a[1]+b[1])/2,span:Math.max(1,Math.hypot(a[0]-b[0],a[1]-b[1]))};
 }
 canvas.addEventListener('wheel',e=>{
  if(state.macro>.7)return;
  e.preventDefault();
  ++cancel;
  let delta=e.deltaY*(e.deltaMode===1?15:e.deltaMode===2?200:1);
  zoomAt(inspection.zoom*Math.exp(clamp(-delta*.0026,-.62,.62)),e.clientX,e.clientY);
 },{passive:false});
 canvas.addEventListener('dblclick',()=>{resetZoom();refresh()});
 canvas.addEventListener('pointerdown',e=>{
  ++cancel;canvas.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId,[e.clientX,e.clientY]);
  if(pointers.size===1)p=[e.clientX,e.clientY,{...state}];
  if(pointers.size===2){quick=false;p=null;pinch=gesture()}
 });
 canvas.addEventListener('pointermove',e=>{
  if(!pointers.has(e.pointerId))return;
  pointers.set(e.pointerId,[e.clientX,e.clientY]);
  if(pinch&&pointers.size>=2){
   let g=gesture();
   if(state.macro<=.7)zoomAt(inspection.zoom*g.span/pinch.span,pinch.x,pinch.y,g.x-pinch.x,g.y-pinch.y);
   pinch=g; return;
  }
  if(!p)return;
  let [x,y,q]=p,dx=e.clientX-x,dy=e.clientY-y;
  if(q.macro>.7)set({gap:gapValue(gapPosition(q.gap)+dy)});
  else if(inspection.zoom>1){
   zoomAt(inspection.zoom,x,y,dx,dy);p[0]=e.clientX;p[1]=e.clientY;
  }else{
   quick=poses.length>0&&q.angle===0;
   set({open:q.open+(dx-dy)/Math.min(innerWidth*.47,innerHeight*.62)});
  }
 });
 function release(e){
  if(quick){quick=false;refresh()}
  pointers.delete(e.pointerId);p=null;if(pointers.size<2)pinch=null;
 }
 for(const kind of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(kind,release);
 let lastSize;function size(){const k=canvas.clientWidth+":"+canvas.clientHeight;if(lastSize===k)return;lastSize=k;resetZoom();engine.size(canvas.clientWidth,canvas.clientHeight);refresh()}
 new ResizeObserver(size).observe(canvas);size();
 window.wheel={engine,state,inspection,set,goto:go,draw:update,stage,exportMesh:stage.exportMesh,project,targets:()=>stage.targets(project),faults(obj){stage.faults(obj);refresh()}};
 dispatchEvent(new CustomEvent('wheelready'));
}
exhibit().catch(e=>{console.error(e);document.getElementById("machineCover")?.remove();let f=document.querySelector('#machine_error');f.hidden=false;f.textContent='The engine needs WebGL2. '+e.message;dispatchEvent(new CustomEvent('wheelerror',{detail:e.message}))});
