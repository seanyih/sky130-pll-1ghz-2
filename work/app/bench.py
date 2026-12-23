"""Local block simulations. Fast mode loads only the relevant files from the pinned PDK."""
from pathlib import Path
import sys,os,re,subprocess,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent/'tb'))
import pll_harness as h
points={1:('tt',27,1.8),2:('ss',125,1.62),3:('ss',27,1.8),4:('ff',-40,1.62),5:('fs',-40,1.8)}
base=Path('/workspace/scratch/pll')
base.mkdir(parents=True,exist_ok=True)
def lib(corner):
 d=h.PDK_LIB.parent
 def lines(path,condition):
    out=''
    for x in (d/path).read_text().splitlines():
        if x.startswith('.include'):
            if not condition(x): continue
            x='.include '+str((d/path).parent/x.split('"')[1])
        out+=x+'\n'
    return out
 return ('.param mc_mm_switch=0 mc_pr_switch=0\n'+
        lines(f'corners/{corner}.spice',lambda x:re.search('pr__(n|p)fet_01v8(_lvt)?__',x))+
        lines('all.spice',lambda x:'lod.spice' in x or 'cap_mim' in x or 'linear.model' in x)+
        lines('r+c/res_typical__cap_typical.spice',lambda x:True)+
        lines('r+c/res_typical__cap_typical__lin.spice',lambda x:True))
def run(name,p,net,sources,stop,signals,dt=2.5,full=False,opts=''):
    c,temp,vdd=points[p]
    wd=base/name
    wd.mkdir(exist_ok=True)
    (wd/'.spiceinit').write_text(h.SPICEINIT)
    (wd/'dut.sp').write_text(h.normalize_netlist(net))
    library=f'.lib {h.PDK_LIB} {c}' if full else lib(c)
    s=f"""test {name}
{library}
.temp {temp}
.include dut.sp
Vvdd vdd 0 {vdd}
Vss vss 0 0
{sources}
.options method=gear {opts}
.save {signals}
.tran {dt}p {stop}n uic
.control
run
set wr_singlescale
set numdgt=12
wrdata w.txt {signals}
quit
.endc
.end
"""
    (wd/'run.cir').write_text(s)
    t=time.time()
    with open(wd/'log','w') as f:
        rc=subprocess.call(['ngspice42','-b','run.cir'],cwd=wd,stdout=f,stderr=f)
    if rc or 'aborted' in (wd/'log').read_text():
        print((wd/'log').read_text()[-900:])
        raise RuntimeError(name)
    print(name,round(time.time()-t,1),'s',flush=True)
    return np.loadtxt(wd/'w.txt').T
def cross(t,x,level=0.9,rise=True):
 i=np.flatnonzero((x[:-1]<level)&(x[1:]>=level) if rise else (x[:-1]>level)&(x[1:]<=level))
 return t[i]+(level-x[i])*(t[i+1]-t[i])/(x[i+1]-x[i])
def stats(t,x,v):
    r=cross(t,x,v/2)
    f=cross(t,x,v/2,False)
    def delta(a,b):
        i=b.searchsorted(a)
        return np.median(b[i[i<len(b)]]-a[i<len(b)]) if any(i<len(b)) else np.nan
    if len(r)<3: return [0,0,0,0]
    per=np.mean(np.diff(r))
    return [1000/per,100*delta(r,f)/per,delta(cross(t,x,.1*v),cross(t,x,.9*v)),delta(cross(t,x,.9*v,False),cross(t,x,.1*v,False))]
