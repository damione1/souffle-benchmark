"""Calcul de l'étude 2 : taux, intervalles, tests et décision par langue. Suit PROTOCOLE.md, sections 6 à 8. Gelé avant toute mesure.

python3 -B calcul.py essai                                  données inventées, aucun fichier lu en dehors des phrases
python3 -B calcul.py PLAN.jsonl PROPRE.jsonl SORTIE.json [SIGNALES.json]    sons propres : résultat principal et décision
SIGNALES.json : identifiants des sons douteux. Le taux est aussi donné sans eux, la décision ne change pas.
Les résultats bruts : une ligne JSON par son et par modèle, avec id, modele, et texte ou erreur.
"""
import json, os, sys
import numpy as np
sys.dont_write_bytecode = True
BM = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BM, "petit-jeu"))
import regles as r

TIRAGES, GRAINE, MARGE, ECART_MIN = 10000, 20270115, 2.0, 1.0
DEPART = dict({l: "nano" for l in r.LANGUES}, ru="gigaam", uk="parakeet-ultra")
REPERES = ("whisper-turbo", "parakeet-ultra")
DELAI_MS = {"nano": 81, "parakeet-ultra": 85, "gigaam": 97, "parakeet-v3-nouveau": 99, "kyutai-1b": 436,
            "whisper-turbo": 1337, "whisper-q5": 1514}  # médianes de l'étude 1
CONNUS = {"nano": set(r.LANGUES) - {"ru", "uk"}, "gigaam": {"ru", "en"}, "kyutai-1b": {"fr", "en"}, "kyutai-2.6b-en": {"en"}}
MODELES = ["whisper-turbo", "whisper-q5", "parakeet-ultra", "parakeet-v3-nouveau", "nano", "gigaam", "kyutai-1b", "kyutai-2.6b-en"]


def holm(ps):
    """Valeurs p corrigées, dans l'ordre donné."""
    out, haut = {}, 0.0
    for i, (k, p) in enumerate(sorted(ps.items(), key=lambda x: x[1])):
        haut = max(haut, min(1.0, p * (len(ps) - i)))
        out[k] = haut
    return out


class Langue:
    """Notes d'une langue : e[modele] = erreurs par phrase, m = mots attendus par phrase."""

    def __init__(self, phrases, m, e):
        self.phrases, self.m, self.e = list(phrases), np.array(m, float), {k: np.array(v, float) for k, v in e.items()}
        self.voix = np.array([r.voix_de(p) for p in self.phrases])

    def sous(self, garde):
        return Langue([p for p, g in zip(self.phrases, garde) if g], self.m[garde], {k: v[garde] for k, v in self.e.items()})

    def tirages(self):
        """Phrases tirées avec remise à l'intérieur de chaque type. Même tirage pour tous les modèles."""
        rng, types = np.random.default_rng(GRAINE), np.array([p[0] for p in self.phrases])
        return np.concatenate([rng.choice(np.flatnonzero(types == t), (TIRAGES, (types == t).sum())) for t in sorted(set(types))], axis=1)

    def taux(self, a):
        i = self.tirages()
        t = 100 * self.e[a][i].sum(1) / self.m[i].sum(1)
        return {"taux": 100 * self.e[a].sum() / self.m.sum(), "bas": float(np.quantile(t, .025)), "haut": float(np.quantile(t, .975)),
                "erreurs": int(self.e[a].sum()), "mots": int(self.m.sum()), "phrases": len(self.m)}

    def ecart(self, a, b):
        """a moins b, en points. Négatif : a fait moins d'erreurs."""
        i, d = self.tirages(), self.e[a] - self.e[b]
        t = 100 * d[i].sum(1) / self.m[i].sum(1)
        cote = min((t <= 0).mean(), (t >= 0).mean())
        return {"ecart": 100 * d.sum() / self.m.sum(), "bas": float(np.quantile(t, .025)), "haut": float(np.quantile(t, .975)),
                "p_difference": float(max(min(1.0, 2 * cote), 1 / TIRAGES)), "p_non_inferiorite": float(max((t >= MARGE).mean(), 1 / TIRAGES))}

    def sans_chaque_voix(self, a, b):
        return {v: self.sous(self.voix != v).ecart(a, b) for v in r.VOIX}


def nets(L, depart, rivaux):
    """Rivaux nettement meilleurs que le modèle de départ."""
    e = {x: L.ecart(x, depart) for x in rivaux}
    p = holm({x: e[x]["p_difference"] for x in rivaux}) if rivaux else {}
    out = []
    for x in rivaux:
        e[x]["p_corrigee"] = p[x]
        if e[x]["ecart"] <= -ECART_MIN and p[x] < .05:
            e[x]["sans_chaque_voix"] = L.sans_chaque_voix(x, depart)
            e[x]["fragile"] = not all(z["haut"] < 0 and z["ecart"] <= -ECART_MIN for z in e[x]["sans_chaque_voix"].values())
            if not e[x]["fragile"]:
                out.append(x)
    return out, e


def meilleur(L, xs):
    """Le moins d'erreurs ; si les premiers sont à égalité, le plus court délai de l'étude 1."""
    xs = sorted(xs, key=lambda x: L.e[x].sum())
    egaux = [x for x in xs if x == xs[0] or L.ecart(xs[0], x)["haut"] >= 0]
    return min(egaux, key=lambda x: DELAI_MS.get(x, 1e9))


def decider(langue, L, vides):
    veto = [m for m in L.e if vides.get(m, 0) > 2.0]
    permis = [m for m in L.e if m not in veto]
    depart, etapes = DEPART[langue], []
    if depart in veto:
        etapes.append(f"veto sur {depart}")
        depart = "parakeet-ultra" if "parakeet-ultra" in permis else "whisper-turbo" if "whisper-turbo" in permis else meilleur(L, permis)
    gagnants, ecarts = nets(L, depart, [m for m in permis if m != depart])
    reperes = [x for x in REPERES if x != depart and x in permis]
    ni = {x: L.ecart(depart, x) for x in reperes}
    russe = langue == "ru" and depart == "gigaam" and "parakeet-ultra" in permis
    if russe:
        gagnants = [x for x in gagnants if x in REPERES]
    if not gagnants and all(z["haut"] < MARGE for z in ni.values()):
        choix, mot = depart, "à égalité"
    elif russe:
        # GigaAM est battu, ou n'a pas montré qu'il tient la marge : Ultra, ou Turbo s'il bat nettement Ultra.
        turbo = "whisper-turbo" in permis and "whisper-turbo" in nets(L, "parakeet-ultra", ["whisper-turbo"])[0]
        choix = "whisper-turbo" if turbo else "parakeet-ultra"
        mot = "écart net" if gagnants else "GigaAM non prouvé, repli"
    elif gagnants:
        choix, mot = meilleur(L, gagnants), "écart net"
    else:
        choix, mot = depart, "non prouvé"
    if mot in ("à égalité",):
        fragile = any(z["haut"] >= MARGE for x in reperes for z in L.sans_chaque_voix(depart, x).values())
    else:
        fragile = False
    return {"depart": DEPART[langue], "choix": choix, "conclusion": mot, "fragile": fragile, "veto": veto, "etapes": etapes,
            "ecarts_rivaux_moins_depart": ecarts, "ecarts_depart_moins_reperes": ni}


def hypotheses(langues):
    def ni(L, a, bs):
        return max(L.ecart(a, b)["p_non_inferiorite"] for b in bs)
    h1 = {l: ni(L, "nano", REPERES) for l, L in langues.items() if l not in ("ru", "uk")}
    h2 = {b: langues["ru"].ecart("gigaam", b)["p_non_inferiorite"] for b in REPERES} if "ru" in langues else {}
    h3 = {l: ni(langues[l], "parakeet-ultra", ["whisper-turbo"]) for l in ("ru", "uk") if l in langues}
    out = {}
    for nom, ps in (("H1", h1), ("H3", h3)):
        c = holm(ps)
        out[nom] = {k: {"p": ps[k], "p_corrigee": c[k], "passe": c[k] < .025} for k in ps}
    # H2 : les deux comparaisons doivent passer, donc la plus grande valeur p suffit.
    out["H2"] = {"p": h2, "p_max": max(h2.values()), "passe": max(h2.values()) < .025} if h2 else {}
    return out


def charger(plan, brut, signales=()):
    """langue -> règle -> Langue, plus le taux de textes vides et les textes longs."""
    P = {x["id"]: x for x in map(json.loads, open(plan, encoding="utf-8"))}
    R = {}
    for x in map(json.loads, open(brut, encoding="utf-8")):
        if x["id"] in P and x["modele"] in MODELES:
            assert (x["id"], x["modele"]) not in R, ("ligne en double", x["id"], x["modele"])
            R[x["id"], x["modele"]] = "" if x.get("erreur") else x.get("texte") or ""
    out, vides, longs, manque = {}, {}, {}, []
    for l in r.LANGUES:
        ids = [i for i, x in P.items() if x["langue"] == l]
        if not ids:
            continue
        T, mods = r.lire(l), [m for m in MODELES if l in CONNUS.get(m, r.LANGUES)]
        manque += [(i, m) for i in ids for m in mods if (i, m) not in R]
        if any((i, m) not in R for i in ids for m in mods):
            continue
        n = {m: {i: r.noter(T[P[i]["phrase"]], l, R[i, m]) for i in ids} for m in mods}
        vides[l] = {m: 100 * sum(not r.normaliser(R[i, m], l) for i in ids) / len(ids) for m in mods}
        court = [i for i in ids if P[i]["principal"]]
        sans_n = [i for i in court if P[i]["phrase"][0] != "N"]
        def faire(quels, col):
            return Langue([P[i]["phrase"] for i in quels], [n[mods[0]][i][2] for i in quels], {m: [n[m][i][col] for i in quels] for m in mods})
        out[l] = {"principale": faire(court, 0), "stricte": faire(court, 1), "sans nombres": faire(sans_n, 0),
                  "sans sons signalés": faire([i for i in court if i not in signales], 0)}
        longs[l] = {m: {P[i]["phrase"]: n[m][i][0::2] for i in ids if not P[i]["principal"]} for m in mods}
    return out, vides, longs, manque


def tout(plan, brut, signales=()):
    regles, vides, longs, manque = charger(plan, brut, signales)
    res = {"manque": manque, "langues": {}, "hypotheses": hypotheses({l: x["principale"] for l, x in regles.items()})}
    for l, x in regles.items():
        L = x["principale"]
        res["langues"][l] = {"taux": {nom: {m: Z.taux(m) for m in Z.e} for nom, Z in x.items()},
                             "par_type": {t: {m: L.sous(np.array([p[0] == t for p in L.phrases])).taux(m) for m in L.e} for t in "CLNPAV"},
                             "textes_vides_pct": vides[l], "textes_longs_erreurs_et_mots": longs[l], "decision": decider(l, L, vides[l])}
    return res


def essai():
    """Cas inventés. Aucun vrai résultat de modèle."""
    phrases = [p for p in r.lire("fr") if p[0] != "D"]
    m = np.full(160, 9)
    rng = np.random.default_rng(1)

    def bruit(taux):
        return rng.binomial(9, taux, 160)
    commun = bruit(.02)
    def monde(**k):
        return Langue(phrases, m, k)
    egal = monde(**{"nano": commun, "parakeet-ultra": commun, "whisper-turbo": commun})
    d = decider("fr", egal, {})
    assert (d["choix"], d["conclusion"]) == ("nano", "à égalité"), d
    net = monde(**{"nano": commun + bruit(.05), "parakeet-ultra": commun + bruit(.05), "whisper-turbo": commun})
    d = decider("fr", net, {})
    assert (d["choix"], d["conclusion"]) == ("whisper-turbo", "écart net"), d
    pire = commun.copy(); pire[:3] += 7
    flou = monde(**{"nano": pire, "parakeet-ultra": commun, "whisper-turbo": commun})
    d = decider("fr", flou, {})
    assert (d["choix"], d["conclusion"]) == ("nano", "non prouvé"), d
    d = decider("fr", egal, {"nano": 5.0})
    assert d["veto"] == ["nano"] and d["choix"] == "parakeet-ultra", d
    # Russe : tient la marge, ne la tient pas, Turbo bat nettement Ultra, GigaAM nettement battu.
    d = decider("ru", monde(**{"gigaam": commun, "parakeet-ultra": commun, "whisper-turbo": commun}), {})
    assert (d["choix"], d["conclusion"]) == ("gigaam", "à égalité"), d
    d = decider("ru", monde(**{"gigaam": pire, "parakeet-ultra": commun, "whisper-turbo": commun}), {})
    assert (d["choix"], d["conclusion"]) == ("parakeet-ultra", "GigaAM non prouvé, repli"), d
    lourd = commun + bruit(.06)
    d = decider("ru", monde(**{"gigaam": pire, "parakeet-ultra": lourd, "whisper-turbo": commun}), {})
    assert d["choix"] == "whisper-turbo", d
    d = decider("ru", monde(**{"gigaam": lourd, "parakeet-ultra": commun, "whisper-turbo": commun}), {})
    assert d["conclusion"] == "écart net" and d["choix"] == "parakeet-ultra", d
    d = decider("uk", monde(**{"parakeet-ultra": commun, "whisper-turbo": commun}), {})
    assert (d["choix"], d["conclusion"]) == ("parakeet-ultra", "à égalité"), d
    une_voix = commun.copy(); une_voix[[r.voix_de(p) == "F1" for p in phrases]] += 1
    assert not nets(monde(nano=une_voix, x=commun), "nano", ["x"])[0], "un écart porté par une seule voix ne doit pas compter"
    assert holm({"a": .01, "b": .04, "c": .03}) == {"a": .03, "c": .06, "b": .06}
    # Chaîne complète sur des textes inventés : phrases justes, un mot en trop, un texte vide.
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        plan, brut = os.path.join(t, "p"), os.path.join(t, "b")
        with open(plan, "w") as f, open(brut, "w") as g:
            for l in ("ru", "uk", "fr"):
                for x in r.sons(l):
                    f.write(json.dumps(dict(x, id=x["cle"])) + "\n")
                    for mod in MODELES:
                        if l in CONNUS.get(mod, r.LANGUES):
                            y = {"id": x["cle"], "modele": mod, "texte": x["texte"] + (" xx" if mod == "whisper-q5" else "")}
                            if mod == "parakeet-v3-nouveau" and x["phrase"] == "C01":
                                y = {"id": x["cle"], "modele": mod, "erreur": "inventée"}
                            g.write(json.dumps(y) + "\n")
        z = tout(plan, brut, {"fr_C01_F1"})
        assert z["langues"]["fr"]["taux"]["sans sons signalés"]["nano"]["phrases"] == 159
        assert not z["manque"] and z["langues"]["ru"]["decision"]["choix"] == "gigaam"
        assert z["langues"]["fr"]["taux"]["principale"]["whisper-q5"]["erreurs"] == 160
        assert z["langues"]["fr"]["taux"]["principale"]["parakeet-v3-nouveau"]["erreurs"] == 3
        assert z["hypotheses"]["H2"]["passe"] and z["hypotheses"]["H1"]["fr"]["passe"]
    print("OK : cas inventés justes")


if __name__ == "__main__":
    if sys.argv[1:] == ["essai"]:
        essai()
    else:
        z = tout(sys.argv[1], sys.argv[2], set(json.load(open(sys.argv[4]))) if len(sys.argv) > 4 else ())
        json.dump(z, open(sys.argv[3], "w"), ensure_ascii=False, indent=1)
        print("lignes manquantes :", len(z["manque"]))
        for l, x in z["langues"].items():
            d = x["decision"]
            print(l, d["choix"], "|", d["conclusion"], "| fragile" if d["fragile"] else "")
