from read import *
def pulse(name):
 d,w=load(name)
 t=w['time']*1e12
 a,b=cross(t,w['ref'],d.vdd*.5)[-2:]
 grid=np.arange(0,b-a-20,2.)
 def samp(k):
    return np.interp(a+grid,t,w[k])
 u=samp('vc')*1e3
 v=samp('vi')*1e3
 cp=samp('cp')*1e3
 # average out VCO ripple for diagnostic
 from scipy.ndimage import uniform_filter1d
 q=uniform_filter1d((u-v[0])*1.8+(v-v[0])*22+(cp-v[0])*.4,125)
 print(name,round(a/1e3,1),'Vc-Vi(uV), Cp-Vi(uV), Q(fC), sp(mV), sn(mV)')
 for i in [150,300,400,500,600,750,1000,1250,1500,2000,2500,3000,3500,4000]:
    print(i*2,np.round([(u-v)[i]*1e3,(cp-v)[i]*1e3,q[i],samp('sp')[i]*1e3,samp('sn')[i]*1e3],3))
for k in sys.argv[1:]:pulse(k)
