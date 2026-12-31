import json, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F="/usr/share/fonts/opentype/inter/"; XB=lambda s: ImageFont.truetype(F+"Inter-ExtraBold.otf",s)
W,H=1080,1920; ROSE=(232,80,143); BLACK=(15,15,15)
def new(): return Image.new("RGBA",(W,H),(0,0,0,0))
def shadow(im,box,r):
    sh=new(); ImageDraw.Draw(sh).rounded_rectangle((box[0],box[1]+8,box[2],box[3]+8),r,fill=(0,0,0,85)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
def rich(d,x,cy,parts,f,fg,hl_bg,hl_fg):
    for p,k in parts:
        tw=d.textlength(p,font=f)
        if k: x+=18; d.rounded_rectangle((x-14,cy-f.size*0.68,x+tw+14,cy+f.size*0.64),18,fill=hl_bg); d.text((x,cy),p,font=f,fill=hl_fg,anchor="lm"); x+=tw+18
        else: d.text((x,cy),p,font=f,fill=fg,anchor="lm"); x+=tw
def split(t): return [(p,i%2==1) for i,p in enumerate(re.split(r"\[|\]",t)) if p]
def card(lines,y0,bg=(255,255,255),fg=BLACK,hb=ROSE,hf="white",fz=58):
    im=new(); d=ImageDraw.Draw(im); L=[split(l) for l in lines]
    while True:
        f=XB(fz); lw=[sum(d.textlength(p,font=f)+(36 if k else 0) for p,k in l) for l in L]
        if max(lw)<=930 or fz<36: break
        fz-=2
    lh=int(fz*1.5); bw=max(lw)+90; box=((W-bw)/2,y0,(W+bw)/2,y0+50+lh*len(L))
    shadow(im,box,36); d=ImageDraw.Draw(im); d.rounded_rectangle(box,36,fill=bg+(250,))
    for j,(l,w) in enumerate(zip(L,lw)): rich(d,(W-w)/2,y0+25+lh*j+lh/2,l,f,fg,hb,hf)
    return im
def liste(title,items,n,y0=1270):
    im=new(); d=ImageDraw.Draw(im); ft=XB(46); fi=XB(46)
    tw=d.textlength(title,font=ft)+60; d.rounded_rectangle((60,y0,60+tw,y0+76),38,fill=ROSE); d.text((90,y0+38),title,font=ft,fill="white",anchor="lm")
    y=y0+96
    for it in items[:n]:
        w=d.textlength(it,font=fi)+60; box=(60,y,60+w,y+76)
        shadow(im,box,38); d=ImageDraw.Draw(im); d.rounded_rectangle(box,38,fill=(255,255,255,250)); d.text((90,y+38),it,font=fi,fill=BLACK,anchor="lm"); y+=92
    return im
ov=[]; k=0
def add(im,a,b):
    global k; p=f"o{k:02d}.png"; im.save(p); ov.append([a,b,p]); k+=1
add(card(["On m'a félicitée d'avoir minci…","mais personne ne connaît [l'histoire]"],360,bg=ROSE,fg="white",hb=(255,255,255),hf=ROSE),0,12.3)
av=["Régimes drastiques","Rien avant 14 h","Plus de vie sociale","Épuisée","Je reprenais tout"]
tm=[24.9,27.74,29.5,31.18,36.36,43.0]
for i in range(5): add(liste("AVANT",av,i+1),tm[i],tm[i+1])
au=["3 vrais repas par jour","Féculents le soir","Mes petits plaisirs"]; tm=[47.38,49.78,53.3,54.9]
add(liste("AUJOURD'HUI",au,0),43.1,tm[0])
for i in range(3): add(liste("AUJOURD'HUI",au,i+1),tm[i],tm[i+1])
add(card(["[−8 kg] en 3 mois","sans me prendre la tête"],1290),54.96,63.4)
add(card(["Tu vois les kilos…","tu ne connais pas [l'histoire]"],1290),69.6,76.2)
add(card(["Écris [PARCOURS] en commentaire"],1330),76.3,79)
json.dump(ov,open("ov12.json","w"))
