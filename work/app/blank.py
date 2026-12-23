"""Turn-off charge of the sampler vs. fraction of dummy switch area. Each variation sees a DC level on both sides."""
from bench import *
from design import *
def test(p,um=1.6):
 vdd=points[p][2]
 levels=[[0],[.96,1.04],[1.16,1.23],[1.1,1.18],[.87,.913],[1.144,1.192]][p]
 c=Circuit()
 sampler(c,ws=um)
 # exercise copies of the switch with shared clock shapes buffered by ideal sources
 nt=0;src=f'Vref ref 0 pulse(0 {vdd} 1n 50p 50p 4n 10n)\nVfix vc 0 {levels[0]}\n'
 fields=['v(sd)','v(sdb)']
 cases=[]
 for level in levels:
    for comp in [.4,.5,.6]:
        suf=str(nt)
        a='a'+suf
        b='b'+suf
        src+=f'V{a} {a} 0 {level}\nV{b} {b} 0 {level}\n'
        c.x(f'{a} gate {b} {b}',f'sky130_fd_pr__pfet_01v8_lvt w={um:g} l=0.35')
        for o in [a,b]:
            c.x(f'{o} gateb {o} {b}',f'sky130_fd_pr__pfet_01v8_lvt w={comp*um:g} l=0.35')
        fields.append(f'i(v{b})')
        cases.append((level,comp))
        nt+=1
 src+='Egate gate 0 sd 0 1\nEgateb gateb 0 sdb 0 1\n'
 res=run('blank'+str(p),p,c.net(),src,5,' '.join(fields),dt=3.1)
 t,sd,sdb,*ii=res
 print(p,'blank window',np.round(t[(sd>vdd/2)&(t>1e-9)][[0,-1]]*1e9-1,3))
 for (level,comp),i in zip(cases,ii):
    q=np.cumsum((i[1:]+i[:-1])*np.diff(t)*.5)*1e15; q-=q[np.searchsorted(t,0.93e-9)]
    print(level,comp,'fC',np.round([q[(sd[1:]>vdd/2)&(t[1:]>1e-9)].mean(),q[-1],min(q),max(q)],4))
for a in sys.argv[1:]: test(int(a))
