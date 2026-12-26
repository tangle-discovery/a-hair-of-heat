"""Mitsuba gallery plates from the exact interactive stage meshes.
Dimensions and mesh labels are exported by the scene. Materials, framing, lamp
and tool finish are artistic guesses. No scene photographs enter this renderer.
"""
import os
os.environ.update(OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",DRJIT_NUM_THREADS="1")
if hasattr(os,'sched_getaffinity'):
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
import time, argparse, numpy as np, subprocess,json,hashlib
from pathlib import Path
from PIL import Image
import mitsuba as mi,drjit as dr
mi.set_variant("scalar_rgb")
dr.set_thread_count(1)
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
run=argparse.ArgumentParser()
run.add_argument('view',choices=['rotor','gap'])
run.add_argument('--scene',type=Path,default=ROOT/'build'/'scene.html')
run.add_argument('--out',type=Path,default=ROOT/'review'/'look'/'stills')
run.add_argument('--tag',default='')
run.add_argument('--width',type=int,default=480)
run.add_argument('--spp',type=int,default=16)
run.add_argument('--gap',type=float,default=.24)
run.add_argument('--batches',type=int,default=1)
run.add_argument('--seed',type=int,default=17)
arg=run.parse_args()
arg.out.mkdir(parents=True,exist_ok=True)
name=arg.out/(arg.view+arg.tag)
macro=arg.view=='gap'
st=time.perf_counter()
def log(*a):
    print(round(time.perf_counter()-st,3),*a,flush=True)
def normalize(x):
    return np.asarray(x,dtype=float)/np.linalg.norm(x)
raw=subprocess.check_output(['node',str(HERE/'export.mjs'),str(arg.scene),str(int(macro)),str(arg.gap)])
log('mesh sha256',hashlib.sha256(raw).hexdigest(),'threads',dr.thread_count())
parts=json.loads(raw)
def environment():
    # Soft-edged light boxes on a dark cyclorama.
    t,p=np.mgrid[0:384,0:768].astype(float)+.5
    t*=np.pi/384;p*=np.pi/384
    xyz=np.stack([np.sin(p)*np.sin(t),np.cos(t),-np.cos(p)*np.sin(t)],axis=-1)
    dome=np.zeros_like(xyz)+[.025,.03,.038]
    dome+=np.maximum(xyz[:,:,1:2],0)**1.5*[.16,.18,.23]
    def lamp(d,w,h,rgb,softness=.1):
        zd=normalize(d)
        xd=normalize(np.cross([0,1,0],zd))
        yd=np.cross(zd,xd)
        x,y,z=[xyz@a for a in [xd,yd,zd]]
        u=np.maximum(np.abs(x)/w,np.abs(y)/h)-z
        intensity=np.clip(.5-u/softness,0.,1.)
        dome[:]+=intensity[:,:,None]*np.asarray(rgb)
    lamp([-.85,.8,.33],.28,.69,[1.8,1.9,2.1])
    lamp([.41,.4,.88],.085,1.1,[2.8,2.7,2.4])
    lamp([.91,.23,-.18],.32,.43,[1.1,.93,.81])
    lamp([.16,1,-.14],1.2,.125,[3.25,3.6,4.2])
    lamp([.02,-.81,-.41],1,.14,[1.8,2.,2.35])
    lamp([-.97,-.18,-.68],.07,.82,[2.7,2.92,3.32])
    lamp([-.13,.45,.92],.11,.83,[3.,3.2,3.5])
    lamp([-1,.39,-.34],.57,.053,[3.3,3.1,2.9],.06)
    lamp([-1,-.026,.25],.47,.044,[8.,8.8,11.],.035)
    lamp([-1,.126,.29],.875,.067,[8.,8.,7.],.065)
    lamp([-.32,.04,.91],.063,.52,[2.1,2.85,3.7],.055)
    return dict(type='envmap',bitmap=mi.Bitmap(dome.astype('f')))
def rgb(v):return {'type':'rgb','value':v}
rng=np.random.default_rng(2469)
def turn_roughness(rough):
    width=512
    marks=rng.standard_normal(width)
    grain=rng.standard_normal((16,width))
    tex=rough*np.exp(.14*marks[None,:]+.06*grain)
    return dict(type='bitmap',bitmap=mi.Bitmap(tex.astype('f')),raw=True)
def material(t):
    if t=='hair':
        return dict(type='roughplastic',distribution='ggx',alpha=.203,diffuse_reflectance=rgb([.52,.126,.028]))
    r={'polished edge':.072,'rotor blade':.148,'ground nickel':.128,'stator vane':.175,'housing':.21,'bronze':.142,'shadowed steel':.22}.get(t,.166)
    eta=[1.9,1.9,1.9]; k=[3.6,3.55,3.47]
    if t=='bronze':eta=[.47,1.62,1.88];k=[3.78,2.31,1.47]
    if t=='housing':eta=[2.35]*3;k=[2.45,2.52,2.54]
    if t=='satin nickel' and not macro:
        # Different highlight widths along the circles and across the grain.
        return dict(type='roughconductor',distribution='ggx',alpha_u=turn_roughness(.122),alpha_v=turn_roughness(.032),eta=rgb(eta),k=rgb(k))
    return dict(type='roughconductor',distribution='ggx',alpha=turn_roughness(.58*r),eta=rgb(eta),k=rgb(k))
materials={t:mi.load_dict(material(t),parallel=False) for t in sorted({p['material'] for p in parts})}
def mesh(part):
    vs=np.array(part['vertices']).reshape(-1,3)
    fs=np.array(part['indices'],dtype=np.uint32).reshape(-1,3)
    ns=np.array(part['normals']).reshape(-1,3)
    r=np.hypot(vs[:,0],vs[:,1]);z=vs[:,2]
    m=part['material']
    grain=z if m in ['bronze','polished edge','ground nickel'] else r
    grain=np.where(np.abs(vs[:,0])<1e-5,r+z*.1,grain)
    uv=np.column_stack([grain/(1.5 if macro else 75.),vs[:,0]/(2 if macro else 18)])
    if m=='satin nickel' and not macro:
        # Radial and angular texture coordinates on the revolved disc.
        uv[:,0]=(r+z*.36)/112
        uv[:,1]=np.arctan2(vs[:,1],vs[:,0])/(2*np.pi)
    obj=mi.Mesh(part['name'],dr.scalar.TensorXu(fs),dr.scalar.TensorXf((vs-focus).astype('f')),dr.scalar.TensorXf(ns.astype('f')),dr.scalar.TensorXf(uv.astype('f')))
    obj.set_bsdf(materials[m])
    return obj
focus=np.array([0,126.1,0] if macro else [-10,0,-29])
axis=normalize([-1.,.033,.72] if macro else [-1.035,.39,1])
height=round(arg.width*.72)
span=.77 if macro else 342
fov=24 if macro else 27
distance=span/(2*np.tan(np.radians(fov/2)))
cam=mi.ScalarTransform4f.look_at(origin=axis*distance,target=[0,0,0],up=[0,1,0])
scene_spec=dict(type='scene',integrator=dict(type="aov",aovs="normal:sh_normal",pic=dict(type="path",max_depth=5,rr_depth=4)),sensor=dict(type='perspective',near_clip=.003 if macro else 3,far_clip=10000,to_world=cam,fov_axis='y',fov=fov,film=dict(type='hdrfilm',width=arg.width,height=height,pixel_format='rgba',filter=dict(type='box')),sampler=dict(type='multijitter')),light=environment())
for i,p in enumerate(parts):scene_spec[f'p{i}']=mesh(p)
log("generated");scene=mi.load_dict(scene_spec,parallel=False,optimize=False)
log('scene ready',len(parts))
scratch=arg.out/'.samples'
scratch.mkdir(exist_ok=True)
key=hashlib.sha256(raw+Path(__file__).read_bytes().split(b'key=hashlib')[0]).hexdigest()[:20]
log('path cache',key)
for j in range(arg.batches):
    f=scratch/f'{key}_{arg.width}_{arg.spp}_{arg.seed+j}.npy'
    if not f.exists():
        a=np.array(mi.render(scene,spp=arg.spp,seed=arg.seed+j))
        np.save(str(f)+'.tmp.npy',a)
        os.replace(str(f)+'.tmp.npy',f)
    else:a=np.load(f)
    if j==0:result=a
    else:result+=a
    log("batch",j+1,"of",arg.batches)
result/=arg.batches
log('render',arg.spp, arg.width,height,result.shape, result[4,4])
y,x=np.mgrid[0:height,0:arg.width]
bg=(.13+.87*np.exp(-((x/arg.width-.5)**2+(y/height-.5)**2)*7))[:,:,None]*[.006,.013,.02]
result[np.linalg.norm(result[:,:,-3:],axis=2)<.001,:4]=0
v=np.clip(result[:,:,:3]*(.78 if macro else .46)+bg*(1-result[:,:,3:4]),0,100)
# Clip rare bright samples against a robust 3x3 neighbourhood before denoising.
from scipy.ndimage import median_filter
lum=v @ [.213,.715,.072]
high=median_filter(lum,size=3)
v*=np.minimum(1.,(.24+2.7*high)/np.maximum(1e-6,lum))[:,:,None]
tone=v
import sys,ctypes,importlib.util
sys.path.append(str(ROOT/'review/look/stills/local'))
library=Path(importlib.util.find_spec('oidn').origin).parent/'lib.linux.x64'
ctypes.CDLL(str(library/'libtbb.so.12.5'))
import oidn
device=oidn.NewDevice()
setcores=ctypes.CDLL(str(library/'libOpenImageDenoise.so.1.4.3')).oidnSetDevice1i
setcores.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_int]
setcores(device,b'numThreads',1)
oidn.CommitDevice(device)
filter=oidn.NewFilter(device,"RT")
hdr=ctypes.CDLL(str(library/'libOpenImageDenoise.so.1.4.3')).oidnSetFilter1b
hdr.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool]
hdr(filter,b'hdr',True)
hdr(filter,b'cleanAux',False)
inp=np.ascontiguousarray(tone,np.float32)
aux=np.ascontiguousarray(result[:,:,-3:],np.float32)
oidn.SetSharedFilterImage(filter,"normal",aux,oidn.FORMAT_FLOAT3,arg.width,height)
albedo=np.ones_like(aux)
oidn.SetSharedFilterImage(filter,"albedo",albedo,oidn.FORMAT_FLOAT3,arg.width,height)
tone=np.empty_like(inp)
oidn.SetSharedFilterImage(filter,"color",inp,oidn.FORMAT_FLOAT3,arg.width,height)
oidn.SetSharedFilterImage(filter,"output",tone,oidn.FORMAT_FLOAT3,arg.width,height)
oidn.CommitFilter(filter);oidn.ExecuteFilter(filter)
assert not oidn.GetDeviceError(device)
oidn.ReleaseFilter(filter);oidn.ReleaseDevice(device)
v=tone
if not macro:
    # Grazing metal can retain high variance after RT denoising.
    # Smooth only neighbouring samples on the same surface normal.
    # Use the inter-batch error to tell a noisy patch from an edge.
    from scipy.ndimage import uniform_filter
    var=np.zeros_like(lum,dtype='f')
    for j in range(arg.batches):
        batch=np.load(scratch/f'{key}_{arg.width}_{arg.spp}_{arg.seed+j}.npy',mmap_mode='r')
        var+=((batch[:,:,:3]-result[:,:,:3]) @ np.array([.213,.715,.072],dtype='f'))**2
    std=.46*np.sqrt(uniform_filter(var,5).clip(min=0)/max(1,arg.batches*(arg.batches-1)))
    weight=np.clip((std-.025)/.06,0,1)
    for scale in (1,2,3):
        for axis in (0,1):
            acc=v.copy()
            count=np.ones_like(std)
            for side in (-scale,scale):
                q=np.roll(v,side,axis)
                normal=np.roll(aux,side,axis)
                dn=(aux-normal)
                dy=(v-q) @ np.array([.213,.715,.072],dtype='f')
                amount=.85*np.exp(-np.einsum('ijk,ijk->ij',dn,dn)*1300-dy**2/(.008+std**2*9))
                acc+=q*amount[:,:,None]
                count+=amount
            v=v+(acc/count[:,:,None]-v)*weight[:,:,None]
tone=v*(2.51*v+.03)/(v*(2.43*v+.59)+.14)
out=np.clip(tone,0,1)**(1/2.2)
Image.fromarray(np.uint8(out*255+.5)).save(str(name)+'.png')
log('saved',name)
