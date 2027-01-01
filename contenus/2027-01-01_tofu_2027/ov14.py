import json
from lib12 import *
from hook11 import hook
ov=[]; k=0
def add(im,a,b):
    global k; p=f"o{k:02d}.png"; im.save(p); ov.append([a,b,p]); k+=1
hook("o_hook.png","Tu veux perdre du poids en 2027 ?","Cette fois, on fait [autrement]",y0=360); ov.append([0,12.5,"o_hook.png"])
it=["Nourrir ton corps","Plus d'énergie","Prendre plaisir à manger"]; tm=[18.6,20.5,22.0,24.2]
for i in range(3): add(liste("CETTE ANNÉE",it,i+1),tm[i],tm[i+1])
it=["Sans te priver","Sans compter","Sans culpabiliser"]; tm=[28.9,30.3,31.3,34.0]
for i in range(3): add(liste("TA MÉTHODE",it,i+1),tm[i],tm[i+1])
add(card(["3 mois d'accompagnement","pour les femmes [débordées]"],1290),34.0,41.5)
add(card(["Cette année, [tu te choisis]","et pas toute seule 💛".replace(" 💛","")],1290),46.9,53.05)
json.dump(ov,open("ov14.json","w"))
