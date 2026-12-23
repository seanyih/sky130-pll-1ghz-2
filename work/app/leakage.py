"""DC reverse channel current through pump switches at high temperature."""
from bench import *
from design import *
c=Circuit()
for j,(k,w,l,nf) in enumerate([('pl',15,.35,2),('n',5.25,.45,1),('pl',30,.35,4),('p',15,.15,3)]):
 c.mos(k,'d'+str(j),'g'+str(j),'s',w,l,nf)
wd=base/'leak'
wd.mkdir(exist_ok=True)
(wd/'.spiceinit').write_text(h.SPICEINIT)
(wd/'dut.sp').write_text(h.normalize_netlist(c.net()))
s='leakage\n'+lib('ss')+"""
.include dut.sp
.temp 125
Vvdd vdd 0 1.62
Vss vss 0 0
Vs s 0 0
""" + ''.join(f'Vd{j} d{j} 0 1.216\nVg{j} g{j} 0 {v}\n' for j,v in enumerate([1.04,.910,1.145,1.04]))+"""
.dc vs 0 1.62 .01
.control
run
set wr_singlescale
wrdata w.txt i(vd0) i(vd1) i(vd2) i(vd3)
quit
.endc
.end
"""
(wd/'run.cir').write_text(s)
with open(wd/'log','w') as f:
 subprocess.run(['ngspice42','-b','run.cir'],cwd=wd,stdout=f,stderr=f,check=True)
res=np.loadtxt(wd/'w.txt')
for k in [0,30,60,80,100,110,115,116,119,120,122,124,125,128,130,140,150,160,162]:
 print(res[k,0],np.round(res[k,1:]*1e6,4))
