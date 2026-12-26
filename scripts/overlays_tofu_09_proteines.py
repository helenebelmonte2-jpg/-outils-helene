import json, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "/home/user/-outils-helene/contenus/"
OUT = sys.argv[1]; CORPS = sys.argv[2]
F = "/usr/share/fonts/opentype/inter/"
XB = lambda s: ImageFont.truetype(F + "Inter-ExtraBold.otf", s)
PINK = (232, 64, 110); RED = (220, 50, 50); GREEN = (40, 170, 90); BLACK = (15, 15, 15)
W, H = 1080, 1920
def load(p):
    im = Image.open(p).convert("RGBA")
    px = im.load()   # fond blanc → transparent
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if r > 244 and g > 244 and b > 244: px[x, y] = (r, g, b, 0)
    return im.crop(im.getbbox())
P = {k: load(R + v) for k, v in {
    "oeufs": "2026-12-05_reel_proteines/proteines/oeufs.png",
    "salade": "2026-11-24_montage_autorise/photos_aliments/salade_commerce.png",
    "skyr": "2026-12-05_reel_proteines/proteines/skyr.png",
    "poulet": "2026-12-05_reel_proteines/proteines/poulet.png",
    "steak": "2026-12-02_reel_prise_perte/aliments/steak_hache.png"}.items()}
c = load(CORPS); cw = c.width
soft = c.crop((0, 0, int(cw * .47), c.height)); soft = soft.crop(soft.getbbox())
fit = c.crop((int(cw * .53), 0, cw, c.height)); fit = fit.crop(fit.getbbox())
L = [("7 h", "oeufs", "2 œufs"), ("12 h", "salade", "1 salade"), ("16 h", "skyr", "1 petit skyr"), ("19 h 30", "poulet", "2 tranches poulet")]
Rr = [("7 h", "oeufs", "3 œufs"), ("12 h", "steak", "150 g steak 5 %"), ("16 h", "skyr", "200 g de skyr"), ("19 h 30", "poulet", "150 g de poulet")]
COLX = [30, 555]; CW = 495; Y0 = 200; RH = 105
def column(im, d, x, rows, n, total, col, label):
    if n == 0 and not total: return
    top = Y0 - 88
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x, top + 8, x + CW, Y0 + 4 * RH + 28), 30, fill=(0, 0, 0, 80))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((x, top, x + CW, Y0 + 4 * RH + 20), 30, fill=(255, 255, 255, 245))
    f = XB(46)
    if total:
        d.rounded_rectangle((x + 20, top + 14, x + CW - 20, top + 80), 20, fill=col)
        d.text((x + CW / 2, top + 47), label, font=f, fill="white", anchor="mm")
    for i, (h, k, t) in enumerate(rows[:n]):
        y = Y0 + 10 + RH * i
        d.rounded_rectangle((x + 14, y + 28, x + 140, y + 76), 14, fill=PINK)
        d.text((x + 77, y + 52), h, font=XB(28 if len(h) > 4 else 32), fill="white", anchor="mm")
        p = P[k].copy(); p.thumbnail((115, 92)); im.alpha_composite(p, (int(x + 210 - p.width / 2), int(y + 52 - p.height / 2)))
        fz = 30
        while d.textlength(t, font=XB(fz)) > CW - 290: fz -= 2
        d.text((x + 282, y + 52), t, font=XB(fz), fill=BLACK, anchor="lm")
    return d
def body(im, img, x, col):
    p = img.copy(); p.thumbnail((200, 330)); bx, by = x, 700
    d = ImageDraw.Draw(im); d.rounded_rectangle((bx - 10, by - 10, bx + 210, by + 350), 26, fill=(255, 255, 255, 240), outline=col, width=6)
    im.alpha_composite(p, (int(bx + 100 - p.width / 2), int(by + 170 - p.height / 2)))
# états : (nL, totalL, bodyL, nR, totalR, bodyR)
T = [(1.28, 1, 0, 0, 0, 0, 0), (2.54, 2, 0, 0, 0, 0, 0), (5.58, 3, 0, 0, 0, 0, 0), (7.7, 4, 0, 0, 0, 0, 0), (9.52, 4, 1, 0, 0, 0, 0), (14.24, 4, 1, 1, 0, 0, 0),
     (17.3, 4, 1, 1, 1, 0, 0), (19.76, 4, 1, 1, 2, 0, 0), (22.62, 4, 1, 1, 3, 0, 0), (24.84, 4, 1, 1, 4, 0, 0), (27.4, 4, 1, 1, 4, 1, 0), (30.36, 4, 1, 1, 4, 1, 1)]
ends = [t[0] for t in T[1:]] + [45.2]
ov = []
for k, ((t, nl, tl, bl, nr, tr, br), e) in enumerate(zip(T, ends)):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    column(im, d, COLX[0], L, nl, tl, RED, "≈ 40 g")
    column(im, d, COLX[1], Rr, nr, tr, GREEN, "110 g")
    if bl: body(im, soft, 25, RED)
    if br: body(im, fit, 835, GREEN)
    n = f"p40_{k}.png"; im.save(OUT + n); ov.append([t, e, n])
# CTA
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
f = XB(58); a, b = "Écris ", "ASSIETTE"; c2 = "en commentaire"
w1 = d.textlength(a, font=f) + d.textlength(b, font=f) + 36
bw = max(w1, d.textlength(c2, font=f)) + 90; y0 = 260
d.rounded_rectangle(((W - bw) / 2, y0, (W + bw) / 2, y0 + 244), 36, fill=(255, 255, 255, 248))
x = (W - w1) / 2; d.text((x, y0 + 76), a, font=f, fill=BLACK, anchor="lm"); x += d.textlength(a, font=f) + 18
tw = d.textlength(b, font=f); d.rounded_rectangle((x - 14, y0 + 34, x + tw + 14, y0 + 116), 18, fill=PINK); d.text((x, y0 + 76), b, font=f, fill="white", anchor="lm")
d.text((W / 2, y0 + 168), c2, font=f, fill=BLACK, anchor="mm")
im.save(OUT + "p40_cta.png"); ov.append([48.88, 60, "p40_cta.png"])
json.dump(ov, open(OUT + "p40_overlays.json", "w"))
