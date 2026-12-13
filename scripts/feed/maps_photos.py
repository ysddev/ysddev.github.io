import random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F='fonts/onest.woff2'
def font(s,w):
    f=ImageFont.truetype(F,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def stars(im,n=260,seed=3):
    r=random.Random(seed);d=ImageDraw.Draw(im)
    for _ in range(n):
        x,y=r.randrange(im.width),r.randrange(im.height);a=r.randint(60,200);s=r.choice([1,1,1,2])
        d.ellipse((x,y,x+s,y+s),fill=(a,a,a))
logo=Image.open('img/ysd-dev-avatar.png').convert('RGB')
out='feed/maps/'
# 1 cover 16:9
W,H=1920,1080;im=Image.new('RGB',(W,H),'#000');stars(im,500)
lg=logo.crop((60,180,740,560)).resize((680,380));m=lg.convert('L').point(lambda v:255 if v>40 else 0).filter(ImageFilter.GaussianBlur(2))
im.paste(lg,((W-680)//2,150),m)
d=ImageDraw.Draw(im)
def ctext(y,t,f,fill):
    w=d.textlength(t,font=f);d.text(((W-w)/2,y),t,font=f,fill=fill)
ctext(560,'Студия веб-разработки',font(56,500),'#fff')
ctext(650,'Сайты · Интернет-магазины · Telegram-боты · Приложения · Реклама',font(38,400),'#bdbdbd')
ctext(760,'от 10 000 ₽  ·  договор  ·  макет до оплаты',font(44,700),'#fff')
ctext(900,'ysddev.com   ·   t.me/ysd_dev_bot',font(36,400),'#8a8a8a')
im.save(out+'cover.jpg',quality=90)
# 2 square logo
im=Image.new('RGB',(1200,1200),'#000');stars(im,300,5);lg2=logo.resize((1000,1000));m2=lg2.convert('L').point(lambda v:255 if v>30 else 0)
im.paste(lg2,(100,100),m2);im.save(out+'logo.jpg',quality=92)
# 3 work mockups
def mock(src,title,url,name,acc):
    W,H=1600,1200;im=Image.new('RGB',(W,H),'#0b0b0c');stars(im,200,len(name))
    d=ImageDraw.Draw(im)
    d.ellipse((W-520,-260,W+260,520),fill=acc)
    im=im.filter(ImageFilter.GaussianBlur(0));d=ImageDraw.Draw(im)
    sh=Image.open(src).convert('RGB');sw=1360;sh=sh.resize((sw,int(sh.height*sw/sh.width)))
    x,y=120,250;bar=46
    d.rounded_rectangle((x-2,y-2,x+sw+2,y+bar+sh.height+2),22,fill='#2a2a2e')
    d.rounded_rectangle((x,y,x+sw,y+bar+20),20,fill='#1c1c1f')
    for i,c in enumerate(['#ff5f57','#febc2e','#28c840']): d.ellipse((x+22+i*26,y+16,x+38+i*26,y+32),fill=c)
    d.rounded_rectangle((x+120,y+10,x+620,y+36),12,fill='#2c2c31');d.text((x+140,y+13),url,font=font(18,400),fill='#bdbdbd')
    mask=Image.new('L',sh.size,0);ImageDraw.Draw(mask).rounded_rectangle((0,0,sh.width,sh.height+30),20,fill=255)
    im.paste(sh,(x,y+bar),mask)
    d.text((120,80),'YSD DEV · наша работа',font=font(34,500),fill='#9a9a9a')
    d.text((120,130),title,font=font(64,700),fill='#fff')
    d.text((120,y+bar+sh.height+40),url+'  ·  разработан студией YSD DEV',font=font(32,400),fill='#bdbdbd')
    im.save(out+name+'.jpg',quality=90)
mock('/tmp/shots/ruspirog.jpg','Сайт сети пекарен с заказом онлайн','ruspirog.com','work-ruspirog','#3d6bff')
mock('/tmp/shots/homuting.jpg','Сайт оптовой компании для B2B','homuting.ru','work-homuting','#ef3f79')
mock('/tmp/shots/dobroserdova.jpg','Сайт студии дизайна интерьеров','dobroserdova-interior.ru','work-dobroserdova','#7b55f6')
# 4 prices
W=1200;im=Image.new('RGB',(W,W),'#000');stars(im,220,9);d=ImageDraw.Draw(im)
d.text((80,70),'YSD DEV',font=font(40,700),fill='#fff');d.text((80,124),'Цены на основные услуги',font=font(62,700),fill='#fff')
rows=[('Сайт-визитка / лендинг','от 10 000 ₽'),('Сайт компании','от 25 000 ₽'),('Интернет-магазин','от 35 000 ₽'),('Telegram-бот','от 15 000 ₽'),('Мобильное приложение','от 40 000 ₽'),('Презентация','от 15 000 ₽'),('Яндекс Директ под ключ','от 15 000 ₽')]
y=260;acc=['#3d6bff','#7b55f6','#0fa674','#ef3f79']
for i,(a,b) in enumerate(rows):
    d.rounded_rectangle((80,y,W-80,y+100),24,fill='#111114');d.ellipse((110,y+38,134,y+62),fill=acc[i%4])
    d.text((160,y+28),a,font=font(38,500),fill='#fff');w=d.textlength(b,font=font(40,700));d.text((W-110-w,y+27),b,font=font(40,700),fill='#fff');y+=116
d.text((80,y+20),'3 пакета на выбор · договор · оплата по этапам',font=font(32,400),fill='#9a9a9a')
im.save(out+'prices.jpg',quality=90)
