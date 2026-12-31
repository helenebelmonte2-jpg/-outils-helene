import json, subprocess
SEG=[(0,30.1),(31.88,63.72),(65.87,81.56),(81.86,82.83)]
fc=[];n=len(SEG)
for i,(a,b) in enumerate(SEG):
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.012}:d=0.012[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][a]")
0 and subprocess.run(["ffmpeg","-v","error","-y","-i","C62536.mov","-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-r","30","-c:v","libx264","-crf","16","-c:a","aac","-b:a","192k","base.mp4"],check=True)
fix={"félicité":"félicitée","complexé":"complexée","ressentirai":"ressenti","par":"PAR","cours":"COURS"}
w=json.load(open("mots_raw.json")); out=[]
for s,e,t in w:
    off=0;ok=False
    for a,b in SEG:
        if s>=a-0.02 and e<=b+0.03: out.append([round(s-a+off,2),round(min(e,b)-a+off,2),t]);ok=True;break
        off+=b-a
# corrections
o2=[]
for x in out:
    t=x[2]
    if t=="j'y": t="j'ai"
    t=fix.get(t,t)
    if t=="mes...": continue
    o2.append([x[0],x[1],t])
for i in range(len(o2)-1):
    if o2[i] and o2[i+1] and o2[i][2]=="PAR" and o2[i+1][2]=="COURS": o2[i]=[o2[i][0],o2[i+1][1],"PARCOURS"]; o2[i+1]=None
o2=[x for x in o2 if x]
json.dump(o2,open("mots12.json","w"),ensure_ascii=False)
print(" ".join(x[2] for x in o2))
