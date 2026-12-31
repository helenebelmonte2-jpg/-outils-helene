from PIL import Image, ImageDraw, ImageFont, ImageFilter
import re
F="/usr/share/fonts/opentype/inter/"; XB=lambda s: ImageFont.truetype(F+"Inter-ExtraBold.otf",s)
W,H=1080,1920; ROSE=(232,80,143)  # #E8508F, le rose de sa DA
def hook(path,l1,l2,y0=200):
    im=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    lines=[[(p,i%2==1) for i,p in enumerate(re.split(r"\[|\]",t)) if p] for t in (l1,l2)]
    for fz in range(62,36,-2):
        f=XB(fz); lw=[sum(d.textlength(p,font=f)+(36 if k else 0) for p,k in ln) for ln in lines]
        if max(lw)<=930: break
    bw=max(lw)+90; y1=y0+60+92*len(lines)
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle(((W-bw)/2,y0+10,(W+bw)/2,y1+10),36,fill=(0,0,0,90))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); d=ImageDraw.Draw(im)
    d.rounded_rectangle(((W-bw)/2,y0,(W+bw)/2,y1),36,fill=ROSE+(255,))
    for j,(ln,w) in enumerate(zip(lines,lw)):
        x=(W-w)/2; cy=y0+76+92*j
        for p,k in ln:
            tw=d.textlength(p,font=f)
            if k:
                x+=18; d.rounded_rectangle((x-14,cy-42,x+tw+14,cy+40),18,fill="white")
                d.text((x,cy),p,font=f,fill=ROSE,anchor="lm"); x+=tw+18
            else: d.text((x,cy),p,font=f,fill="white",anchor="lm"); x+=tw
    im.save(path)
hook("hook_rose.png","Mauvais, bon ou excellent","pour [perdre du poids] ?",y0=360)
