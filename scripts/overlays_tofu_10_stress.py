import json, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = "/usr/share/fonts/opentype/inter/"
XB = lambda s: ImageFont.truetype(F + "Inter-ExtraBold.otf", s)
PINK = (232, 64, 110); BLACK = (15, 15, 15); W, H = 1080, 1920
def new(): return Image.new("RGBA", (W, H), (0, 0, 0, 0))
def shadow(im, box, r):
    sh = new(); ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 8, box[2], box[3] + 8), r, fill=(0, 0, 0, 80))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
def card(lines, y0, fz=56):
    im = new(); d = ImageDraw.Draw(im)
    L = [[(p, i % 2 == 1) for i, p in enumerate(re.split(r"\[|\]", t)) if p] for t in lines]
    f = XB(fz); lw = [sum(d.textlength(p, font=f) + (36 if k else 0) for p, k in ln) for ln in L]
    bw = max(lw) + 90; y1 = y0 + 50 + 86 * len(L); box = ((W - bw) / 2, y0, (W + bw) / 2, y1)
    shadow(im, box, 36); d = ImageDraw.Draw(im); d.rounded_rectangle(box, 36, fill=(255, 255, 255, 248))
    for j, (ln, w) in enumerate(zip(L, lw)):
        x = (W - w) / 2; cy = y0 + 25 + 43 + 86 * j
        for p, k in ln:
            tw = d.textlength(p, font=f)
            if k:
                x += 18; d.rounded_rectangle((x - 14, cy - 39, x + tw + 14, cy + 38), 18, fill=PINK)
                d.text((x, cy), p, font=f, fill="white", anchor="lm"); x += tw + 18
            else: d.text((x, cy), p, font=f, fill=BLACK, anchor="lm"); x += tw
    return im
def lst(title, items, n, y0=150):
    im = new(); d = ImageDraw.Draw(im); f = XB(44)
    y = y0
    if title:
        tw = d.textlength(title, font=f); box = (40, y, 40 + tw + 50, y + 76); shadow(im, box, 22); d = ImageDraw.Draw(im)
        d.rounded_rectangle(box, 22, fill=PINK); d.text((65, y + 38), title, font=f, fill="white", anchor="lm"); y += 96
    for i, t in enumerate(items[:n]):
        tw = d.textlength(t, font=f); box = (40, y, 40 + 100 + tw + 30, y + 76); shadow(im, box, 22); d = ImageDraw.Draw(im)
        d.rounded_rectangle(box, 22, fill=(255, 255, 255, 248))
        d.ellipse((52, y + 10, 108, y + 66), fill=PINK); d.text((80, y + 38), str(i + 1), font=f, fill="white", anchor="mm")
        d.text((125, y + 38), t, font=f, fill=BLACK, anchor="lm"); y += 92
    return im
Z = Image.open("zones_m.png").convert("RGB"); sq = [(40, 142, 443, 610), (495, 142, 897, 610), (945, 142, 1360, 610)]
def zones(n):
    im = new(); d = ImageDraw.Draw(im); S = 320; xs = [30, 380, 730]; lab = ["Menton", "Ventre", "Bras"]
    for i in range(n):
        p = Z.crop(sq[i]).resize((S, S)); x, y = xs[i], 150
        shadow(im, (x - 8, y - 8, x + S + 8, y + S + 70), 26); d = ImageDraw.Draw(im)
        d.rounded_rectangle((x - 8, y - 8, x + S + 8, y + S + 70), 26, fill="white")
        im.paste(p, (x, y)); d.text((x + S / 2, y + S + 32), lab[i], font=XB(40), fill=PINK, anchor="mm")
    return im
ov = []
def add(a, b, im, n): im.save(n); ov.append([a, b, n])
for k, (a, b) in enumerate([(2.04, 4.68), (4.68, 7.28), (7.28, 10.2)]): add(a, b, zones(k + 1), f"vt_z{k}.png")
add(10.54, 16.9, card(["Méthode [3R] :", "d'abord comprendre", "[pourquoi tu craques]"], 170), "vt_3r.png")
S = ["Fatigue tout le temps", "Mauvais sommeil", "La tête dans le brouillard", "Envie de sucre"]
for k, (a, b) in enumerate([(18.86, 20.2), (20.2, 21.64), (21.64, 22.88), (22.88, 24.26), (24.26, 28.2)]): add(a, b, lst("Ton stress ?", S, k), f"vt_s{k}.png")
add(29.9, 35.6, card(["Pourquoi mon corps", "ne montre [rien] ?"], 190), "vt_q.png")
P = ["Le stress", "Les hormones", "Le manque de récupération"]
for k, (a, b) in enumerate([(40.88, 43.08), (43.08, 44.38), (44.38, 45.3), (45.3, 48.86)]): add(a, b, lst("Le vrai problème", P, k), f"vt_p{k}.png")
add(50.98, 56.3, card(["En faire encore [plus]", "peut [aggraver] les choses"], 190), "vt_plus.png")
add(63.0, 80, card(["Écris [STRESS]", "en commentaire"], 260, 58), "vt_cta.png")
json.dump(ov, open("vt_overlays.json", "w"))
