// The rotational axis is Z. All dimensions are millimetres.
function sectionStage(dim) {
 const assembly=new Group,stator=new Group,rotor=new Group,seal=new Group;
 assembly.add(stator,rotor,seal);
 const w=layout.blade_height*1000,h=layout.radius*1000-w/2,b=h+w;
 const R=layout.seal_radius*1000,S=R-dim.fin_height;
 // The surface direction uses cylindrical coordinates so marks follow the part.
 function metal(name,color,roughness,metalness=1,mark=0){
  const m=new Material({color,roughness,metalness});m.name=name;
  m.onBeforeCompile=s=>{
   const cut=name==='hair',foil=name==='rotor blade'||name==='stator vane';
   s.vertexShader='varying vec3 vLocal;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvLocal=position;');
   s.fragmentShader=`varying vec3 vLocal;
   float ran(float s){return fract(sin(mod(s,2000.)*.31926)*4919.3151);}
   float smoothNoise(float f){float q=floor(f);return mix(ran(q),ran(q+1.),smoothstep(0.,1.,fract(f)));}
   float marks(float f){
    float w=fwidth(f);return (smoothNoise(f)*2.-1.)*(1.-smoothstep(.32,1.24,w));}
   `+s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
    float radius=length(vLocal.xy), sheet=vLocal.z;
    float phi=atan(vLocal.y,vLocal.x);
    float cutFace=1.-smoothstep(.0005,.002,abs(vLocal.x));
    float grain=${mark===1?'radius + .005 * sheet':mark===2?'sheet + .005 * radius':'radius + .08 * sheet'};
    grain=mix(grain,radius+.024*sheet,cutFace);
    float ax=phi*radius;
    float grainA=grain + .003 * sin(ax*2. + .05*grain);
    float micro = marks(grainA*400.+.4*sin(ax*19.));
    float fine = marks(grainA*112.+.1*micro);
    float turn = marks(grainA*20.+.07*fine);
    float lay = marks(grainA*3.+.06*turn);
    float tool=.32*micro+.14*fine+.045*turn+.019*lay;
    float longRoll=.5*sin(grain*.55+.2*sin(ax*.52))+.3*cos(grain*.73-ax*.27);
    roughnessFactor=clamp(roughnessFactor*(1.+.56*tool+.035*longRoll)+.09*cutFace,.112,.74);
    diffuseColor.rgb*=1.+.2*tool+.01*longRoll;
    ${cut?`
     float fibril=atan(sheet,radius-${R+layout.hair*500+.00025});
     float ridge=sin(fibril*4.+2.*ax);
     float hairs=marks(fibril*9.+ridge*.1);
     float scale=marks(ax*94.+.6*ridge);
     float end=1.-smoothstep(-.047,-.041,vLocal.x);
     float edge=length(vec2(sheet,radius-${R+layout.hair*500+.00025}))/${layout.hair*500};
     diffuseColor.rgb*=mix(1.+.24*hairs+.16*scale,.70+.42*smoothstep(.18,.95,edge)+.05*hairs+.03*tool,end);
     roughnessFactor=mix(.39+.045*scale,.65,end);
    `:` `}
   `).replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    // Rough turned surfaces break a strip-light highlight into narrow changing bands.
    vec3 tangentGrad=dFdx(grain)*dFdx(-vViewPosition)+dFdy(grain)*dFdy(-vViewPosition);
    tangentGrad=tangentGrad-normal*dot(normal,tangentGrad);
    normal=normalize(normal+tangentGrad/(length(tangentGrad)+.000000001)*(.046*tool+.0015*longRoll));
   `).replace('#include <opaque_fragment>',`
    ${foil?`
      float wall=min(radius-${h.toFixed(4)},${b.toFixed(4)}-radius);
      float edgeDistance=min(sheet - ${(name==='rotor blade'?dim.rotor[0]:dim.vane[0]).toFixed(4)},${(name==='rotor blade'?dim.rotor[1]:dim.vane[1]).toFixed(4)}-sheet);
      float shadeWall=.6+.4*smoothstep(0.,10.,max(0.,wall));
      outgoingLight*=shadeWall*(1.-.70*smoothstep(.5,10.,edgeDistance));
    `:` `}
    ${name==='bronze' || name==='polished edge'?`
      outgoingLight*=mix(.046,1.,exp(-3.1*abs(vLocal.x)));
    `:` `}
    #include <opaque_fragment>
   `);
  };
  m.customProgramCacheKey=()=>'grain_'+name+'_'+mark;
  return m;
 }
 const stock=metal('satin nickel','#adb0af',.31,1,1);
 const ground=metal('ground nickel','#caced0',.25,1,2);
 const polished=metal('polished edge','#d4d8da',.22,1,2);
 const ring=metal('housing','#898f92',.37,.98,1);
 const bronze=metal('bronze','#ce914f',.3,.95,2);
 const dark=metal('shadowed steel','#5b6369',.33);
 const silver=metal('silver','#e0e2e2',.21);
 const chestnut=metal('hair','#954422',.39,.04);
 const bladeMat=metal('rotor blade','#bac0c6',.29,1,1),statorMat=metal('stator vane','#b9b7b0',.31,1,1);
 const byName={};
 function add(g,n,geo,mat){
  const o=shape(g,geo,mat);o.name=n;byName[n]=o;return o;
 }
 // Trim each profile corner and replace it by a circular tangent arc.
 function smooth(p){
  const arc=[];
  const sub=(a,b)=>[a[0]-b[0],a[1]-b[1]],len=a=>Math.hypot(...a);
  p.forEach(([x,y,d],i)=>{
   if(!d){arc.push([x,y]);return}
   let a=sub(p[(i+p.length-1)%p.length],[x,y]),b=sub(p[(i+1)%p.length],[x,y]);
   let l=len(a),r=len(b);a=a.map(q=>q/l);b=b.map(q=>q/r);
   let theta=Math.acos(clamp(a[0]*b[0]+a[1]*b[1],-1,1))/2;
   let q=Math.min(d/Math.tan(theta),l*.49,r*.49);
   let radius=q*Math.tan(theta);
   let delta=(a[1]*b[0]-a[0]*b[1])>0?1:-1;
   let cx=x+q*a[0]+delta*a[1]*radius,cy=y+q*a[1]-delta*a[0]*radius;
   let t0=Math.atan2(y+q*a[1]-cy,x+q*a[0]-cx);
   for(let j=0;j<=4;j++){
    let t=t0+delta*(Math.PI-theta*2)*j/4;
    arc.push([cx+radius*Math.cos(t),cy+radius*Math.sin(t)])
   }
  }); return arc;
 }
 function triangulate(p){
  let active=p.map((_,i)=>i),faces=[];
  function cross(i,j,k){
   let a=p[i],b=p[j],c=p[k];return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
  }
  while(active.length>2){
   let l=active.length,found=false;
   for(let i=0;i<l;i++){
    let a=active[(i+l-1)%l],b=active[i],c=active[(i+1)%l];
    if(cross(a,b,c)<1e-11)continue;
    if(active.some(k=>k!==a&&k!==b&&k!==c&&cross(a,b,k)>=-1e-11&&cross(b,c,k)>=-1e-11&&cross(c,a,k)>=-1e-11))continue;
    active.splice(i,1);faces.push([a,b,c]);found=true;break;
   }
   if(!found)throw Error("Non-simple cross-section");
  }
  return faces;
 }
 function lathe(profile,a=0,end=TAU,steps=160){
  let p=smooth(profile),m=p.length,closed=end-a>TAU-.0001;
  let area=p.reduce((s,[x,y],i)=>s+x*p[(i+1)%m][1]-y*p[(i+1)%m][0],0);
  if(area<0)p.reverse();
  let points=[],faces=[];
  function sample(q){
   let c=Math.cos(q),s=Math.sin(q);
   for(const [r,z] of p)points.push(r*c,r*s,z);
  }
  for(let j=0;j<steps;j++){
   sample(mix(a,end,j/steps));
   let st=m*j,nt=closed?m*((j+1)%steps):st+m;
   for(let i=0;i<m;i++){
    let k=(i+1)%m;
    faces.push(st+i,nt+i,nt+k,st+i,nt+k,st+k);
   }
  }
  if(!closed){
   sample(end);
   let first=points.length/3,last=first+m;
   sample(a);sample(end);
   for(let [u,v,w] of triangulate(p))faces.push(first+u,first+v,first+w,last+u,last+w,last+v);
  }
  return solid(points,faces)
 }
 function annulus(parent,name,mat,r0,r1,z0,z1,f=.25,start=0,end=TAU,steps=160){
  return add(parent,name,lathe([[r0,z0,f],[r1,z0,f],[r1,z1,f],[r0,z1,f]],start,end,steps),mat);
 }
 const [A0,A1]=dim.rotor,[B0,B1]=dim.vane,shaft=dim.shaft_r;
 // Smooth, hollow web is one continuous solid of revolution.
 let face=[[shaft,-18,.42],[shaft+8,-18,.55],[shaft+11,-14,1.6],[shaft+15,-10,2.4],[h-19,-6.2,2],[h-10,-7.4,1.6],[h-8,A0,.75],[h,A0,.4],[h,A1,.4],[h-7.5,A1,.68],[h-10,7.5,1.65],[h-16,6.4,1.6],[shaft+18,8.8,2.3],[shaft+14,10.5,1.8],[shaft+10,15,1.2],[shaft+10,17,.4],[shaft,17,.53]];
 add(rotor,'Disc',lathe(face),stock);
 annulus(rotor,'Hub collar',polished,shaft+.25,shaft+9.8,17,18.35,.24);
 annulus(rotor,'Hub shoulder',ground,shaft+1.5,shaft+8.5,18.35,21,.34);
 annulus(rotor,'Hub seat',dark,shaft+2.5,shaft+6.5,21,21.9,.4);
 annulus(stator,'Nozzle hub',ring,h-13,h,B0,B1,.6);
 annulus(stator,'Nozzle hub lip',ground,h-15.7,h-13,B0-1.5,B1+1.5,.4);
 annulus(stator,'Nozzle band',stock,b,b+5.5,B0,B1,.52);
 annulus(stator,'Nozzle band step',ground,b+5.5,b+8.8,B0+1.25,B0+4.5,.46);
 annulus(stator,'Nozzle band shoulder',ground,b+5.5,b+8.8,B1-4.5,B1-1.25,.46);
 // Camber and round nose/tail lofted through a twisted annular span.
 function vane(isRotor){
  let parts=[],index=[],rows=[],m=56;
  let [z0,z1]=isRotor?dim.rotor:dim.vane;
  const fillet=isRotor?.84:.92;
  for(let i=0;i<6;i++){
   const a=i/5*Math.PI*.5;
   rows.push([h+fillet*(1-Math.cos(a)),fillet*(1-Math.sin(a))]);
  }
  for(let i=1;i<6;i++)rows.push([mix(h+fillet,b-fillet,i/6),0]);
  for(let i=5;i>=0;i--)rows.push([b-(rows[i][0]-h),rows[i][1]]);

  rows.forEach(([r,flare],j)=>{
   let u=(r-h)/(b-h),s=u-.5;
   for(let i=0;i<m;i++){
    let a=i*TAU/m,t=(1-Math.cos(a))*.5;
    let axial=mix(z0+1,z1-1,t)-Math.cos(a)*flare;
    let offset=isRotor?-3+22*t-25*t*t:-6+1.7*t+10*t*t;
    offset+=s*(t-.5)*(isRotor?4:-2.4);
    const thick=(isRotor?2.07:2.83)*(1-.22*s)*(1.45-.98*t);
    let v=offset-Math.sin(a)*(thick+flare);
    let ang=v/r;
    parts.push(r*Math.cos(ang),r*Math.sin(ang),axial);

    if(j){
     let k=j*m+i,n=j*m+(i+1)%m;
     index.push(k-m,k,n,k-m,n,n-m);
    }
   }
  });
  let last=m*(rows.length-1);
  // Each end follows its own twist. Short strips keep the closing skin
  // on the cylinder and prevent a root diagonal cutting across the tip.
  const base=parts.length/3;
  parts.push(...parts.slice(0,3*m),...parts.slice(3*last,3*(last+m)));
  const close=(a,b,c)=>index.push(base+a,base+b,base+c,base+m+a,base+m+c,base+m+b);
  for(let i=0;i<m/2;i++){
    const j=(m-i)%m,k=m-i-1;
    if(i)close(i,i+1,j);
    if(k!==i+1)close(i+1,k,j);
  }
  const skin=solid(parts,index),normal=skin.attributes.normal;
  for(let i=base;i<base+2*m;i++){
    const r=i<base+m?-h:b;
    normal.setXYZ(i,parts[i*3]/r,parts[i*3+1]/r,0);
  }
  return skin
 }
 const pattern=(count,g,name,geo,mat)=>{
  for(let i=0;i<count;i++)add(g,name+' '+(i+1),geo,mat).rotation.z=TAU*i/count;
 };
 pattern(layout.blade_count,rotor,'Blade',vane(true),bladeMat);
 pattern(layout.vane_count,stator,'Vane',vane(false),statorMat);
 // Front sector removed through the seal. The section at +Y cuts all three teeth.
 const top=TAU*.25,start=-TAU*.48;
 annulus(rotor,'Shroud',ground,b,S,A0,A1,.22,start,top,228);
 const tip=dim.fin_crest/2;
 for(let j=0;j<layout.fin_count;j++){
  let axial=(j-(layout.fin_count-1)*.5)*dim.fin_pitch;
  const fin=lathe([[S,-.65,.1],[S+.23,-.46,.16],[R,-tip,.021],[R,tip,.021],[S+.23,.46,.16],[S,.65,.1]],start,top,228);
  add(rotor,'Fin '+(j+1),fin,polished).position.z=axial;
 }
 const bore=dim.housing_plus_gap[0],OD=dim.housing_plus_gap[1];
 const deck=[[bore+1.3,-12,.28],[OD-2,-12,.25],[OD,-10.3,.48],[OD,-9.1,.21],[OD-1,-8.75,.16],[OD-1,-7.3,.12],[OD,-6.9,.14],[OD,7.1,.22],[OD-1,7.45,.16],[OD-1,8.5,.16],[OD,8.85,.28],[OD,10,.5],[OD-2,12,.28],[bore+1.3,12,.22]];
 add(seal,'Ring',lathe(deck,start+.15,top,192),ring);
 annulus(seal,'Liner',bronze,bore,bore+1.3,-11.68,11.68,.068,start+.15,top,192);
 const hairRadius=layout.hair*500;
 const hair=add(rotor,'Hair',lathe(Array.from({length:64},(_,i)=>[R+hairRadius+hairRadius*Math.cos(TAU*i/64),hairRadius*Math.sin(TAU*i/64)]),top-.068,top+.0004,96),chestnut);
 const hairAttr=hair.geometry.attributes.position;
 for(let i=0;i<hairAttr.count;i++){
  const px=hairAttr.getX(i),py=hairAttr.getY(i);
  if(px<-.047)hairAttr.setX(i,px+.07*(py-R-hairRadius)+.0003*Math.sin(py*1250));
 }
 hair.geometry.computeVertexNormals();
 
 hair.visible=false;
 function setGap(mm){seal.scale.x=seal.scale.y=(R+mm)/R;hair.visible=mm>=2*hairRadius;}
 // Defects appear only on one selected example. Colours illustrate wear, not temperature.
 const affected={rough:byName['Blade 19'],edge:byName['Vane 17'],leak:byName.Ring};
 const severity={rough:{value:0},edge:{value:0},leak:{value:0}};
 const edgeVane=affected.edge;
 edgeVane.geometry=edgeVane.geometry.clone();
 const edgeAttr=edgeVane.geometry.attributes.position,edgeClean=edgeAttr.array.slice();
 for (const [k,o] of Object.entries(affected)){
  const m=o.material.clone(),base=o.material;
  m.name=base.name;
  m.customProgramCacheKey=()=>base.customProgramCacheKey()+'_'+k;
  m.onBeforeCompile=s=>{
   base.onBeforeCompile(s);
   s.uniforms.severity=severity[k];
   let patch=k==='rough'?`
    float scratches=marks(radius*3.+.13*sheet)*.5+.5;
    float strip=.4+.6*scratches;
    float strength=severity*smoothstep(0.,4.,wall);
    outgoingLight=mix(outgoingLight,vec3(.22,.138,.071)*strip+outgoingLight*.18,strength);
   `:k==='edge'?`
    float edgeBand=severity*smoothstep(-21.,-15.,sheet);
    outgoingLight=mix(outgoingLight,vec3(.6,.31,.09)*(.65+.35*longRoll)+outgoingLight*.14,edgeBand);
   `:`
    float seam=(1.-smoothstep(.003,.016,abs(phi-1.19)))*severity;
    float patina=(1.-smoothstep(.02,.092,abs(phi-1.19)))*severity;
    outgoingLight=mix(outgoingLight,vec3(.17,.067,.023)+outgoingLight*.20,patina);
    outgoingLight*=1.-.96*seam;
   `;
   s.fragmentShader='uniform float severity;\n'+s.fragmentShader.replace('#include <opaque_fragment>',patch+'\n#include <opaque_fragment>');
   if(k==='rough'){
    s.fragmentShader=s.fragmentShader.replace('#include <metalnessmap_fragment>',`#include <metalnessmap_fragment>
     roughnessFactor=mix(roughnessFactor,.82,severity);
     metalnessFactor*=1.-.46*severity;
    `);
   }
  };
  o.material=m;
 }
 function faults(values){
  for(const [k,v] of Object.entries(values))if(severity[k])severity[k].value=clamp(+v||0);
  if(values.edge!==undefined){
   // A 0.1 mm total trailing-edge increment at unit severity, tapered into both sides.
   for(let i=0;i<edgeAttr.count;i++){
    let angle=TAU*(i%56)/56;
    let da=-clamp(Math.sin(angle)*4,-1,1)*.05*severity.edge.value*ease(.45,.93,(1-Math.cos(angle))*.5)/Math.hypot(edgeClean[i*3],edgeClean[i*3+1]);
    edgeAttr.setXY(i,edgeClean[i*3]*Math.cos(da)-edgeClean[i*3+1]*Math.sin(da),edgeClean[i*3+1]*Math.cos(da)+edgeClean[i*3]*Math.sin(da));
   }
   edgeAttr.needsUpdate=true;
   edgeVane.geometry.computeVertexNormals();
  }
 }
 function targets(project){
   const radial=(o,r,t,z)=>project(r*Math.cos(t+o.rotation.z),r*Math.sin(t+o.rotation.z),z);
   return {rough:radial(affected.rough,108,0,5),edge:radial(affected.edge,108,.035,-15+stator.position.z),leak:radial(affected.leak,134,1.19,10),gap:project(0,R*seal.scale.y,0)};
 }
 function exportMesh(){
  let arrays=[];
  assembly.updateMatrixWorld(true);
  assembly.traverseVisible(o=>{
   if(!o.isMesh)return;
   const g=o.geometry.clone();g.applyMatrix4(o.matrixWorld);
   arrays.push({name:o.name,material:o.material.name,vertices:Array.from(g.attributes.position.array),normals:Array.from(g.attributes.normal.array),indices:Array.from(g.index.array)});
   g.dispose();
  });
  return arrays;
 }
 return {assembly,stator,rotor,seal,setGap,hair,exportMesh,byName,faults,targets};
}
