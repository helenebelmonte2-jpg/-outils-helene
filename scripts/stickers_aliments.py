"""Transforme des photos d'aliments (fond blanc ou déjà détourées) en « autocollants » : détourage du fond blanc,
contour blanc épais et légère ombre (style du Reel « Prise de poids / Perte de poids »).
Usage : python3 stickers_aliments.py DOSSIER   (lit src_*.png, écrit <nom>.png en 520 px)"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = sys.argv[1]

def largest(al):
    """Garde les grandes zones opaques (enlève ombres et miettes détachées)."""
    m = np.array(al) > 0; h, w = m.shape; lab = np.zeros((h, w), np.int32); n = 0; sizes = []
    for y0 in range(h):
        for x0 in np.nonzero(m[y0] & (lab[y0] == 0))[0]:
            if lab[y0, x0]: continue
            n += 1; st = [(y0, x0)]; lab[y0, x0] = n; c = 0
            while st:
                y, x = st.pop(); c += 1
                for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                    if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not lab[yy, xx]:
                        lab[yy, xx] = n; st.append((yy, xx))
            sizes.append(c)
    keep = [k + 1 for k, c in enumerate(sizes) if c >= 0.12 * max(sizes)]
    return Image.fromarray(np.where(np.isin(lab, keep), 255, 0).astype(np.uint8))
for src in sorted(glob.glob(f"{D}/src_*.png")):
    name = os.path.basename(src)[4:]
    im = Image.open(src).convert("RGBA")
    if im.getchannel("A").getextrema()[0] == 255:          # pas encore détourée : fond blanc à enlever
        rgb = im.convert("RGB")
        w, h = rgb.size
        marker = (255, 0, 255)
        for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
            if sum(rgb.getpixel(seed)) > 690:
                ImageDraw.floodfill(rgb, seed, marker, thresh=int(os.environ.get("THRESH_" + name[:-4], 22)))
        a = np.array(rgb); bg = (a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255)
        alpha = Image.fromarray(np.where(bg, 0, 255).astype(np.uint8))
        im.putalpha(alpha)
    im = im.resize((im.width * 520 // max(im.size), im.height * 520 // max(im.size)), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(2, 80, 2))
    al = im.getchannel("A").point(lambda v: 255 if v > 110 else 0).filter(ImageFilter.MinFilter(3))
    al = largest(al); im.putalpha(al)
    bb = al.getbbox(); im = im.crop(bb); al = al.crop(bb)
    pad = 26
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big = Image.new("L", out.size, 0); big.paste(al, (pad, pad))
    stroke = big.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1.2))
    shadow = stroke.filter(ImageFilter.GaussianBlur(8)).point(lambda v: v * 90 // 255)
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); sh.putalpha(shadow)
    out.alpha_composite(sh, (3, 6))
    wl = Image.new("RGBA", out.size, (255, 255, 255, 0)); wl.putalpha(stroke)
    out.alpha_composite(wl)
    out.alpha_composite(im, (pad, pad))
    out.save(f"{D}/{name}")
    print(name, out.size)
