"""Contrôle des règles sur les textes déjà connus de l'étude 2. N'utilise aucun texte FLEURS.

La référence est la forme lue par la voix (nombres en lettres). Les modèles écrivent souvent en chiffres : une bonne règle
principale doit donner des taux proches de ceux de l'étude 2, qui avait une liste d'écritures acceptées à la main.
python3 -I -B essai_regles_etude2.py [detail LANGUE N]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collections, json, os, sys
import regles3 as r
import regles_etude2 as e2
BM = os.environ["SOUFFLE_BENCHMARK"] + "/petit-jeu"
E2 = os.environ["SOUFFLE_QA_AUDIO"] + "/resultats/2026-12-25-cbeee7b6-etude2/phase-b/brut/propre.jsonl"
e2.ICI = BM
T = {l: e2.lire(l) for l in e2.LANGUES}
C = collections.defaultdict(lambda: [0] * 6)
ecarts = []
for x in map(json.loads, open(E2, encoding="utf-8")):
    l, p, _ = x["id"].split("_")
    if p[0] == "D": continue
    ref = e2.formes(T[l][p])[0]
    a, n, s, m = r.noter(ref, l, x["texte"])
    b = e2.noter(T[l][p], l, x["texte"])
    c = C[l, x["modele"]]
    for i, v in enumerate((a, n, b[0], b[1], b[2], a > b[0])): c[i] += v
    if a != b[0]: ecarts.append((l, a - b[0], ref, x["texte"], r.mots(ref, l), r.mots(x["texte"], l)))
if len(sys.argv) > 1:
    vus = set()
    for e in sorted((e for e in ecarts if e[0] == sys.argv[2]), key=lambda e: -abs(e[1])):
        if (e[2], tuple(e[5])) in vus: continue
        vus.add((e[2], tuple(e[5])))
        if len(vus) <= int(sys.argv[3]): print(e[1], "|", e[2], "|", e[3], "|", " ".join(e[4]), "|", " ".join(e[5]))
else:
    print("langue modèle | règle de l'étude 3 | règle principale de l'étude 2 | règle stricte de l'étude 2 (%)")
    for (l, m), c in C.items(): print(f"{l:6}{m:20} {100*c[0]/c[1]:6.2f} {100*c[2]/c[4]:6.2f} {100*c[3]/c[4]:6.2f}")
