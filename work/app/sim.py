"""Run the supplied stimulus with optional block-debug shortcuts, write incremental binary waves."""
from bench import *
import argparse,json
def simulate(name,p,f,step=2.5,stop=None,ramp=100,start=200,quick=False,dut='pll.spice',probes='vc vi en fb up dn pre nb sp sn u3 d2 bp v0 cp sd',opts='',binary='ngspice42'):
    c,temp,v=points[p]
    wd=base/name
    wd.mkdir(exist_ok=True)
    (wd/'.spiceinit').write_text(h.SPICEINIT)
    (wd/'raw.sp').write_text(Path(dut).read_text())
    (wd/'dut.sp').write_text(h.normalize_netlist(Path(dut).read_text()))
    h.TSTEP=step*1e-12
    h.SUPPLY_RAMP=ramp*1e-9
    h.T_REF=start*1e-9
    d=h.Deck(name,corner=c,temp=temp,vdd=v,frefs=[x*1e6 for x in f])
    (wd/'params').write_text(json.dumps([p,f,step,start]))
    deck=h.render_deck(d,'dut.sp','unused').partition('.control')[0]
    if stop: deck=deck.replace(f'{d.stop():.9e}',f'{stop}n')
    if quick: deck=deck.replace(f'.lib {h.PDK_LIB} {c}',lib(c))
    deck=deck.replace('method=gear','method=gear '+opts).replace('.save ','.save '+' '.join(f'v(xdut.{s})' for s in probes.split())+' ')
    (wd/'run.cir').write_text(deck+'.end\n')
    t=time.time()
    with open(wd/'log','w') as fp:
        rc=subprocess.call([binary,'-b','-r','wave.raw','run.cir'],cwd=wd,stdout=fp,stderr=fp)
    print(name,'done',rc,round(time.time()-t,2),flush=True)
    if rc: print((wd/'log').read_text()[-500:])
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 for k,typ in [('name',str),('p',int)]:ap.add_argument(k,type=typ)
 ap.add_argument('f',type=float,nargs='+')
 for k,v in dict(step=2.5,stop=0.,ramp=100.,start=200.,opts='',dut='pll.spice',binary='ngspice42').items(): ap.add_argument('--'+k,type=type(v),default=v)
 ap.add_argument('--quick',action='store_true')
 simulate(**vars(ap.parse_args()))
