"""Plan de mesure : chaque son de FLEURS par chaque modèle qui connaît la langue, dans un ordre mélangé fixé par une graine.

python3 -I -B plan3.py principal      sons préparés (niveau de l'étude 2)  -> plan-principal.jsonl
python3 -I -B plan3.py niveau-brut en fr    sons d'origine, modèle conseillé et les deux repères -> plan-niveau-brut.jsonl
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, os, random, sys
import calcul3 as k
import fleurs as F

GRAINE = 20271227


def plan(lot, langues=F.LANGUES):
    jobs = []
    for l in langues:
        mods = k.modeles(l) if lot == "principal" else list(dict.fromkeys([k.CONSEIL[l], *k.REPERES]))
        for s in F.lignes(l):
            f = os.path.join(F.D, "fleurs", "sons-prepares", l, s["id"] + ".wav") if lot == "principal" else F.chemin_son(l, s["fichier"])
            jobs += [{"id": s["id"], "langue": l, "modele": m, "fichier": f, "duree_s": s["echantillons"] / 16000} for m in mods]
    random.Random(GRAINE).shuffle(jobs)
    return jobs


if __name__ == "__main__":
    J = plan(sys.argv[1], sys.argv[2:] or F.LANGUES)
    with open(os.path.join(F.D, f"plan-{sys.argv[1]}.jsonl"), "w", encoding="utf-8") as f:
        for j in J: f.write(json.dumps(j, ensure_ascii=False) + "\n")
    print(len(J), "mesures")
