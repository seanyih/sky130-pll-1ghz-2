"""Schedule additional decks as earlier workers finish. Restrict actual simulators to four."""
from bench import *
def busy():
 count=0
 for x in Path('/proc').glob('[0-9]*/comm'):
    try:
        count+=x.read_text().strip() in ('ngspice','ngspice42')
    except OSError: pass
 return count
def schedule(cases):
 tasks=[]
 for name,p,*freqs in cases:
    while busy()>=4:time.sleep(15)
    if p:
        cmd=['python3','sim.py',name,str(p),*map(str,freqs)]
    else:
        cmd=['pll42','python3','-u','/app/tb/public/run_public.py','--keep',str(base/'public')]
    print('running',name,time.ctime(),flush=True)
    with open(base/(name+'.out'),'w') as fp:
        tasks.append(subprocess.Popen(cmd,stdout=fp,stderr=fp))
    time.sleep(25)
 for task in tasks:task.wait()
if __name__=='__main__':
 schedule([('e3',3,110),('rev',1,115,85),('pub',0),('hi5',5,110),('hi4',4,110),('lo3',3,90),('lo2',2,90)])
