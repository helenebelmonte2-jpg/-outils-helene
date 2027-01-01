import json, subprocess
SEG=[(0,12.56),(14.6,27.47),(28.95,56.3)]
fc=[];n=len(SEG)
for i,(a,b) in enumerate(SEG):
    fc.append(f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.012}:d=0.012[a{i}]")
fc.append("".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][a]")
subprocess.run(["ffmpeg","-v","error","-y","-i","DE7AE7.mov","-filter_complex",";".join(fc),"-map","[v]","-map","[a]","-r","30","-c:v","libx264","-crf","16","-c:a","aac","-b:a","192k","base.mp4"],check=True)
w=json.load(open("mots_raw.json"))
w[147]=[49.32,49.6,"de"]; w.insert(148,[49.6,50.0,"plus."]); w[149]=[50.45,50.66,"Tu"]
fix={"encore,":"encore,","2027":"2027"}
out=[]
for s,e,t in w:
    off=0
    for a,b in SEG:
        if s>=a-0.02 and e<=b+0.03: out.append([round(s-a+off,2),round(min(e,b)-a+off,2),t.replace(",","").replace(".","")]);break
        off+=b-a
# "je sais que ce que c'est" -> "je sais ce que c'est"
out=[x for x in out if not (abs(x[0]-8.22)<0.01 and x[2]=="que")]
json.dump(out,open("mots14.json","w"),ensure_ascii=False)
print(" ".join(x[2] for x in out))
for x in out:
    if x[2] in ("imagine","nourrir","plaisir","priver","culpabiliser","débordées","trois","Alors","choisis","seule","toi","Prendre"): print(x)
