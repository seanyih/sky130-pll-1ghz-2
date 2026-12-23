from bench import *
import json
def load(name):
 wd=base/name
 p,f,step,start=json.loads((wd/'params').read_text())
 c,temp,v=points[p]
 h.T_REF=start*1e-9
 deck=h.Deck(name,corner=c,temp=temp,vdd=v,frefs=[x*1e6 for x in f])
 with open(wd/'wave.raw','rb') as fp:
    fields=[]
    for ln in iter(fp.readline,b'Binary:\n'):
        if not ln: raise ValueError(name)
        if ln.startswith(b'\t'):
            k=ln.decode().split()[1].replace('xdut.','')
            fields.append(k[2:-1] if k.startswith('v(') else k)
    data=np.fromfile(fp,dtype='d')
 data=data[:len(data)//len(fields)*len(fields)].reshape(-1,len(fields)).T
 return deck,dict(zip(fields,data))
def inspect(name,detail=0):
 d,w=load(name)
 v=d.vdd
 t=w['time']*1e9
 print(name,round(t[-1],1),'ns',end=' ')
 r=cross(t,w['out'],v/2)
 f=cross(t,w['fb'],v/2)
 ref=cross(t,w['ref'],v/2)
 print('last Vctrl Vi pre iref en',np.round([w[k][-1] for k in 'vc vi pre iref en'.split()],4),end=' ')
 print('out',np.round(np.diff(r[-4:]),5),'fb',np.round(np.diff(f[-4:]),5))
 if len(ref)<3: return
 if detail:
    for a,b in list(zip(ref,ref[1:]))[-detail:]:
        sl=slice(*t.searchsorted([a,b]))
        e=r[(r>=a)&(r<b)]-a
        er=f[np.argmin(abs(f-a))]-a if len(f) else 0
        print('%6.1f %2d %7.4f %7.4f '%(a,len(e),e[0] if len(e) else 0,er),np.round([w['vi'][sl][0],np.min(w['vc'][sl]),np.max(w['vc'][sl]),np.mean(w['up'][sl])/v*(b-a),np.mean(w['dn'][sl])/v*(b-a)],6))
 T=(ref[-1]-ref[-2])*.1
 tail=r[(r>ref[-1]-60*T)&(r<ref[-1])]
 if len(tail)>10:
    err=(np.diff(tail)-T)*1e3
    print('period ps',np.round(err[-10:],4),'range',np.round([min(err),max(err)],4))
    if len(err)>=40:print('wander est',np.round([np.ptp(np.cumsum(err[-40:]).reshape(-1,10).mean(axis=1)),np.ptp(np.cumsum(err[-40:]))],5))
def measure(name,early=False):
 d,w=load(name)
 if early:
    h.SEG_LEN=min(h.SEG_LEN,(w['time'][-1]-h.T_REF)-1.1/d.frefs[0])
    h.LOCK_WINDOW=min(300e-9,h.SEG_LEN*.4)
 a=h.Waves(w['time'].tolist(),w['out'].tolist(),w['iref'].tolist(),(-d.vdd*w['i(vvdd)']-w['ref']*w['i(vref)']).tolist())
 print(name)
 for s in h.measure(a,d).segments:
    print(f'{s.fref/1e6:.5g} MHz  edges bad {s.n_edges_bad}  TIE {s.tie_pp*1e12:.4f} wander {s.wander_pp*1e12:.5f} per {s.per_dev*1e12:.4f} ps  duty {s.duty_min*100:.2f}..{s.duty_max*100:.2f}%  swing {s.swing_lo:.4f}..{s.swing_hi:.4f}  tr/tf {s.t_rise*1e12:.2f}/{s.t_fall*1e12:.2f} ps  iref min {s.iref_min:.4f} V  lock {s.lock_time*1e9 if s.lock_time is not None else -1:.2f} ns  {s.power*1e3:.3f} mW')
if __name__=='__main__':
 for name in sys.argv[1:]:
    if name.startswith('+'): measure(name[1:])
    elif name.startswith('-'): measure(name[1:],True)
    else: inspect(*[int(x) if i else x for i,x in enumerate(name.split(':'))])
