"""Ordre des mesures, tiré au hasard avec une graine fixe. python3 -B plan.py > ../plan-memoire.json"""
import json, random
G = 20261225
r = random.Random(G)
M = ["whisper-turbo", "whisper-q5", "parakeet-ultra", "parakeet-v3-nouveau", "nano", "gigaam", "kyutai-1b", "kyutai-2.6b-en"]
plan = []
for bloc in range(1, 6):
    complet = bloc in (1, 3, 5)
    app = [("app", m, "liberation" if complet else "charge") for m in M + ["sans-modele"]]
    outil = [("outil", m, c) for m in M for c in (["35s-fichier", "609s-fichier", "35s-dictee"] if complet else ["35s-fichier"])]
    r.shuffle(app); r.shuffle(outil)
    parties = [app, outil]; r.shuffle(parties)
    plan.append({"bloc": bloc, "mesures": [("temoin-outil", "-", "500Mo")] + [x for p in parties for x in p]})
print(json.dumps({"graine": G, "blocs": plan}, indent=1))
