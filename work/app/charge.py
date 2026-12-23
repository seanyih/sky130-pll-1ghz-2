"""Characterize pump gain, residual injected charge waveform and phase-detector offsets."""
from bench import *
from design import *
def trial(p,cfg,vc,offset,dt=2.5):
 v=points[p][2]
 c=Circuit()
 detector(c)
 cp(c,**cfg)
 src='Iref iref 0 100u\nVfix vc 0 '+str(vc)+'\nVen en 0 '+str(v)
 for k in ['ref','fb']:
    src+=f'\nV{k} {k} 0 pwl(0 0'
    for j,off in enumerate(offset):
        t=10+j*5+(off*.001 if k=='fb' else 0)
        src+=f' {t}n 0 {t+.05}n {v} {t+2.1}n {v} {t+2.15}n 0'
    src+=')'
 t,i,pu,pd,sp,sn,vp,vn=run('ch'+str(p),p,c.net(),src,10+len(offset)*5,'i(vfix) v(u3) v(d2) v(sp) v(sn) v(iref) v(nb)',dt=dt)
 t*=1e12
 traces=[]
 for j,off in enumerate(offset):
    x=np.arange(-1300,3700,2)
    cur=np.interp(x+10000+j*5000,t,i)*1e6
    traces.append(cur)
 traces=np.array(traces)
 Q=np.mean(traces,axis=1)*5
 ix=np.searchsorted(Q,0)
 ib=traces[ix-1]+(traces[ix]-traces[ix-1])*(-Q[ix-1]/(Q[ix]-Q[ix-1]))
 q=np.cumsum(ib)*.002
 print('point',p,'Vc',vc,'offset ps',round(np.interp(0,Q,offset),1),'gain uA',round(1000*(Q[ix]-Q[ix-1])/(offset[ix]-offset[ix-1]),2),'range fC',np.round([Q[0],Q[-1]],2),'peak fC',np.round([min(q),max(q)],2),'area fC*ns',round(np.sum(q)*.002,3),flush=True)
 return Q,q
if __name__=='__main__':
 for arg in sys.argv[1:]:
    p=int(arg)
    trial(p,{},[0,1.005,1.22,1.135,.89,1.145][p],[-650,-300,-150,-75,-40,0,40,75,150,300,650],dt=5.31)
