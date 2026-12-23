"""All dimensions are in microns. Generate a parameter-free PDK subcircuit."""
class Circuit:
 def __init__(self):
    self.lines=[]
    self.idx=0
 def put(self,s):
    self.lines.append(s)
 def x(self,pins,model):
    self.idx+=1
    self.put(f'X{self.idx} {pins} {model}')
 def mos(self,k,d,g,s,w,l=.15,nf=1):
    b='vdd' if k.startswith('p') else 'vss'
    model=k[0]+'fet_01v8'+('_lvt' if k.endswith('l') else '')
    self.x(f'{d} {g} {s} {b}',f'sky130_fd_pr__{model} w={w:g} l={l:g} nf={nf}')
 def n(self,d,g,s,w=.6,l=.15,nf=1):
    self.mos('n',d,g,s,w,l,nf)
 def p(self,d,g,s,w=1.2,l=.15,nf=1):
    self.mos('p',d,g,s,w,l,nf)
 def inv(self,i,o,w=.6,r=2,nf=1):
    self.n(o,i,'vss',w,nf=nf)
    self.p(o,i,'vdd',w*r,nf=nf)
 def cap(self,a,ff,b='vss'):
    u=(ff*.5)**.5
    self.x(a+' '+b,f'sky130_fd_pr__cap_mim_m3_1 w={u:.5g} l={u:.5g}')
 def res(self,a,b,k):
    self.x(a+' '+b+' vss',f'sky130_fd_pr__res_high_po_0p35 l={(k-.74)/1.112:.5g}')
 def net(self):
    return '\n'.join(self.lines)+'\n'
def vco(c,n=.65,r=2.4,g=1.2,s=3,wn=1.2,rp=2.1,cl=0):
 c.put('* Replica biased ring')
 c.n('bp','vc','vss',n*4)
 c.p('bp','bp','vdd',n*r*4)
 for j in range(s):
    i=f'v{(j-1)%s}'
    o=f'v{j}'
    c.n('sn'+o,'vc','vss',n)
    c.p('sp'+o,'bp','vdd',n*r)
    c.n(o,i,'sn'+o,g)
    c.p(o,i,'sp'+o,g*1.8)
    if cl: c.cap(o,cl)
 c.inv('v0','b0',wn,rp)
def buf(c,scale=1,rat=2.5):
 c.put('* Fanout taper')
 for i,(w,nf) in enumerate([(4,2),(14,5),(48,16),(165,50)]):
    c.inv(f'b{i}',f'b{i+1}' if i<3 else 'out',w*scale,rat,nf)
def nand(c,a,b,o,w=.85,r=1.3):
 c.n(o,a,'y'+o,w)
 c.n('y'+o,b,'vss',w)
 c.p(o,a,'vdd',r*w)
 c.p(o,b,'vdd',r*w)
def nor(c,a,b,o,w=.55,r=3.4):
 c.p(o,a,'y'+o,r*w)
 c.p('y'+o,b,'vdd',r*w)
 c.n(o,a,'vss',w)
 c.n(o,b,'vss',w)
def tspc(c,clk,d,qn,w=.65):
 # single-phase positive edge, inverted output
 u='u'+qn
 b='b'+qn
 c.p('p'+qn,d,'vdd',2.5*w)
 c.p(u,clk,'p'+qn,2.5*w)
 c.n(u,d,'vss',w)
 c.p(b,clk,'vdd',2*w)
 c.n(b,clk,'g'+qn,1.8*w)
 c.n('g'+qn,u,'vss',1.8*w)
 c.p(qn,b,'vdd',2.0*w)
 c.n(qn,b,'h'+qn,1.25*w)
 c.n('h'+qn,clk,'vss',1.25*w)
def divider(c):
 c.put('* /2 toggle followed by /5 shift counter')
 c.inv('out','ob',.65)
 c.inv('ob','ck',2.3)
 tspc(c,'ck','t','t',1)
 c.inv('t','tn',1.3)
 c.inv('tn','ck2',3.8)
 tspc(c,'ck2','d0','q0n')
 tspc(c,'ck2','q0','q1n')
 tspc(c,'ck2','q1','q2n')
 c.inv('q0n','q0')
 c.inv('q1n','q1')
 c.inv('q2n','fb')
 nor(c,'q1','fb','d0')
def bias(c,pw=32,nw=1):
 c.put('* IREF current mirrors')
 c.p('iref','iref','vdd',pw,.45,8)
 c.p('bn','iref','vdd',pw,.45,8)
 c.n('bn','bn','vss',nw)
def detector(c):
 c.put('* Static NAND phase-frequency detector, shared delayed reset')
 for clk,q in [('ref','up'),('fb','dn')]:
    nand(c,q+'a',q+'b',q+'d')
    nand(c,clk,q+'d',q+'a')
    nand(c,clk,q+'a',q+'s')
    nand(c,q+'s',q+'b',q)
    nand(c,'rstb',q,q+'b')
 nand(c,'up','dn','readyb')
 c.inv('readyb','r1')
 c.inv('r1','r2')
 c.inv('r2','r3')
 c.inv('r3','rstb',1.1)
def startup(c):
 c.put('* Start in tracking mode. First reference sets the enable latch.')
 c.inv('en','por',.48,2)
 c.inv('por','en',.85,1.5)
 c.n('por','ref','vss',4)
 c.cap('en',36)
 c.cap('por',8,'vdd')
 # TG: precharge both terminals of filter R to replica gate voltage
 for a in ['vc','vi']:
    c.p(a,'en','pre',6,.15,2)
    c.n(a,'por','pre',3)
def cp(c,sw=24,pm=15,nm=5.25,pre=1.0,boost=6,clamp=.95):
 c.put('* Mirrored currents and startup replica')
 for o in ['iref','nb']:
    c.mos('pl',o,'iref','vdd',16,.35,4)
 c.n('nb','nb','vss',6,.45,2)
 c.mos('pl','pre','iref','vdd',16*boost,.35,4*boost)
 c.n('pre','pre','vss',pre*boost,.15,boost)
 c.cap('iref',500)
 c.cap('nb',500)
 c.put('* Source-switched charge pump')
 nand(c,'up','en','u1',1.6)
 c.inv('u1','u2',1.8)
 c.inv('u2','u3',4)
 nand(c,'dn','en','d1',1.6)
 c.inv('d1','d2',3)
 c.p('sp','u3','vdd',sw,.15,4)
 c.mos('pl','cp','iref','sp',pm,.35,2)
 c.n('sn','d2','vss',sw*.5,.15,2)
 c.n('cp','nb','sn',nm,.45)
 # Reset floating source nodes to cut off residual subthreshold currents
 if clamp:
    c.mos('pl','sp','u2','pre',3.6,.35)
    c.cap('pre',900)
    c.p('sn','d2','vdd',clamp*2.2)
def sampler(c,ws=1.6,comp=.4875,delay=64,cpff=400):
 c.put('* Blank the charge pump during phase comparison; match both ends with dummy switches')
 c.inv('ref','sd0',.42)
 c.cap('sd0',delay)
 c.inv('sd0','sd1',.6)
 c.cap('sd1',delay)
 c.inv('sd1','sd2',1)
 nand(c,'ref','sd2','sdb',1.8)
 c.inv('sdb','sd',1.5)
 c.cap('cp',cpff)
 c.x('cp sd vc vc',f'sky130_fd_pr__pfet_01v8_lvt w={ws:g} l=0.35')
 for a in ['cp','vc']:
    c.x(f'{a} sdb {a} vc',f'sky130_fd_pr__pfet_01v8_lvt w={ws*comp:g} l=0.35')
def filt(c,ci=17000,cf=1800,res=3.15):
 c.put('* Lead-lag loop filter')
 c.cap('vi',ci)
 c.res('vi','vc',res)
 c.cap('vc',cf)
def make(osc={},drv={'scale':1.4,'rat':2.21},pump={},loop={},sample={}):
 c=Circuit()
 c.put('.subckt pll vdd vss iref ref out')
 vco(c,**osc)
 buf(c,**drv)
 divider(c)
 detector(c)
 startup(c)
 cp(c,**pump)
 sampler(c,**sample)
 filt(c,**loop)
 c.put('.ends pll')
 return c.net()
if __name__=='__main__':
 import sys,ast
 from pathlib import Path
 Path('pll.spice').write_text(make(**(ast.literal_eval(sys.argv[1]) if len(sys.argv)>1 else {})))
