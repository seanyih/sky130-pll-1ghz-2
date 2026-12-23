from read import *
def decay(name):
    d,w=load(name)
    t=w['time']*1e12
    v=d.vdd
    f=cross(t,w['fb'],v/2); rr=cross(t,w['ref'],v/2)
    er=np.array([f[np.argmin(abs(f-a))]-a for a in rr[:-1]])
    # two-pole fit to late phase response
    for n in (10,18,24):
        a,b,c=np.linalg.lstsq(np.stack([er[-n-1:-1],er[-n-2:-2],np.ones(n)],1),er[-n:],rcond=None)[0]
        print(name,n,'detector offset ps %g'%(c/(1-a-b)),'roots',np.round(np.roots([1,-a,-b]),4),'amplitude per cycle %.4f'%np.sqrt(abs(b)))
    print('fb offsets',np.round(er[-13:],3))
for k in sys.argv[1:]:decay(k)
