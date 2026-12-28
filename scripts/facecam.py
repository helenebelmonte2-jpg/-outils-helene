"""Reel face caméra plein écran (9:16) : hook fixe en haut + gros sous-titres (2-3 mots), blancs raccourcis.
Usage : WORDS=mots.json python3 facecam.py VIDEO DEBUT FIN "Ligne 1 du hook" "Ligne 2 avec [mot rose]" SORTIE.mp4 [mots_roses]
- mots.json : [[debut, fin, "mot"], ...] en temps absolus de la vidéo (transcription corrigée à la main si besoin).
- MAXGAP (défaut 0.5) : un blanc plus long que ça entre deux mots est coupé (il reste 0,15 s avant / après la voix).
- HOOK_END, OVERLAYS : voir plus bas.
- SUB_Y (défaut 1480) : hauteur des sous-titres ; HOOK_Y (défaut 200) : hauteur du hook."""
import sys, os, re, json, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

src, t0, t1, h1, h2, out = sys.argv[1:7]; t0, t1 = float(t0), float(t1)
pink = {w.strip().lower() for w in (sys.argv[7] if len(sys.argv) > 7 else "").split(",") if w.strip()}
W, H, FPS = 1080, 1920, 30
PINK = (232, 64, 110); WHITE = (255, 255, 255); BLACK = (15, 15, 15)
F = "/usr/share/fonts/opentype/inter/"
XB = lambda s: ImageFont.truetype(F + "Inter-ExtraBold.otf", s)
T = tempfile.mkdtemp()
MAXGAP = float(os.environ.get("MAXGAP", 0.5)); SUB_Y = int(os.environ.get("SUB_Y", 1480)); HOOK_Y = int(os.environ.get("HOOK_Y", 200))

words = [w for w in json.load(open(os.environ["WORDS"])) if w[0] >= t0 - 0.05 and w[1] <= t1 + 0.1 and w[2].strip()]
# 1) morceaux gardés : on coupe les blancs trop longs (détectés dans le son : la transcription « avale » souvent les pauses)
import numpy as np
au = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-to", str(t1), "-i", src, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                                  capture_output=True).stdout, np.int16).astype(np.float32) / 32768
hop = 160; db = np.array([20 * np.log10(np.sqrt(np.mean(au[i:i + hop] ** 2)) + 1e-9) for i in range(0, len(au) - hop, hop)])
thr = np.percentile(db, 20) + float(os.environ.get("THR", 14)); sp = db > thr
runs, k = [], 0
while k < len(sp):
    if sp[k]:
        j = k
        while j < len(sp) and sp[j]: j += 1
        runs.append([k / 100, j / 100]); k = j
    else: k += 1
runs = [r for r in runs if r[1] - r[0] >= 0.05]
keep = [[max(0, runs[0][0] - 0.15), runs[0][1]]]
for a, b in zip(runs, runs[1:]):
    if b[0] - a[1] > MAXGAP: keep[-1][1] = a[1] + 0.15; keep.append([b[0] - 0.15, b[1]])
    else: keep[-1][1] = b[1]
keep[-1][1] = min(t1 - t0, keep[-1][1] + 0.35)
keep = [[t0 + a, t0 + b] for a, b in keep]
for i in sorted({int(x) for x in os.environ.get("JOIN", "").split(",") if x.strip()}, reverse=True):   # JOIN=0,4 : ne pas couper aux coupes n° 0 et 4 (ex. clignement)
    keep[i:i + 2] = [[keep[i][0], keep[i + 1][1]]]
if os.environ.get("DROPEMPTY"):   # DROPEMPTY=1 : supprime les morceaux où aucun mot n'est dit (bruit de fond pris pour de la voix)
    keep = [k for k in keep if any(w[1] > k[0] + 0.05 and w[0] < k[1] - 0.05 for w in words)]
if os.environ.get("NOBLINK"):   # NOBLINK=visage.json (scripts/analyse_visage.py) : chaque coupe est déplacée (± 0,45 s, dans le blanc) sur une image yeux ouverts, face caméra (NOBLINK_YAW : tolérance de tête tournée, défaut 13°)
    vis = json.load(open(os.environ["NOBLINK"]))
    def ok(t):
        near = [f for tt, f in vis if abs(tt - t) <= 0.11]
        return near and all(f["blink"] < 0.4 and abs(f["yaw"]) < float(os.environ.get("NOBLINK_YAW", 13)) for f in near)
    def best(t, lo, hi):
        if ok(t): return t
        c = [t + s * k / 30 for k in range(1, 14) for s in (1, -1) if lo <= t + s * k / 30 <= hi]
        return next((x for x in c if ok(x)), t)
    for i in range(len(keep)):
        lo = keep[i - 1][1] + 0.05 if i else t0
        keep[i][0] = best(keep[i][0], lo, keep[i][0] + 0.12)
        hi = keep[i + 1][0] - 0.05 if i + 1 < len(keep) else t1
        keep[i][1] = best(keep[i][1], keep[i][1] - 0.12, hi)
keep = [[round(a * FPS) / FPS, round(b * FPS) / FPS] for a, b in keep]
def remap(t):
    o = 0.0
    for a, b in keep:
        if t < a: return o
        if t <= b: return o + t - a
        o += b - a
    return o
L = sum(b - a for a, b in keep)

# 2) hook : carte blanche, texte noir, mot clé dans un bandeau rose
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
lines = [[(p, i % 2 == 1) for i, p in enumerate(re.split(r"\[|\]", t)) if p] for t in (h1, h2)]
for fz in range(62, 36, -2):   # taille réduite si une ligne est trop longue
    f = XB(fz); lw = [sum(d.textlength(p, font=f) + (36 if k else 0) for p, k in ln) for ln in lines]
    if max(lw) <= 930: break
bw = max(lw) + 90; y0 = HOOK_Y; y1 = y0 + 60 + 92 * len(lines)
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle(((W - bw) / 2, y0 + 10, (W + bw) / 2, y1 + 10), 36, fill=(0, 0, 0, 90))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
d.rounded_rectangle(((W - bw) / 2, y0, (W + bw) / 2, y1), 36, fill=(255, 255, 255, 248))
for j, (ln, w) in enumerate(zip(lines, lw)):
    x = (W - w) / 2; cy = y0 + 30 + 46 + 92 * j
    for p, k in ln:
        tw = d.textlength(p, font=f)
        if k:
            x += 18; d.rounded_rectangle((x - 14, cy - 42, x + tw + 14, cy + 40), 18, fill=PINK + (255,))
            d.text((x, cy), p, font=f, fill=WHITE, anchor="lm"); x += tw + 18
        else:
            d.text((x, cy), p, font=f, fill=BLACK, anchor="lm"); x += tw
im.save(f"{T}/hook.png")

# 3) sous-titres : 1 à 3 mots (max ~16 caractères), coupure sur la ponctuation
chunks, cur = [], []
for w in words:
    cur.append(w); txt = " ".join(x[2] for x in cur)
    if len(txt) >= 12 or re.search(r"[.,?!:]$", w[2]) or len(cur) == 3:
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
inputs, fc, last = ["-i", f"{T}/hook.png"], [], "[v]"
for k, c in enumerate(chunks):
    txt = " ".join(x[2] for x in c).rstrip(",.")
    im = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(im); fs = XB(84 if len(txt) <= 14 else 70)
    key = re.sub(r"[^\wàâäéèêëîïôöùûüçœ' -]", "", txt.lower())
    col = PINK if any(p in key for p in pink) else WHITE
    d.text((W / 2, 100), txt, font=fs, fill=col, anchor="mm", stroke_width=10, stroke_fill=BLACK)
    im.save(f"{T}/s{k}.png"); inputs += ["-i", f"{T}/s{k}.png"]
    s = remap(c[0][0]); e = remap(chunks[k + 1][0][0]) if k + 1 < len(chunks) else L
    e = min(e, remap(c[-1][1]) + 0.5)
    fc.append(f"{last}[{k + 2}:v]overlay=0:{SUB_Y - 100}:enable='gte(t,{s - 0.005:.3f})*lt(t,{e - 0.005:.3f})'[o{k}]"); last = f"[o{k}]"

# 3b) CARDS=cartes.json : [[debut, fin, "photo_avant.png", "photo_apres.png"], ...] (temps absolus) → « ça → ça » :
#     photo barrée en rouge à gauche, flèche, photo validée en vert à droite (la 2e apparaît quand elle dit « par »)
if os.environ.get("CARDS"):
    CY = int(os.environ.get("CARDS_Y", 470)); S2 = 250
    def card(im, x, path, ok):
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x + 4, CY + 12, x + S2 + 4, CY + S2 + 12), 40, fill=(0, 0, 0, 100))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(im)
        col = (46, 170, 80) if ok else (214, 38, 50)
        d.rounded_rectangle((x, CY, x + S2, CY + S2), 40, fill=(255, 255, 255, 250), outline=col + (255,), width=8)
        e = Image.open(path).convert("RGBA"); e = e.crop(e.getchannel("A").getbbox()); e.thumbnail((S2 - 50, S2 - 50), Image.LANCZOS)
        im.alpha_composite(e, (x + (S2 - e.width) // 2, CY + (S2 - e.height) // 2)); d = ImageDraw.Draw(im)
        bx, by = x + S2 - 30, CY - 10
        d.ellipse((bx - 38, by - 38, bx + 38, by + 38), fill=col + (255,), outline=(255, 255, 255, 255), width=5)
        if ok: d.line([(bx - 18, by), (bx - 5, by + 14), (bx + 19, by - 14)], fill=WHITE, width=9, joint="curve")
        else:
            d.line([(bx - 14, by - 14), (bx + 14, by + 14)], fill=WHITE, width=9); d.line([(bx - 14, by + 14), (bx + 14, by - 14)], fill=WHITE, width=9)
    for k, (a, b, p1, p2, *mid) in enumerate(json.load(open(os.environ["CARDS"]))):
        m = mid[0] if mid else (a + b) / 2
        for j, (s_, e_) in enumerate(((a, m), (m, b))):
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); card(im, 150, p1, False)
            if j:
                d = ImageDraw.Draw(im); y = CY + S2 // 2
                d.line([(440, y), (620, y)], fill=WHITE, width=14); d.polygon([(640, y), (600, y - 30), (600, y + 30)], fill=WHITE)
                card(im, 680, p2, True)
            im.save(f"{T}/c{k}_{j}.png"); n = len(inputs) // 2 + 1; inputs += ["-i", f"{T}/c{k}_{j}.png"]
            fc.append(f"{last}[{n}:v]overlay=0:0:enable='gte(t,{remap(s_) - 0.005:.3f})*lt(t,{remap(e_) - 0.005:.3f})'[cc{k}{j}]"); last = f"[cc{k}{j}]"

# 3c) OVERLAYS=overlays.json : [[debut, fin, "image_1080x1920.png"], ...] (temps absolus) → images posées par-dessus (photos, carte de profil, CTA)
if os.environ.get("OVERLAYS"):
    for k, (a, b, p) in enumerate(json.load(open(os.environ["OVERLAYS"]))):
        n = len(inputs) // 2 + 1; inputs += ["-i", p]
        fc.append(f"{last}[{n}:v]overlay=0:0:enable='gte(t,{remap(a) - 0.005:.3f})*lt(t,{remap(b) - 0.005:.3f})'[ov{k}]"); last = f"[ov{k}]"

# 4) vidéo : morceaux mis bout à bout (image et son ensemble), son nettoyé
cut = "".join(f"[0:v]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS}[v{i}];"
              f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b - a - 0.03:.4f}:d=0.03[a{i}];" for i, (a, b) in enumerate(keep))
cut += "".join(f"[v{i}][a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=1[vc][ac0];"
HE = os.environ.get("HOOK_END")   # HOOK_END=24.3 : le hook disparaît à ce moment (temps absolu), sinon il reste tout le Reel
cut += "[ac0]highpass=f=80,afftdn=nr=10:nf=-40,loudnorm=I=-16:TP=-1.5[ac];[vc][1:v]overlay=0:0" + (f":enable='lt(t,{remap(float(HE)):.3f})'" if HE else "") + "[v];"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, *inputs, "-filter_complex", cut + ";".join(fc), "-map", last, "-map", "[ac]",
                "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", out], check=True)
json.dump(keep, open(out + ".segs.json", "w"))
print("OK", out, round(L, 2), "morceaux :", len(keep))
