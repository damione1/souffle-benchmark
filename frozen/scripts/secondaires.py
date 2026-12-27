"""Analyses SECONDAIRES de l'étude 2 (B1 à B8). Aucune ne change la décision principale, qui vient de calcul.py seul.

python3 -B secondaires.py essai                                       données inventées, réponses connues à la main
python3 -B secondaires.py PLAN.jsonl PROPRE.jsonl SIGNALES.json PRINCIPAL.json SORTIE.json
PRINCIPAL.json : sortie de calcul.py. Le calcul principal passe donc toujours avant. Le script refuse un jeu incomplet.

Sauf mention : règle principale, 160 phrases, modèle de départ prévu moins chaque repère, tirages de calcul.py.
"""
import collections, hashlib, json, math, os, sys
sys.dont_write_bytecode = True
import numpy as np
import calcul as k
import regles as r

NOTE = "Analyse secondaire. Sans effet sur la décision principale."
TITRES = {
    "B1": "Marge de 1 point : borne haute de l'intervalle à 95 % sous 1 pour tous les repères",
    "B2": "Rapport des erreurs : départ divisé par repère, intervalle à 95 % par les mêmes tirages",
    "B3": "Marge de 2 points après correction de Holm (H1, H2 et H3 de calcul.py)",
    "B4": "Tableau par voix, sans test",
    "B5": "Décision refaite sur les 96 phrases C, L et N, créées une par une",
    "B6": "Décision refaite sans les sons signalés",
    "B7": "Test des signes exact par phrase, à deux côtés, non corrigé",
    "B8": "Taux et écarts sans les 24 phrases P (noms propres)",
}
ATTENDU = 8692


def reperes(depart):
    return [x for x in k.REPERES if x != depart]


def types(L, garde):
    return L.sous(np.array([p[0] in garde for p in L.phrases]))


def b1(L, a):
    out = {}
    for b in reperes(a):
        i, d, z = L.tirages(), L.e[a] - L.e[b], L.ecart(a, b)
        t = 100 * d[i].sum(1) / L.m[i].sum(1)
        assert (float(np.quantile(t, .025)), float(np.quantile(t, .975))) == (z["bas"], z["haut"]), "tirages différents de calcul.py"
        out[b] = {"ecart": float(z["ecart"]), "bas": z["bas"], "haut": z["haut"], "part_1_point_ou_plus": float((t >= 1).mean())}
    return {"reperes": out, "tient_a_1_point": all(x["haut"] < 1 for x in out.values())}


def b2(L, a):
    """Repère à 0 faute dans un tirage : rapport infini. Les deux à 0 : rien à dire, compté des deux côtés, donc intervalle plus large.

    Pas de rapport ni d'intervalle si un des deux modèles a 0 faute en tout : seuls les comptes sont publiés. haut = None veut dire sans limite.
    """
    out = {}
    for b in reperes(a):
        x = {"fautes_depart": int(L.e[a].sum()), "fautes_repere": int(L.e[b].sum()), "phrases_fausses_depart": int((L.e[a] > 0).sum()),
             "phrases_fausses_repere": int((L.e[b] > 0).sum()), "rapport": None}
        if x["fautes_depart"] and x["fautes_repere"]:
            i = L.tirages()
            n, d = L.e[a][i].sum(1), L.e[b][i].sum(1)
            t = np.divide(n, d, out=np.full(len(n), np.inf), where=d > 0)
            rien = (n == 0) & (d == 0)
            haut = float(np.quantile(t, .975, method="higher"))
            x.update(rapport=x["fautes_depart"] / x["fautes_repere"], bas=float(np.quantile(np.where(rien, 0, t), .025, method="lower")),
                     haut=haut if math.isfinite(haut) else None, part_repere_a_zero=float((d == 0).mean()))
        out[b] = x
    return out


def b3(langue, h):
    out = {}
    if langue in h["H1"]:
        out["H1"] = dict(h["H1"][langue])
    if langue == "ru":
        out["H2"] = dict(h["H2"])
    if langue in h["H3"]:
        out["H3"] = dict(h["H3"][langue])
    mots = {"H2": ("pas pire de 2 points", "non prouvé")}  # une seule langue : pas de correction à faire
    return {n: dict(x, mot=mots.get(n, ("pas pire de 2 points, corrigé", "non prouvé après correction"))[not x["passe"]]) for n, x in out.items()}


def b4(L, a):
    out = {}
    for v in r.VOIX:
        Z = L.sous(L.voix == v)
        out[v] = {"phrases": len(Z.m), "mots": int(Z.m.sum()), "fautes": {m: int(Z.e[m].sum()) for m in Z.e},
                  "ecart_points": {b: float(100 * (Z.e[a] - Z.e[b]).sum() / Z.m.sum()) for b in reperes(a)}}
    return out


def redecider(langue, L, vides, principale):
    d = k.decider(langue, L, vides)
    return {"phrases": len(L.m), "choix": d["choix"], "conclusion": d["conclusion"], "fragile": bool(d["fragile"]),
            "pareil": (d["choix"], d["conclusion"]) == (principale["choix"], principale["conclusion"]),
            "ecarts_depart_moins_reperes": d["ecarts_depart_moins_reperes"]}


def signes(n1, n2):
    n = n1 + n2
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(n1, n2) + 1)) / 2 ** n)


def b7(L, a):
    out = {}
    for b in reperes(a):
        n1, n2 = int((L.e[a] > L.e[b]).sum()), int((L.e[a] < L.e[b]).sum())
        out[b] = {"n1_depart_plus_de_fautes": n1, "n2_repere_plus_de_fautes": n2, "p": signes(n1, n2)}
    return out


def b8(L, a):
    Z = types(L, "CLNAV")
    return {"phrases": len(Z.m), "taux": {m: Z.taux(m) for m in Z.e}, "ecarts": {b: Z.ecart(a, b) for b in reperes(a)}}


class Refus(Exception):
    pass


def verifier_plan(plan, brut, signales):
    P = [json.loads(l) for l in open(plan, encoding="utf-8")]
    ids = {x["id"] for x in P}
    veut = {x["cle"]: (x["langue"], x["phrase"], x["principal"]) for l in r.LANGUES for x in r.sons(l)}
    if len(P) != len(ids) or {x["id"]: (x["langue"], x["phrase"], x["principal"]) for x in P} != veut:
        raise Refus("plan incomplet ou différent des 10 langues x 164 sons")
    if not signales or not set(signales) <= ids:
        raise Refus("sons signalés absents ou inconnus")
    try:
        lignes = [json.loads(l) for l in open(brut, encoding="utf-8")]
    except json.JSONDecodeError as e:
        raise Refus(f"ligne illisible : {e}")
    n = collections.Counter((x["id"], x["modele"]) for x in lignes)
    att = {(i, m) for i in ids for m in k.MODELES if veut[i][0] in k.CONNUS.get(m, r.LANGUES)}
    assert len(att) == ATTENDU
    if set(n) != att or len(lignes) != ATTENDU:
        raise Refus(f"jeu incomplet : {len(att - set(n))} lignes manquantes, {len(set(n) - att)} en trop, {len(lignes) - len(n)} doubles")


def tout(plan, brut, signales, principal):
    verifier_plan(plan, brut, signales)
    regles, vides, _, manque = k.charger(plan, brut, signales)
    if manque or list(regles) != r.LANGUES:
        raise Refus("jeu incomplet pour calcul.py")
    h = k.hypotheses({l: x["principale"] for l, x in regles.items()})
    res = {"note": NOTE, "titres": TITRES, "langues": {}}
    for l, x in regles.items():
        L, a, d = x["principale"], k.DEPART[l], principal["langues"][l]["decision"]
        ici = k.decider(l, L, vides[l])
        if (ici["choix"], ici["conclusion"]) != (d["choix"], d["conclusion"]):
            raise Refus(f"{l} : PRINCIPAL.json ne vient pas de ces mesures")
        seules = types(L, "CLN")
        assert (len(L.m), len(seules.m)) == (160, 96)
        res["langues"][l] = {"depart": a, "decision_principale": {"choix": d["choix"], "conclusion": d["conclusion"]},
                             "B1": b1(L, a), "B2": b2(L, a), "B3": b3(l, h), "B4": b4(L, a), "B5": redecider(l, seules, vides[l], d),
                             "B6": redecider(l, x["sans sons signalés"], vides[l], d), "B7": b7(L, a), "B8": b8(L, a)}
    return res


def sha(f):
    return hashlib.sha256(open(f, "rb").read()).hexdigest()


def verifier_gel(plan, signales):
    lignes = [l.split("  ", 1) for l in open(os.path.join(k.BM, "GEL.txt"), encoding="utf-8").read().splitlines()]
    gel = {os.path.join(k.BM, x[1]): x[0] for x in lignes if len(x[0]) == 64}
    faux = [f for f, h in gel.items() if sha(f) != h]
    if not gel or faux or not {sha(plan), sha(signales)} <= set(gel.values()):
        raise Refus(f"gel non respecté : {faux or 'plan ou signalés différents'}")


def afficher(res):
    print(NOTE)
    for l, x in res["langues"].items():
        print(f"\n{l} : départ {x['depart']}, décision principale {x['decision_principale']['choix']} ({x['decision_principale']['conclusion']})")
        print("  B1 tient à 1 point :", "oui" if x["B1"]["tient_a_1_point"] else "non")
        for b, y in x["B2"].items():
            i = "" if y["rapport"] is None else f", rapport {y['rapport']:.2f} [{y['bas']:.2f} ; {'sans limite' if y['haut'] is None else format(y['haut'], '.2f')}]"
            print(f"  B2 contre {b} : {y['fautes_depart']} et {y['fautes_repere']} fautes{i}")
        print("  B3", {n: y["mot"] for n, y in x["B3"].items()})
        print("  B4", {v: y["ecart_points"] for v, y in x["B4"].items()})
        for n in ("B5", "B6"):
            print(f"  {n} {x[n]['choix']} ({x[n]['conclusion']}), {x[n]['phrases']} phrases, {'pareil' if x[n]['pareil'] else 'DIFFÉRENT'}")
        print("  B7", {b: (y["n1_depart_plus_de_fautes"], y["n2_repere_plus_de_fautes"], round(y["p"], 4)) for b, y in x["B7"].items()})
        print("  B8", {b: round(float(y["ecart"]), 2) for b, y in x["B8"]["ecarts"].items()})


def essai():
    """Cas inventés, réponses calculées à la main. Aucun vrai résultat."""
    import tempfile
    phrases = [p for p in r.lire("fr") if p[0] != "D"]
    zero = np.zeros(160)
    T, U = "whisper-turbo", "parakeet-ultra"

    def monde(m, nano, turbo=zero, ultra=zero):
        return k.Langue(phrases, np.full(160, m), {"nano": nano, T: turbo, U: ultra})

    def marque(f):
        return np.array([1.0 if f(p) else 0.0 for p in phrases])
    un = marque(lambda p: True)
    # B1 : la même faute partout donne le même écart à chaque tirage. 1 mot sur 200 = 0,5 point ; 3 sur 200 = 1,5 ; 1 sur 100 = 1 juste.
    for m, e, ecart, tient in ((200, un, .5, True), (200, 3 * un, 1.5, False), (100, un, 1.0, False)):
        z = b1(monde(m, e), "nano")
        assert z["tient_a_1_point"] == tient and all(y["ecart"] == y["bas"] == y["haut"] == ecart for y in z["reperes"].values()), z
        assert z["reperes"][T]["part_1_point_ou_plus"] == (ecart >= 1)
    assert monde(200, 3 * un).ecart("nano", T)["haut"] < k.MARGE  # 1,5 point : sous la marge de 2, pas sous celle de 1
    assert not b1(monde(200, 3 * un, 3 * un), "nano")["tient_a_1_point"]  # un seul repère ne suffit pas
    # B2 : 2 fautes contre 1 partout = 2 ; 0 faute = pas de rapport ; une seule phrase fausse = sans limite en haut ; même phrase = 0 à sans limite.
    seule = marque(lambda p: p == "C01")
    z = b2(monde(9, 2 * un, un), "nano")
    assert (z[T]["rapport"], z[T]["bas"], z[T]["haut"]) == (2, 2, 2) and z[U]["rapport"] is None and z[U]["fautes_depart"] == 320, z
    assert b2(monde(9, zero, un), "nano")[T]["rapport"] is None
    z = b2(monde(9, un, seule), "nano")[T]
    assert z["rapport"] == 160 and z["haut"] is None and .33 < z["part_repere_a_zero"] < .39, z  # (31/32)^32 = 0,362
    z = b2(monde(9, seule, seule), "nano")[T]
    assert (z["rapport"], z["bas"], z["haut"]) == (1, 0, None), z
    # B3 : 8 langues, p de 0,001 et 0,004 : corrigées 0,001 x 8 = 0,008 (passe) et 0,004 x 7 = 0,028 (ne passe pas, seuil 0,025).
    ps = dict.fromkeys([l for l in r.LANGUES if l not in ("ru", "uk")], .5)
    ps.update(fr=.001, en=.004)
    c = k.holm(ps)
    assert math.isclose(c["fr"], .008) and math.isclose(c["en"], .028)
    h = {"H1": {l: {"p": ps[l], "p_corrigee": c[l], "passe": c[l] < .025} for l in ps}, "H2": {"passe": True}, "H3": {l: {"passe": False} for l in ("ru", "uk")}}
    assert b3("fr", h)["H1"]["mot"].startswith("pas pire") and b3("en", h)["H1"]["mot"].startswith("non prouvé")
    assert b3("ru", h)["H2"]["mot"] == "pas pire de 2 points" and set(b3("ru", h)) == {"H2", "H3"} and set(b3("uk", h)) == {"H3"}
    # B4 : une faute par phrase de F1, 40 phrases de 10 mots : 10 points pour F1, 0 ailleurs.
    z = b4(monde(10, marque(lambda p: r.voix_de(p) == "F1")), "nano")
    assert z["F1"] == {"phrases": 40, "mots": 400, "fautes": {"nano": 40, T: 0, U: 0}, "ecart_points": {T: 10.0, U: 10.0}}, z["F1"]
    assert all(z[v]["ecart_points"][T] == 0 and z[v]["mots"] == 400 for v in ("H1", "F2", "H2"))
    # B5 : fautes seulement en P, A et V : nettement battu sur 160, à égalité sur 96.
    L = monde(9, marque(lambda p: p[0] in "PAV"))
    p = k.decider("fr", L, {})
    z = redecider("fr", types(L, "CLN"), {}, p)
    assert p["conclusion"] == "écart net" and (z["phrases"], z["choix"], z["conclusion"], z["pareil"]) == (96, "nano", "à égalité", False), (p, z)
    # B7 : 5 contre 0 = 2/32 ; 3 contre 1 = 10/16 ; rien = 1 ; 2 contre 2 borné à 1. Les phrases à égalité ne comptent pas.
    assert [signes(5, 0), signes(0, 5), signes(3, 1), signes(0, 0), signes(2, 2)] == [.0625, .0625, .625, 1, 1]
    z = b7(monde(9, un * 0 + marque(lambda p: p in phrases[:5]) * 3), "nano")[T]
    assert (z["n1_depart_plus_de_fautes"], z["n2_repere_plus_de_fautes"], z["p"]) == (5, 0, .0625), z
    # B8 : fautes seulement en P : 24 fautes sur 160 phrases, 0 sur les 136 autres.
    z = b8(monde(9, marque(lambda p: p[0] == "P")), "nano")
    assert (z["phrases"], z["taux"]["nano"]["erreurs"], z["taux"]["nano"]["mots"], z["ecarts"][T]["ecart"]) == (136, 0, 1224, 0), z

    # Chaîne entière sur 10 langues inventées. Tout est juste, sauf Nano en français : 4 mots en trop sur 20 sons « signalés ».
    with tempfile.TemporaryDirectory() as t:
        plan, brut = os.path.join(t, "plan"), os.path.join(t, "brut")
        sons = [x for l in r.LANGUES for x in r.sons(l)]
        signales = [x["cle"] for x in sons if x["langue"] == "fr" and x["phrase"] in [f"{c}{i:02}" for c in "CLNAV" for i in range(1, 5)]]
        assert len(signales) == 20
        lignes = [{"id": x["cle"], "modele": m, "texte": x["texte"] + (" xx" * 4 if m == "nano" and x["cle"] in signales else "")}
                  for x in sons for m in k.MODELES if x["langue"] in k.CONNUS.get(m, r.LANGUES)]

        def ecrire(f, xs):
            open(f, "w", encoding="utf-8").write("".join(json.dumps(x) + "\n" for x in xs))
        ecrire(plan, [dict(x, id=x["cle"]) for x in sons])
        ecrire(brut, lignes)
        principal = json.loads(json.dumps(k.tout(plan, brut, set(signales))))
        avant = json.dumps(principal, sort_keys=True)
        res = json.loads(json.dumps(tout(plan, brut, signales, principal)))
        afficher(res)
        assert json.dumps(principal, sort_keys=True) == avant and list(res["langues"]) == r.LANGUES
        f, e = res["langues"]["fr"], res["langues"]["en"]
        assert f["decision_principale"]["conclusion"] == "écart net", f["decision_principale"]
        assert (f["B6"]["phrases"], f["B6"]["choix"], f["B6"]["conclusion"], f["B6"]["pareil"]) == (140, "nano", "à égalité", False), f["B6"]
        assert f["B2"][T]["fautes_depart"] == 80 and f["B7"][T]["n1_depart_plus_de_fautes"] == 20 and not f["B1"]["tient_a_1_point"]
        assert e["B1"]["tient_a_1_point"] and e["B5"]["pareil"] and e["B6"]["pareil"] and e["B3"]["H1"]["passe"]
        assert list(res["langues"]["uk"]["B1"]["reperes"]) == [T] and list(res["langues"]["ru"]["B1"]["reperes"]) == [T, U]

        def refuse(p=None, b=None, s=signales, pr=principal):
            fp, fb = plan, brut
            if p is not None:
                fp = os.path.join(t, "plan2"); ecrire(fp, p)
            if b is not None:
                fb = os.path.join(t, "brut2"); ecrire(fb, b) if isinstance(b, list) else open(fb, "w").write(b)
            try:
                tout(fp, fb, s, pr)
            except Refus:
                return True
            return False
        P = [dict(x, id=x["cle"]) for x in sons]
        assert refuse(b=lignes[:-1]), "une ligne manque"
        assert refuse(b=lignes + lignes[:1]), "un double"
        assert refuse(b=[x for x in lignes if not x["id"].startswith("de_")]), "une langue manque"
        assert refuse(p=[x for x in P if x["langue"] in ("fr", "ru", "uk")], b=[x for x in lignes if x["id"][:2] in ("fr", "ru", "uk")]), "3 langues complètes ne suffisent pas"
        assert refuse(b=open(brut).read()[:-20]), "dernière ligne coupée"
        assert refuse(s=[]) and refuse(s=["inconnu"]), "signalés"
        autre = json.loads(avant); autre["langues"]["fr"]["decision"]["choix"] = "nano"
        assert refuse(pr=autre), "résultat principal d'un autre jeu"
    print("\nOK : cas inventés justes")


if __name__ == "__main__":
    if sys.argv[1:] == ["essai"]:
        essai()
    else:
        plan, brut, sig, principal, sortie = sys.argv[1:]
        if os.path.exists(sortie):
            sys.exit("REFUS : la sortie existe déjà")
        try:
            verifier_gel(plan, sig)
            res = tout(plan, brut, list(json.load(open(sig, encoding="utf-8"))), json.load(open(principal, encoding="utf-8")))
        except Refus as e:
            sys.exit(f"REFUS : {e}")
        res["empreintes"] = {"secondaires.py": sha(os.path.abspath(__file__)), "calcul.py": sha(k.__file__), "propre": sha(brut), "principal": sha(principal)}
        json.dump(res, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        afficher(res)
