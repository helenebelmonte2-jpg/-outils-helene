"""Reel « Prise de poids / Perte de poids » (TOFU, modèle @vincentvialle envoyé par Hélène le 02/12) dans la DA d'Hélène :
deux cartes en haut (« PRISE DE POIDS » blanc/rose, « PERTE DE POIDS » rose/blanc), le repas dans une pastille noire,
les aliments en autocollants (contour blanc) à gauche (prise) et à droite (perte), qui DESCENDENT AVEC SES MAINS :
la position de ses mains est suivie image par image grâce à ses ongles rouges (HANDS = json [t, y_gauche, y_droite]).
Fin : carte de profil + « Abonne-toi ».
Usage : CONFIG=config.json HANDS=hands.json ALIM=dossier PROFIL=carte.png ABO="à @helene_belmonte_" \
        python3 montage_prise_perte.py VIDEO.mov SORTIE.mp4"""
import sys, os, json, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT = sys.argv[1:3]
W, H, FPS = 1080, 1920, 30
PINK = (232, 64, 110); WHITE = (255, 255, 255); BLACK = (12, 12, 12)
F = "/usr/share/fonts/opentype/inter/"
XB = lambda s: ImageFont.truetype(F + "Inter-ExtraBold.otf", s)
CFG = json.load(open(os.environ["CONFIG"])); HANDS = json.load(open(os.environ["HANDS"])); ALIM = os.environ["ALIM"]
T = tempfile.mkdtemp()
XL, XR = 178, 902                     # centres des colonnes (prise à gauche, perte à droite)

# ---------- habillage fixe ----------
def header():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = XB(74)
    for x0, x1, bg, fg, sh in ((40, 515, WHITE, PINK, True), (565, 1040, PINK, WHITE, True)):
        s = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(s).rounded_rectangle((x0 + 4, 150, x1 + 4, 338), 30, fill=(0, 0, 0, 120))
        im.alpha_composite(s.filter(ImageFilter.GaussianBlur(10)))
        d.rounded_rectangle((x0, 140, x1, 328), 30, fill=bg + (255,))
        d.text(((x0 + x1) / 2, 196), "PRISE DE" if x0 < 500 else "PERTE DE", font=f, fill=fg, anchor="mm")
        d.text(((x0 + x1) / 2, 274), "POIDS", font=f, fill=fg, anchor="mm")
    return im

def pill(text):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = XB(56)
    w = d.textlength(text, font=f) + 70
    d.rounded_rectangle(((W - w) / 2, 348, (W + w) / 2, 432), 42, fill=BLACK + (255,))
    d.text((W / 2, 390), text, font=f, fill=WHITE, anchor="mm")
    return im

def fin_card():
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, ln in enumerate(("Abonne-toi", os.environ.get("ABO", "à @helene_belmonte_"))):
        d.text((W / 2, 1160 + k * 88), ln, font=XB(74 if k == 0 else 62), fill=WHITE, anchor="mm", stroke_width=8, stroke_fill=(10, 10, 10))
    pf = os.environ.get("PROFIL")
    if pf:
        w = int(os.environ.get("PROFIL_W", 900)); pc = Image.open(pf).convert("RGB"); h = round(pc.height * w / pc.width)
        pc = pc.resize((w, h), Image.LANCZOS); x, y = (W - w) // 2, 1300
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x + 6, y + 12, x + w + 6, y + h + 12), 40, fill=(0, 0, 0, 110))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), 40, fill=255)
        im.paste(pc, (x, y), m); ImageDraw.Draw(im).rounded_rectangle((x, y, x + w, y + h), 40, outline=PINK, width=6)
    return im

def column(names):
    """Autocollants d'une colonne, chacun dans sa case, centres répartis de haut en bas (position finale)."""
    n = len(names)
    bw, bh, y0, y1 = {2: (360, 330, 720, 1150), 3: (350, 310, 650, 1400), 4: (320, 268, 610, 1500), 5: (300, 225, 580, 1540)}[n]
    ys = np.linspace(y0, y1, n)
    out = []
    for nm, yc in zip(names, ys):
        st = Image.open(f"{ALIM}/{nm}.png").convert("RGBA"); r = min(bw / st.width, bh / st.height)
        st = st.resize((round(st.width * r), round(st.height * r)), Image.LANCZOS); out.append((st, int(yc)))
    return out

# ---------- courbe des mains (ongles rouges) ----------
def hand_curve(a, b, side):
    pts = [(t, v[side]) for t, *v in HANDS if a - 0.05 <= t <= b + 0.05 and v[side] is not None]
    ts = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts], float)
    ys = np.maximum.accumulate(ys)                       # les mains ne font que descendre pendant le geste
    k = np.ones(3) / 3; ys = np.convolve(np.pad(ys, 1, mode="edge"), k, "valid")
    return ts, ys - ys[-1]                               # décalage (négatif = plus haut que la position finale)

HDR = header(); FIN = fin_card()
MEALS = []
for r in CFG["repas"]:
    a, b = r["descente"]
    MEALS.append(dict(r, pill=pill(r["label"]), cols=[(XL, column(r["prise"]), hand_curve(a, b, 0)), (XR, column(r["perte"]), hand_curve(a, b, 1))]))

def overlay(t):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if t >= CFG["fin_debut"]:
        im.alpha_composite(FIN); im.alpha_composite(HDR); return im
    cur = None
    for m in MEALS:
        if m["visible"] <= t < m["fin"]: cur = m
    if cur:
        a, b = cur["descente"]
        if t >= a:
            fade = 1.0
            if cur["fin"] - t < 0.2: fade = max(0.0, (cur["fin"] - t) / 0.2)
            for xc, items, (ts, off) in cur["cols"]:
                dy = float(np.interp(t, ts, off))
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                for st, yc in items:
                    y = int(yc + dy - st.height / 2)
                    if y + st.height <= 0 or y >= H: continue
                    lay.alpha_composite(st, (int(xc - st.width / 2), max(y, 0)), (0, max(-y, 0)))
                if fade < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * fade)))
                im.alpha_composite(lay)
        im.alpha_composite(HDR); im.alpha_composite(cur["pill"])
    else:
        im.alpha_composite(HDR)
    return im

# ---------- rendu ----------
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", f"{T}/v.mp4"], stdin=subprocess.PIPE)
for a, b in CFG["segments"]:
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a}", "-to", f"{b}", "-i", SRC, "-vf", f"fps={FPS},scale={W}:{H}",
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    n = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        fr = Image.frombuffer("RGB", (W, H), buf).convert("RGBA")
        fr.alpha_composite(overlay(a + n / FPS)); enc.stdin.write(fr.convert("RGB").tobytes()); n += 1
    dec.wait(); print(f"segment {a}-{b}: {n} images", flush=True)
enc.stdin.close(); enc.wait()

# son : mêmes segments, nettoyé une fois, petits fondus aux coupes
parts = []
for k, (a, b) in enumerate(CFG["segments"]):
    p = f"{T}/a{k}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-to", f"{b}", "-i", SRC, "-vn", "-ac", "2", "-ar", "48000",
                    "-af", f"afade=t=in:d=0.02,afade=t=out:st={b - a - 0.03:.3f}:d=0.03", p], check=True); parts.append(p)
lst = f"{T}/l.txt"; open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-af",
                "highpass=f=80,afftdn=nr=12:nf=-40:tn=1,loudnorm=I=-16:TP=-1.5", "-ar", "48000", f"{T}/a.wav"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{T}/v.mp4", "-i", f"{T}/a.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-shortest", "-movflags", "+faststart", OUT], check=True)
print("OK", OUT)
