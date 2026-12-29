"""Calcul du test sans découpage. Suit PROTOCOLE.md.

python3 -I -B calcul.py base               taux déjà connus, avec les deux règles : vérifie les règles importées
python3 -I -B calcul.py SORTIE.json        refuse de calculer s'il manque une mesure ou s'il y a un doublon
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import commun as c
import contextlib, io, itertools, json, runpy
import numpy as np
import calcul3 as k3
import fleurs as F
import regles3 as r

LONG_S, PETIT = 30.0, 1.0


def regle_courante():
    """verif_fr.py calcule dès qu'on le lit : on l'exécute tel quel, sans ses impressions, et on prend ses fonctions."""
    garde, sys.argv = sys.argv, ["verif_fr.py", c.E3]
    try:
        with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path(os.path.join(c.E3, "exploration/verif_fr.py"))
    finally: sys.argv = garde
    return g["basic"], g["lev"], g["NOR"]


def rep(w):
    """Suites répétées tout de suite : 3 mots ou plus deux fois, ou 1 ou 2 mots trois fois."""
    out = set()
    for n in range(1, len(w) // 2 + 1):
        fois = 3 if n < 3 else 2
        for i in range(len(w) - fois * n + 1):
            if all(w[i:i + n] == w[i + q * n:i + (q + 1) * n] for q in range(1, fois)): out.add(tuple(w[i:i + n]))
    return out


def bloc_oublie(ops, fin=False):
    """Plus longue suite de mots oubliés. fin=True : seulement celle qui termine la phrase."""
    if fin: return sum(1 for _ in itertools.takewhile(lambda o: o[0] == "o", reversed(ops)))
    return max((sum(1 for _ in g) for s, g in itertools.groupby(ops, key=lambda o: o[0]) if s == "o"), default=0)


def noter_tout(sons, textes, courante):
    """textes : (id, clé) -> texte. Rend les deux jeux de fautes et les effets de bord par clé."""
    basic, lev, NOR = courante
    cles = sorted({k for _, k in textes})
    ref, ref2 = [r.mots(s["brut"], "fr") for s in sons], [basic(NOR[s["id"]]) for s in sons]
    P, C, B = {}, {}, {}
    for k in cles:
        P[k], C[k], B[k] = [], [], {n: [] for n in ("vide", "tronque", "bloc_oublie", "repetition", "ajout_fin")}
        for s, a, a2 in zip(sons, ref, ref2):
            t = r.mots(textes[s["id"], k], "fr")
            n, ops = r.aligner(a, t, "fr")
            P[k].append(n); C[k].append(lev(a2, basic(textes[s["id"], k])))
            vide = not t
            marque = {"vide": vide, "tronque": not vide and (bloc_oublie(ops, True) >= 3 or len(t) < .7 * len(a)), "bloc_oublie": not vide and bloc_oublie(ops) >= 3,
                      "repetition": bool(rep(t) - rep(a)), "ajout_fin": k3.mots_en_trop_a_la_fin(ops) > 0}
            for nom, v in marque.items(): B[k][nom].append(bool(v))
    ph, ge = [s["phrase"] for s in sons], [s["genre"] for s in sons]
    return {"fleurs": k3.Langue(ph, ge, [len(a) for a in ref], P), "courante": k3.Langue(ph, ge, [len(a) for a in ref2], C)}, {k: {n: np.array(v) for n, v in b.items()} for k, b in B.items()}


def double_ecart(L, a, b):
    """(a sans - b sans) - (a avec - b avec)."""
    d = L.e[f"{a}|sans"] - L.e[f"{b}|sans"] - L.e[f"{a}|avec"] + L.e[f"{b}|avec"]
    t = 100 * L.somme(d) / L.somme(L.m)
    return {"ecart": 100 * d.sum() / L.m.sum(), "bas": float(np.quantile(t, .025)), "haut": float(np.quantile(t, .975))}


def lecture(e):
    """Règle de lecture du protocole. e : sans moins avec."""
    if e["haut"] < 0 and e["p_corrigee"] < .05: return "le découpage ajoute des fautes" + (", au moins 1 point" if e["ecart"] <= -PETIT else ", moins de 1 point")
    if e["bas"] > 0 and e["p_corrigee"] < .05: return "le découpage évite des fautes" + (", au moins 1 point" if e["ecart"] >= PETIT else ", moins de 1 point")
    return "pas d'effet montré" + (", et un effet de 1 point ou plus est peu probable" if -PETIT < e["bas"] and e["haut"] < PETIT else "")


def temps(xs): return {"n": len(xs), "mediane": float(np.median(xs)), "c95": float(np.percentile(xs, 95))} if len(xs) else None


def avant():
    return {(x["id"], x["modele"]): x for x in c.lire(os.path.join(c.E3, "brut/principal.jsonl")) if x["langue"] == "fr" and x["modele"] in c.MODELES}


def main():
    sons, A, courante = list(F.lignes("fr")), avant(), regle_courante()
    assert len(sons) == 676 and len(A) == 2028
    texte = lambda x: "" if x.get("erreur") else x.get("texte") or ""
    if sys.argv[1] == "base":
        J, _ = noter_tout(sons, {(i, m): texte(x) for (i, m), x in A.items()}, courante)
        for n, L in J.items(): print(n, {m: round(L.taux(m)["taux"], 2) for m in c.MODELES})
        return
    S, T = {}, {}
    for x in c.lire(os.path.join(c.D, "brut/principal.jsonl")):
        d = S if x["condition"] == "sans" else T
        assert (x["id"], x["modele"]) not in d, "doublon"
        d[x["id"], x["modele"]] = x
    assert set(S) == set(A) and len(T) == 300, ("mesures manquantes", len(S), len(T))
    textes = {(i, m + "|avec"): texte(x) for (i, m), x in A.items()} | {(i, m + "|sans"): texte(x) for (i, m), x in S.items()}
    J, B = noter_tout(sons, textes, courante)

    def finales(x):  # chaque ligne « audio » décrit le décodage qui se termine à la ligne suivante, « final » ou « apercu »
        out, audio = [], None
        for l in x.get("journal", []):
            if l["sorte"] == "audio": audio = l
            elif l["sorte"] in ("final", "apercu"):
                if l["sorte"] == "final": out.append(dict(l, audio=audio))
                audio = None
        return out
    donne = {k: max((z["audio"]["donne"] / 16000 for z in finales(x) if z["audio"]), default=0) for k, x in S.items()}
    longs = {i for (i, _), d in donne.items() if d > LONG_S}
    court = np.array([s["id"] not in longs for s in sons])
    duree = np.array([s["echantillons"] / 16000 for s in sons])
    groupes = {"principal": court, "tous les sons": court | True}
    q1, q2 = np.quantile(duree, [1 / 3, 2 / 3])
    groupes |= {f"moins de {q1:.1f} s": court & (duree < q1), f"{q1:.1f} à {q2:.1f} s": court & (duree >= q1) & (duree < q2), f"{q2:.1f} s et plus": court & (duree >= q2)}
    res = {"sons_trop_longs": [{"id": s["id"], "duree_s": s["echantillons"] / 16000, "donne_s": {m: donne[s["id"], m] for m in c.MODELES},
                                "fautes": {k: int(J["fleurs"].e[k][i]) for k in J["fleurs"].e}, "mots": int(J["fleurs"].m[i])} for i, s in enumerate(sons) if s["id"] in longs], "regles": {}}
    for regle, L in J.items():
        res["regles"][regle] = {}
        for g, garde in groupes.items():
            Z, o = L.sous(garde), {}
            for m in c.MODELES:
                e = Z.ecart(m + "|sans", m + "|avec"); d = Z.e[m + "|sans"] - Z.e[m + "|avec"]
                e.pop("p_non_inferiorite")
                o[m] = {"avec": Z.taux(m + "|avec"), "sans": Z.taux(m + "|sans"), "sans_moins_avec": e, "ameliores": int((d < 0).sum()), "degrades": int((d > 0).sum()), "egaux": int((d == 0).sum())}
            for m, p in k3.holm({m: o[m]["sans_moins_avec"]["p_difference"] for m in c.MODELES}).items(): o[m]["sans_moins_avec"]["p_corrigee"] = p; o[m]["lecture"] = lecture(o[m]["sans_moins_avec"])
            o["entre_modeles"] = {f"{a} moins {b}": {"avec": Z.ecart(a + "|avec", b + "|avec"), "sans": Z.ecart(a + "|sans", b + "|sans"), "changement": double_ecart(Z, a, b)} for a, b in itertools.combinations(c.MODELES, 2)}
            res["regles"][regle][g] = o
    ids = [s["id"] for s in sons]
    res["effets_de_bord"] = {k: {n: {"nombre": int(v.sum()), "ids": [i for i, z in zip(ids, v) if z]} for n, v in b.items()} for k, b in B.items()}
    res["temps_ms"], res["controle_technique"] = {}, {}
    for m in c.MODELES:
        w = [i for i in ids if (i, m) in T]
        fin = lambda d, L: [sum(z["ms"] for z in finales(d[i, m])) for i in L if "erreur" not in d[i, m]]
        tot = lambda d, L: [d[i, m]["ms_total"] for i in L if "erreur" not in d[i, m]]
        res["temps_ms"][m] = {"decodages finaux, temoins avec": temps(fin(T, w)), "decodages finaux, memes sons sans": temps(fin(S, w)), "decodages finaux, tous sans": temps(fin(S, ids)),
                              "total avec apercus, temoins avec": temps(tot(T, w)), "total, memes sons sans": temps(tot(S, w)), "total, tous sans": temps(tot(S, ids))}
        fs = [finales(S[i, m]) for i in ids]; ft = [finales(T[i, m]) for i in w]
        res["controle_technique"][m] = {"erreurs_sans": sum("erreur" in S[i, m] for i in ids), "alertes_sans": sum("alertes" in S[i, m] for i in ids),
            "sons_avec_un_seul_decodage_sans": sum(len(f) == 1 for f in fs), "apercus_sans": sum(l["sorte"] == "apercu" for i in ids for l in S[i, m].get("journal", [])),
            "fenetres_par_son_temoins_avec": float(np.mean([len(f) for f in ft])), "temoins_decodes_en_une_seule_fenetre": sum(sum(z["audio"] is not None for z in f) == 1 for f in ft),
            "sons_avec_pause_ajoutee_sans": sum(any(z["audio"] and z["audio"]["pause"] > 0 for z in f) for f in fs), "temoins_avec_pause_ajoutee_avec": sum(any(z["audio"] and z["audio"]["pause"] > 0 for z in f) for f in ft),
            "memes_temoins_avec_pause_ajoutee_sans": sum(any(z["audio"] and z["audio"]["pause"] > 0 for z in finales(S[i, m])) for i in w),
            "rejets_pas_de_parole_sans": sum(l["sorte"] == "rejet" for i in ids for l in S[i, m].get("journal", [])),
            "temoins_identiques_a_fleurs": sum(texte(T[i, m]) == texte(A[i, m]) for i in w), "langues_whisper_sans": {k: sum(l.get("langue") == k for i in ids for l in S[i, m].get("journal", []) if l["sorte"] == "langue") for k in {l["langue"] for i in ids for l in S[i, m].get("journal", []) if l["sorte"] == "langue"}}}
    with open(sys.argv[1], "x", encoding="utf-8") as f: json.dump(res, f, ensure_ascii=False, indent=1)
    print("écrit :", sys.argv[1])


if __name__ == "__main__":
    main()
