import json, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/usr/share/fonts/opentype/inter/"; XB=lambda s: ImageFont.truetype(F+"Inter-ExtraBold.otf",s)
W,H=1080,1920; BLACK=(15,15,15); PINK=(232,64,110)
COL={"M":(220,48,48),"B":(242,148,24),"E":(34,168,88)}; LAB={"M":"MAUVAIS","B":"BON","E":"EXCELLENT"}
def new(): return Image.new("RGBA",(W,H),(0,0,0,0))
def shadow(im,box,r):
    sh=new(); ImageDraw.Draw(sh).rounded_rectangle((box[0],box[1]+8,box[2],box[3]+8),r,fill=(0,0,0,80)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
def wrap(d,t,f,mx):
    ws=t.split(); L=[""]
    for w in ws:
        c=(L[-1]+" "+w).strip()
        if d.textlength(c,font=f)<=mx: L[-1]=c
        else: L.append(w)
    return L
def card(name,ver,y0=1300):
    im=new(); d=ImageDraw.Draw(im)
    for fz in (60,54,48,44):
        f=XB(fz); L=wrap(d,name,f,860)
        if len(L)<=2: break
    lh=fz+14; ph=78; h=40+lh*len(L)+24+ph+36; bw=960; box=((W-bw)/2,y0,(W+bw)/2,y0+h)
    shadow(im,box,36); d=ImageDraw.Draw(im); d.rounded_rectangle(box,36,fill=(255,255,255,248))
    y=y0+40
    for l in L: d.text((W/2,y+lh/2),l,font=f,fill=BLACK,anchor="mm"); y+=lh
    y+=24; fp=XB(34); pw=[d.textlength(LAB[k],font=fp)+56 for k in "MBE"]; gap=22; x=(W-sum(pw)-2*gap)/2
    for k,w in zip("MBE",pw):
        on=(ver==k); c=COL[k] if on else (225,225,225); tc="white" if on else (150,150,150)
        if on: d.rounded_rectangle((x-6,y-6,x+w+6,y+ph+6),(ph+12)/2,fill=(255,255,255),outline=c,width=4)
        d.rounded_rectangle((x,y,x+w,y+ph),ph/2,fill=c); d.text((x+w/2,y+ph/2),LAB[k],font=fp,fill=tc,anchor="mm"); x+=w+gap
    return im
def cta(y0=1420):
    im=new(); d=ImageDraw.Draw(im); f=XB(58)
    parts=[("Écris ",0),("KILOS",1),(" en commentaire",0)]
    w=sum(d.textlength(p,font=f)+(36 if k else 0) for p,k in parts); bw=w+90; box=((W-bw)/2,y0,(W+bw)/2,y0+130)
    shadow(im,box,36); d=ImageDraw.Draw(im); d.rounded_rectangle(box,36,fill=(255,255,255,248)); x=(W-w)/2; cy=y0+65
    for p,k in parts:
        tw=d.textlength(p,font=f)
        if k: x+=18; d.rounded_rectangle((x-14,cy-40,x+tw+14,cy+40),18,fill=PINK); d.text((x,cy),p,font=f,fill="white",anchor="lm"); x+=tw+18
        else: d.text((x,cy),p,font=f,fill=BLACK,anchor="lm"); x+=tw
    return im
fr=lambda f: float(subprocess.check_output(["ffprobe","-v","error","-select_streams","v","-count_frames","-show_entries","stream=nb_read_frames","-of","csv=p=0",f]).decode())/30
I=json.load(open("items.json")); p=json.load(open("plan.json")); t=0; ov=[]
for k,x in enumerate(p):
    fs=t
    for j in range(len(x['fill'])): t+=fr(f"f{k}_{j}.mp4")
    vs=t; t+=fr(f"s{k}b.mp4")
    if k<len(I):
        nom,ver=I[k][0],I[k][3]
        a=3.6 if k==0 else fs+0.05
        card(nom,None).save(f"c{k}a.png"); card(nom,ver).save(f"c{k}b.png")
        ov+=[[round(a,3),round(vs+0.1,3),f"c{k}a.png"],[round(vs+0.1,3),round(t,3),f"c{k}b.png"]]
words=json.load(open("base_mots.json")); ks=[w[0] for w in words if w[2].lower().startswith("savoir")]
cta().save("cta.png"); ov.append([round(ks[0]-0.6,3),round(t+1,3),"cta.png"])
json.dump(ov,open("ov11.json","w")); print(ov[-3:], t)
