import sys, subprocess, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
W,H,FPS=1920,1080,30
BAR=138
F='/usr/share/fonts/truetype/dejavu/'
def font(s,n='DejaVuSerif.ttf'): return ImageFont.truetype(F+n,s)
SANS='DejaVuSans.ttf'; BOLD='DejaVuSerif-Bold.ttf'

def grad(top,bot):
    t=np.linspace(0,1,H)[:,None,None]
    a=np.array(top,float)*(1-t)+np.array(bot,float)*t
    return Image.fromarray(np.repeat(a,W,1).astype(np.uint8))
def glow(img,cx,cy,rx,ry,color,a):
    y,x=np.ogrid[0:H,0:W]
    g=np.exp(-(((x-cx)/rx)**2+((y-cy)/ry)**2))[...,None]*a
    arr=np.asarray(img,float)
    return Image.fromarray(np.clip(arr+g*np.array(color),0,255).astype(np.uint8))
def layer(): return Image.new('RGBA',(W,H),(0,0,0,0))
def put(img,l,blur=0):
    if blur: l=l.filter(ImageFilter.GaussianBlur(blur))
    img.paste(l,(0,0),l); return img
def shape(img,pts,fill,blur=1.2):
    l=layer(); ImageDraw.Draw(l).polygon(pts,fill=fill); return put(img,l,blur)
def ell(img,box,fill,blur=1.2):
    l=layer(); ImageDraw.Draw(l).ellipse(box,fill=fill); return put(img,l,blur)
def rect(img,box,fill,blur=0,r=0):
    l=layer(); ImageDraw.Draw(l).rounded_rectangle(box,r,fill=fill); return put(img,l,blur)
def text(img,xy,s,f,fill,anchor='mm'):
    l=layer(); ImageDraw.Draw(l).text(xy,s,font=f,fill=fill,anchor=anchor); return put(img,l)

def person(img,cx,cy,s,col=(4,5,9,255),rim=None):
    def draw(dx,c):
        P=lambda pts:[(cx+dx+x*s,cy+y*s) for x,y in pts]
        l=layer(); d=ImageDraw.Draw(l)
        d.polygon(P([(-190,420),(-175,190),(-130,105),(-45,70),(-38,20),(38,20),(45,70),(130,105),(175,190),(190,420)]),fill=c)
        d.ellipse(P([(-78,-140),(78,55)]),fill=c)
        d.chord(P([(-90,-165),(90,20)]),165,375,fill=c)
        put(img,l,1.5)
    if rim: draw(-7*s,rim)
    draw(0,col)

def woman(img,cx,cy,s,alpha=1.0):
    l=Image.new('RGB',(W,H)); l.paste(img); base=img.copy()
    P=lambda pts:[(cx+x*s,cy+y*s) for x,y in pts]
    hair=(2,2,3,255)
    shape(l,P([(-60,-185),(60,-185),(130,-90),(150,120),(190,460),(-190,460),(-150,120),(-130,-90)]),hair,3)
    ell(l,P([(-68,-125),(68,95)]),(214,214,208,255),2)
    for sx in (-30,30):
        ell(l,P([(sx-27,-50),(sx+27,8)]),(70,70,72,200),7*s)
        ell(l,P([(sx-18,-38),(sx+18,-4)]),(0,0,0,255),1)
        ell(l,P([(sx-3,-27),(sx+3,-21)]),(150,150,150,255),0)
    ell(l,P([(-19,42),(19,64)]),(25,8,10,255),3)
    for side in (-1,1):
        shape(l,P([(0,-140),(side*75,-110),(side*88,0),(side*105,200),(side*55,330),(side*66,90),(side*55,-30),(side*30,-95)]),hair,2)
    shape(l,P([(-12,-135),(10,-135),(-6,-55),(-20,10),(-18,-60)]),hair,1)
    return Image.blend(base,l,alpha)

def phone(img,box,glowc=(30,45,70)):
    x0,y0,x1,y1=box
    rect(img,(x0-22,y0-22,x1+22,y1+22),(8,8,11,255),1,70)
    rect(img,box,glowc+(255,),0,52)
    rect(img,((x0+x1)/2-80,y0+16,(x0+x1)/2+80,y0+52),(2,2,3,255),0,18)

def room(morning=False):
    if morning: img=grad((150,128,104),(70,56,46))
    else: img=grad((13,19,32),(3,4,8))
    d=ImageDraw.Draw(img)
    # window
    sky=(255,226,170) if morning else (38,62,100)
    d.rectangle((1260,220,1640,660),fill=sky)
    if not morning:
        d.ellipse((1510,270,1575,335),fill=(205,215,230))
    fr=(52,40,32) if morning else (5,7,12)
    d.rectangle((1250,210,1650,670),outline=fr,width=18)
    d.line((1450,220,1450,660),fill=fr,width=12); d.line((1260,440,1640,440),fill=fr,width=12)
    img=glow(img,1450,440,380,380,(255,190,110) if morning else (20,40,75),0.8 if morning else 0.7)
    shape(img,[(1260,660),(1640,660),(1200,1080),(450,1080)],(255,214,150,70) if morning else (70,110,170,28),25)
    rect(img,(0,850,W,H),(62,45,34,255) if morning else (4,5,8,255),3)
    return img

def chair(img,x,y):
    c=(10,11,17,255)
    rect(img,(x-270,y+30,x+270,y+330),c,2,70)
    rect(img,(x-330,y+180,x-230,y+420),c,2,45); rect(img,(x+230,y+180,x+330,y+420),c,2,45)

def door(light=True):
    img=grad((9,9,13),(2,2,4))
    rect(img,(690,170,1230,950),(34,21,17,255))
    for b in [(750,235,935,500),(985,235,1170,500),(750,560,935,880),(985,560,1170,880)]:
        rect(img,b,(23,14,12,255),2,6)
    ell(img,(1150,560,1190,600),(150,122,70,255))
    rect(img,(665,145,1255,172),(14,9,8,255)); rect(img,(665,145,692,950),(14,9,8,255)); rect(img,(1228,145,1255,950),(14,9,8,255))
    rect(img,(0,950,W,H),(8,6,6,255))
    img=glow(img,780,420,520,480,(34,30,38),1)
    if light:
        rect(img,(695,950,1225,968),(255,196,110,255),3)
        img=glow(img,960,975,380,70,(120,80,35),1)
    return img

def camview(turn=0.0,w=0.0,msg=False,dark=1.0):
    img=grad((28,36,40),(9,12,15))
    rect(img,(140,200,520,1000),(14,18,22,255),5)
    rect(img,(1430,130,1760,1000),(2,3,4,255),5)
    img=glow(img,330,300,330,330,(45,55,50),1)
    if w>0: img=woman(img,1270,470,1.15,w)
    # Murad
    cx=880+int(turn*40)
    person(img,cx,560,1.55,(24,27,31,255),(85,105,112,255))
    skin=(122,116,108,255)
    fx=cx+turn*75; k=1-turn*0.45
    ell(img,(fx-92*k,390,fx+92*k,620),skin,5)
    shape(img,[(cx-125,470),(cx-105,350),(cx,310),(cx+112,360),(cx+125,470),(fx+75*k,425),(fx,410),(fx-80*k,440)],(9,9,11,255),3)
    for sx in (-38,38):
        e=fx+sx*k+turn*12
        ell(img,(e-24*k,475,e+24*k,500),(200,200,195,255),1.5)
        ell(img,(e-8+turn*13,477,e+8+turn*13,498),(8,8,10,255),0.8)
        shape(img,[(e-30*k,455),(e+28*k,443 if sx<0 else 458),(e+28*k,452 if sx<0 else 467),(e-30*k,465 if sx<0 else 452)],(20,18,18,255),1.5)
    shape(img,[(fx-5,500),(fx+18*k+turn*20,548),(fx-8,552)],(95,90,85,255),2)
    ell(img,(fx-26*k,568,fx+26*k,594),(30,14,14,255),2)
    return img

def bubble(img,s,a):
    l=layer(); d=ImageDraw.Draw(l)
    d.rounded_rectangle((430,255,1490,435),42,fill=(34,36,44,int(240*a)))
    d.text((485,298),'Naməlum nömrə  •  indi',font=font(32,SANS),fill=(160,165,180,int(255*a)),anchor='lm')
    d.text((485,371),s,font=font(46,SANS),fill=(255,255,255,int(255*a)),anchor='lm')
    return put(img,l)

# ---- scenes: (duration, function(t)->(img, zoom, subtitle, color)) ----
C={}
def cached(k,f):
    if k not in C: C[k]=f()
    return C[k].copy()
WHITE=(236,236,236); RED=(255,110,100); MOM=(255,206,140)

def s_title(t):
    img=Image.new('RGB',(W,H),(0,0,0))
    img=glow(img,960,540,520,200,(55,0,4),min(1,t/3))
    a=int(255*min(1,max(0,(t-1)/2)))
    text(img,(960,515),'SONUNCU ZƏNG',font(122,BOLD),(225,225,225,a))
    text(img,(960,645),'bir gecə  •  bir nömrə  •  bir səs',font(36),(150,60,60,int(a*min(1,max(0,(t-3))))))
    return img,1+t*0.006,'',WHITE
def base_room():
    img=room(); chair(img,720,600); person(img,720,600,1.0,(3,4,8,255),(55,90,135,255))
    rect(img,(695,840,760,872),(120,170,225,255),2,8)
    return glow(img,725,840,90,60,(30,55,85),1)
def s_room(t):
    img=cached('room',base_room)
    text(img,(330,330),'03:17',font(96,'DejaVuSansMono-Bold.ttf'),(215,40,40,255 if int(t*2)%2==0 or t>3 else 140))
    sub='Gecə saat 03:17.' if 1.5<t<6 else ('Murad evdə tək oturmuşdu.' if 7<t<12.5 else '')
    return img,1+t*0.009,sub,WHITE
def s_ring(t):
    img=Image.new('RGB',(W,H),(4,5,9)); ring=(t%2.2)<1.3 and t<9
    if ring: img=glow(img,960,540,480,520,(20,45,80),1)
    dx=int(8*math.sin(t*95)) if ring else 0
    phone(img,(720+dx,170,1200+dx,910))
    text(img,(960+dx,300),'Naməlum nömrə',font(44,SANS),(255,255,255,255))
    text(img,(960+dx,360),'zəng edir...',font(30,SANS),(170,185,210,255))
    ell(img,(895+dx,440,1025+dx,570),(60,70,95,255)); text(img,(960+dx,505),'?',font(74,SANS),(220,225,235,255))
    ell(img,(775+dx,730,885+dx,840),(190,45,45,255)); ell(img,(1035+dx,730,1145+dx,840),(45,170,85,255))
    if t>8.6: ell(img,(1025+dx,720,1155+dx,850),(255,255,255,90),4)
    return img,1+t*0.012,'',WHITE
def base_call():
    img=room(); person(img,800,520,1.75,(5,6,11,255),(70,110,165,255))
    shape(img,[(948,420),(995,410),(1035,610),(990,625)],(12,14,20,255))
    shape(img,[(985,590),(1045,590),(1150,1080),(1010,1080)],(5,6,11,255))
    return glow(img,975,470,100,150,(35,70,110),1)
def s_call(t):
    img=cached('call',base_call); sub=''; col=WHITE
    if 1<t<3.8: sub='Murad: — Alo?.. Kimdir?'
    elif 4.8<t<7.6: sub='Telefondan onun ÖZ SƏSİ gəldi.'
    elif 8.2<t<12.4: sub='— Murad... nə olursa olsun, qapını açma.'; col=RED
    elif 13.2<t<16.6: sub='— Mən artıq evdəyəm...'; col=RED
    return img,1.0+t*0.016,sub,col
def base_drop():
    img=grad((5,7,12),(10,11,17))
    shape(img,[(250,520),(1670,520),(1920,1080),(0,1080)],(26,19,17,255),3)
    l=layer(); d=ImageDraw.Draw(l); d.polygon([(800,700),(1080,665),(1190,850),(895,895)],fill=(8,9,12,255))
    d.polygon([(828,712),(1066,684),(1160,837),(908,870)],fill=(36,62,92,255)); put(img,l,1)
    return glow(img,985,780,260,170,(25,48,75),1)
def s_drop(t):
    img=cached('drop',base_drop)
    if t>3.2: img=Image.blend(img,Image.new('RGB',(W,H)),min(.75,(t-3.2)*1.5))
    return img,1.06+t*0.012,'Murad qorxu içində telefonu yerə qoydu.' if t<4 else '',WHITE
def s_knock(t):
    img=cached('door',door); sub='TAQ!  TAQ!  TAQ!' if 1.8<t<5.2 else ''
    z=1+t*0.012
    for k in (1.8,2.8,3.8):
        if 0<=t-k<0.25: z+=0.035*(1-(t-k)*4)
    return img,z,sub,WHITE
def s_mom(t):
    img=cached('door',door)
    if t>1:
        o=40*math.sin(t*0.6)
        for x in (885,1010): rect(img,(x+o,948,x+o+48,972),(6,3,2,255),3)
    sub=''; col=MOM
    if 1<t<6: sub='— Oğlum, qapını aç... mənəm...'
    elif 7<t<10.5: sub='Bu, anasının səsi idi.'; col=WHITE
    elif 11.5<t<14: sub='— Üşüyürəm, oğlum...'
    return img,1.05+t*0.018,sub,col
def base_photo():
    img=grad((10,8,8),(2,2,3)); img=glow(img,960,540,500,450,(45,28,12),1)
    rect(img,(700,180,1220,850),(92,68,38,255),2,8); rect(img,(735,215,1185,815),(150,128,100,255))
    person(img,960,490,0.78,(66,50,42,255))
    ell(img,(908,420,1012,540),(172,142,112,255),3)
    shape(img,[(1100,180),(1220,180),(1220,330)],(5,4,4,255),1)
    ell(img,(1300,700,1335,790),(255,170,70,255),6); rect(img,(1302,775,1333,900),(190,180,160,255),2)
    return glow(img,1318,740,110,130,(110,65,20),1)
def s_photo(t):
    return cached('photo',base_photo),1.02+t*0.014,'Amma Muradın anası 3 il əvvəl vəfat etmişdi.' if t>1 else '',WHITE
def overlay_cam(img,t):
    text(img,(150,222),'● REC   ÖN KAMERA',font(34,SANS),(255,80,70,255),'lm')
    text(img,(1770,222),'03:%02d'%(19 if t<60 else 20),font(34,SANS),(230,230,230,255),'rm')
    return img
def s_cam(t):
    img=overlay_cam(cached('cam0',camview),t)
    if t>4.5: img=bubble(img,'Geri baxma. O, artıq arxandadır.',min(1,(t-4.5)*4))
    return img,1.0+t*0.008,'Murad telefonun kamerasına baxdı.' if .8<t<4 else '',WHITE
def s_turn(t):
    p=min(1,max(0,(t-1)/7.5)); p=round(p*p*(3-2*p)*40)/40
    a=min(1,max(0,(t-4)/5)); a=round(a*20)/20
    k=('turn',p,a)
    if k not in C: C.clear(); C[k]=camview(p,a)
    img=overlay_cam(C[k].copy(),0)
    z=1+t*0.012
    if t>9.6:
        img=overlay_cam(woman(camview(1,0),1150,520,2.3),0); z=1.04+(t-9.6)*0.16
    return img,z,'Yavaş-yavaş başını çevirməyə başladı...' if 1<t<5 else '',WHITE
def s_black(t):
    img=Image.new('RGB',(W,H))
    if 2.6<t<2.75:
        img=woman(img,960,560,2.9)
    return img,1,'— Qapını açdın, Murad...' if 4<t<6.5 else '',RED
def base_morning():
    img=room(True); chair(img,720,600)
    l=layer(); d=ImageDraw.Draw(l); d.polygon([(880,915),(1040,895),(1110,985),(940,1010)],fill=(10,10,13,255)); put(img,l,1)
    return img
def s_morning(t):
    img=cached('morn',base_morning)
    sub='Səhər açıldı.' if 1<t<4 else ('Murad evdə yox idi.' if 5<t<8 else ('Qapı isə içəridən bağlı qalmışdı.' if 8.5<t<12 else ''))
    return img,1+t*0.01,sub,WHITE
def s_last(t):
    img=Image.new('RGB',(W,H),(3,3,6)); img=glow(img,960,540,450,500,(14,30,52),1)
    phone(img,(720,170,1200,910))
    text(img,(960,320),'03:17',font(92,SANS),(255,255,255,255))
    text(img,(960,440),'Zəng edilir...',font(34,SANS),(170,185,210,255))
    text(img,(960,540),'Murad',font(80,BOLD),(255,255,255,255))
    ell(img,(905,730,1015,840),(190,45,45,255))
    sub='— Murad... nə olursa olsun, qapını açma.' if 3<t<8 else ''
    return img,1+t*0.014,sub,RED
def s_end(t):
    img=Image.new('RGB',(W,H))
    a=int(255*min(1,t/1.5))
    text(img,(960,510),'SONUNCU ZƏNG',font(96,BOLD),(200,30,30,a))
    text(img,(960,620),'SON',font(40),(200,200,200,a))
    return img,1,'',WHITE

S=[(7,s_title),(13,s_room),(10,s_ring),(17,s_call),(5,s_drop),(7,s_knock),(14,s_mom),(7,s_photo),(10,s_cam),(11,s_turn),(7,s_black),(13,s_morning),(9,s_last),(4,s_end)]

def frame(i,t):
    dur,fn=S[i]; img,z,sub,col=fn(t)
    if z>1.0005:
        cw,ch=W/z,H/z
        img=img.transform((W,H),Image.EXTENT,((W-cw)/2,(H-ch)/2,(W+cw)/2,(H+ch)/2),Image.BILINEAR)
    if 'vig' not in C_V:
        y,x=np.ogrid[0:H,0:W]
        C_V['vig']=np.clip(1.12-0.55*(((x-960)/1100)**2+((y-540)/650)**2),0.2,1).astype(np.float32)[...,None]
        r=np.random.default_rng(1)
        C_V['g']=[r.normal(0,4.5,(H//2,W//2)).astype(np.float32).repeat(2,0).repeat(2,1)[...,None] for _ in range(6)]
    a=np.asarray(img,np.float32)*C_V['vig']
    fade=min(1,t/0.5,(dur-t)/0.5)
    if i in (8,9): fade=1 if (i==9 or t>.5) else t*2
    if i==10: fade=1
    if i==1 and 9<t<9.3: fade*=0.35
    a=a*max(0,fade)+C_V['g'][int(t*FPS)%6]
    a[:BAR]=0; a[-BAR:]=0
    img=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    if sub:
        ImageDraw.Draw(img).text((960,H-BAR-62),sub,font=font(46),fill=col,anchor='mm',stroke_width=3,stroke_fill=(0,0,0))
    return img
C_V={}

def render(i):
    dur=S[i][0]; tmp=f'tmp{i:02d}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
    for n in range(dur*FPS): p.stdin.write(frame(i,n/FPS).tobytes())
    p.stdin.close()
    assert p.wait()==0
    os.rename(tmp,f's{i:02d}.mp4')

def audio():
    import wave
    R=44100; total=sum(d for d,_ in S); A=np.zeros(total*R); rng=np.random.default_rng(3)
    st=np.cumsum([0]+[d for d,_ in S])
    T=lambda d:np.arange(int(d*R))/R
    def add(at,x,g=1.0):
        i=int(at*R); x=x[:len(A)-i]; A[i:i+len(x)]+=x*g
    def env(x,a=0.5,r=0.5):
        n=len(x); e=np.minimum(1,np.minimum(np.arange(n)/(a*R+1),np.arange(n)[::-1]/(r*R+1))); return x*e
    def noise(d,k):
        x=rng.normal(0,1,int(d*R)); return np.convolve(x,np.ones(k)/k,'same')
    def drone(d,f=48):
        t=T(d); return env((np.sin(2*np.pi*f*t)+.7*np.sin(2*np.pi*f*1.06*t)+.25*np.sin(2*np.pi*f*3.01*t))*(1+.3*np.sin(2*np.pi*.17*t))+noise(d,400)*3,2,1)
    add(0,drone(st[11]-0),0.09)
    for k in np.arange(st[1],st[2],1.0):
        t=T(.03); add(k,np.sin(2*np.pi*2200*t)*np.exp(-t*200),0.12)
    for k in np.arange(st[2],st[2]+9,2.2):
        t=T(1.3); add(k,env((np.sin(2*np.pi*880*t)+np.sin(2*np.pi*1108*t))*(np.sin(2*np.pi*18*t)>0),.01,.05),0.13)
    def whisper(at,d):
        x=noise(d,6)-noise(d,60); t=T(d)[:len(x)]
        add(at,env(x*np.clip(np.sin(2*np.pi*3.1*t),0,1)**.6,.1,.3),0.3)
    whisper(st[3]+8.2,4.2); whisper(st[3]+13.2,3.4); whisper(st[10]+4,2.5); whisper(st[12]+3,5)
    def knock(at,g=0.9):
        t=T(.5); add(at,(np.sin(2*np.pi*95*t)+noise(.5,30)*3)*np.exp(-t*16),g)
    for k in (1.8,2.8,3.8): knock(st[5]+k)
    for k in (12.6,13.0): knock(st[6]+k,0.6)
    t=T(13); add(st[6]+1,env(np.sin(2*np.pi*(330*t+2*np.sin(2*np.pi*.7*t)))+.5*np.sin(2*np.pi*392*t),3,3),0.035)
    t=T(.6); add(st[8]+4.5,np.sin(2*np.pi*1320*t)*np.exp(-t*9),0.3)
    t=T(9); add(st[9],env(np.sin(2*np.pi*(180*t+14*t*t))+np.sin(2*np.pi*(191*t+15*t*t)),7,.1),0.09)
    def heart(a,b,g):
        k=a; gap=1.0
        while k<b:
            for o in (0,.22):
                t=T(.25); add(k+o,np.sin(2*np.pi*55*t)*np.exp(-t*18),g)
            k+=gap; gap=max(.45,gap*.93)
    heart(st[8],st[9]+9.5,0.5); heart(st[10]+.6,st[10]+6.5,0.55)
    t=T(1.4); add(st[9]+9.6,env(sum(np.sin(2*np.pi*f*t) for f in (466,494,698,1244,1319))/4+noise(1.4,3),.005,.05),0.55)
    for k in np.arange(st[11]+.5,st[12]-1,1.3):
        f=rng.uniform(2600,4200); t=T(.12)
        for o in (0,.18,.36): add(k+o,env(np.sin(2*np.pi*(f*t+3000*t*t)),.02,.05),0.04)
    for k in np.arange(st[12],st[12]+3,1.5):
        t=T(.8); add(k,env(np.sin(2*np.pi*425*t),.02,.02),0.12)
    add(st[12],drone(13,40),0.12)
    A=np.tanh(A*1.1)*0.92
    with wave.open('a.wav','wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((A*32767).astype(np.int16).tobytes())

if __name__=='__main__':
    if sys.argv[1]=='preview':
        ims=[frame(i,t).resize((640,360)) for i,t in [(0,5),(1,8),(2,9),(3,10),(5,3),(6,4),(7,4),(8,7),(9,8.8),(9,10),(11,6),(12,5)]]
        g=Image.new('RGB',(1920,1440))
        for n,im in enumerate(ims): g.paste(im,((n%3)*640,(n//3)*360))
        g.save('prev.jpg',quality=90)
    else:
        audio()
        with Pool(os.cpu_count()) as p: p.map(render,range(len(S)),chunksize=1)
        open('l.txt','w').write(''.join(f"file 's{i:02d}.mp4'\n" for i in range(len(S))))
        subprocess.run('ffmpeg -y -loglevel error -f concat -safe 0 -i l.txt -i a.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart Sonuncu_Zeng.mp4',shell=True,check=True)
