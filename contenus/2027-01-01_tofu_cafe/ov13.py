import json
from lib12 import *
from hook11 import hook
ov=[]; k=0
def add(im,a,b):
    global k; p=f"o{k:02d}.png"; im.save(p); ov.append([a,b,p]); k+=1
hook("o_hook.png","Ton café du matin change ton ventre","[même le décaféiné]",y0=360); ov.append([0,8.3,"o_hook.png"])
add(card(["La bactérie qui augmente :","[Lawsonibacter]"],1290),16.8,18.6)
add(card(["Ce sont les [polyphénols] du café","qui nourrissent tes bactéries"],1290),20.5,26.3)
add(card(["Des effets réels…","mais [modestes]"],1290),30.0,33.9)
add(card(["6 cafés par jour","pas mieux que [2 ou 3] bien répartis"],1290),34.1,39.6)
it=["Quand","Comment","Avec quoi"]; tm=[46.8,47.9,48.5,50.2]
for i in range(3): add(liste("LE SECRET",it,i+1),tm[i],tm[i+1])
add(card(["Écris [CAFÉ] en commentaire"],1330),52.8,56.8)
json.dump(ov,open("ov13.json","w"))
