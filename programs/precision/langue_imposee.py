"""Second passage, secondaire : langue automatique puis langue imposée, modèle gardé chargé.

PLAN=... LANGUES=fr,en python3 -B langue_imposee.py [--a-blanc]
"""
import os, sys, time
import commun as c
from serie import lancer

for m in ("nano", "whisper-turbo", "whisper-q5"):
    tous = [s for s in c.sons(m) if s["principal"]]
    for l in dict.fromkeys(s["langue"] for s in tous):
        jobs = [dict(s, passe=1) for s in tous if s["langue"] == l]
        for mode, code in (("auto", "auto"), ("imposee", l.split("-")[0])):
            sortie = os.path.join(c.RES, f"brut/langue-{mode}-{m}.jsonl")
            if "--a-blanc" in sys.argv:
                print(m, l, code, len(jobs), sortie)
                continue
            lancer(m, jobs, sortie, f"langue-{mode}", langue=code, apercus=False, dictee=True)
            print(time.strftime("%H:%M:%S"), m, l, mode, flush=True)
