"""Planning d'organisation d'Hélène (Excel) : semaine type, contenus à poster, chiffres de la semaine, to-do."""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule

OUT = sys.argv[1]
ROSE, ROSE_CL, GRIS = "E8508F", "FDE7F0", "F4F4F4"
fin = Side(style="thin", color="D9D9D9"); B = Border(left=fin, right=fin, top=fin, bottom=fin)
H = Font(bold=True, color="FFFFFF", size=12); T = Font(bold=True, size=16, color=ROSE)
wrap = Alignment(wrap_text=True, vertical="top"); centre = Alignment(horizontal="center", vertical="center", wrap_text=True)

def entete(ws, titre, cols, widths, sous=None):
    ws["A1"] = titre; ws["A1"].font = T
    if sous: ws["A2"] = sous; ws["A2"].font = Font(italic=True, color="777777")
    for i, (c, w) in enumerate(zip(cols, widths), 1):
        cell = ws.cell(row=4, column=i, value=c); cell.font = H; cell.alignment = centre
        cell.fill = PatternFill("solid", fgColor=ROSE); cell.border = B
        ws.column_dimensions[cell.column_letter].width = w
    ws.row_dimensions[4].height = 32; ws.freeze_panes = "A5"

def lignes(ws, rows, start=5, h=60):
    for r, row in enumerate(rows, start):
        for c, v in enumerate(row, 1):
            cell = ws.cell(row=r, column=c, value=v); cell.alignment = wrap; cell.border = B
            if r % 2 == 0: cell.fill = PatternFill("solid", fgColor=GRIS)
        ws.row_dimensions[r].height = h

wb = Workbook()

# 1. Semaine type
ws = wb.active; ws.title = "Ma semaine type"
entete(ws, "Ma semaine type 💛", ["Jour", "Travail", "5 h – 7 h (avant le travail)", "Pause / midi", "Après le travail", "Soir (19 h 30 – 21 h)", "Stories du jour", "À poster"],
       [12, 14, 30, 22, 34, 26, 26, 22], "Choisis tes horaires dans la colonne « Travail » (menu déroulant). Le reste est une proposition : modifie comme tu veux.")
S = {"long": ("Répondre aux messages clientes (15 min) + stories du jour", "Gamelle prête 🥗", "Repos ! 15 min de réponses aux commentaires / DM seulement",
              "Dîner + 10 min prospection (likes, nouvelles abonnées)"),
     "court": ("Messages clientes + stories du jour", "Gamelle prête 🥗", "30 min prospection (inconnues) + appels découverte / coaching",
               "Dîner + préparer les stories du lendemain"),
     "repos": ("Sport 🏃‍♀️ + messages clientes", "—", "Tournage Reels (changer de haut) + vidéo YouTube + batch cooking",
               "Envoyer les rushs (WeTransfer) + programmer sur Metricool")}
jours = [("Lundi", "Repos", "repos", "Valeur + CTA"), ("Mardi", "7 h – 17 h 30", "long", "On dit souvent que… (quiz)"),
         ("Mercredi", "7 h – 12 h", "court", "Sur moi (angle pro)"), ("Jeudi", "7 h – 17 h 30", "long", "Avis / retours"),
         ("Vendredi", "7 h – 12 h", "court", "Valeur + CTA"), ("Samedi", "7 h – 17 h 30", "long", "Lifestyle"),
         ("Dimanche", "Repos", "repos", "Boîte à questions")]
lignes(ws, [[j, t, *S[k], st, "1 TOFU + 1 MOFU (+ Facebook)"] for j, t, k, st in jours], h=75)
dv = DataValidation(type="list", formula1='"Repos,7 h – 12 h,7 h – 17 h 30"', allow_blank=True); ws.add_data_validation(dv); dv.add("B5:B11")
for i in range(5, 12): ws.cell(row=i, column=1).font = Font(bold=True)
ws.conditional_formatting.add("B5:B11", CellIsRule(operator="equal", formula=['"Repos"'], fill=PatternFill("solid", fgColor="DFF5E1")))
ws.conditional_formatting.add("B5:B11", CellIsRule(operator="equal", formula=['"7 h – 17 h 30"'], fill=PatternFill("solid", fgColor=ROSE_CL)))
r = 13
for k, v in [("Priorité n° 1", "Les appels : 2 à 3 appels de plus par semaine (Jonathan)."), ("Chaque jour", "1 TOFU + 1 MOFU, publiés aussi sur Facebook (8 fois plus de vues)."),
             ("Prospection", "Uniquement des inconnues : likes, commentaires, nouvelles abonnées, groupes Facebook."), ("Coucher", "21 h – 21 h 30 : on ne sacrifie pas le sommeil 😴")]:
    ws.cell(row=r, column=1, value=k).font = Font(bold=True, color=ROSE); ws.cell(row=r, column=2, value=v); ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8); r += 1

ws.title = "Semaine type (modèle)"

# 0. Semaine du 07/12 (congés)
ws = wb.create_sheet("Semaine du 07-12", 0)
entete(ws, "Ma semaine du 7 au 13 décembre 💛", ["Jour", "Travail", "Rendez-vous", "Matin", "Après-midi", "Soir", "Stories du jour", "À poster"],
       [16, 18, 26, 32, 34, 26, 24, 22], "Tournage de tout le lundi, programmation le mardi : le reste de la semaine, tu n'as plus qu'à poster 😉")
sem = [
 ["Lundi 7", "Congé", "9 h 30 : essai salle de sport (Noyelles-Godault) 🏋️‍♀️ / 10 h 45 : ongles 💅", "Messages clientes, puis essai salle et ongles", "🎬 TOURNAGE DE TOUTE LA SEMAINE : 4 Reels « Ventre ou taille fine ? », Mythe ou vérité 3, « Ça ou ça ? », vidéo YouTube, BOFU", "Envoyer les rushs (WeTransfer)", "Valeur + CTA (« ton corps stocke » + quiz)", "TOFU : Reel d'essai Mythe ou vérité v2 ✅ posté\nMOFU : J2 Motivation ✅ prêt (dernier MOFU en stock)"],
 ["Mardi 8", "11 h – 12 h travail", "", "Messages clientes + stories", "Programmer toute la semaine sur Metricool (dès que les montages sont prêts) + 30 min prospection", "Préparer les stories de demain", "On dit souvent que… (« il faut supprimer le pain et les féculents »)", "TOFU : Prise / Perte « malbouffe » ✅ prêt (dernier TOFU en stock)\nMOFU : 1er MOFU « Tu manges peu » (si filmé lundi)"],
 ["Mercredi 9", "Congé", "", "Sport + 30 min prospection", "Guide à 27 € : relecture + recette de la quiche", "Repos", "Sur moi (angle pro)", "TOFU : Ventre ou taille fine n° 1 (tournage lundi)\nMOFU : vidéo « Tu manges peu » (tournage lundi)"],
 ["Jeudi 10", "Congé", "Midi : resto avec Bahiga 🍽️ / 16 h : conciliation voisins", "30 min prospection + appels découverte", "16 h : conciliation (rien d'autre de prévu)", "Repos", "Avis / retours", "TOFU : Ventre ou taille fine n° 2\nMOFU : « Tu manges peu »"],
 ["Vendredi 11", "Congé", "", "30 min prospection + appels découverte", "Batch cooking pour le week-end", "Préparer les gamelles", "Valeur + CTA", "TOFU : Mythe ou vérité partie 3\nMOFU : « Tu manges peu »"],
 ["Samedi 12", "7 h – 12 h / 14 h – 17 h 30", "", "Messages clientes (15 min)", "Pause midi : répondre aux commentaires", "10 min prospection, puis repos", "Lifestyle", "TOFU : Ventre ou taille fine n° 3\nMOFU : « Tu manges peu » (Metricool)"],
 ["Dimanche 13", "7 h – 12 h / 14 h – 17 h 30", "", "Messages clientes (15 min)", "Pause midi : répondre aux commentaires", "Remplir « Mes chiffres » (5 min)", "Boîte à questions", "TOFU : « Ça ou ça ? »\nMOFU : « Tu manges peu » (Metricool)"]]
lignes(ws, sem, h=80)
for i in range(5, 12):
    ws.cell(row=i, column=1).font = Font(bold=True)
    t = ws.cell(row=i, column=2).value
    col = "DFF5E1" if t == "Congé" else (ROSE_CL if "17 h 30" in t else "FFF4D6")
    ws.cell(row=i, column=2).fill = PatternFill("solid", fgColor=col)
    if ws.cell(row=i, column=3).value: ws.cell(row=i, column=3).font = Font(bold=True, color=ROSE)
ws.cell(row=13, column=1, value="⚠️ Important").font = Font(bold=True, color=ROSE)
ws.cell(row=13, column=2, value="Après mardi, il n'y a plus de vidéo prête : le tournage de lundi après-midi est indispensable (envoie-moi les rushs, je monte tout).")
ws.merge_cells("B13:H13")

# Semaines de décembre (horaires donnés par Hélène le 10/12)
STY = {0: "Valeur + CTA", 1: "On dit souvent que… (quiz)", 2: "Sur moi (angle pro)", 3: "Avis / retours", 4: "Valeur + CTA", 5: "Lifestyle", 6: "Boîte à questions"}
def jour(nom, wd, trav, rdv="", post="1 TOFU + 1 MOFU (+ Facebook)", note=None):
    if trav == "Repos":
        m, a, s = "Sport 🏃‍♀️ + messages clientes", "🎬 Tournage (changer de haut) ou batch cooking", "Envoyer les rushs + programmer sur Metricool"
    elif "14 h" in trav or "13 h" in trav:
        m, a, s = "Messages clientes (15 min) + stories du jour", "Pause midi : répondre aux commentaires (15 min)", "10 min prospection, puis repos 😴"
    else:
        m, a, s = "Messages clientes + stories du jour", "30 min prospection (inconnues) + appels découverte", "Préparer les stories du lendemain"
    if note: a = note
    return [nom, trav, rdv, m, a, s, STY[wd], post]

def semaine(titre_onglet, titre, sous, rows, alerte=None):
    ws = wb.create_sheet(titre_onglet, 0)
    entete(ws, titre, ["Jour", "Travail", "Rendez-vous", "Matin", "Après-midi", "Soir", "Stories du jour", "À poster"],
           [16, 18, 26, 32, 34, 26, 24, 26], sous)
    lignes(ws, rows, h=80)
    for i in range(5, 5 + len(rows)):
        ws.cell(row=i, column=1).font = Font(bold=True)
        t = ws.cell(row=i, column=2).value
        col = "DFF5E1" if t.startswith("Repos") else (ROSE_CL if "17 h 30" in t else "FFF4D6")
        ws.cell(row=i, column=2).fill = PatternFill("solid", fgColor=col)
        if ws.cell(row=i, column=3).value: ws.cell(row=i, column=3).font = Font(bold=True, color=ROSE)
    if alerte:
        r = 6 + len(rows)
        ws.cell(row=r, column=1, value="💡 À retenir").font = Font(bold=True, color=ROSE)
        ws.cell(row=r, column=2, value=alerte); ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8)

C, L, L13 = "7 h – 12 h", "7 h – 12 h / 14 h – 17 h 30", "7 h – 12 h / 13 h – 17 h 30"
semaine("Semaine du 28-12", "Ma semaine du 28 décembre au 3 janvier 💛", "Fin d'année : on prépare janvier, le mois où tout le monde veut « commencer ».", [
 jour("Lundi 28", 0, C, post="TOFU : « Après les fêtes : ce que je fais (et ce que je ne fais PAS) »\nMOFU : stock"),
 jour("Mardi 29", 1, L, post="TOFU + MOFU (programmés)\nIdée stories : « On dit souvent qu'il faut se mettre au régime en janvier »"),
 jour("Mercredi 30", 2, L13, rdv="🎄 19 h : Noël Mélissa", post="BOFU : « Je commencerai en janvier » 🎯"),
 jour("Jeudi 31", 3, C, rdv="Réveillon du Nouvel An 🥂", post="TOFU léger (programmé)\nStories : bilan 2026 + « Et toi, ton objectif 2027 ? »", note="Rien de prévu : prépare-toi pour ce soir ✨"),
 jour("Vendredi 1er", 4, "Repos (jour férié)", post="Story : « Bonne année ! » + CTA DÉCLIC (programmé)", note="Repos total 🛋️"),
 jour("Samedi 2", 5, "Repos", post="TOFU + MOFU (programmés)", note="Préparer les 1ers contenus de janvier + bilan des chiffres de décembre"),
 jour("Dimanche 3", 6, "Repos", post="TOFU + MOFU (programmés)", note="🎬 Tournage de la semaine (contenus « nouveau départ » sans régime)")],
 "Janvier = le pic des « je commence lundi ». Tes BOFU « Je commencerai en janvier » et tes appels découverte doivent être prêts dès le 1er.")
semaine("Semaine du 21-12", "Ma semaine du 21 au 27 décembre 💛", "Semaine de Noël : on programme tout avant le 24, puis repos.", [
 jour("Lundi 21", 0, L, post="TOFU : Ventre ou taille fine – petit-déj (GUIDE)\nMOFU + Facebook"),
 jour("Mardi 22", 1, L, post="TOFU : Les sauces (GUIDE) ✓ posté\nMOFU + Facebook"),
 jour("Mercredi 23", 2, L13, post="TOFU : Ventre ou taille fine – goûter (GUIDE)\nMOFU + Facebook\n⚠️ Tout programmer jusqu'au 27 sur Metricool"),
 jour("Jeudi 24", 3, C, rdv="Réveillon de Noël 🎄", post="TOFU : J'achète / J'achète pas partie 2 (GUIDE)\nStories : 2-3 lifestyle seulement", note="Rien de prévu : prépare le réveillon ✨"),
 jour("Vendredi 25", 4, "Repos (Noël)", post="TOFU : Je commence en janvier (DÉCLIC, programmé)\nStory « Joyeux Noël » (programmée)", note="Repos total 🎁"),
 jour("Samedi 26", 5, "Repos", post="TOFU + MOFU (programmés)\nStories lifestyle : « Le lendemain des fêtes, je fais quoi ? »", note="Balade digestive 🚶‍♀️ (story !)"),
 jour("Dimanche 27", 6, "Repos", post="TOFU + MOFU (programmés)", note="🎬 Tournage : BOFU « Je commencerai en janvier » + contenus de fin d'année")],
 "Pendant les fêtes, montre que TU te fais plaisir sans culpabiliser : c'est ta meilleure preuve.")
semaine("Semaine du 14-12", "Ma semaine du 14 au 20 décembre 💛", "Repos le mercredi 16 et le dimanche 20 : ce sont tes 2 jours de tournage.", [
 jour("Lundi 14", 0, C),
 (lambda r: r[:5] + ["🧀 Soir : raclette avec Claire"] + r[6:])(jour("Mardi 15", 1, L, rdv="🧀 Soir : raclette avec Claire")),
 jour("Mercredi 16", 2, "Repos", note="🎬 TOURNAGE : Reels de fêtes (« Repas de fêtes : autorisé ou pas ? », « Comment profiter des fêtes sans culpabiliser ») + ce qui reste à filmer"),
 jour("Jeudi 17", 3, L, post="TOFU : Estomac partie 2 (GUIDE)\nMOFU + Facebook"),
 jour("Vendredi 18", 4, L, post="TOFU : Mythe ou vérité partie 3 (GUIDE)\nMOFU + Facebook"),
 (lambda r: r[:5] + ["💃 Soir : spectacle de Joy"] + r[6:])(jour("Samedi 19", 5, C, rdv="💃 Soir : spectacle de Joy", post="TOFU : Les féculents (GUIDE)\nMOFU + Facebook")),
 (lambda r: r[:3] + ["Sport 🏃‍♀️ tôt, puis 11 h : spectacle de danse de Yael 💃"] + r[4:])(jour("Dimanche 20", 6, "Repos", rdv="💃 11 h : spectacle de danse de Yael", post="TOFU : Remplace ça par ça (GUIDE)\nMOFU + Facebook", note="🎬 Tournage + programmer la semaine de Noël sur Metricool + remplir « Mes chiffres »"))],
 "3 grosses journées (mar, jeu, ven) : sur ces jours-là, seulement 15 min de messages et 10 min de prospection.")

# 2. Contenus à poster
ws = wb.create_sheet("Contenus à poster")
entete(ws, "Mes contenus prêts à poster 🎬", ["Date prévue", "Type", "Contenu", "Instagram", "Facebook", "TikTok", "YouTube Shorts", "Posté ✓"],
       [14, 10, 46, 12, 12, 12, 15, 10], "Coche « ✓ » quand c'est posté (menu déroulant).")
stock = [["Ven 04/12", "TOFU", "Prise de poids / Perte de poids (v3)", "✓"], ["Sam 05/12", "TOFU", "J'achète / J'achète pas (v5)", "✓"],
         ["Sam 05/12", "MOFU", "MOFU 8 – Se faire accompagner", "✓"], ["Mar 08/12", "TOFU", "Prise / Perte version « malbouffe » (mot-clé GUIDE)", ""],
         ["Dim 06/12", "TOFU", "Les protéines qui accélèrent / ralentissent", "✓"], ["Dim 06/12", "MOFU", "MOFU 2 – Ton corps stocke (vidéo régime)", ""],
         ["Lun 07/12", "TOFU", "Reel d'essai Mythe ou vérité v2 (nouvelle DA)", "✓"], ["Lun 07/12", "MOFU", "MOFU J2 – Motivation (vidéo jean)", ""],
         ["Jeu 17/12", "TOFU", "Estomac partie 2 (GUIDE)", ""], ["Ven 18/12", "TOFU", "Mythe ou vérité partie 3 (GUIDE)", ""],
         ["Sam 19/12", "TOFU", "Les féculents qui accélèrent / ralentissent (GUIDE)", ""], ["Dim 20/12", "TOFU", "Remplace ça par ça (GUIDE)", ""],
         ["Lun 21/12", "TOFU", "Ventre ou taille fine – petit-déj (GUIDE)", ""], ["Mar 22/12", "TOFU", "Les sauces qui accélèrent / ralentissent (GUIDE)", "✓"],
         ["Mer 23/12", "TOFU", "Ventre ou taille fine – goûter (GUIDE)", ""], ["Jeu 24/12", "TOFU", "J'achète / J'achète pas partie 2 (GUIDE)", ""],
         ["Ven 25/12", "TOFU", "Je commence en janvier (DÉCLIC)", ""],
         ["", "TOFU", "À filmer : « Ça ou ça ? Lequel cale le mieux ? »", ""], ["", "MOFU", "À filmer : vidéo YouTube « Tu manges peu » (→ 6 MOFU)", ""],
         ["", "BOFU", "À filmer : les 6 BOFU (objections)", ""]]
lignes(ws, [s[:3] + ["", "", "", "", s[3]] for s in stock] + [[""] * 8 for _ in range(15)], h=24)
dv2 = DataValidation(type="list", formula1='"✓,—"', allow_blank=True); ws.add_data_validation(dv2); dv2.add("D5:H39")
ws.conditional_formatting.add("H5:H39", CellIsRule(operator="equal", formula=['"✓"'], fill=PatternFill("solid", fgColor="DFF5E1")))

# 3. Mes chiffres
ws = wb.create_sheet("Mes chiffres")
entete(ws, "Mes chiffres de la semaine 📊", ["Semaine du", "TOFU postés", "MOFU postés", "Abonnées gagnées Insta", "Abonnés gagnés Facebook",
       "Conversations", "Appels", "Ventes", "% appels → ventes"], [14, 12, 12, 16, 16, 14, 10, 10, 16], "À remplir chaque dimanche soir (5 min).")
semaines = ["30/11", "07/12", "14/12", "21/12", "28/12", "04/01", "11/01", "18/01"]
lignes(ws, [[s, None, None, None, None, None, None, None, None] for s in semaines], h=22)
for i in range(5, 5 + len(semaines)):
    ws.cell(row=i, column=9, value=f'=IF(G{i}>0,H{i}/G{i},"")').number_format = "0%"
t = 5 + len(semaines); ws.cell(row=t, column=1, value="TOTAL").font = Font(bold=True)
for c in "BCDEFGH": ws[f"{c}{t}"] = f"=SUM({c}5:{c}{t-1})"; ws[f"{c}{t}"].font = Font(bold=True)
ws[f"I{t}"] = f'=IF(G{t}>0,H{t}/G{t},"")'; ws[f"I{t}"].number_format = "0%"

# 4. To-do
ws = wb.create_sheet("To-do")
entete(ws, "Ma to-do 📝", ["Tâche", "Priorité", "Pour quand", "Fait ✓"], [60, 12, 14, 10])
todo = [["Call avec Jonathan (budget avant le prix, MOFU…)", "Haute", "Ven 04/12 – 18 h", ""],
        ["Tournage : Ventre ou taille fine ×4, Mythe 3, Ça ou ça, YouTube « Tu manges peu », BOFU", "Haute", "Lun 07/12 après-midi", ""],
        ["Activer GUIDE / DÉCLIC dans ManyChat sur chaque Reel (Insta + Facebook)", "Haute", "", ""],
        ["Relancer Samia (paiement)", "Haute", "", ""], ["Répondre à tous les commentaires Facebook", "Haute", "Chaque jour", ""],
        ["Demander prénoms + résultats + accord à mes 2 copines (preuves sociales)", "Moyenne", "", ""],
        ["Filmer les 6 BOFU (objections des appels)", "Moyenne", "", ""], ["Relire le guide à 27 € (brouillon n° 2)", "Moyenne", "", ""],
        ["Changer « 10 kg perdus » sur la bannière Facebook ?", "Basse", "", ""]]
lignes(ws, todo + [["", "", "", ""] for _ in range(15)], h=24)
dv3 = DataValidation(type="list", formula1='"Haute,Moyenne,Basse"', allow_blank=True); ws.add_data_validation(dv3); dv3.add("B5:B30")
dv4 = DataValidation(type="list", formula1='"✓"', allow_blank=True); ws.add_data_validation(dv4); dv4.add("D5:D30")
ws.conditional_formatting.add("B5:B30", CellIsRule(operator="equal", formula=['"Haute"'], fill=PatternFill("solid", fgColor=ROSE_CL)))
ws.conditional_formatting.add("D5:D30", CellIsRule(operator="equal", formula=['"✓"'], fill=PatternFill("solid", fgColor="DFF5E1")))

for w in wb.worksheets:
    w.sheet_view.showGridLines = False; w.page_setup.orientation = "landscape"; w.page_setup.fitToWidth = 1
wb.save(OUT); print("OK", OUT)
