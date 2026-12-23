import numpy as np,sys
from pathlib import Path
for a in sys.argv[1:]:
 name='ch'+a
 t,i,pu,pd,sp,sn,vp,vn=np.loadtxt('/workspace/scratch/pll/'+name+'/w.txt').T
 t=t*1e12
 n=round((t[-1]-10000)/5000)
 x=np.arange(-1200,3800,1)
 tt=x[None]+10000+np.arange(n)[:,None]*5000
 ii=np.interp(tt,t,i)*1e6
 q=np.cumsum(ii,axis=1)*.001
 b=q[:,-1].searchsorted(0)
 def interp(x):
    return x[b-1]+(x[b]-x[b-1])*(-q[b-1,-1]/(q[b,-1]-q[b-1,-1]))
 print(name,'Q',np.round(q[:,-1],1))
 print('net Q vs t',np.round(interp(q)[1300:2600:50],1))
 for z in [pu,pd,sp,sn]:
    r=interp(np.interp(tt,t,z))
    print(np.round(r[1300:2600:50],2))
