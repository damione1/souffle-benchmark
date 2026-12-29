"""Essai à blanc avec des sons de l'étude 2 seulement. Fait les sons d'essai et le plan. Aucun son FLEURS.

Lots : r24 = son d'origine de l'étude 2 (24 kHz) refait, pour voir si un modèle redonne le même texte ;
r16 = le même son à 16 kHz ; bas = r16 au niveau médian de l'anglais de FLEURS (parole à 0,0013 RMS) ;
remonte = « bas » arrondi en 16 bits comme les fichiers FLEURS, puis préparé avec preparer_sons.py.
python3 -I -B essai_a_blanc.py plan | comparer
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collections, json, os, random, subprocess, sys
import numpy as np
import commun_etude2 as c
import preparer_sons as s
import regles3 as r

D = os.path.join(s.F.D, "essai")
PLAN, SORTIE = os.path.join(D, "plan.jsonl"), os.path.join(D, "brut.jsonl")
E2 = os.path.join(c.BANQUE, "resultats/2026-12-25-cbeee7b6-etude2/phase-b/brut/propre.jsonl")


def plan():
    P = [json.loads(l) for l in open(os.path.join(c.JEU, "plan-propre.jsonl"), encoding="utf-8")]
    rng, jobs = random.Random(20270129), []
    for l in dict.fromkeys(x["langue"] for x in P):
        ici = [x for x in P if x["langue"] == l]
        choix = [x for x in ici if x["phrase"][0] == "D"] + [x for t, n in (("C", 1), ("L", 3), ("N", 1), ("P", 1)) for x in rng.sample([x for x in ici if x["phrase"][0] == t], n)]
        for x in choix:
            brut = subprocess.run(["ffmpeg", "-v", "error", "-i", x["fichier"], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], check=True, stdout=subprocess.PIPE).stdout
            y = np.frombuffer(brut, "<f4").astype(float)
            sons = {"r16": y}
            if l in ("fr", "en", "nl", "uk"):
                sons["bas"] = np.round(y * 0.0013 / s.rms_parole(y) * 32768) / 32768
                sons["remonte"] = sons["bas"] * s.gain(sons["bas"])
            for lot, z in sons.items():
                f = os.path.join(D, "sons", x["id"] + "__" + lot + ".wav")
                s.ecrire(f, z, flottant=lot == "bas")
                jobs += [{"id": x["id"] + "__" + lot, "langue": l, "modele": m, "fichier": f, "duree_s": len(z) / 16000} for m in c.MODELES if l in c.MODELES[m][4]]
            if l in ("fr", "en", "ru"):
                jobs += [{"id": x["id"] + "__r24", "langue": l, "modele": m, "fichier": x["fichier"], "duree_s": len(y) / 16000} for m in c.MODELES if l in c.MODELES[m][4]]
    rng.shuffle(jobs)
    with open(PLAN, "w", encoding="utf-8") as f:
        for j in jobs: f.write(json.dumps(j, ensure_ascii=False) + "\n")
    print(len(jobs), dict(collections.Counter(j["id"].split("__")[1] for j in jobs)))


def comparer():
    P = {x["id"]: x["texte"] for x in map(json.loads, open(os.path.join(c.JEU, "plan-propre.jsonl"), encoding="utf-8"))}
    avant = {(x["id"], x["modele"]): x.get("texte", "") for x in map(json.loads, open(E2, encoding="utf-8"))}
    R = collections.defaultdict(lambda: [0] * 6)
    for x in c.lignes(SORTIE):
        i, lot = x["id"].split("__"); l = x["langue"]; t = x.get("texte") or ""
        a = avant[i, x["modele"]]
        for k in ((lot, x["modele"]),):
            z = R[k]
            z[0] += 1; z[1] += t == a; z[2] += r.mots(t, l) == r.mots(a, l)
            e, n, _, _ = r.noter(P[i], l, t); z[3] += e; z[4] += r.noter(P[i], l, a)[0]; z[5] += not t.strip()
    print("lot, modèle : sons | texte identique à l'étude 2 | mêmes mots | fautes maintenant | fautes étude 2 | textes vides")
    for k in sorted(R): print(*k, ":", " | ".join(map(str, R[k])))


if __name__ == "__main__":
    {"plan": plan, "comparer": comparer}[sys.argv[1]]()
