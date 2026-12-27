"""Étude 2 : descriptions prévues au protocole mais absentes de calcul.py. Aucune ne change une décision.

python3 -B precision_descriptions.py        écrit ../resultats-precision-descriptions.json et ../journal/erreurs-sans-modele.tsv

Règles, tirages et graine : ceux de regles.py et calcul.py gelés, importés sans changement. Script écrit après l'ouverture.
Prévu (PROTOCOLE.md, MESURES.md M2 et M5, ECARTS.md) : variantes, langue automatique contre imposée, textes vides, anglais sans P15 et P19.
Exploratoire : décision refaite sur les variantes, écart selon la durée du son, temps de calcul, nombre d'erreurs identiques entre modèles.
"""
import collections, json, os, statistics, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
E2 = os.path.dirname(ICI)
sys.path.insert(0, os.environ["SOUFFLE_BENCHMARK"] + "/scripts")
import numpy as np
import calcul as k
import regles as r

JEU = os.environ["SOUFFLE_QA_AUDIO"] + "/petit-jeu/"
P = {x["id"]: x for x in map(json.loads, open(JEU + "plan-propre.jsonl", encoding="utf-8"))}
T = {l: r.lire(l) for l in r.LANGUES}
IDS = {l: [i for i, x in P.items() if x["langue"] == l and x["principal"]] for l in r.LANGUES}


def lire(nom):
    R = {}
    for x in map(json.loads, open(f"{E2}/phase-b/brut/{nom}.jsonl", encoding="utf-8")):
        assert (x["id"], x["modele"]) not in R
        R[x["id"], x["modele"]] = x
    return R


def texte(x):
    return "" if x.get("erreur") else x.get("texte") or ""


def langue(R, l, mods, suffixe="", ids=None, col=0):
    """Un objet Langue de calcul.py : mêmes erreurs, mêmes mots, mêmes tirages."""
    ids = ids or IDS[l]
    n = {m: [r.noter(T[l][P[i]["phrase"]], l, texte(R[i + suffixe, m])) for i in ids] for m in mods}
    return k.Langue([P[i]["phrase"] for i in ids], [x[2] for x in n[mods[0]]], {m: [x[col] for x in n[m]] for m in mods})


def modeles(l):
    return [m for m in k.MODELES if l in k.CONNUS.get(m, r.LANGUES)]


def coller(**ls):
    """Plusieurs conditions sur les mêmes phrases : un nom par condition, pour un écart par paires."""
    a = next(iter(ls.values()))
    assert all(x.phrases == a.phrases and (x.m == a.m).all() for x in ls.values())
    return k.Langue(a.phrases, a.m, {f"{c}|{m}": v for c, x in ls.items() for m, v in x.e.items()})


def ecart(L, a, b):
    z = L.ecart(a, b)
    return {"ecart": float(z["ecart"]), "bas": z["bas"], "haut": z["haut"]}


def vides(R, l, mods, suffixe, ids):
    return {m: sum(not r.normaliser(texte(R[i + suffixe, m]), l) for i in ids) for m in mods}


def main():
    propre, var = lire("propre"), lire("variantes")
    res = {"note": "Descriptions. Aucun effet sur la décision.", "variantes": {}, "langue": {}, "vides": {}, "anglais_sans_P15_P19": {}, "exploratoire": {}}

    # Contrôle : les taux refaits ici doivent être ceux de calcul.py.
    principal = json.load(open(f"{E2}/resultats-precision.json", encoding="utf-8"))
    for l in r.LANGUES:
        L = langue(propre, l, modeles(l))
        for m in modeles(l):
            assert int(L.e[m].sum()) == principal["langues"][l]["taux"]["principale"][m]["erreurs"], (l, m)

    decision_var = {}
    for l in r.LANGUES:
        mods = modeles(l)
        X = coller(propre=langue(propre, l, mods), bas=langue(var, l, mods, "__bas"), bruit=langue(var, l, mods, "__bruit"))
        S = {c: langue(var, l, mods, "__" + c, col=1) for c in ("bas", "bruit")}
        res["variantes"][l] = {m: {"propre": X.taux("propre|" + m), **{c: dict(X.taux(f"{c}|{m}"), stricte=S[c].taux(m)["taux"], moins_propre=ecart(X, f"{c}|{m}", "propre|" + m))
                                                                      for c in ("bas", "bruit")}} for m in mods}
        res["vides"][l] = {"propre_164": vides(propre, l, mods, "", [i for i, x in P.items() if x["langue"] == l]),
                           "bas_160": vides(var, l, mods, "__bas", IDS[l]), "bruit_160": vides(var, l, mods, "__bruit", IDS[l])}
        a = k.DEPART[l]
        decision_var[l] = {}
        for c in ("bas", "bruit"):
            L = langue(var, l, mods, "__" + c)
            d = k.decider(l, L, {})
            decision_var[l][c] = {"choix": d["choix"], "conclusion": d["conclusion"], "fragile": bool(d["fragile"]),
                                  "depart_moins_reperes": {b: ecart(L, a, b) for b in k.REPERES if b != a}}
    res["exploratoire"]["decision_sur_variantes"] = decision_var

    # Langue automatique contre imposée. Même programme, mêmes sons.
    for m in ("nano", "whisper-turbo", "whisper-q5"):
        A, I = lire("langue-auto-" + m), lire("langue-imposee-" + m)
        res["langue"][m] = {}
        for l in r.LANGUES:
            if m not in modeles(l):
                continue
            def paire(ids):
                X = coller(auto=langue(A, l, [m], ids=ids), imposee=langue(I, l, [m], ids=ids))
                return {"phrases": len(ids), "auto": X.taux("auto|" + m), "imposee": X.taux("imposee|" + m), "auto_moins_imposee": ecart(X, "auto|" + m, "imposee|" + m)}
            court = [i for i in IDS[l] if A[i, m]["audio_s"] < 3]
            res["langue"][m][l] = {"toutes": paire(IDS[l]), "phrases_courtes_C": paire([i for i in IDS[l] if P[i]["phrase"][0] == "C"]),
                                   "sons_de_moins_de_3_s": paire(court), "vides_auto": vides(A, l, [m], "", IDS[l])[m], "vides_imposee": vides(I, l, [m], "", IDS[l])[m],
                                   "textes_differents_entre_app_et_outil": sum(texte(A[i, m]) != texte(propre[i, m]) for i in IDS[l])}

    # Anglais sans les deux sons où une personne a entendu un bruit au début.
    ids = [i for i in IDS["en"] if P[i]["phrase"] not in ("P15", "P19")]
    L = langue(propre, "en", modeles("en"), ids=ids)
    d = k.decider("en", L, {})
    res["anglais_sans_P15_P19"] = {"phrases": len(ids), "taux": {m: L.taux(m) for m in L.e}, "choix": d["choix"], "conclusion": d["conclusion"],
                                   "nano_moins_reperes": {b: ecart(L, "nano", b) for b in k.REPERES}}

    # Temps d'un son, chargement du modèle non compris (cli.rs, wall_ms), son envoyé d'un coup. Ce n'est pas le délai du protocole.
    t = collections.defaultdict(list)
    for (i, m), x in propre.items():
        t[m].append(x.get("ms_total"))
    res["exploratoire"]["ms_total_sons_propres"] = {m: {"sons": len(v), "mediane": statistics.median(v), "p95": float(np.quantile(v, .95))} for m, v in t.items() if None not in v}

    json.dump(res, open(f"{E2}/resultats-precision-descriptions.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # Erreurs sans nom de modèle, pour chercher les écritures justes oubliées sans savoir à qui elles profitent.
    with open(f"{E2}/journal/erreurs-sans-modele.tsv", "w", encoding="utf-8") as f:
        f.write("langue\tphrase\tligne de référence\ttexte entendu (forme normalisée)\terreurs\n")
        for l in r.LANGUES:
            vus = set()
            for i in IDS[l]:
                for m in modeles(l):
                    h = texte(propre[i, m])
                    e = r.noter(T[l][P[i]["phrase"]], l, h)[0]
                    if e:
                        vus.add((P[i]["phrase"], " ".join(r.normaliser(h, l)), e))
            for p, h, e in sorted(vus):
                f.write(f"{l}\t{p}\t{T[l][p]}\t{h}\t{e}\n")


main()
