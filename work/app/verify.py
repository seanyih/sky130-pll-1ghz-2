"""Apply limits from the operator-supplied tables to harness measurements of raw waves."""
from read import *
def spec(p,f,statement):
    par=[]
    lim=[]
    for ln in statement.splitlines():
        row=[s.strip() for s in ln.split('|')]
        if len(row)<3 or row[1] != f'P{p}': continue
        if len(row)>10:par=list(map(float,row[6:11]))
        else:lim.append(list(map(float,row[2:7])))
    assert par and lim
    fs,*cols=np.array(lim).T
    assert fs[0]-.00001<=f<=fs[-1]+.00001
    return par+[np.interp(f,fs,c) for c in cols]
def verify(name,statement,record=None):
    p,f,step,start=json.loads((base/name/'params').read_text())
    d,w=load(name)
    ok=True
    assert w['time'][-1]>=d.stop()-1e-14,'incomplete'
    print(name,'P'+str(p),'dt',step,'ps, start',start,'ns,',len(w['time']),'samples')
    for key in ('time','out','ref','iref','i(vvdd)','i(vref)'):
        # Match default wrdata output precision of the supplied harness.
        a=w[key]
        q=np.power(10.,np.clip(8-np.floor(np.log10(np.maximum(np.abs(a),1e-100))),0,110))
        w[key]=np.rint(a*q)/q
    wave=h.Waves(w['time'].tolist(),w['out'].tolist(),w['iref'].tolist(),(-d.vdd*w['i(vvdd)']-w['ref']*w['i(vref)']).tolist())
    return compare(name,p,d,wave,statement,record)
def compare(name,p,d,wave,statement,record=None):
    ok=True
    for j,seg in enumerate(h.measure(wave,d).segments):
        f=seg.fref/1e6
        limits=spec(p,f,statement)
        limits[4]=-limits[4]
        limits.extend([0,-d.vdd*.98,d.vdd*.02])
        vals=[seg.t_rise*1e12,seg.t_fall*1e12,seg.wander_pp*1e12,seg.lock_time*1e9 if seg.lock_time is not None else float('inf'),-seg.iref_min,seg.tie_pp*1e12,seg.per_dev*1e12,max(50-100*seg.duty_min,100*seg.duty_max-50),seg.power*1e3,seg.n_edges_bad,-seg.swing_hi,seg.swing_lo]
        print('%.10g MHz'%f,'  '.join(f'{k} {(-a if k in ("iref","hi") else a):.5g}'+('' if a<=b else f' FAIL({(-b if k in ("iref","hi") else b):g})') for k,a,b in zip(['tr','tf','wander','lock','iref','TIE','period','dutyDev','mW','bad','hi','lo'],vals,limits)))
        if record is not None: record(name,p,j,seg,vals,limits)
        ok&=all(a<=b for a,b in zip(vals,limits))
    return ok
if __name__=='__main__':
    statement=Path(sys.argv[1]).read_text()
    if not all([verify(name,statement) for name in sys.argv[2:]]):sys.exit(1)
