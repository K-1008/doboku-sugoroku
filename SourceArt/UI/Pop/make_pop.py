"""「スタート！」(T_Race_Start) と同じ立体的な字の絵を作る。 python make_pop.py -> *.png"""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H=os.path.dirname(os.path.abspath(__file__)); G='C:/Windows/Fonts/BIZ-UDGothicB.ttc'; K=3
DARK=(52,14,6)
def star(d,cx,cy,r,rot,fill): d.polygon([(cx+math.cos(rot+i*math.pi/5-math.pi/2)*(r if i%2==0 else r*.52),cy+math.sin(rot+i*math.pi/5-math.pi/2)*(r if i%2==0 else r*.52)) for i in range(10)],fill=fill)
def grad(size,box,c):
    y=np.clip((np.arange(size[1])-box[1])/max(1,box[3]-box[1]),0,1)[:,None]; xs=[i/(len(c)-1) for i in range(len(c))]
    a=np.stack([np.interp(y[:,0],xs,[q[k] for q in c]) for k in range(3)],-1).astype('uint8'); return Image.fromarray(np.broadcast_to(a[:,None,:],(size[1],size[0],3)).copy())
def pop(name,lines,W,HH,deco=True,arc=0,W0=None):
    """lines: (text, centre x, baseline, px, colours top..bottom)"""
    n=(W*K,HH*K); im=Image.new('RGBA',n,(0,0,0,0)); allm=Image.new('L',n,0); parts=[]
    for t,cx,base,px,cols in lines:
        f=ImageFont.truetype(G,px*K); s=int(px*.055*K); m=Image.new('L',n,0); widths=[f.getlength(c)*(.55 if c=='！' else 1) for c in t]
        gap=px*.05*K; tot=sum(widths)+gap*(len(t)-1); x=cx*K-tot/2
        for i,c in enumerate(t):      # every letter leans a little, like hand lettering
            u=(x+widths[i]/2-cx*K)/(tot/2+1); g=Image.new('L',(int(px*1.9*K),)*2,0); q=g.width//2
            if c=='！':      # a wedge and a round dot, as in the picture of the start
                e=ImageDraw.Draw(g); r=px*.1*K; e.ellipse((q-r,q+px*.43*K-2*r,q+r,q+px*.43*K),fill=255)
                e.polygon([(q-px*.105*K,q-px*.40*K),(q+px*.105*K,q-px*.40*K),(q+px*.055*K,q+px*.12*K),(q-px*.055*K,q+px*.12*K)],fill=255)
                e.ellipse((q-px*.105*K,q-px*.49*K,q+px*.105*K,q-px*.31*K),fill=255); e.ellipse((q-px*.055*K,q+px*.07*K,q+px*.055*K,q+px*.17*K),fill=255); g=g.rotate(-9,Image.BICUBIC)
            else: ImageDraw.Draw(g).text((q,q+px*.36*K),c,font=f,anchor='ms',fill=255,stroke_width=s,stroke_fill=255); g=g.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(9))
            g=g.rotate(-u*arc*.55+(3 if i%2 else -3)*(1 if len(t)>1 else 0),Image.BICUBIC); m.paste(255,(int(x+widths[i]/2-q),int(base*K-px*.36*K-q+arc*.9*K*u*u*px/100)),g); x+=widths[i]+gap
        parts.append((m,px,cols)); allm=Image.fromarray(np.maximum(np.asarray(allm),np.asarray(m)))
    big=max(p[1] for p in parts); r=lambda v:int(v*K)|1
    def grow(m,v):    # round growth: blur + threshold
        return m.filter(ImageFilter.GaussianBlur(v*K*.75)).point(lambda a:255 if a>10 else 0).filter(ImageFilter.GaussianBlur(K*.5))
    out=Image.new('L',n,0)
    for m,px,_ in parts: out=Image.fromarray(np.maximum(np.asarray(out),np.asarray(grow(m,px*.075))))
    dep=Image.new('L',n,0)
    for k in range(0,int(big*.05*K)+1,2): dep=Image.fromarray(np.maximum(np.asarray(dep),np.roll(np.asarray(out),k,0)))
    decoM=Image.new('L',n,0); decoC=Image.new('RGBA',n,(0,0,0,0))
    if deco:
        b=allm.getbbox(); d=ImageDraw.Draw(decoM); e=ImageDraw.Draw(decoC); q=big*.13*K
        for sx in (-1,1):
            X=b[0] if sx<0 else b[2]; Y0=(b[1]+b[3])/2; h=b[3]-b[1]
            for dx,dy,z in ((.05,-.62,1.15),(.62,.52,.95)): star(d,X+sx*dx*big*K,Y0+dy*h,q*z,.2*sx,255); star(e,X+sx*dx*big*K,Y0+dy*h,q*z,.2*sx,(255,206,36,255)); star(e,X+sx*dx*big*K-q*.1,Y0+dy*h-q*.12,q*z*.55,.2*sx,(255,236,120,255))
            for a,l in ((-.32,1.),(.12,.8)):
                x0,y0=X+sx*.42*big*K,Y0+a*h; an=a*.9; ux,uy=sx*math.cos(an),math.sin(an); L=big*.42*l*K; w0,w1=big*.035*K,big*.085*K
                p=[(x0-uy*w0,y0+ux*w0),(x0+ux*L-uy*w1,y0+uy*L+ux*w1),(x0+ux*L+uy*w1,y0+uy*L-ux*w1),(x0+uy*w0,y0-ux*w0)]; d.polygon(p,fill=255); e.polygon(p,fill=(255,150,20,255))
    dark=Image.fromarray(np.maximum(np.asarray(dep),np.asarray(grow(decoM,big*.035)) if deco else 0)); white=grow(dark,big*.022)
    sh=Image.fromarray(np.roll(np.asarray(white.filter(ImageFilter.GaussianBlur(4*K))),5*K,0)).point(lambda a:int(a*.35)); im.paste((0,0,0,255),(0,0),sh)
    im.paste((255,255,255,255),(0,0),white); im.paste(DARK+(255,),(0,0),dark); im.alpha_composite(decoC)
    for m,px,cols in parts:
        im.paste(grad(n,m.getbbox(),cols),(0,0),m); a=np.asarray(m).astype(float)/255
        inner=np.asarray(Image.fromarray((255-np.asarray(m))).filter(ImageFilter.GaussianBlur(px*.03*K))).astype(float)/255
        low=np.clip(np.roll(inner,-int(px*.035*K),0)-.25,0,1)*a; im.paste(tuple(int(v*.72) for v in cols[-1])+(255,),(0,0),Image.fromarray((low*210).clip(0,255).astype('uint8')))
        # the gloss: a thin bright band just inside the upper edge
        core=m.filter(ImageFilter.GaussianBlur(px*.022*K)).point(lambda v:255 if v>232 else 0); up=np.asarray(core).astype(int)-np.roll(np.asarray(core).astype(int),int(px*.045*K),0)
        yy=np.arange(n[1])[:,None]; b=m.getbbox(); fade=np.clip(1-(yy-b[1])/((b[3]-b[1])*.62),0,1); gl=(np.clip(up,0,255)*fade*.95).astype('uint8'); im.paste((255,255,255,255),(0,0),Image.fromarray(gl).filter(ImageFilter.GaussianBlur(K*.8)))
    im=im.resize((W,HH),Image.LANCZOS); im.save(f'{H}/{name}.png'); return im
GOLD=((255,246,70),(255,206,20),(255,122,10)); AQUA=((190,255,250),(70,226,236),(0,150,214)); RED=((255,190,90),(255,110,50),(222,34,20))
if __name__=='__main__':
    r=[pop('T_Pop_Finish',[('おわり！',480,212,150,GOLD)],960,300,arc=5),
       pop('T_Pop_Clean',[('ピカピカ！',560,210,150,AQUA)],1120,300,arc=4),
       pop('T_Pop_BridgeDone',[('てんけん かんりょう！',800,185,124,GOLD)],1600,270,arc=3)]
    pop('T_Pop_Plus5',[('みんなに +5てん',450,105,92,GOLD)],900,150,deco=False)
    pop('T_Pop_NextBridge',[('つぎの はしへ',450,105,92,((210,255,150),(130,226,40),(40,160,20)))],900,150,deco=False)
    r+=[pop(f'T_Pop_Count{i}',[(str(i),200,310,290,c)],400,400,deco=False) for i,c in ((3,GOLD),(2,GOLD),(1,RED))]
    # the faces of the player plates, and the striped tape
    for i in range(1,5):
        src=f'{H}/src/T_HUD_Player_{i}P.png'      # exported from /Game/UI/Minigame
        f=Image.open(src).convert('RGBA').crop((110-74,100-74,110+74,100+74)).resize((160,160),Image.LANCZOS)
        m=Image.new('L',(640,640),0); ImageDraw.Draw(m).ellipse((4,4,635,635),fill=255); f.putalpha(m.resize((160,160),Image.LANCZOS)); f.save(f'{H}/T_Pop_Face{i}P.png')
    t=Image.new('RGB',(960*4,14*4),(255,205,40)); d=ImageDraw.Draw(t)
    for x in range(-2,42): d.polygon([(x*96+0,56),(x*96+48,56),(x*96+104,0),(x*96+56,0)],fill=(30,30,34))
    t.resize((960,14),Image.LANCZOS).save(f'{H}/T_Pop_Tape.png')
    # nine-slice panel of the board messages (same family as the quiz board): dark rim, yellow frame, striped corners, bolts, cream inside
    w,h,z=400,240,4; p=Image.new('RGBA',(w*z,h*z),(0,0,0,0)); d=ImageDraw.Draw(p); R=lambda v,r,c:d.rounded_rectangle((v*z,v*z,(w-v)*z-1,(h-v)*z-1),r*z,fill=c)
    R(2,28,(43,26,14,255)); R(7,23,(255,196,30,255))
    st=Image.new('RGBA',p.size,(0,0,0,0)); e=ImageDraw.Draw(st)
    for x in range(-12,30): e.polygon([(x*28*z,h*z),((x*28+14)*z,h*z),((x*28+14+h)*z,0),((x*28+h)*z,0)],fill=(38,30,26,255))
    k=Image.new('L',p.size,0); e=ImageDraw.Draw(k); e.rounded_rectangle((7*z,7*z,(w-7)*z-1,(h-7)*z-1),23*z,fill=255)
    q=Image.new('L',p.size,0); e=ImageDraw.Draw(q); c=66*z
    for X,Y,a,b in ((0,0,1,1),(w*z,0,-1,1),(0,h*z,1,-1),(w*z,h*z,-1,-1)): e.polygon([(X,Y),(X+a*c,Y),(X,Y+b*c)],fill=255)
    from PIL import ImageChops; p.paste(st,(0,0),ImageChops.multiply(ImageChops.multiply(k,q),st.getchannel('A')))
    R(23,17,(43,26,14,255)); R(27,13,(255,250,232,255)); d.rounded_rectangle((33*z,33*z,(w-33)*z,(h-33)*z),9*z,outline=(244,214,150,255),width=2*z)
    for X in (w*z//2,): pass
    p.resize((w,h),Image.LANCZOS).save(f'{H}/T_Pop_Panel.png')
    # plate of the sewer gauge: the family of T_HUD_TimeRemain
    w,h=660,78; p=Image.new('RGBA',(w*z,h*z),(0,0,0,0)); d=ImageDraw.Draw(p)
    d.rounded_rectangle((0,0,w*z-1,h*z-1),39*z,fill=(52,18,8,255)); k=Image.new('L',p.size,0); ImageDraw.Draw(k).rounded_rectangle((5*z,5*z,(w-5)*z-1,(h-5)*z-1),34*z,fill=255)
    p.paste(grad(p.size,(0,0,w*z,h*z),((70,214,255),(20,160,240),(8,120,214))),(0,0),k); d=ImageDraw.Draw(p); d.rounded_rectangle((40*z,10*z,(w-40)*z,15*z),3*z,fill=(200,244,255,255))
    d.rounded_rectangle((170*z,20*z,622*z,68*z),24*z,fill=(52,18,8,255)); p.resize((w,h),Image.LANCZOS).save(f'{H}/T_Pop_GaugePlate.png')
    o=Image.new('RGB',(1900,1300),(96,120,120)); pos=((0,0),(0,320),(0,760),(1200,0),(1200,380),(1550,0))
    for i,p in zip(r,pos): i=i.resize((int(i.width*.9),int(i.height*.9))); o.paste(i,p,i)
    t=Image.open('C:/Users/kinosita/AppData/Local/Temp/claude/s/552174449324/scratchpad/tx/T_Race_Start.png').convert('RGBA'); o.paste(t,(940,1010),t); [o.paste(Image.open(f'{H}/T_Pop_Face{i}P.png'),(1200+170*(i-1),760),Image.open(f'{H}/T_Pop_Face{i}P.png')) for i in range(1,5)]; o.paste(Image.open(f'{H}/T_Pop_Tape.png'),(900,970)); [o.paste(Image.open(f'{H}/{n}.png'),q,Image.open(f'{H}/{n}.png')) for n,q in (('T_Pop_Panel',(20,1040)),('T_Pop_GaugePlate',(450,1100)),('T_Pop_Plus5',(0,560)),('T_Pop_NextBridge',(900,560)))]; o.save('C:/Users/kinosita/AppData/Local/Temp/claude/s/552174449324/scratchpad/pop.png')
