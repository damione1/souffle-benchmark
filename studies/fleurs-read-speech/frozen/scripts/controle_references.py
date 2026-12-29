"""Contrôle sans modèle : dans FLEURS, la référence avec ponctuation contre la même sans ponctuation doit donner 0 faute.

Une faute ici montre un endroit où la règle dépend de la ponctuation, donc traiterait autrement un modèle qui ponctue peu.
python3 -I -B controle_references.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fleurs as F
import regles3 as r

for l in F.LANGUES:
    vus, n, mots, cas = set(), 0, 0, []
    for s in F.lignes(l):
        if s["phrase"] in vus: continue
        vus.add(s["phrase"])
        a, b = r.mots(s["brut"], l), r.mots(s["simple"], l)
        e, ops = r.aligner(a, b, l)
        n += e; mots += len(a)
        if e: cas.append(" ; ".join(" ".join(a[x:y]) + " > " + " ".join(b[z:t]) for o, x, y, z, t in ops if o != "="))
    print(f"{l} : {n} fautes sur {mots} mots ({100 * n / mots:.2f} %), {len(cas)} phrases sur {len(vus)}")
    for c in cas: print("   ", c)
