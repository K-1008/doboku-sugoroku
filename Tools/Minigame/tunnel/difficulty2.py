"""How often would people fail with the rules of 2026-12-24 (random time to the fall, but always a safe time)?
The people are made up: their reaction times are ASSUMPTIONS, not measurements."""
import random
from difficulty import WHO
R=dict(v=5.2,bs=.11,bm=5,n=10,len=220,g0=1.5,g1=1.0,gb=.10,s0=1.0,s1=.70,spread=.4,crowd=.25,w0=2.4,w1=1.6,stuck=2.2,place=.5,quick=.85)
def play(who,R,rnd):
    rate,mu,sd,slip,ex,_=WHO[who]; v0=R['v']*min(1,.2*rate); t=m=0.; boost=falls=0; late=[]; taught=0; n=R['n']
    P=lambda u:10+(R['len']-32)*(u+R['crowd']*u*(1-u))
    for k in range(n):
        a,b=P(k/n),P((k+1)/n); at=a+rnd.uniform(0,.6)*(b-a); d=max(0,at-m); v=v0*(1+R['bs']*boost); t+=d/v; m=max(m,at)
        if t>45: return m-(t-45)*v,None,falls,late
        w=k/(n-1); safe=R['s0']+(R['s1']-R['s0'])*w; luck=1+R['spread']*(rnd.uniform(0,1) if taught<1 else rnd.uniform(-1,1))
        g=max(safe,(R['g0']+(R['g1']-R['g0'])*w-R['gb']*boost)*luck)
        rt=max(.28,rnd.gauss(mu,sd))+(rnd.expovariate(1/ex)+.25 if rnd.random()<slip else 0)+.10
        if rt>g: falls+=1; late.append(k); assert rt>safe; t+=g+R['stuck']; boost=0; m+=v0*.5; continue
        m+=v0*rt*.9; t+=rt+R['place']; taught+=1
        if rt<R['quick']: boost=min(R['bm'],boost+1)
    v=v0*(1+R['bs']*boost); t+=max(0,R['len']-m)/v
    return (R['len'],t,falls,late) if t<=45 else (R['len']-(t-45)*v,None,falls,late)
def table(name,R):
    print(name)
    for w in WHO:
        rnd=random.Random(1); r=[play(w,R,rnd) for _ in range(6000)]; f=[x[2] for x in r]; g=[x[1] for x in r if x[1]]; L=[k for x in r for k in x[3]]
        print('  %s fall %.1f nomiss %2.0f%% exit %3.0f%% dist %.0fm  falls in 1st/2nd half %.2f/%.2f'%(w,sum(f)/len(f),100*f.count(0)/len(f),100*len(g)/len(r),sum(x[0] for x in r)/len(r),sum(k<5 for k in L)/len(r),sum(k>=5 for k in L)/len(r)))
if __name__=='__main__':
    table('in the game',R); table('no spread',dict(R,spread=0))
