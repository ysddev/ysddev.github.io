import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='/tmp/site-bl/fonts/onest.woff2'
def font(s,w):
    f=ImageFont.truetype(F,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
BLUE,VIO,PINK,GREEN='#3d6bff','#7b55f6','#ef3f79','#0fa674'
logo=Image.open('/tmp/site-bl/img/ysd-dev-avatar.png').convert('RGB').crop((60,180,740,560))
def stars(im,n,seed):
    r=random.Random(seed);d=ImageDraw.Draw(im)
    for _ in range(n):
        x,y=r.randrange(im.width),r.randrange(im.height);a=r.randint(50,170);s=r.choice([1,1,2])
        d.ellipse((x,y,x+s,y+s),fill=(a,a,a))
def glow(im,xy,r,col):
    g=Image.new('RGB',im.size,'#000');ImageDraw.Draw(g).ellipse((xy[0]-r,xy[1]-r,xy[0]+r,xy[1]+r),fill=col)
    g=g.filter(ImageFilter.GaussianBlur(r*0.6));return Image.blend(im,Image.composite(g,im,Image.new('L',im.size,0)),0) if False else Image.fromarray(__import__('numpy').maximum(__import__('numpy').array(im),__import__('numpy').array(g)))
def put_logo(im,x,y,w):
    lg=logo.resize((w,int(w*380/680)));m=lg.convert('L').point(lambda v:255 if v>40 else 0)
    im.paste(lg,(x,y),m)
def wrap(d,t,f,W):
    out=[];cur=''
    for w in t.split(' '):
        s=(cur+' '+w).strip()
        if d.textlength(s,font=f)<=W: cur=s
        else: out.append(cur);cur=w
    out.append(cur);return out
def browser(sh,w):
    sh=sh.resize((w,int(sh.height*w/sh.width)));bar=int(w*0.035)
    im=Image.new('RGB',(w,sh.height+bar),'#1c1c1f');d=ImageDraw.Draw(im)
    for i,c in enumerate(['#ff5f57','#febc2e','#28c840']):
        r=bar*0.18;cx=bar*0.6+i*bar*0.55;d.ellipse((cx-r,bar/2-r,cx+r,bar/2+r),fill=c)
    im.paste(sh,(0,bar));m=Image.new('L',im.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,im.width,im.height+40),int(w*0.02),fill=255)
    return im,m
def phone(w,h,kind):
    im=Image.new('RGB',(w,h),'#0e0e11');d=ImageDraw.Draw(im)
    d.rounded_rectangle((0,0,w-1,h-1),int(w*0.14),outline='#3a3a40',width=max(3,w//60),fill='#0e0e11')
    p=int(w*0.07);y=int(h*0.08)
    d.text((p,y),'YSD DEV',font=font(int(w*0.075),700),fill='#fff');d.text((p,y+int(w*0.09)),'бот',font=font(int(w*0.05),400),fill='#8a8a8a')
    y+=int(w*0.22)
    if kind=='bot':
        msgs=[('Здравствуйте! Что нужно сделать?',0),('Запись клиентов в салон',1),('Посчитали: Старт 15 000 ₽, срок от 5 дней',0)]
        for t,me in msgs:
            f=font(int(w*0.052),400);ls=wrap(d,t,f,int(w*0.62));hh=len(ls)*int(w*0.07)+int(w*0.05)
            x0=p if not me else w-p-int(w*0.7)
            d.rounded_rectangle((x0,y,x0+int(w*0.7),y+hh),int(w*0.05),fill=('#26262c' if not me else BLUE))
            for i,l in enumerate(ls): d.text((x0+int(w*0.04),y+int(w*0.025)+i*int(w*0.07)),l,font=f,fill='#fff')
            y+=hh+int(w*0.04)
        for i,(t,c) in enumerate([('Записаться',BLUE),('Цены',None),('Связаться',None)]):
            yy=h-int(h*0.08)-(3-i)*int(w*0.15)
            d.rounded_rectangle((p,yy,w-p,yy+int(w*0.12)),int(w*0.04),fill=c or '#26262c')
            f=font(int(w*0.055),600);tw=d.textlength(t,font=f);d.text(((w-tw)/2,yy+int(w*0.03)),t,font=f,fill='#fff')
    return im
def slides(w,h):
    im=Image.new('RGB',(w,h),'#000');d=ImageDraw.Draw(im);M=Image.new('L',(w,h),0);md=ImageDraw.Draw(M)
    cards=[(0.0,0.18,0.62,0.78,VIO),(0.36,0.0,1.0,0.6,BLUE),(0.30,0.45,0.95,1.0,'#1a1a1f')]
    for i,(x0,y0,x1,y1,c) in enumerate(cards):
        X0,Y0,X1,Y1=int(x0*w),int(y0*h),int(x1*w),int(y1*h)
        d.rounded_rectangle((X0,Y0,X1,Y1),int(w*0.03),fill='#141418',outline='#2c2c33',width=3);md.rounded_rectangle((X0,Y0,X1,Y1),int(w*0.03),fill=255)
        cw=X1-X0;ch=Y1-Y0
        d.text((X0+cw*0.07,Y0+ch*0.08),['Рынок','Рост выручки','Итоги квартала'][i],font=font(int(min(cw*0.07,ch*0.11)),700),fill='#fff')
        if i==1:
            vals=[.3,.45,.4,.62,.75,.9]
            for k,v in enumerate(vals):
                bx=X0+cw*0.08+k*cw*0.145;d.rounded_rectangle((bx,Y1-ch*0.1-v*ch*0.6,bx+cw*0.1,Y1-ch*0.1),8,fill=BLUE if k==5 else '#3a3a46')
        elif i==0:
            cx,cy,r=X0+cw*0.32,Y0+ch*0.62,min(cw,ch)*0.24
            d.pieslice((cx-r,cy-r,cx+r,cy+r),0,230,fill=VIO);d.pieslice((cx-r,cy-r,cx+r,cy+r),230,320,fill=PINK);d.pieslice((cx-r,cy-r,cx+r,cy+r),320,360,fill='#3a3a46')
        else:
            for k in range(2):
                yy=Y0+ch*(0.32+k*0.17);d.rounded_rectangle((X0+cw*0.07,yy,X0+cw*0.07+cw*[0.8,0.6,0.7][k],yy+ch*0.09),8,fill='#2a2a32')
            d.text((X0+cw*0.07,Y1-ch*0.33),'+38%',font=font(int(min(cw*0.11,ch*0.2)),700),fill=GREEN)
    im.M=M
    return im
def banner(W,H,name,title,sub,cta,visual,acc,seed):
    im=Image.new('RGB',(W,H),'#000');stars(im,int(W*H/5000),seed);im=glow(im,(int(W*0.82),int(H*0.25)),int(min(W,H)*0.35),acc)
    d=ImageDraw.Draw(im);wide=W/H>1.3
    pad=int(min(W,H)*0.07)
    put_logo(im,pad,pad,int(min(W,H)*0.2))
    if wide:
        tw=int(W*0.46);ts=int(H*0.085)
    else:
        tw=W-2*pad;ts=int(W*0.068)
    f=font(ts,700)
    while True:
        ls=wrap(d,title,f,tw)
        if len(ls)<=3 or ts<30: break
        ts-=4;f=font(ts,700)
    y=pad+int(min(W,H)*0.16)
    for l in ls: d.text((pad,y),l,font=f,fill='#fff');y+=int(ts*1.15)
    fs=font(int(ts*0.42),400)
    for l in wrap(d,sub,fs,tw): d.text((pad,y+int(ts*0.25)),l,font=fs,fill='#bdbdbd');y+=int(ts*0.55)
    fc=font(int(ts*0.45),700);cw=d.textlength(cta,font=fc)+int(ts*0.9);ch=int(ts*0.95)
    cy=(H-pad-ch) if wide else y+int(ts*0.7)
    d.rounded_rectangle((pad,cy,pad+cw,cy+ch),ch//2,fill=acc);d.text((pad+int(ts*0.45),cy+int(ch*0.2)),cta,font=fc,fill='#fff')
    # visual
    if wide: vx,vy,vw,vh=int(W*0.52),int(H*0.12),int(W*0.43),int(H*0.76)
    else:
        top=cy+ch+int(pad*0.8);vx,vy,vw,vh=pad,top,W-2*pad,H-top-pad
    v,m=visual(vw,vh)
    if v.width>vw or v.height>vh:
        k=min(vw/v.width,vh/v.height);v=v.resize((int(v.width*k),int(v.height*k)));m=m.resize(v.size)
    im.paste(v,(vx+(vw-v.width)//2,vy+(vh-v.height)//2),m)
    im.save(f'/home/claude/banners/{name}.jpg',quality=90)
SH={k:Image.open(f'/tmp/shots/{k}.jpg').convert('RGB') for k in ['ruspirog','homuting','dobroserdova']}
def v_site(k):
    def f(w,h):
        b,m=browser(SH[k],w);return b,m
    return f
def v_works(w,h):
    c=Image.new('RGB',(w,h),'#000');m=Image.new('L',(w,h),0)
    for i,k in enumerate(['dobroserdova','homuting','ruspirog']):
        bw=int(w*0.7);b,bm=browser(SH[k],bw);x=int(i*w*0.13);y=int(i*h*0.17)
        c.paste(b,(x,y),bm);m.paste(bm,(x,y),bm)
    return c,m
def v_phone(w,h):
    ph=int(h*0.98);pw=int(min(w,ph*0.5));ph=int(pw*2.0);p=phone(pw,ph,'bot');m=Image.new('L',p.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,pw-1,ph-1),int(pw*0.14),fill=255);return p,m
def v_slides(w,h):
    s=slides(w,h);return s,s.M
SETS=[
 ('site','Сайт под ключ от\u00a010\u00a0000\u00a0₽','Смета и срок — бесплатно за\u00a015\u00a0минут в Telegram. Договор, оплата по этапам.','Посчитать бесплатно',v_site('ruspirog'),BLUE),
 ('presentation','Презентация, которая продаёт — от\u00a015\u00a0000\u00a0₽','Структура, дизайн и инфографика. Макет до оплаты.','Бесплатная смета',v_slides,VIO),
 ('bot','Telegram-бот для бизнеса — от\u00a015\u00a0000\u00a0₽','Запись, заявки и ответы клиентам 24/7. Смета за\u00a015\u00a0минут.','Посчитать бесплатно',v_phone,BLUE),
 ('works','Сайты, которые приносят заявки','Наши настоящие работы: пекарня, B2B-опт, студия интерьеров.','Хочу так же',v_works,PINK),
 ('retarget','Вы были у нас на сайте','Смета по вашему проекту всё ещё бесплатно — ответим за\u00a015\u00a0минут.','Получить смету',v_site('homuting'),GREEN),
]
for i,(n,t,s,c,v,a) in enumerate(SETS):
    banner(1080,1080,n+'-1x1',t,s,c,v,a,i)
    banner(1920,1080,n+'-16x9',t,s,c,v,a,i+10)
