"""Cycle-by-cycle PFD error and VCO period modulation in a debug simulation."""
from read import *
def trace(name,n=12,plot=False):
 d,w=load(name)
 v=d.vdd
 t=w['time']*1e12
 r=cross(t,w['out'],v/2)
 f=cross(t,w['fb'],v/2)
 ref=cross(t,w['ref'],v/2)
 vi=w['vi']
 print(name,'t(ns) fb_offset(ps) up/dn_width(ps) vi(V) count TIEspan(ps) avg_period_err(ps) maxDev(ps)')
 for j,(a,b) in enumerate(list(zip(ref,ref[1:]))[-n:]):
    sl=slice(*t.searchsorted([a-1000,b-1000]))
    e=r[(r>=a)&(r<b)]-a
    er=f[np.argmin(abs(f-a))]-a if len(f) else 0
    per=np.diff(e)-(b-a)*.1
    if len(per)<2:continue
    wid=[np.trapezoid(w[k][sl],t[sl])/v for k in ['up','dn']]
    print('%7.2f %9.3f %7.2f %7.2f %.6f %2d %8.3f %8.4f %7.4f'%(a*.001,er,*wid,vi[sl][0],len(e),np.ptp(e-np.arange(len(e))*(b-a)*.1),np.mean(per),max(abs(per))))
 if plot:
    print('relative time (ps) up dn U3 D2 SD Cp-Vi(mV) Vc-Vi(mV) Vi-Vi0(uV)')
    wi=vi[sl][0]
    for dt in np.arange(-100,2500,50):
        j=t.searchsorted(a+dt)
        print('%4d %4.2f %4.2f %4.2f %4.2f %4.2f %8.3f %7.4f %8.2f'%(dt,*[w[k][j] for k in ['up','dn','u3','d2','sd']],(w['cp'][j]-wi)*1e3,(w['vc'][j]-wi)*1e3,(vi[j]-wi)*1e6))
if __name__=='__main__':
 for a in sys.argv[1:]:trace(a.lstrip('+'),plot=a.startswith('+'))
