"""Only opened first trial and indexed design inputs in second/selection.md."""
from refit import fitflow, fiteta, fitseal, root
from math import degrees,sqrt,tan,radians,atan
import json
def predict():
    out=[]
    def add(group,case,name,units,y,width,allow,metric,strict):
        out.append(dict(group=group,case=case,name=name,units=units,forecast=round(y,9),
            low=round(y-width,9),high=round(y+width,9),allowance=allow,metric=metric,strict=strict))
    for g in (3.,4.5,6.):
        for r in (1.3,2.):
            f=fitseal(g,r,13,29.4)
            add('ETC9-268',[g,r],'flow','s sqrt(K)/m',f,.32*f,.1,'relative',.1)
    for n in (.5,.7,1.):
        for r in (1.4,1.7,2.):
            ref=1.909
            y=fitflow(n,r,2.27,ref)
            e=fiteta(n,r,91,ref)
            # Estimated exit volume flow ratio using total densities.
            t=lambda pr,eff: 1-eff*.01*(1-pr**(-2/7))
            axial=(y/2.27)*(r/ref)*t(r,e)/t(ref,91)
            a=degrees(atan(tan(radians(56))*(n/axial-1)))
            k='NASA-19740018139'
            add(k,[n,r],'flow','kg/s',y,.09*y,.03,'relative',.02)
            add(k,[n,r],'efficiency','percent',e,8,3,'absolute',2)
            add(k,[n,r],'angle','degree',a,22,4,'absolute',3)
    return out
if __name__=='__main__':print(json.dumps(predict(),indent=2,allow_nan=False))
