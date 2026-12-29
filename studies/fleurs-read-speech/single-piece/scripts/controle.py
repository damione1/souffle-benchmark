"""Compare les textes du contrôle (ou des témoins) à ceux de l'étude FLEURS. python3 -I -B controle.py controle|temoin"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collections, json
import commun as c

cond = sys.argv[1]
avant = {(x["id"], x["modele"]): x for x in c.lire(os.path.join(c.E3, "brut/principal.jsonl")) if x["langue"] == "fr"}
n, faux = collections.Counter(), []
for x in c.lire(os.path.join(c.D, "brut", ("controle" if cond == "controle" else "principal") + ".jsonl")):
    if x["condition"] != cond: continue
    n[x["modele"]] += 1
    if x.get("texte") != avant[x["id"], x["modele"]].get("texte"): faux.append((x["modele"], x["id"], avant[x["id"], x["modele"]].get("texte"), x.get("texte", x.get("erreur"))))
print(dict(n), "différents :", len(faux))
for f in faux: print(*f, sep="\n  ")
