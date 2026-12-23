from bench import *
from design import *
for p in [1,2,3,4,5]:
 c=Circuit()
 src=''
 variants=[('p',32,.45),('p',80,.15),('p',160,.15),('pl',16,.35),('pl',32,.35),('pl',64,.35),('p',120,.35)]
 for j,(k,w,l) in enumerate(variants):
    a=f'a{j}'
    c.mos(k,a,a,'vdd',w,l,int(w/4))
    src+=f'I{j} {a} 0 100u\n'
 res=run('id'+str(p),p,c.net(),src,4,' '.join(f'v(a{i})' for i in range(len(variants))),dt=25)
 print(p,np.round(res[1:,-1],3))
