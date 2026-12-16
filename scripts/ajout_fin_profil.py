"""Ajoute une fin « Abonne-toi » + carte de profil à un Reel déjà monté, sur SES vraies images silencieuses (yeux ouverts, bouche fermée).
Usage : SEGS="60.367-61.40,61.62-63.3" PROFIL=carte.png python3 ajout_fin_profil.py REEL.mp4 SOURCE.mov SORTIE.mp4
- SEGS : morceaux de la vidéo d'origine (en secondes) ; le 1er est collé sans fondu (il continue la vidéo si le Reel s'arrête au même moment),
  les suivants arrivent avec un fondu de XFADE s (0.2 par défaut).
- TEXTE="Abonne-toi à|@helene_belmonte_", TEXT_Y (1170), PROFIL_W (980), PROFIL_CY (1560).
- PINGPONG=1 : rejoue la fin à l'envers pour l'allonger (seulement si elle est immobile).
- Son : silence sur la fin (elle se tait)."""
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
REEL, SRC, OUT = sys.argv[1:4]
W, H, FPS, SR = 1080, 1920, 30, 48000
T = tempfile.mkdtemp()
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "modeles", "fonts") + "/"
PINK = (232, 64, 110); WHITE = (255, 255, 255)
XB = lambda s: ImageFont.truetype(F + "Inter-ExtraBold.otf", s)
XF = float(os.environ.get("XFADE", "0.2"))
def run(*a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

# 1) habillage de fin
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ty = int(os.environ.get("TEXT_Y", 1170))
for k, ln in enumerate(os.environ.get("TEXTE", "Abonne-toi à|@helene_belmonte_").split("|")):
    f = XB(78); xy = (W / 2, ty + k * 100)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((xy[0] + 4, xy[1] + 6), ln, font=f, fill=(0, 0, 0, 190), anchor="mm")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    ImageDraw.Draw(im).text(xy, ln, font=f, fill=WHITE, anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
w = int(os.environ.get("PROFIL_W", 980)); cy = int(os.environ.get("PROFIL_CY", 1560))
pc = Image.open(os.environ["PROFIL"]).convert("RGB"); h = round(pc.height * w / pc.width)
pc = pc.resize((w, h), Image.LANCZOS); x, y = (W - w) // 2, cy - h // 2
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x + 6, y + 12, x + w + 6, y + h + 12), 40, fill=(0, 0, 0, 110))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w, h), 40, fill=255)
im.paste(pc, (x, y), m)
ImageDraw.Draw(im).rounded_rectangle((x, y, x + w, y + h), 40, outline=PINK, width=6)
ov = f"{T}/fin.png"; im.save(ov)

# 2) morceaux de la vidéo d'origine, même cadrage que le Reel
segs = [tuple(map(float, s.split("-"))) for s in os.environ["SEGS"].split(",")]
clips = []
for i, (a, b) in enumerate(segs):
    c = f"{T}/s{i}.mp4"
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{a}", "-to", f"{b}", "-i", SRC, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS}",
        "-an", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", c); clips.append(c)
end = clips[0]
for i, c in enumerate(clips[1:]):
    o = f"{T}/x{i}.mp4"; d0 = dur(end)
    run("ffmpeg", "-v", "error", "-y", "-i", end, "-i", c, "-filter_complex", f"[0][1]xfade=transition=fade:duration={XF}:offset={d0 - XF:.3f}",
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", o); end = o
if os.environ.get("PINGPONG"):  # PINGPONG=1 : la fin est rejouée à l'envers (plan immobile → fin plus longue sans image figée)
    pp = f"{T}/pp.mp4"
    run("ffmpeg", "-v", "error", "-y", "-i", end, "-filter_complex", "[0]split[a][b];[b]reverse,trim=start_frame=1[r];[a][r]concat=n=2:v=1[v]", "-map", "[v]",
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", pp); end = pp
endo = f"{T}/end_ov.mp4"; LE = dur(end)
run("ffmpeg", "-v", "error", "-y", "-i", end, "-i", ov, "-f", "lavfi", "-t", f"{LE:.3f}", "-i", f"anullsrc=r={SR}:cl=stereo",
    "-filter_complex", "[0][1]overlay=0:0:format=auto[v]", "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-shortest", endo)

# 3) Reel + fin (son du Reel coupé en douceur sur les 60 dernières ms)
LR = dur(REEL)
run("ffmpeg", "-v", "error", "-y", "-i", REEL, "-i", endo, "-filter_complex",
    f"[0:v]fps={FPS},setsar=1[a];[1:v]fps={FPS},setsar=1[b];[0:a]aresample={SR},afade=t=out:st={LR - 0.06:.3f}:d=0.06[aa];[1:a]aresample={SR}[ba];"
    "[a][aa][b][ba]concat=n=2:v=1:a=1[v][au]", "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT)
print(OUT, round(dur(OUT), 2), "s")
