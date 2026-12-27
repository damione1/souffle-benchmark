"""Découpe les créations groupées en un son par phrase. Aucun réseau, aucun crédit, aucun modèle testé.

python3 -B decouper.py
groupes.json : {groupe: {langue, voix, ids}}. Entrée : groupes/LANGUE/GROUPE.mp3, gardée entière.
Sortie : originaux/LANGUE/ID.wav et decoupe.json (position, début, fin, signes). Un groupe dont le compte est faux n'est pas découpé.
"""
import json, os, sys, wave
import numpy as np
BANQUE = os.environ["SOUFFLE_QA_AUDIO"]
JEU = os.environ.get("JEU", os.path.join(BANQUE, "petit-jeu"))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(BANQUE, "scripts"))
import audio as a

AVANT, APRES, FONDU, PAUSE_MIN = 0.05, 0.16, 0.01, 0.45  # secondes


def silences(x):
    """Silences internes, du plus long au plus court. Seuil bas : 1,5 % de la trame la plus forte."""
    f = a.frames(x)
    m = f > f.max() * 0.015
    ix, out, d = np.flatnonzero(m), [], None
    for i in range(ix[0], ix[-1] + 1):
        if not m[i] and d is None:
            d = i
        elif m[i] and d is not None:
            out.append((d * a.FRAME, i * a.FRAME)); d = None
    return ix[0] * a.FRAME, (ix[-1] + 1) * a.FRAME, sorted(out, key=lambda s: s[0] - s[1])


if __name__ == "__main__":
    groupes = json.load(open(os.path.join(JEU, "groupes.json")))
    sortie = os.path.join(JEU, "decoupe.json")
    fait = json.load(open(sortie)) if os.path.exists(sortie) else {}
    for g, d in groupes.items():
        src = os.path.join(JEU, "groupes", d["langue"], g + ".mp3")
        if g in {x["groupe"] for x in fait.values()} or not os.path.exists(src):
            continue
        x, n = a.read(src), len(d["ids"])
        debut, fin, s = silences(x)
        longs = [round((q - p) / a.SR, 2) for p, q in s]
        coupes, reste = s[:n - 1], longs[n - 1:] or [0]
        if len(coupes) < n - 1 or (n > 1 and (longs[n - 2] < PAUSE_MIN or longs[n - 2] < 1.15 * reste[0])):
            print("À VOIR", g, n, "phrases, silences :", longs[:n + 4]); continue
        coupes = sorted(coupes)
        bords = [(p, q) for p, q in zip([debut] + [q for _, q in coupes], [p for p, _ in coupes] + [fin])]
        for k, (i, (p, q)) in enumerate(zip(d["ids"], bords)):
            limite_g = 0 if k == 0 else (coupes[k - 1][0] + coupes[k - 1][1]) // 2
            limite_d = len(x) if k == n - 1 else (coupes[k][0] + coupes[k][1]) // 2
            p, q = max(limite_g, p - int(AVANT * a.SR)), min(limite_d, q + int(APRES * a.SR))
            y, r = x[p:q].copy(), int(FONDU * a.SR)
            y[:r] *= np.linspace(0, 1, r, dtype=np.float32); y[-r:] *= np.linspace(1, 0, r, dtype=np.float32)
            os.makedirs(os.path.join(JEU, "originaux", d["langue"]), exist_ok=True)
            a.write(os.path.join(JEU, "originaux", d["langue"], i + ".wav"), y)
            fait[i] = {"groupe": g, "position": k + 1, "taille": n, "debut_s": round(p / a.SR, 3), "fin_s": round(q / a.SR, 3),
                       "plus_petite_coupe_s": longs[n - 2] if n > 1 else None, "plus_long_silence_garde_s": reste[0]}
        print("ok", g, n, "coupe la plus courte", longs[n - 2] if n > 1 else "-", "silence gardé le plus long", reste[0])
    json.dump(fait, open(sortie, "w"), ensure_ascii=False, indent=1)
