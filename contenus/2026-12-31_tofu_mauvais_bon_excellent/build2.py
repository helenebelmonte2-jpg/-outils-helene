import json, subprocess, os
R = "../r26/D52FA6.mov"; VO = "../r26/vo23.wav"
vo = json.load(open("../r26/vo23_mots.json")); rw = json.load(open("../r26/D52FA6_mots.json"))
# (nom, vo_debut, vo_fin, verdict, v_debut, v_fin, mots du verdict)
I = [("Le pain de mie industriel",7.65,9.08,"M",3.53,4.14,"Mauvais."),
("Le pain au levain",11.31,12.73,"B",5.56,6.01,"Bon."),
("Quatre œufs",14.3,15.37,"E",7.44,8.14,"Excellent."),
("Le jus de fruits",16.65,17.83,"M",9.92,10.5,"Mauvais."),
("L'eau",18.93,19.9,"B",11.76,12.29,"Bon."),
("Un verre d'eau avec du vinaigre de cidre avant le repas",21.96,24.99,"E",14.3,15.03,"Excellent."),
("Le yaourt « protéiné »",26.58,27.88,"M",17.25,22.28,"Alors attention, c'est mauvais, mauvais, mauvais. Surtout, il y a toujours du sucre qui est caché."),
("Une pomme",29.78,30.68,"B",23.83,25.37,"Bon ! Elle a des fibres."),
("Un œuf dur tout seul",32.86,34.42,"B",26.84,29.93,"Alors c'est bon, mais il va quand même te manquer des protéines."),
("L'huile de tournesol",36.82,38.36,"M",31.29,31.87,"Mauvais."),
("L'huile d'olive",40.17,41.78,"E",33.81,34.52,"Excellent."),
("Le pain complet",43.85,45.1,"B",36.09,36.76,"Bon."),
("Les pommes de terre",47.35,48.75,"E",37.81,38.52,"Excellent."),
("Les lentilles",50.33,51.32,"E",40.16,40.9,"Excellent.")]
json.dump(I, open("items.json","w"), ensure_ascii=False)
segs = []  # (src, a, b, reverse, audio:'mute'|'orig', vo:(a,b) or None)
def silent_fill(sa, sb, need, vo_a, vo_b, lead=0.15):
    L = sb - sa; out = []; tot = 0; fwd = True
    parts = []
    while tot < need:
        parts.append(fwd); tot += L; fwd = not fwd
    # build from end : last part is forward ending at sb
    parts = parts[::-1]
    seq = []
    for k, f in enumerate(reversed(range(len(parts)))):
        pass
    n = len(parts); res = []
    for k in range(n):
        f = ((n - 1 - k) % 2 == 0)
        res.append([sa, sb, not f])
    over = tot - need
    res[0][0 if not res[0][2] else 1] = res[0][0 if not res[0][2] else 1]
    if res[0][2]:  # reversed first part: trim its start (= sb side)
        res[0][1] = sb - over
    else: res[0][0] = sa + over
    return res
vis=json.load(open('rush_vis.json'))
def okf(t): 
    n=[f for tt,f in vis if abs(tt-t)<=0.07]
    return bool(n) and all(f['blink']<0.4 for f in n)
def snap(t,lo,hi):
    for k in range(0,20):
        for s in (1,-1):
            x=t+s*k/30
            if lo<=x<=hi and okf(x): return x
    return t
prev_end = 0.25
plan=[]
hook=(2.1, 5.15)
for k,(nom,va,vb,v,a,b,txt) in enumerate(I):
    ga, gb = prev_end, a - 0.08
    vos=([hook] if k==0 else [])+[(va,vb)]
    need=sum(y-x for x,y in vos)+0.2*(len(vos)-1)+0.3
    L=gb-ga
    if k==0:
        ga=snap(0.3,0.2,1.0)
    if L>=need and k>0:
        st=snap(gb-need, ga, gb-need+0.3)
        fill=[[st,gb,False]]
    else:
        L=gb-ga; ext=(need-L)/2
        # pick q,p clean with p-q=ext inside G, prefer middle
        best=None
        for i in range(int((L-ext)*30)):
            q=ga+0.1+i/30; p=q+ext
            if p>gb-0.1: break
            if okf(q) and okf(p) and all(okf(q+j/30) for j in range(int(ext*30)+1)):
                best=(q,p); break
        if best is None: q=ga+0.1; p=min(gb-0.1,q+ext)
        else: q,p=best
        fill=[[ga,p,False],[q,p,True],[q,gb,False]]
    plan.append(dict(fill=fill,vos=vos,v=(a-0.08,b+0.15),nom=nom,verdict=v,txt=txt))
    prev_end=b+0.15
plan.append(dict(fill=[],vos=[],v=(41.05,58.1),nom=None,verdict=None,txt=None))
json.dump(plan,open('plan.json','w'),ensure_ascii=False)
# render
files = []; t = 0.0; timeline = []
for k, p in enumerate(plan):
    if p["fill"]:
        fl = []
        for j, (a, b, rev) in enumerate(p["fill"]):
            f = f"f{k}_{j}.mp4"
            vf = "reverse," if rev else ""
            subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a:.3f}","-to",f"{b:.3f}","-i",R,"-an","-vf",vf+"fps=30","-c:v","libx264","-preset","fast","-crf","18",f],check=True)
            fl.append(f)
        # audio for fill : vo pieces
        d = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0"] + []+[fl[0]]).decode()) if len(fl)==1 else None
        lst = open(f"fl{k}.txt","w"); [lst.write(f"file '{x}'\n") for x in fl]; lst.close()
        subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"fl{k}.txt","-c","copy",f"fv{k}.mp4"],check=True)
        D = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"fv{k}.mp4"]).decode())
        # place vo pieces : end of last vo at D-0.1
        filt = []; inputs = []; pos = D - 0.1 - sum(b - a for a, b in p["vos"]) - 0.2 * (len(p["vos"]) - 1)
        pos = max(0.05, pos)
        for j, (a, b) in enumerate(p["vos"]):
            inputs += ["-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", VO]
            filt.append(f"[{j+1}:a]aresample=48000,adelay={int(pos*1000)}|{int(pos*1000)},apad[a{j}]")
            timeline.append(("vo", t + pos, a, b)); pos += (b - a) + 0.2
        mix = "".join(f"[a{j}]" for j in range(len(p["vos"]))) + f"amix=inputs={len(p['vos'])}:normalize=0,atrim=0:{D:.3f},volume=1.6[ao]"
        subprocess.run(["ffmpeg","-v","error","-y","-i",f"fv{k}.mp4"] + inputs + ["-filter_complex",";".join(filt)+";"+mix,"-map","0:v","-map","[ao]","-c:v","copy","-c:a","aac","-ar","48000","-ac","1",f"s{k}a.mp4"],check=True)
        files.append(f"s{k}a.mp4"); timeline.append(("fill", t, t + D, p["nom"])); t += D
    a, b = p["v"]
    subprocess.run(["ffmpeg","-v","error","-y","-ss",f"{a:.3f}","-to",f"{b:.3f}","-i",R,"-vf","fps=30","-af","aresample=48000","-ac","1","-c:v","libx264","-preset","fast","-crf","18","-c:a","aac",f"s{k}b.mp4"],check=True)
    D = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"s{k}b.mp4"]).decode())
    files.append(f"s{k}b.mp4"); timeline.append(("verdict", t, t + D, a, p["nom"], p["verdict"])); t += D
open("all.txt","w").write("".join(f"file '{f}'\n" for f in files))
json.dump(timeline, open("timeline.json","w"), ensure_ascii=False)
print(t)
