"""Précision attendue par langue. Vraie structure de FLEURS (phrases, lectures, mots) et fautes inventées ; aucun texte de modèle.

Taux de départ : résultats FLEURS publiés pour Parakeet Ultra (fiche moondream/parakeet-ultra). Les fautes d'un son dépendent de la phrase,
de la lecture, et d'une part propre à chaque modèle. « prudent » : effets très inégaux ; « favorable » : effets moins inégaux.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import calcul3 as c
import fleurs as F
import regles3 as r

PUBLIE = {"fr": 4.32, "en": 3.55, "de": 3.61, "es": 2.72, "it": 2.00, "nl": 5.46, "pl": 5.54, "pt-BR": 3.96, "ru": 5.21, "uk": 4.75}
MONDES = 300


def monde(rng, k, m, taux, ecart, forme):
    n = k.max() + 1
    g = lambda t: rng.gamma(forme, 1 / forme, t)
    commun = g(n)[k] * g(len(k))
    return [np.minimum(rng.poisson(m * p / 100 * commun * g(n)[k] * g(len(k))), m) for p in (taux + ecart, taux)]


if __name__ == "__main__":
    c.TIRAGES = 1000
    print("langue cas | demi-largeur de l'intervalle | marge prouvée si vrai écart 0 / 0,5 / 1 point | écart net vu si vrai écart 1,5 / 2 / 3 points (%)")
    for l in F.LANGUES:
        S = list(F.lignes(l)); m = np.array([len(r.mots(s["brut"], l)) for s in S])
        _, k = np.unique([s["phrase"] for s in S], return_inverse=True)
        for nom, forme in (("prudent", 1.0), ("favorable", 3.0)):
            rng, ligne, larg = np.random.default_rng(7), [], []
            for e in (0, .5, 1, 1.5, 2, 3):
                ok = 0
                for _ in range(MONDES):
                    a, b = monde(rng, k, m, PUBLIE[l], e, forme)
                    z = c.Langue(k, k, m, {"a": a, "b": b}).ecart("a", "b")
                    if e == 0: larg.append((z["haut"] - z["bas"]) / 2)
                    ok += z["haut"] < c.MARGE if e <= 1 else z["ecart"] >= c.ECART_MIN and z["bas"] > 0
                ligne.append(round(100 * ok / MONDES))
            print(f"{l:6}{nom:10} | {np.median(larg):.2f} | {ligne[0]:3} {ligne[1]:3} {ligne[2]:3} | {ligne[3]:3} {ligne[4]:3} {ligne[5]:3}", flush=True)
