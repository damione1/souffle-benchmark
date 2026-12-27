"""Intégrité de la phase B : comptes, doubles, erreurs de programme, textes vides. Aucun taux d'erreur. python3 -B integrite_phase_b.py"""
import collections, glob, json, os, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = os.environ["SOUFFLE_QA_AUDIO"] + "/petit-jeu/"
sys.path.insert(0, D + "/scripts/phase_b"); import commun as c
plans = {p: [json.loads(l) for l in open(f"{J}plan-{p}.jsonl")] for p in ("propre", "variantes")}
L = {x["id"]: x["langue"] for p in plans.values() for x in p}
for f in sorted(glob.glob(D + "/phase-b/brut/*.jsonl")):
    n = os.path.basename(f)[:-6]; q = [json.loads(l) for l in open(f) if l.strip()]; fait = {(x["id"], x["modele"]) for x in q}
    if n in plans: att = {(x["id"], m) for x in plans[n] for m in c.MODELES if x["langue"] in c.MODELES[m][4]}
    else: m = n.split("-", 2)[2]; att = {(x["id"], m) for x in plans["propre"] if x["principal"] and x["langue"] in c.MODELES[m][4]}
    v = collections.Counter((x["modele"], L[x["id"]]) for x in q if "erreur" not in x and not (x.get("texte") or "").strip())
    e = collections.Counter((x["modele"], L[x["id"]], x["erreur"][:80]) for x in q if "erreur" in x)
    print(f"{n} : {len(q)} lignes, attendu {len(att)}, manque {len(att - fait)}, en trop {len(fait - att)}, doubles {len(q) - len(fait)}, erreurs {dict(e)}, vides {dict(v)}")
