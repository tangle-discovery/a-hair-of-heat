#!/usr/bin/env python3
"""Serial OpenFOAM study. Run from a fresh study directory."""
import os,sys,subprocess,hashlib,math,re,time,resource,json
from collections import defaultdict
from pathlib import Path
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
import numpy as np
root=Path.cwd()
def setup():
    base=root/'dep'
    for name,sha in [('libopenfoam','3ee623d08b2eb38caa06aa1bf608f7df83ef858d79fe010a70be70089a046ce6'),('openfoam','79959979587cae196dc92024e97501dc244768e1a36d75858776cb1fd49d386c')]:
        pkg=name+'_1912.200626-3+b1_amd64.deb'
        base.mkdir(exist_ok=True)
        if not (base/pkg).exists(): subprocess.check_call(['curl','-fsSLO','https://deb.debian.org/debian/pool/main/o/openfoam/'+pkg],cwd=base)
        assert hashlib.sha256((base/pkg).read_bytes()).hexdigest()==sha
        if not (base/('usr/lib/dummy/libPstream.so' if name=='libopenfoam' else 'usr/bin/rhoSimpleFoam')).exists():subprocess.check_call(['dpkg-deb','-x',pkg,'.'],cwd=base)
    d=str(base/'usr')
    os.environ.update(WM_PROJECT_DIR=d+'/share/openfoam',LD_LIBRARY_PATH=d+'/lib/dummy:'+d+'/lib',PATH=str(root)+':'+d+'/bin:'+os.environ['PATH'])
def cpu():
    a=resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime+a.ru_stime+time.process_time()
def command(case,*args):
    start=cpu()
    log=case/('log.'+args[0])
    with log.open('w') as stream:
        result=subprocess.run(args,cwd=case,stdout=stream,env=dict(os.environ,PWD=str(case.resolve())),stderr=subprocess.STDOUT)
    print(case,args,cpu()-start,'cpu seconds',flush=True)
    if result.returncode: print(log.read_text()[-2000:]);raise RuntimeError(result)
def foam(case,path,text,c='dictionary'):
    f=case/path
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text('FoamFile\n{\nversion 2.0; format ascii; class '+c+'; object '+f.name+';\n}\n'+text+'\n')
def seq(lst):return str(len(lst))+'\n(\n'+'\n'.join(lst)+'\n)\n'
def vec(v):return '('+' '.join(map(str,v))+')'
def mesh(case,X,Y,active,side,angle=0):
    # Cartesian logical indexing and a single azimuthal cell
    verts={}; points=[]; faces={}; internal=[];bound=defaultdict(list)
    for n,(i,j) in enumerate(np.argwhere(active)):
        v=[]
        for k in [-1,1]:
            for a,b in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]:
                key=(a,b,k)
                if key not in verts:
                    verts[key]=len(points)
                    points.append(vec((X[a,b],Y[a,b]*math.cos(angle),k*Y[a,b]*math.sin(angle) if angle else k*.0005)))
                v.append(verts[key])
        for s,ids in enumerate(((0,4,7,3),(1,2,6,5),(0,1,5,4),(3,7,6,2),(0,3,2,1),(4,5,6,7))):
            f=[v[q] for q in ids]
            if s>=4: bound[('minus','plus')[s-4] if angle else 'empty'].append((n,f,i,j));continue
            key=tuple(sorted(f))
            if key in faces:
                owner,ff,*_=faces.pop(key)
                internal.append((owner,n,ff))
            else:faces[key]=(n,f,i,j,s)
    for n,f,i,j,s in faces.values():bound[side(i,j,s)].append((n,f,i,j))
    internal.sort()
    ff=[f for o,n,f in internal];oo=[str(o) for o,n,f in internal]
    path='constant/polyMesh/'
    foam(case,path+'points',seq(points),'vectorField')
    bd=[]
    for name,items in bound.items():
        typ='wedge' if name in ('plus','minus') else 'empty' if name=='empty' else 'patch' if name in ['inlet','outlet','main'] else 'wall'
        bd.append(f'{name}\n{{ type {typ}; nFaces {len(items)}; startFace {len(ff)}; }}')
        for n,f,i,j in items:ff.append(f);oo.append(str(n))
    foam(case,path+'faces',seq(['4'+vec(f) for f in ff]),'faceList')
    foam(case,path+'boundary',seq(bd),'polyBoundaryMesh')
    foam(case,path+'owner',seq(oo),'labelList')
    foam(case,path+'neighbour',seq([str(n) for o,n,f in internal]),'labelList')
    return bound
def config(case,bound,end,mu,M,Cp,initial,inlet,po,turb=True,main=None,order='upwind',rel=(.2,.65),freq=None):
    foam(case,'constant/thermophysicalProperties',f"""
thermoType
{{
 type hePsiThermo; mixture pureMixture; transport const; thermo hConst;
 equationOfState perfectGas; specie specie; energy sensibleEnthalpy;
}}
mixture
{{
 specie {{molWeight {M};}}
 thermodynamics {{Cp {Cp}; Hf 0;}}
 transport {{mu {mu}; Pr 0.72;}}
}}""")
    foam(case,'constant/turbulenceProperties','simulationType RAS; RAS { RASModel kOmegaSST; turbulence on; printCoeffs on; }' if turb else 'simulationType laminar;')
    foam(case,'system/controlDict',f"""
application rhoSimpleFoam;
startFrom startTime; startTime 0; stopAt endTime; endTime {end}; deltaT 1;
writeControl timeStep; writeInterval {freq or end}; purgeWrite 3;
writeFormat ascii; writePrecision 13; writeCompression off; timeFormat general;
timePrecision 8; runTimeModifiable false;
""")
    foam(case,'system/fvSchemes',"""
ddtSchemes {default steadyState;}
gradSchemes {default Gauss linear;}
divSchemes
{
 default none;
 div(phid,p) Gauss upwind;
 div(phi,U) Gauss """+order+""";
 div(phi,h) Gauss upwind;
 div(phi,K) Gauss upwind;
 div(phi,k) Gauss upwind;
 div(phi,omega) Gauss upwind;
 div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
 div(((rho*nuEff)*dev2(T(grad(U))))) Gauss linear;
 div(((muEff*dev2(T(grad(U)))))) Gauss linear;
 div((muEff*dev2(T(grad(U))))) Gauss linear;
}
laplacianSchemes {default Gauss linear corrected;}
interpolationSchemes {default linear;}
snGradSchemes {default corrected;}
wallDist { method meshWave; }
""")
    foam(case,'system/fvSolution',"""
solvers
{
 p {solver GAMG; tolerance 1e-10; relTol 0.03; smoother DICGaussSeidel; nFinestSweeps 2; cacheAgglomeration true; agglomerator faceAreaPair; nCellsInCoarsestLevel 12; mergeLevels 1;}
 "(U|h|k|omega)" {solver smoothSolver; smoother symGaussSeidel; tolerance 1e-11; relTol 0.05; nSweeps 1;}
}
SIMPLE {transonic no; nNonOrthogonalCorrectors 0;}
relaxationFactors
{
 fields {p """+str(rel[0])+"""; rho 0.25;}
 equations {"(U|h|k|omega)" """+str(rel[1])+""";}
}""")
    dims=dict(U='0 1 -1',p='1 -1 -2',T='0 0 0 1',k='0 2 -2',omega='0 0 -1',nut='0 2 -1',alphat='1 -1 -1')
    for field,z in initial.items():
        d=dims[field].split()
        body='dimensions ['+' '.join(d+['0']*(7-len(d)))+'];\ninternalField '+(str(z) if str(z).startswith('nonuniform') else 'uniform '+str(z))+';\nboundaryField\n{\n'
        for name in bound:
            if name in ['plus','minus']:b='wedge'
            elif name=='empty':b='empty'
            elif name=='slip':b='slip' if field=='U' else 'zeroGradient'
            elif name in ['inlet','main','outlet']:
                if field in ['nut','alphat']:b='calculated; value uniform 0'
                elif name=='outlet':b='fixedValue; value uniform '+str(po) if field=='p' else 'zeroGradient'
                else:b=(main if name=='main' else inlet)[field]
            else:
                b=dict(U='rotatingWallVelocity; origin (0 0 0); axis (1 0 0); omega constant 2827.43338823; value uniform (0 0 350)' if name=='rotor' else 'noSlip',p='zeroGradient',T='zeroGradient',k='kqRWallFunction; value uniform 1',omega='omegaWallFunction; value uniform 10000',nut='nutkWallFunction; value uniform 0',alphat='compressible::alphatWallFunction; value uniform 0')[field]
            body+=f'{name} {{type {b};}}\n'
        foam(case,'0/'+field,body+'}\n','volVectorField' if field=='U' else 'volScalarField')
def parse(folder,field,name,count=None):
    txt=(folder/field).read_text()
    txt=txt.split('internalField')[1] if name=='all' else re.split(r'\b'+name+r'\s*\{',txt)[-1].split('}')[0].split('value')[-1]
    t=txt.split(';')[0].strip()
    if t.startswith('nonuniform'):t=t.split('(',1)[1]
    elif t.startswith('uniform'):t=t.split('uniform')[1]
    else:raise ValueError(t[:100])
    a=np.fromstring(t.replace('(',' ').replace(')',' '),sep=' ')
    if field=='U':a=a.reshape((-1,3))
    if count and len(a)==1:a=np.repeat(a,count,axis=0)
    return a
def fixed(x):return 'fixedValue; value uniform '+str(x)
def total(p,t,U,sw=0,g=1.4):
    return dict(U=(f'pressureInletOutletVelocity; tangentialVelocity uniform (0 0 {sw})' if sw else 'pressureInletVelocity')+f'; value uniform {U}',T=f'totalTemperature; T0 uniform {t}; gamma {g}; value uniform {t}',p=f'totalPressure; p0 uniform {p}; psi thermo:psi; gamma {g}; value uniform {p}')
def nu(a):
    a=np.asarray(a)
    return 'nonuniform List<vector> '+seq([vec(x) for x in a]) if a.ndim==2 else 'nonuniform List<scalar> '+seq(list(map(str,a)))
def nozzle(p0=110000.,u0=126):
    path=Path('nozzle' if p0==110000 else 'nozzle'+str(int(p0)))
    X,Y=np.meshgrid(np.linspace(0,.04,161),np.linspace(0,.001,9),indexing='ij')
    Y*=1.5+.5*np.cos(np.pi*X/.04)
    bd=mesh(path,X,Y,np.ones((160,8),bool),lambda i,j,s:['inlet','outlet','slip','slip'][s])
    U='(90 0 0)'
    po=100000.; t=300.;R=8314.462618/28.97
    xx=(X[1:,1:]+X[:-1,:-1]).ravel()/.08
    u=u0/(1.5+.5*np.cos(xx*np.pi))
    z=0*u
    tc=t-u*u/(7*R)
    pc=p0*(tc/t)**3.5
    config(path,bd,1800,1e-6,28.97,3.5*R,dict(U=nu(np.c_[u,z,z]),p=nu(pc),T=nu(tc)),total(p0,t,U),po,False,rel=(.2,.65))
    if p0>110000:
        ff=path/'system/fvSolution'
        ff.write_text(ff.read_text().replace('rho 0.25','rho 0.025').replace('p 0.2;','p 0.12;'))
    command(path,'sealFoam')
    out=path/'1800'
    te=t*(po/p0)**(2/7)
    ue=(7*R*(t-te))**.5
    ex=po/(R*te)*ue*1e-6
    q=sum(parse(out,'phi','outlet',8))
    print('nozzle',q,ex,q/ex-1,te,ue,parse(out,'U','all')[-8:][:,0],parse(out,'T','all')[-8:])
    return q/ex-1
def channel():
    path=Path('channel')
    X,Y=np.meshgrid(np.linspace(0,.6,241),np.linspace(0,.01,25),indexing='ij')
    bd=mesh(path,X,Y,np.ones((240,24),bool),lambda i,j,s:['inlet','outlet','wall','wall'][s])
    a=dict(U='(45 0 0)',T=300,k=6,omega=4000)
    mu=1.8e-5; R=8314.462618/28.97
    config(path,bd,1100,mu,28.97,3.5*R,dict(a,p=100400,nut=.0001,alphat=.0001),dict({f:fixed(q) for f,q in a.items()},p='zeroGradient'),100000,rel=(.25,.7))
    command(path,'sealFoam')
    out=path/'1100'
    p=parse(out,'p','all').reshape(240,-1).mean(1)
    U=parse(out,'U','all')[:,0].reshape(240,-1).mean(1)
    dpdx=np.polyfit(X[160:230,0],p[160:230],1)[0]
    u=U[160:230].mean()
    rho=p[160:230].mean()/(R*300)
    f=-dpdx*.02/(.5*rho*u*u)
    Re=rho*u*.01/mu
    dean=4*.073*Re**(-.25)
    print('wall',u,rho,Re,dpdx,f,dean,f/dean-1)
    return f/dean-1
angle=.0004; scale=2*math.pi/math.sin(2*angle)
M=29.5;R=8314.462618/M;Cp=1130.;gamma=Cp/(Cp-R);mu=3.3e-5
def geom(gap,grid,fins,worn):
    f=grid/6
    def seg(a,b,n,q=1):
        N=max(1,round(n*f))
        d=np.geomspace(1,q,N)
        return a+(b-a)*np.cumsum(d)/sum(d)
    def axis(a,spans):
        arr=[a]
        for b,n,*q in spans:arr.extend(seg(arr[-1],b,n,*q))
        return np.round(arr,10)
    spans=[]
    centers=(np.arange(fins)-(fins-1)/2)*6
    for c in centers:
        begin=spans[-1][0] if spans else -11
        spans.extend([((begin+c-.125)/2,10,6 if spans else 1),(c-.125,12,1/8),(c-.075,2),(c+.075,3),(c+.125,2)])
    spans.extend([((spans[-1][0]+11)/2,12,8),(11,10,1/5),(41,62,8)])
    x=axis(-11,spans);y=axis(112,[(122,21,1/6),(124,10),(125.95,17,1/9),(126,2),(126+gap,6)])
    X,Y=np.meshgrid(x,y,indexing='ij')
    xc=(x[1:]+x[:-1])*.5;yc=(y[1:]+y[:-1])*.5
    Xc,Yc=np.meshgrid(xc,yc,indexing='ij')
    active=(Xc>11)|(Yc>124)
    for c in centers:
        active&=~((abs(Xc-c)<.125)&(Yc<126))
        if worn:
            for sign in [-1,1]:
                dx=(X-(c+sign*.125))*sign
                dy=Y-126
                d=np.hypot(np.minimum(0.,dx),np.minimum(0.,dy))
                theta=np.pi/4*np.minimum(1,d/.05)*np.sign(dy-dx)
                w=np.exp(-np.hypot(np.maximum(0.,dx),np.maximum(0.,dy))/.06)*(d<.05)*(Y<126+gap-1e-6)
                X+=sign*w*(.05*(np.cos(np.pi/4+theta)-1)-np.minimum(dx,0))
                Y+=w*(.05*(np.sin(np.pi/4+theta)-1)-np.minimum(dy,0))
    return X*.001,Y*.001,active,Xc[active],Yc[active],centers
def wedge(gap=.24,grid=6,end=1200,worn=False,fins=3,p0=39e6,sw=240,order='upwind',label=''):
    path=Path(f'g{round(gap*1000)}n{grid}'+('r' if worn else '')+label)
    X,Y,active,x,y,centers=geom(gap,grid,fins,worn)
    def side(i,j,s):
        if s==0 and i==0:return 'inlet'
        if s==1 and i==active.shape[0]-1:return 'outlet'
        if s==2 and j==0:return 'slip'
        if s==3 and j==active.shape[1]-1:return 'housing'
        if s==0 and Y[i,j]<.122-1e-8:return 'main'
        return 'rotor'
    bd=mesh(path,X,Y,active,side,angle)
    print(path,active.sum(),{k:len(v) for k,v in bd.items()},flush=True)
    T0=545.;po=24.35e6
    pct=sum(np.clip((x-c+.75)/1.5,0,1) for c in centers)/fins
    pin=p0*(1-sw**2/(2*Cp*T0))**(Cp/R)
    pinit=pin*(1-pct)+po*pct
    vx=np.where(x>11,90.,np.where(y>126,120.,16.))
    vz=np.where(x>11,40.,sw*(1-.35*pct))
    temp=np.where(x>11,481.,T0-(vx*vx+vz*vz)/(2*Cp))
    a=dict(U='(90 0 40)',T=481,k=40,omega=16000)
    main=dict({f:fixed(q) for f,q in a.items()},p='zeroGradient')
    b=total(p0,T0,f'(16 0 {sw})',sw,gamma)
    ri=np.array([.5*(Y[i,j]+Y[i,j+1]) for _,_,i,j in bd['inlet']])
    pi=pin*(ri/.125)**(sw**2/(R*(T0-sw**2/(2*Cp))))
    b.update(p='fixedValue; value '+nu(pi),T=fixed(T0-sw**2/(2*Cp)),k=fixed(160),omega=fixed(45000))
    init=dict(U=nu(np.c_[vx,vx*0,vz]),T=nu(temp),k=100,omega=50000,p=nu(pinit),nut=.0002,alphat=.01)
    config(path,bd,end,mu,M,Cp,init,b,po,main=main,order=order,rel=(.09,.65),freq=end//4)
    ff=path/"system/fvSolution";ff.write_text(ff.read_text().replace("SIMPLE {","SIMPLE {pMin 15000000; pMax 48000000; ").replace("rho 0.25","rho 0.018").replace('equations {','equations {h 0.83; '))
    ff=path/"system/fvSchemes";ff.write_text(re.sub(r"div\(phi,(\w+)\) Gauss",r"div(phi,\1) bounded Gauss",ff.read_text()))
    command(path,'checkMesh')
    command(path,'sealFoam')
    for i in (end//2,3*end//4,end):
        analyze(gap,grid,i,worn,fins,label)
        tt=path/str(i)
        print(tt,[round(sum(parse(tt,'phi',k,len(bd[k])))*scale,7) for k in ['inlet','main','outlet']])
def build():
    import shutil
    src=root/'src'
    src.mkdir(exist_ok=True)
    tar='openfoam_1912.200626.orig.tar.bz2'
    if not (src/tar).exists():subprocess.check_call(['curl','-fsSLO','https://deb.debian.org/debian/pool/main/o/openfoam/'+tar],cwd=src)
    assert hashlib.sha256((src/tar).read_bytes()).hexdigest()=='c75ca0f04cc4f49708296c1926cbde9d0138b3fef298fed54270dfe29e2df404'
    if not (src/'src/OpenFOAM').exists():subprocess.check_call(['tar','xjf',tar,'--strip-components=1','--wildcards','*/src/*','*/applications/solvers/compressible/rhoSimpleFoam/*'],cwd=src)
    d=src/'applications/solvers/compressible/rhoSimpleFoam'
    out=root/'buildFoam';out.mkdir(exist_ok=True)
    flags=['g++','-I.','-std=c++14','-w','-O1','-DOPENFOAM=1912','-DWM_DP','-DWM_LABEL_SIZE=32','-DNoRepository','-Dlinux64','-Dlinux','-I'+str(src/'src/finiteVolume/cfdTools')]
    for i,dirn in enumerate('finiteVolume meshTools sampling transportModels/compressible thermophysicalModels/basic TurbulenceModels/turbulenceModels TurbulenceModels/compressible OpenFOAM OSspecific/POSIX'.split()):
        inc=out/str(i);inc.mkdir(exist_ok=True)
        for p in (src/'src'/dirn).rglob('*'):
            if p.suffix in ('.H','.C','.h') and not (inc/p.name).exists():(inc/p.name).symlink_to(p)
        flags+=['-I'+str(inc)]
    for p in list(d.glob('*.H'))+list(d.glob('*.C')):shutil.copyfile(p,out/p.name)
    ee=out/'EEqn.H'
    ee.write_text(ee.read_text().replace('fvScalarMatrix EEqn','''surfaceScalarField tauW("stressWork", (mesh.Sf() & fvc::interpolate(turbulence->devRhoReff())) & fvc::interpolate(U));
    if (runTime.writeTime()) tauW.write();
    fvScalarMatrix EEqn''').replace('fvOptions(rho, he)','fvOptions(rho, he) - fvc::div(tauW)'))
    cmd=flags+['rhoSimpleFoam.C','-o','../sealFoam','-L'+str(root/'dep/usr/lib/dummy'),'-L'+str(root/'dep/usr/lib'),'-Wl,--no-as-needed']+re.findall('-l[A-Za-z]+',(d/'Make/options').read_text())+['-lOpenFOAM','-lPstream','-ldl','-lm']
    subprocess.check_call(cmd,cwd=out)
def analyze(gap,grid,end,worn=False,fins=3,label=''):
    path=Path(f'g{round(gap*1000)}n{grid}'+('r' if worn else '')+label)
    X,Y,active,x,y,c=geom(gap,grid,fins,worn)
    # recover patch ordering from original owner files without writing
    poly=path/'constant/polyMesh'
    bounds=(poly/'boundary').read_text()
    owners=np.fromstring((poly/'owner').read_text().split('(')[1].split(')')[0],sep=' ',dtype=int)
    bd={name:owners[int(start):int(start)+int(count)] for name,count,start in re.findall(r'(\w+)\s*\{ type \w+; nFaces (\d+); startFace (\d+);',bounds)}
    tt=path/str(end)
    U,T,p,k=[parse(tt,f,'all') for f in ['U','T','p','k']]
    mass={}; ent={}; h={}; pt={};heat={};wt={};rev={}
    def patch(f,name):return parse(tt,f,name,len(bd[name]))
    for b in ['inlet','main','outlet']:
        n=bd[b]
        j=np.argwhere(active)[n,1]
        r1=Y[-1,j];r2=Y[-1,j+1]
        A=np.pi*(r2*r2-r1*r1)
        r=2/3*(r2**3-r1**3)/(r2**2-r1**2)
        u=U[n] if b=='outlet' else patch('U',b)
        t=T[n] if b=='outlet' else patch('T',b)
        P=p[n] if b=='main' else patch('p',b)
        q=patch('phi',b)*scale*(1 if b=='outlet' else -1)
        H=Cp*t+.5*np.sum(u*u,axis=1)
        s=Cp*np.log(t/481)-R*np.log(P/24.35e6)
        mass[b]=q.sum()
        rev[b]=np.minimum(q,0).sum()
        ent[b]=q@s/mass[b]
        h[b]=q@H/mass[b]
        pt[b]=q@(P*(H/(Cp*t))**(Cp/R))/mass[b]
        dx=abs(x[n]-dict(inlet=-11,main=11,outlet=41)[b])*.001
        heat[b]=np.sum((mu/.72+patch('alphat',b))*Cp*A*(t-T[n])/dx)
        wt[b]=-sum(patch('stressWork',b))*scale
    wr=-sum(patch('stressWork','rotor'))*scale
    mi,mm,mo=mass.values()
    m=mi+mm
    ain=sum(A)
    vx=(q@u[:,0]+A@P)/mo
    vs=q@(r*u[:,2])/(mo*(A@r/ain))
    a=1-.5*R/Cp
    b=R/Cp*(h['outlet']-.5*vs**2)
    ux=2*b/(vx+(vx**2-4*a*b)**.5)
    tm=(h['outlet']-.5*(ux**2+vs**2))/Cp
    pm=mo*R*tm/(ux*ain)
    sm=Cp*math.log(tm/481)-R*math.log(pm/24.35e6)
    ptmix=pm*(h['outlet']/(Cp*tm))**(Cp/R)
    Qin=sum(heat.values())
    wt['slip']=-sum(patch('stressWork','slip'))*scale
    balance=mo*h['outlet']-mi*h['inlet']-mm*h['main']-wr-sum(wt.values())-Qin
    sin=mi*ent['inlet']+mm*ent['main']+heat['inlet']/patch('T','inlet')[0]+heat['main']/481
    sg=mo*sm-sin
    tail=mo*(sm-ent['outlet'])
    dis=Cp*545*(1-(253/443)**(R/Cp))
    loss=481*sg/(363*dis)*100
    dp=ptmix*np.expm1(sg/(R*mo))
    nh=bd['housing']
    yp=.09**.25*np.sqrt(k[nh])*p[nh]/(R*T[nh])*gap*.001/(2*grid*mu)
    log=(path/'log.sealFoam').read_text()
    step=log.split(f'\nTime = {end}\n')[-1].split('\nTime =')[0]
    res=dict(re.findall('Solving for (\\w+), Initial residual = ([^,]+),',step))
    ans=dict(case=str(path),end=end,cells=len(x),cpu=float(re.findall('ExecutionTime = ([.0-9]+)',step)[0]),mass=mass,rev=rev,merr=(mo-m)/m,h=h,pt=pt,entropy=ent,heat=heat,work=wt,rotor=wr,errW=balance,errRel=balance/(mo*h['outlet']),tm=tm,pm=pm,ux=ux,vs=vs,ptmix=ptmix,dp=dp,S=sg,Stail=tail,dis=dis,loss=loss,res=res,Tmin=min(T),Tmax=max(T),rmin=min(p/(R*T)),rmax=max(p/(R*T)),Mmax=max(np.linalg.norm(U,axis=1)/(gamma*R*T)**.5),yp=np.percentile(yp,[0,50,100]).tolist())
    print(json.dumps(ans),flush=True)
    (path/f'row{end}.json').write_text(json.dumps(ans))
    return ans
def resume(gap,grid,end,extra,worn=False,fins=3,label='a'):
    path=Path(f'g{round(gap*1000)}n{grid}'+('r' if worn else '')+label)
    c=path/'system/controlDict'
    ff=path/"system/fvSolution"
    text=ff.read_text()
    if "h 0.83;" in text:
        text=text.replace('h 0.83;', 'U 0.82;').replace('U|h|k|omega)" 0.65','U|k|omega)" 0.65')
        text=text.replace(' p {solver',' h {solver PBiCGStab; preconditioner DILU; tolerance 1e-11; relTol 0.005;}\n p {solver')
        ff.write_text(text)
    orig=re.sub(r'startTime [0-9]+;', 'startTime 0;',c.read_text())
    c.write_text(re.sub('writeInterval [0-9]+;',f'writeInterval {extra//2};',orig.replace(f'endTime {end};',f'endTime {end+extra};').replace('startTime 0;',f'startTime {end};')))
    log=path/'log.sealFoam'
    prev=log.read_text()
    command(path,'sealFoam')
    log.write_text(prev+log.read_text())
    for i in (end+extra//2,end+extra):
        analyze(gap,grid,i,worn,fins,label)
def campaign(gap,grid,end,worn=False,fins=3,label='a'):
    p0,sw=boundary.get(label,(39e6,240))
    wedge(gap,grid,end,worn,fins,p0,sw,label=label)
    return finish(gap,grid,end,worn,fins,label)
def finish(gap,grid,end,worn=False,fins=3,label='a'):
    path=Path(f'g{round(gap*1000)}n{grid}'+('r' if worn else '')+label)
    step=end//4
    for attempt in range(6):
        a,b=[json.loads((path/f'row{i}.json').read_text()) for i in (end-step,end)]
        if end>={4:8400,6:10000,9:12000}[grid] and abs(b['merr'])<1e-5 and abs(b['errRel'])<2e-5 and abs(a['loss']-b['loss'])<.004 and abs(a['mass']['inlet']-b['mass']['inlet'])<.003 and float(b['res']['p'])<.0001:break
        if attempt==5:break
        resume(gap,grid,end,step*2,worn,fins,label)
        end+=step*2
    print('COMPLETED',path,end,b['loss'],b['errRel'],flush=True)
    return b
def cuts(path,gap,grid,end,worn=False,fins=3):
    # Optional diagnostics using the same discretization on internal faces
    X,Y,active,x,y,centers=geom(gap,grid,fins,worn)
    ij=np.argwhere(active)
    poly=path/'constant/polyMesh'
    def labels(name):return np.fromstring((poly/name).read_text().split('(')[1].split(')')[0],sep=' ',dtype=int)
    nn=labels('neighbour');oo=labels('owner')[:len(nn)]
    tt=path/str(end)
    phi=parse(tt,'phi','all')*scale
    assert len(nn)==len(phi)
    U,T,p,at=[parse(tt,f,'all') for f in ['U','T','p','alphat']]
    ent=Cp*np.log(T/481)-R*np.log(p/24.35e6)
    out={}
    for pos in list(centers)+[11.]:
        ids=(x[oo]<=pos+1e-8)&(x[nn]>pos+1e-8)
        q=phi[ids]; o=oo[ids]; n=nn[ids];u=np.where(q>=0,o,n)
        i,j=ij[n].T
        dx=1e-3*(x[n]-x[o])
        r1=Y[i,j];r2=Y[i,j+1]
        area=np.pi*(r2*r2-r1*r1)
        w=(X[i,j]-x[o]*.001)/dx
        tf=w*T[n]+(1-w)*T[o]
        pf=w*p[n]+(1-w)*p[o]
        diff=Cp*(mu/.72+(1-w)*at[o]+w*at[n])*area*(T[o]-T[n])/dx
        sf=q@ent[u]+sum(diff/tf)
        out[str(pos)]=dict(m=q.sum(),rev=np.minimum(0,q).sum(),p=area@pf/area.sum(),T=area@tf/area.sum(),u=(q@U[u]/sum(q)).tolist(),S=sf)
    return out

def collect(gap,grid,worn=False,fins=3,label='a'):
    path=Path(f'g{round(gap*1000)}n{grid}'+('r' if worn else '')+label)
    files=sorted(path.glob('row*.json'),key=lambda f:int(f.stem[3:]))
    if len(files)<2:return
    a,b=[json.loads(f.read_text()) for f in files[-2:]]
    log=(path/'log.sealFoam').read_text()
    if not log.rstrip().endswith('End'):return
    times=[float(re.findall('ExecutionTime = ([.0-9]+)',part)[-1]) for part in log.split('\nEnd\n') if 'ExecutionTime = ' in part]
    last=log.split(f'\nTime = {b["end"]-99}\n')[-1]
    data=cuts(path,gap,grid,b['end'],worn,fins)
    sealS=data["11.0"]['S']-b['mass']['inlet']*b['entropy']['inlet']-b['heat']['inlet']/parse(path/str(b['end']),'T','inlet')[0]
    b.update(cuts=data,sealS=sealS,mixS=b['S']-sealS,seconds=sum(times),deltaLoss=b['loss']-a['loss'],deltaLeak=b['mass']['inlet']-a['mass']['inlet'],lastInterval=b['end']-a['end'],limits=last.count('pressureControl:')+last.count('bounding '),meshOK='Mesh OK.' in (path/'log.checkMesh').read_text())
    return b
def identical_below(results):
    # Same axial vertices, owner, neighbour, boundary and faces for sharp pairs.
    for grid in (4,6,9):
        paths=[Path(n)/'constant/polyMesh' for n in results if n.endswith('n'+str(grid)+'a')]
        if not paths:continue
        for name in ['faces','owner','neighbour','boundary']:
            assert len({hashlib.sha256((p/name).read_bytes()).digest() for p in paths})==1
        def vertices(path):
            return np.array([[float(t) for t in z[1:-1].split()] for z in (path/'points').read_text().splitlines() if z.startswith('(') and len(z)>2])
        a=vertices(paths[0])
        m=np.hypot(a[:,1],a[:,2])<.12600000001
        for p in paths[1:]:
            b=vertices(p)
            assert np.array_equal(a[m],b[m]) and np.array_equal(a[:,0],b[:,0])
        print('gap rows, matched vertices, vertices total',grid,m.sum(),len(a))

def tables(cases,fins=3,bracket=False):
    results={}
    for gap,grid,end,worn in cases:
        b=collect(gap,grid,worn,fins)
        if not b:continue
        results[b['case']]=b
    if bracket:
        for lab in boundary:
            for g in [.24,.32]:
                b=collect(g,4,False,fins,lab)
                if b:results[b['case']]=b
    identical_below(results)
    Path('evidence.json').write_text(json.dumps(results,indent=1))
    print('name cells steps CPU_s last_interval deltaLeak deltaPoint mass_relative energy_relative p_res h_res maxU_res k_res omega_res bounds_last100 checkMesh')
    for name,b in results.items():
        r=b['res']
        print(name,b['cells'],b['end'],round(b['seconds'],2),b['lastInterval'],*(f'{v:.4g}' for v in (b['deltaLeak'],b['deltaLoss'],b['merr'],b['errRel'],float(r['p']),float(r['h']),max(float(r[f]) for f in ['Ux','Uy','Uz']),float(r['k']),float(r['omega']))),b['limits'],b['meshOK'])
    print('name seal main out reverse_inlet rotor_kW p0seal_bar p0main_bar p0out_bar p0mix_bar loss_bar Sseal Sreentry_including_tail Stail Stotal points')
    for name,b in results.items():
        print(name,*(f'{v:.6f}' for v in (*b['mass'].values(),b['rev']['inlet'],b['rotor']*.001,*[q*1e-5 for q in b['pt'].values()],b['ptmix']*1e-5,b['dp']*1e-5,b['sealS'],b['mixS'],b['Stail'],b['S'],b['loss'])))
    print('name pFin_bar... leakFin... reverse_x11 x11_mass x11_Vtheta Tmix rhoMin rhoMax peakMach yplus_housing_min_med_max')
    for name,b in results.items():
        *teeth,exit_=list(b['cuts'].values())
        print(name,*(f'{v:.6f}' for v in (*[z['p']*1e-5 for z in teeth],*[z['m'] for z in teeth],exit_['rev'],exit_['m'],exit_['u'][2],b['tm'],b['rmin'],b['rmax'],b['Mmax'],*b['yp'])))
    print('first second extra_leak extra_W_per_K extra_points fixed_ratio_K last_interval_abs_sum_K common_step common_extra_leak common_extra_points common_K prior_common_K')
    pairs=[]
    for grid in (4,6,9):
        for g in (80,160,240,320):
            pairs.append((f'g{g}n{grid}a',f'g{g+80}n{grid}a'))
    pairs.extend([('g240n6a','g240n6ra'),('g320n6a','g320n6ra'),('g240n6ra','g320n6ra')])
    if bracket:pairs.extend((f'g240n4{lab}',f'g320n4{lab}') for lab in boundary)
    for a,b in pairs:
        if a not in results or b not in results:continue
        x,y=results[a],results[b]
        diff=y['loss']-x['loss']
        both=sorted(set(int(f.stem[3:]) for f in Path(a).glob('row*.json')) & set(int(f.stem[3:]) for f in Path(b).glob('row*.json')))
        def same(step):
            f,g=[json.loads((Path(n)/f'row{step}.json').read_text()) for n in [a,b]]
            return g['mass']['inlet']-f['mass']['inlet'],g['loss']-f['loss']
        mm,ee=same(both[-1])
        print(a,b,*(f'{v:.6f}' for v in (y['mass']['inlet']-x['mass']['inlet'],y['S']-x['S'],diff,diff*6.44,6.44*(abs(x['deltaLoss'])+abs(y['deltaLoss'])))),both[-1],*(f'{z:.6f}' for z in (mm,ee,ee*6.44,same(both[-2])[1]*6.44)))

boundary={'p365':(36.5e6,240),'p415':(41.5e6,240),'s210':(39e6,210),'s270':(39e6,270)}
cases=[(.24,6,4000,False),(.32,6,4000,False),(.24,4,2800,False),(.32,4,2800,False),(.24,9,6000,False),(.32,9,6000,False),(.16,6,4000,False),(.08,6,4000,False),(.4,6,4000,False),(.24,6,4000,True),(.32,6,4000,True)]
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',action='store_true')
    parser.add_argument('--checks',action='store_true')
    parser.add_argument('--fins',type=int,choices=(1,2,3,4),default=3)
    parser.add_argument('--bracket',action='store_true',help='Run the separate coarse boundary sensitivity only')
    args=parser.parse_args()
    if not args.report:
        setup()
        if not (root/'sealFoam').exists():build()
        for pt,guess in [(110000.,126),(125000.,190),(145000.,234),(155000.,210)]:
            if abs(nozzle(pt,guess))>=.005:raise RuntimeError('nozzle accuracy')
        if abs(channel())>=.15:raise RuntimeError('channel friction')
        if args.checks:sys.exit()
        if args.bracket:
            for lab in boundary:
                for g in [.24,.32]:campaign(g,4,2800,False,args.fins,lab)
        else:
            for gap,grid,end,worn in cases:
                campaign(gap,grid,end,worn,args.fins)
    tables(cases,args.fins,args.bracket)
