from bench import *
from design import *
p=int(sys.argv[1])
v=points[p][2]
c=Circuit()
vco(c)
buf(c,1.4,2.21)
divider(c)
bias(c)
vc0=[0,1.01,1.195,1.125,.895,1.17][p]
vs=([vc0,vc0+.1,vc0+.2,vc0+.3] if len(sys.argv)<3 else [float(sys.argv[2])])
T=40
src='Vvc vc 0 pwl('+ ' '.join(f'{i*T}n {vi} {(i+1)*T-.05}n {vi}' for i,vi in enumerate(vs))+')\nCout out 0 1p\nIref iref 0 100u'
res=run(f'div{p}',p,c.net(),src,T*len(vs),'v(out) i(vvdd) v(iref) v(bn) v(t) v(ck2) v(q0) v(q1) v(fb)',dt=3.5)
res[0]*=1e12
for i,vc in enumerate(vs):
 t,y,cur,iref,bn,*q=res[:,(res[0]>(T*i+4)*1000)&(res[0]<(i+1)*T*1000)]
 print(p,round(vc,2),'f,duty,tr,tf,iref,bn,power',np.round(stats(t,y,v)+[iref[-1],bn[-1],-np.trapezoid(cur,t)*v*1000/np.ptp(t)],3))
 print('edges',[len(cross(t,x,v/2)) for x in [y]+q], 'fb periods',np.round(np.diff(cross(t,q[-1],v/2))*0.001,3))
