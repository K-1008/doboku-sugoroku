"""「トンネルほりの遊び方」の絵。写真は試作のゲーム画面、形はほかのミニゲームの説明の絵に合わせる。2026-12-24"""
import glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
R='Saved/ChatRoles/minigame4/'; OUT='Saved/ChatRoles/intro_art/T_TunnelDigIntro.png'; S=2; W,H=1672,941
shots=sorted(glob.glob(R+'shots/i4/g_*.jpg')); film=sorted(glob.glob(R+'f_card/c*.png'));   # rec.ps1 -Tag card, seconds 46-55.5 at 15 a second
res=Image.open(sorted(glob.glob(R+'shots/n3/g_*.jpg'))[-12]).convert('RGB')
F=lambda n:ImageFont.truetype('C:/Windows/Fonts/UDDigiKyokashoN-B.ttc',int(n*S))
bg=ImageEnhance.Brightness(res.resize((W*S,H*S)).filter(ImageFilter.GaussianBlur(34*S))).enhance(1.02)
# the ground: a strip of the earth along the bottom
earth=Image.open(shots[66]).convert('RGB').crop((1150,130+225*1+20,1900,130+225*2-8)).resize((W*S,int(230*S))).filter(ImageFilter.GaussianBlur(3*S)); bg.paste(earth,(0,H*S-earth.height))
im=bg; d=ImageDraw.Draw(im)
def shadow(box,r,off=7):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle([v*S for v in (box[0]+off*.4,box[1]+off,box[2]+off*.4,box[3]+off)],r*S,fill=120); im.paste((40,25,10),(0,0),m.filter(ImageFilter.GaussianBlur(5*S)))
def rr(box,r,fill,line=None,w=0): d.rounded_rectangle([v*S for v in box],r*S,fill=fill,outline=line,width=int(w*S))
def width(parts,px): return sum(d.textlength(p[0],font=F(px)) for p in parts)/S
def line(x,base,parts,px,col,edge=None,ew=0,center=False,ruby=True):
    """parts = (text, furigana[, colour])"""
    if center: x-=width(parts,px)/2
    for pas in ((1,0) if edge else (0,)):
        X=x*S
        for p in parts:
            s,rb=p[0],p[1]; c=p[2] if len(p)>2 else col; L=d.textlength(s,font=F(px))
            a=dict(anchor='ls')
            if pas: d.text((X,base*S),s,font=F(px),fill=edge,stroke_width=int(ew*S),stroke_fill=edge,**a)
            else: d.text((X,base*S),s,font=F(px),fill=c,stroke_width=int(px*.025*S),stroke_fill=c,**a)
            if rb and ruby:
                rp=px*.40; rl=d.textlength(rb,font=F(rp)); q=(X+(L-rl)/2,(base-px*.93)*S)
                if pas: d.text(q,rb,font=F(rp),fill=edge,stroke_width=int(ew*.6*S),stroke_fill=edge,**a)
                else: d.text(q,rb,font=F(rp),fill=c,stroke_width=int(.4*S),stroke_fill=c,**a)
            X+=L
# title on a board
shadow((336,24,1336,176),30); rr((336,24,1336,176),30,(122,70,28),(255,214,120),6); rr((350,38,1322,162),22,(148,88,38))
for y in (68,100,132): d.line((362*S,y*S,1310*S,y*S),fill=(134,78,32),width=2*S)
line(W/2,143,[('トンネルほり',''),('の ',''),('遊','あそ'),('び',''),('方','かた')],80,(255,226,60),(92,44,10),9,center=True)
CARDS=[((40,204,556,752),(26,112,216),(232,243,255),'1',[('どんどん ほろう！','')]),
       ((578,204,1094,752),(214,40,40),(255,238,236),'2',[('赤','あか'),('く なったら ささえよう！','')]),
       ((1116,204,1632,752),(24,140,60),(234,250,234),'3',[('はやい',''),('人','ひと'),('が ',''),('勝','か'),('ち！','')])]
def photo(img,box,line_col):
    x0,y0,x1,y1=box; w,h=int((x1-x0)*S),int((y1-y0)*S); s=max(w/img.width,h/img.height); q=img.resize((int(img.width*s)+1,int(img.height*s)+1),Image.LANCZOS)
    q=q.crop(((q.width-w)//2,(q.height-h)//2,(q.width-w)//2+w,(q.height-h)//2+h)); q=ImageEnhance.Brightness(q).enhance(1.15); m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w-1,h-1),14*S,fill=255)
    im.paste(q,(int(x0*S),int(y0*S)),m); rr(box,14,None,line_col,3)
def lane(i,r,x0,x1): return Image.open(film[i]).convert('RGB').crop((x0,130+225*r+7,x1,130+225*r+221))
PH=[lane(71,2,446,926),None,Image.open(sorted(glob.glob(R+'f_goal2/c*.png'))[48]).convert('RGB').crop((1190,130+225+7,1680,130+225+221))]     # rec.ps1 -Tag goal ... -TunnelNoFolk -TunnelFrom=205, seconds 11-25 at 10
for (b,c,pale,n,t),ph in zip(CARDS,PH):
    shadow(b,30); rr(b,30,c,(255,255,255),6); rr((b[0]+16,b[1]+84,b[2]-16,b[3]-16),20,pale)
    ptn=36 if n!='2' else 32; line((b[0]+88+b[2]-10)/2,b[1]+68,t,ptn,(255,255,255),None,0,center=True)
    d.ellipse([v*S for v in (b[0]-14,b[1]-16,b[0]+82,b[1]+80)],fill=c,outline=(255,255,255),width=6*S); d.text(((b[0]+34)*S,(b[1]+39)*S),n,font=F(62),anchor='mm',fill=(255,255,255),stroke_width=2*S,stroke_fill=(255,255,255))
    if ph: photo(ph,(b[0]+28,b[1]+96,b[2]-28,b[1]+96+212),c)
    else:                                                  # before -> after
        x,y=b[0]+28,b[1]+96; photo(lane(21,0,517,741),(x,y,x+220,y+212),c); photo(lane(80,0,468,712),(x+240,y,x+460,y+212),(24,140,60))
        a=[(x+206,y+88),(x+230,y+88),(x+230,y+68),(x+262,y+106),(x+230,y+144),(x+230,y+124),(x+206,y+124)]; d.polygon([(int(u*S),int(v*S)) for u,v in a],fill=(255,200,30),outline=(120,60,0),width=4*S)
def key(x,y,s,w,col):
    rr((x-w/2,y-25,x+w/2,y+31),12,tuple(int(v*.6) for v in col)); rr((x-w/2,y-27,x+w/2,y+25),12,col,(255,255,255),3); d.text((x*S,(y-1)*S),s,font=F(28),anchor='mm',fill=(255,255,255),stroke_width=S,stroke_fill=(255,255,255))
def pad(x,y,s,col): d.ellipse([v*S for v in (x-29,y-26,x+29,y+32)],fill=tuple(int(v*.6) for v in col)); d.ellipse([v*S for v in (x-29,y-30,x+29,y+28)],fill=col,outline=(255,255,255),width=3*S); d.text((x*S,(y-1)*S),s,font=F(36),anchor='mm',fill=(255,255,255),stroke_width=S,stroke_fill=(255,255,255))
def keys(b,k,w,p,col):
    y=b[1]+366; rr((b[0]+28,y-42,b[2]-28,y+44),14,(255,255,255))
    for x,l in ((b[0]+82,'キーボード'),(b[0]+350,'コントローラー')): d.text((x*S,(y+2)*S),l,font=F(15.5),anchor='mm',fill=(70,80,100))
    key(b[0]+202,y+1,k,w,col); pad(b[0]+448,y+1,p,col)
GR,RE=(20,140,56),(206,30,30); INK,DR,DG=(20,50,100),(130,16,16),(10,84,40)
keys(CARDS[0][0],'スペース',126,'A',GR); keys(CARDS[1][0],'Enter',112,'B',RE)
def dots(b,rows,col,y0,px,gap):
    for k,r in enumerate(rows): y=b[1]+y0+k*gap; d.ellipse([v*S for v in (b[0]+34,y-18,b[0]+48,y-4)],fill=col); line(b[0]+58,y,r,px,col)
dots(CARDS[0][0],[[('ボタンを れんだ すると すすむ','')],[('長','なが'),('さは 220メートル','')]],INK,464,28,52)
dots(CARDS[1][0],[[('赤','あか'),('くなって すぐ おせば まにあう','')],[('おそいと ',''),('岩','いわ'),('が おちて ',''),('止','と'),('まる！','')]],DR,464,26,52)
b=CARDS[2][0]; dots(b,[[('はやく ',''),('出口','でぐち'),('に ついた ',''),('人','ひと'),('が 1',''),('位','い')],[('はやく ささえると スピードアップ','',(214,70,0))],[('出口','でぐち'),('に ',''),('近','ちか'),('いほど むずかしい','')]],DG,362,25,52)
# limit
y=b[1]+500; rr((b[0]+28,y-14,b[2]-28,y+22),12,(255,255,255)); line((b[0]+b[2])/2,y+15,[('せいげん ',''),('じかん ',''),('45','',(230,90,0)),(' びょう','')],25,DG,center=True)
# start
B=(300,786,1372,904); shadow(B,56); rr(B,56,(255,196,20),(120,60,0),6); rr((B[0]+12,B[1]+11,B[2]-12,B[1]+52),40,(255,222,90))
line(W/2,868,[('ボタンを おして スタート！','')],60,(255,255,255),(20,70,170),8,center=True)
im=im.resize((W,H),Image.LANCZOS); im.save(OUT); im.save(R+'look.png')
