"""Discrete time loop poles as a function of control sensitivity, delivered current and feedback path delay."""
import numpy as np
from scipy.linalg import expm
def poles(t=10.,kv=4,ip=70,ci=22,cf=1.8,cp=.4,r=2.2,rs=5,delay=1.1):
 # time error in ns, voltages, nF/us
 def propagate(rsw,dt):
    return expm(np.array([[0.,0.,0.,-kv],
                          [0.,-1/(rsw*cp),0.,1/(rsw*cp)],
                          [0.,0.,-1/(r*ci),1/(r*ci)],
                          [0.,1/(rsw*cf),1/(r*cf),-(1/r+1/rsw)/cf]])*dt)
 step=np.eye(4)
 step[1,0]=ip*.001/cp
 return np.linalg.eigvals(propagate(rs,t-delay)@propagate(1e10,delay)@step)
if __name__=='__main__':
 for r in (2.15,2.6,2.9):
    for k,ip,t,rs,dt in [(1.72,50,10,4,2.1),(1.72,65,10,4,2.1),(4.15,61,11.76,5.3,1.1),(4.8,62,11.11,3.8,1.1),(6.25,65,11.11,5,1.05),(6.25,94,11.11,5,1.05),(5,85,9.09,5,1.1)]:
        print(r,k,ip,np.round(poles(t,k,ip,r=r,rs=rs,delay=dt),3))
