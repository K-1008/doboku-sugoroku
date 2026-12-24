"""How often would people fail? The rules of the tunnel game with made-up people (reaction times are ASSUMPTIONS)."""
import random
#            presses/s, reaction mean, sd, share of slips (much too late), slip extra, presses B at a feint
WHO={'得意な人':(7.0,.38,.06,.03,.4,.08),'おとな':(6.0,.50,.09,.05,.5,.12),'高学年':(5.5,.60,.13,.08,.6,.22),'低学年':(4.5,.78,.18,.12,.7,.35)}
def play(who,R,rnd):
    rate,mu,sd,slip,ex,fp=WHO[who]; v0=R['v']*min(1,.2*rate); m=t=0.; boost=falls=0; ev=[]
    for k in range(R['n']): ev.append((R['first']+R['gap']*k+rnd.uniform(0,R['jit']),1,k))
    for k in range(R['feint']): ev.append((rnd.uniform(25,R['len']-10),0,k))
    for at,real,k in sorted(ev):
        d=max(0,at-m); t+=d/(v0*(1+R.get('bs',.16)*boost)); m=max(m,at)
        if t>45: return m-(t-45)*v0*(1+R.get('bs',.16)*boost),None,falls
        if not real:
            if rnd.random()<fp: t+=.6
            continue
        a=k/(R['n']-1); grace=R['g0']+(R['g1']-R['g0'])*a-R.get('gb',0)*boost; grace=max(grace,R.get('gf',0)); wait=R['w0']+(R['w1']-R['w0'])*a
        rt=max(.28,rnd.gauss(mu,sd))+(rnd.expovariate(1/ex)+.25 if rnd.random()<slip else 0)
        dig=rt+.10                                            # the last presses still work
        if dig>grace or rt+.16>max(wait,grace+.5): falls+=1; t+=grace+R['stuck']; boost=0; m+=v0*.5; continue
        m+=v0*dig*.9; t+=rt+.16+R['place']
        if rt+.16<R['quick']: boost=min(R.get('bm',3),boost+1)
    t+=max(0,R['len']-m)/(v0*(1+R.get('bs',.16)*boost))
    return (R['len'],t,falls) if t<=45 else (R['len']-(t-45)*v0*(1+R.get('bs',.16)*boost),None,falls)
def table(name,R):
    print(name)
    for w in WHO:
        rnd=random.Random(1); r=[play(w,R,rnd) for _ in range(6000)]; f=[x[2] for x in r]; g=[x[1] for x in r if x[1]]
        print('  %s 失敗 平均%.1f回 ノーミス%2.0f%%  出口まで%3.0f%% (%.0f秒)  距離%.0fm'%(w,sum(f)/len(f),100*f.count(0)/len(f),100*len(g)/len(r),sum(g)/max(1,len(g)),sum(x[0] for x in r)/len(r)))
old=dict(v=5.2,n=8,first=10,gap=22.5,jit=14,feint=0,len=200,g0=.9,g1=.9,w0=3.5,w1=3.5,stuck=2.2,place=.28,quick=.75)
if __name__=='__main__':
    table('今の決まり',old)
    for g0,g1,gb,gf,bs,bm,L,n in ((1.25,1.1,.14,.45,.11,5,220,10),(1.25,1.1,.13,.48,.11,5,220,10),(1.3,1.15,.15,.45,.11,5,220,10),(1.3,1.15,.15,.45,.12,5,230,10)):
        table(f'案 grace {g0}->{g1} 1段-{gb} 下限{gf} 加速{bs}x{bm} 長さ{L} 回数{n}',dict(old,n=n,gap=(L-20-12)/n,jit=12,len=L,g0=g0,g1=g1,gb=gb,gf=gf,bs=bs,bm=bm,w0=2.4,w1=1.6,place=.5,quick=.85))
