import ast
from bench import *
from design import *
p=int(sys.argv[1])
v=points[p][2]
cfg=ast.literal_eval(sys.argv[2]) if len(sys.argv)>2 else {}
bufcfg=ast.literal_eval(sys.argv[3]) if len(sys.argv)>3 else {}
c=Circuit()
vco(c,**cfg)
buf(c,**bufcfg)
vt=np.arange(.65,v+.001,.1)
period=12
src='Vvc vc 0 pwl('+ ' '.join(f'{i*period}n {vi} {(i+1)*period-.05}n {vi}' for i,vi in enumerate(vt))+')\nCout out 0 1p'
t,x,b,y,cur,bp=run(f'ring{p}',p,c.net(),src,period*len(vt),'v(v0) v(b0) v(out) i(vvdd) v(bp)',dt=5)
t*=1e12
for i,vi in enumerate(vt):
 z=(t>(period*i+4)*1000)&(t<(i+1)*period*1000)
 print(p,round(vi,2),np.round(stats(t[z],y[z],v)+[np.mean(bp[z]),np.mean(x[z])/v*100,np.mean(b[z])/v*100,-np.trapezoid(cur[z],t[z])*v*1000/np.ptp(t[z])],3))
