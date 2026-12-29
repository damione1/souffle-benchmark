"""Fait les deux plans. python3 -I -B plan.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, random
import commun as c

GRAINE, N_CONTROLE, N_TEMOIN = 20271228, 60, 100
jobs = c.francais()
par = {m: sorted((j for j in jobs if j["modele"] == m), key=lambda j: j["id"]) for m in c.MODELES}
assert all(len(v) == 676 for v in par.values())
h = random.Random(GRAINE)
controle = [dict(j, condition="controle") for m in c.MODELES for j in h.sample(par[m], N_CONTROLE)]
memes = set(h.sample([j["id"] for j in par["nano"]], N_TEMOIN))
principal = [dict(j, condition="sans") for m in c.MODELES for j in par[m]] + [dict(j, condition="temoin") for m in c.MODELES for j in par[m] if j["id"] in memes]
for nom, p in (("controle", controle), ("principal", principal)):
    h.shuffle(p)
    with open(os.path.join(c.D, f"plan-{nom}.jsonl"), "w", encoding="utf-8") as f:
        for j in p: f.write(json.dumps(j, ensure_ascii=False) + "\n")
    print(nom, len(p))
