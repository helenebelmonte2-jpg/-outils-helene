"""Reel fruits « accélère / ralentit » en gardant SA vidéo d'origine en continu (aucune coupe, aucun plan réutilisé) :
seule la voix qui dit le fruit est remplacée par la voix off (calée pour finir juste avant sa réponse), ses réponses gardent leur son d'origine.
Usage : ITEMS=items.json EST=dossier_fruits python3 montage_fruits_continu.py BASE.mov VOIX.m4a SORTIE.mp4
items.json : [nom, vo0, vo1, rep0, rep1, accelere(bool), image]  (temps de la vidéo d'origine pour rep0/rep1)"""
import sys, os, json, subprocess, tempfile, re, importlib.util
BASE, VO, OUT = sys.argv[1:4]
T = tempfile.mkdtemp(); W, H, FPS, SR = 1080, 1920, 30, 48000
ITEMS = json.load(open(os.environ["ITEMS"]))
START = float(os.environ.get("START", "1.0")); END = float(os.environ.get("END", str(ITEMS[-1][4] + 0.05)))
# habillage : on réutilise les fonctions de montage_fruits.py (sans exécuter le montage)
_m = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "montage_fruits.py")).read()
_head = _m.split("BASE, VO, FACEF, OUT")[0]
_consts = _m[_m.index("W, H = 1080, 1920"):_m.index("T = tempfile.mkdtemp()")]
_draw = _m[_m.index("def glow_text"):_m.index("def clean_track")]
g = {}; exec(_head, g); exec(_consts, g); g["T"] = T; exec(_draw, g)
def run(*a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)
# 1) vidéo d'origine remise droite (rotation appliquée), 1080x1920, sans déformation
base = f"{T}/base.mp4"
run("ffmpeg", "-v", "error", "-y", "-ss", f"{START}", "-to", f"{END}", "-i", BASE, "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}," + (os.environ.get("VFX","")+"," if os.environ.get("VFX") else "") + f"setsar=1,fps={FPS}",
    "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", base)
L = dur(base)
# 2) son : piste d'origine nettoyée (ses réponses) + voix off nettoyée (noms)
def clean(src_, name):
    out = f"{T}/{name}.wav"
    run("ffmpeg", "-v", "error", "-y", "-i", src_, "-vn", "-af", "highpass=f=80,afftdn=nr=12:nf=-40:tn=1,loudnorm=I=-16:TP=-1.5", "-ar", str(SR), "-ac", "2", out); return out
BA = clean(BASE, "base_a"); VA = clean(VO, "vo_a")
parts = []; t = START; overlays = []; o = 0.0; segs = []
TIGHT = os.environ.get("TIGHT")  # TIGHT=1 : enlève les blancs entre les aliments (coupes seulement pendant qu'elle se tait)
fr = lambda x: START + round((x - START) * FPS) / FPS  # cale sur les images
for k, (nom, v0, v1, a0, a1, acc, img, *opt) in enumerate(ITEMS):
    a1 = fr(a1)
    if TIGHT:
        t_prev = t
        tmp = f"{T}/vt{k}.wav"
        run("ffmpeg", "-v", "error", "-y", "-ss", f"{v0}", "-to", f"{v1}", "-i", VA, "-af", "silenceremove=start_periods=1:start_threshold=-38dB:stop_periods=-1:stop_duration=0.25:stop_threshold=-38dB", tmp)
        t = max(t, fr(a0 - dur(tmp) - 0.06 - float(os.environ.get("PAD", "0.25"))))
        if opt and opt[0] is not None: t = max(t_prev, fr(opt[0]))  # 8e champ : début du morceau imposé (plus tôt ou plus tard, ex. pour éviter un clignement)
    LR = opt[1] if TIGHT and len(opt) > 1 else None   # 9e champ [debut, fin] : plan d'écoute pris AILLEURS (ex. elle baisse la tête juste avant sa réponse)
    if LR: t = fr(LR[0])
    slot = (fr(LR[1]) - t) if LR else a0 - t
    # voix off du fruit : resserrée (blancs > 0,25 s retirés), accélérée si elle dépasse la place disponible
    vf = f"{T}/vo{k}.wav"
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{v0}", "-to", f"{v1}", "-i", VA, "-af", "silenceremove=start_periods=1:start_threshold=-38dB:stop_periods=-1:stop_duration=0.25:stop_threshold=-38dB", vf)
    d = dur(vf); room = slot - 0.08
    if d > room:
        f2 = f"{T}/vo{k}b.wav"; run("ffmpeg", "-v", "error", "-y", "-i", vf, "-af", f"atempo={min(d / room, 1.6):.3f}", f2); vf = f2; d = dur(vf)
    lead = max(0.0, slot - 0.06 - d)
    seg = f"{T}/s{k}.wav"
    run("ffmpeg", "-v", "error", "-y", "-i", vf, "-af", f"adelay={int(lead * 1000)}:all=1,apad,atrim=end_sample={round(slot * SR)}", "-ar", str(SR), "-ac", "2", seg)
    ans = f"{T}/r{k}.wav"
    run("ffmpeg", "-v", "error", "-y", "-ss", f"{a0}", "-to", f"{a1}", "-i", BA, "-af", f"afade=t=in:d=0.03,afade=t=out:st={a1 - a0 - 0.05:.3f}:d=0.05,apad,atrim=end_sample={round((a1 - a0) * SR)}", "-ar", str(SR), "-ac", "2", ans)
    parts += [seg, ans]
    overlays.append((g["overlay"](f"q{k}", nom, None, img), o, o + slot))
    overlays.append((g["overlay"](f"a{k}", nom, "V" if acc else "M", img), o + slot, o + slot + a1 - (fr(a0) if LR else a0)))
    if LR: segs += [(t - START, fr(LR[1]) - START), (fr(a0) - START, a1 - START)]; o += slot + a1 - fr(a0)
    else: segs.append((t - START, a1 - START)); o += a1 - t
    t = a1
if TIGHT:  # vidéo = morceaux d'origine mis bout à bout (aucune image réutilisée ni figée)
    XF = float(os.environ.get("XFADE", "0.2"))  # fondu court entre deux morceaux (la fin du morceau est prolongée d'autant, pendant qu'elle se tait)
    if XF > 0 and len(segs) > 1:
        fcv = "".join(f"[0:v]trim=start={a:.4f}:end={b + (XF if i < len(segs) - 1 else 0):.4f},setpts=PTS-STARTPTS[c{i}];" for i, (a, b) in enumerate(segs))
        prev, off = "[c0]", 0.0
        for i in range(1, len(segs)):
            off += segs[i - 1][1] - segs[i - 1][0]; nxt = "[v]" if i == len(segs) - 1 else f"[x{i}]"
            fcv += f"{prev}[c{i}]xfade=transition=fade:duration={XF}:offset={off:.4f}{nxt}" + (";" if i < len(segs) - 1 else ""); prev = nxt
    else:
        fcv = "".join(f"[0:v]trim=start={a:.4f}:end={b:.4f},setpts=PTS-STARTPTS[c{i}];" for i, (a, b) in enumerate(segs))
        fcv += "".join(f"[c{i}]" for i in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0[v]"
    b2 = f"{T}/base_tight.mp4"
    run("ffmpeg", "-v", "error", "-y", "-i", base, "-filter_complex", fcv, "-map", "[v]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", b2)
    base = b2; L = dur(base)
    json.dump([[round(a + START, 3), round(b + START, 3)] for a, b in segs], open(OUT + ".segs.json", "w"))  # morceaux de la vidéo d'origine (pour vérifier les coupes)
open(f"{T}/a.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
run("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{T}/a.txt", "-af", f"apad,atrim=end_sample={round(L * SR)}", f"{T}/audio.wav")
# 3) habillage posé sur la vidéo continue
inputs = ["-i", base, "-i", f"{T}/audio.wav"]; fc = []; last = "[0:v]"
for i, (png, s, e) in enumerate(overlays):
    inputs += ["-i", png]; nxt = f"[v{i}]"
    fc.append(f"{last}[{i + 2}:v]overlay=0:0:enable='gte(t,{s - 0.005:.4f})*lt(t,{e - 0.005:.4f})'{nxt}"); last = nxt
run("ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(fc), "-map", last, "-map", "1:a", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT)
print("OK", OUT, round(L, 2))
