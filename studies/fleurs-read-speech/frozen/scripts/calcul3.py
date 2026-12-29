"""Calcul de l'étude 3 (FLEURS). Suit PROTOCOLE.md. À geler avant toute mesure.

python3 -I -B calcul3.py essai                 données inventées seulement
python3 -I -B calcul3.py BRUT.jsonl SORTIE.json   refuse de calculer s'il manque une mesure ou s'il y a un doublon
python3 -I -B calcul3.py niveau-brut BRUT.jsonl BRUT-NIVEAU.jsonl SORTIE.json   secondaire : même son, au niveau d'origine et remonté
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import itertools, json, sys
import numpy as np
import fleurs as F
import regles3 as r
import regles_etude2 as e2

TIRAGES, GRAINE, MARGE, ECART_MIN, VETO, MIN_GENRE = 10000, 20270115, 2.0, 1.0, 2.0, 100
LANGUES = list(F.LANGUES)
CONSEIL = dict({l: "nano" for l in LANGUES}, ru="gigaam", uk="parakeet-ultra")  # modèle conseillé après l'étude 2
REPERES = ("whisper-turbo", "parakeet-ultra")
CONNUS = {"nano": set(LANGUES) - {"ru", "uk"}, "gigaam": {"ru", "en"}, "kyutai-1b": {"fr", "en"}, "kyutai-2.6b-en": {"en"}}
MODELES = ["whisper-turbo", "whisper-q5", "parakeet-ultra", "parakeet-v3-nouveau", "nano", "gigaam", "kyutai-1b", "kyutai-2.6b-en"]


def modeles(langue):
    return [m for m in MODELES if langue in CONNUS.get(m, LANGUES)]


def temoins(langue):
    """Modèles qui servent à signaler une référence douteuse."""
    return list(dict.fromkeys([*REPERES, CONSEIL[langue]]))


def lire_brut(chemin):
    """(id, modèle) -> texte. Un échec compte comme un texte vide. Une ligne coupée par une panne est ignorée : la mesure a été refaite."""
    R = {}
    for l in open(chemin, encoding="utf-8"):
        try: x = json.loads(l)
        except json.JSONDecodeError: continue
        k = x["id"], x["modele"]
        assert k not in R, ("ligne en double", k)
        R[k] = "" if x.get("erreur") else x.get("texte") or ""
    return R


def holm(ps):
    out, haut = {}, 0.0
    for i, (k, p) in enumerate(sorted(ps.items(), key=lambda x: x[1])):
        haut = max(haut, min(1.0, p * (len(ps) - i)))
        out[k] = haut
    return out


class Langue:
    """Un son par ligne : phrase, genre, mots attendus m, fautes e[modele]. Le tirage se fait par phrase, avec toutes ses lectures."""

    def __init__(self, phrases, genres, m, e):
        self.phrases, self.genres = np.array(phrases), np.array(genres)
        self.m, self.e = np.array(m, float), {k: np.array(v, float) for k, v in e.items()}
        u, k = np.unique(self.phrases, return_inverse=True)
        self.k, self.n, self._w = k, len(u), None

    def sous(self, garde):
        garde = np.asarray(garde, bool)
        return Langue(self.phrases[garde], self.genres[garde], self.m[garde], {k: v[garde] for k, v in self.e.items()})

    def somme(self, v):
        """Totaux de v dans chaque tirage. Même tirage pour tous les modèles."""
        if self._w is None:
            self._w = np.random.default_rng(GRAINE).multinomial(self.n, np.full(self.n, 1 / self.n), TIRAGES).astype(float)
        return self._w @ np.bincount(self.k, v, self.n)

    def taux(self, a):
        t = 100 * self.somme(self.e[a]) / self.somme(self.m)
        return {"taux": 100 * self.e[a].sum() / self.m.sum(), "bas": float(np.quantile(t, .025)), "haut": float(np.quantile(t, .975)),
                "erreurs": int(self.e[a].sum()), "mots": int(self.m.sum()), "sons": len(self.m), "phrases": self.n}

    def ecart(self, a, b):
        """a moins b, en points. Négatif : a fait moins d'erreurs."""
        d = self.e[a] - self.e[b]
        t = 100 * self.somme(d) / self.somme(self.m)
        cote = min((t <= 0).mean(), (t >= 0).mean())
        return {"ecart": 100 * d.sum() / self.m.sum(), "bas": float(np.quantile(t, .025)), "haut": float(np.quantile(t, .975)),
                "p_difference": float(max(min(1.0, 2 * cote), 1 / TIRAGES)), "p_non_inferiorite": float(max((t >= MARGE).mean(), 1 / TIRAGES))}


def nets(L, sans_nombres, base, rivaux):
    """Rivaux nettement meilleurs que base : 1 point ou plus, Holm, et l'écart tient sans les phrases à nombres et pour chaque genre."""
    e = {x: L.ecart(x, base) for x in rivaux}
    p, out = holm({x: e[x]["p_difference"] for x in rivaux}), []
    for x in rivaux:
        e[x]["p_corrigee"] = p[x]
        if e[x]["ecart"] <= -ECART_MIN and p[x] < .05:
            s = sans_nombres.ecart(x, base)
            g = {k: L.sous(L.genres == k).ecart(x, base) for k in ("MALE", "FEMALE") if min((L.genres == q).sum() for q in ("MALE", "FEMALE")) >= MIN_GENRE}
            e[x].update(sans_nombres=s, par_genre=g, solide=s["haut"] < 0 and s["ecart"] <= -ECART_MIN and all(z["ecart"] < 0 for z in g.values()))
            if e[x]["solide"]: out.append(x)
    return out, e


def lire_cas(langue, x, vides):
    """Accord, désaccord ou écart non départagé avec le conseil de l'étude 2. Ne choisit jamais un nouveau modèle."""
    L, sans_n = x["principale"], x["sans nombres"]
    c = CONSEIL[langue]
    reperes = [z for z in REPERES if z != c]
    gagnants, e = nets(L, sans_n, c, [m for m in L.e if m != c])
    ni = {z: L.ecart(c, z) for z in reperes}
    fragiles = [m for m, z in e.items() if z.get("solide") is False]  # 1 point ou plus et significatif, mais la condition 3 manque
    trop_vide, pire = vides.get(c, 0) > VETO, any(z["bas"] >= MARGE for z in ni.values())
    if trop_vide: cas = "désaccord : textes vides ou échecs"
    elif gagnants: cas = "désaccord : un autre modèle est nettement meilleur"
    elif pire: cas = "désaccord : le modèle conseillé est pire de 2 points ou plus"
    elif fragiles: cas = "non départagé : écart fragile"
    elif all(z["haut"] < MARGE for z in ni.values()): cas = "accord"
    else: cas = "non départagé"
    # Le signal « référence douteuse » efface les fautes communes des témoins, donc l'avantage d'un rival qui n'en est pas un : pas exigé pour lui.
    exige = {g: ["stricte"] + (["sans références douteuses"] if g in temoins(langue) else []) for g in gagnants}
    revoir = trop_vide or pire or any(all(x[n].ecart(g, c)["haut"] < 0 for n in exige[g]) for g in gagnants)
    info = {g: {n: x[n].ecart(g, c) for n in ("stricte", "sans références douteuses")} for g in gagnants}
    return {"modele_conseille": c, "cas": cas, "ouvre_une_revision": bool(revoir), "nettement_meilleurs": gagnants, "regles_exigees": exige, "controle_des_gagnants": info, "fragiles": fragiles, "rivaux_moins_conseille": e, "conseille_moins_reperes": ni}


def hypotheses(langues):
    def ni(L, a, bs): return max(L.ecart(a, b)["p_non_inferiorite"] for b in bs)
    h1 = {l: ni(L, "nano", REPERES) for l, L in langues.items() if l not in ("ru", "uk")}
    h2 = {b: langues["ru"].ecart("gigaam", b)["p_non_inferiorite"] for b in REPERES} if "ru" in langues else {}
    h3 = {l: ni(langues[l], "parakeet-ultra", ["whisper-turbo"]) for l in ("ru", "uk") if l in langues}
    out = {}
    for nom, ps in (("H1", h1), ("H3", h3)):
        c = holm(ps)
        out[nom] = {k: {"p": ps[k], "p_corrigee": c[k], "passe": c[k] < .025} for k in ps}
    out["H2"] = {"p": h2, "p_max": max(h2.values()), "passe": max(h2.values()) < .025} if h2 else {}
    return out


def fautes(ops, texte):
    """Fautes localisées : (début, fin dans la référence, mots écrits à la place)."""
    return {(a, b, " ".join(texte[c:d])) for s, a, b, c, d in ops if s != "="}


def mots_en_trop_a_la_fin(ops):
    n = 0
    for o in reversed(ops):
        if o[0] != "a": break
        n += 1
    return n


def charger(brut, sons=None):
    sons = sons or {l: list(F.lignes(l)) for l in LANGUES}
    connus = {s["id"]: l for l in sons for s in sons[l]}
    R = lire_brut(brut)
    for i, m in R: assert i in connus and m in modeles(connus[i]), ("ligne imprévue", i, m)
    manque = [(s["id"], m) for l in sons for s in sons[l] for m in modeles(l) if (s["id"], m) not in R]
    assert not manque, (len(manque), "mesures manquantes, par exemple", manque[:3])
    out, extra = {}, {}
    for l in sons:
        S, mods = sons[l], modeles(l)
        ref, strict = [r.mots(s["brut"], l) for s in S], [e2.normaliser(s["brut"], l) for s in S]
        P, X, fin, F_ = {}, {}, {}, {}
        for m in mods:
            P[m], X[m], fin[m], F_[m] = [], [], 0, []
            for s, a, b in zip(S, ref, strict):
                t = r.mots(R[s["id"], m], l)
                n, ops = r.aligner(a, t, l)
                P[m].append(n); X[m].append(e2.distance(b, e2.normaliser(R[s["id"], m], l))); F_[m].append(fautes(ops, t))
                fin[m] += mots_en_trop_a_la_fin(ops) > 0
        doute = np.array([bool(set.intersection(*(F_[m][i] for m in temoins(l)))) for i in range(len(S))])
        nombre = np.array([r.a_nombre(s["brut"], l) for s in S])
        base = Langue([s["phrase"] for s in S], [s["genre"] for s in S], [len(a) for a in ref], P)
        out[l] = {"principale": base, "stricte": Langue(base.phrases, base.genres, [len(a) for a in strict], X),
                  "sans nombres": base.sous(~nombre), "sans références douteuses": base.sous(~doute)}
        extra[l] = {"vides_pct": {m: 100 * sum(not r.mots(R[s["id"], m], l) for s in S) / len(S) for m in mods},
                    "mots_en_trop_a_la_fin_pct": {m: 100 * fin[m] / len(S) for m in mods},
                    "references_douteuses": [s["id"] for s, d in zip(S, doute) if d], "phrases_a_nombres": int(len(set(base.phrases[nombre])))}
    return out, extra


def tout(brut, sons=None):
    jeux, extra = charger(brut, sons)
    res = {"hypotheses": hypotheses({l: x["principale"] for l, x in jeux.items()}), "langues": {}}
    for l, x in jeux.items():
        L = x["principale"]
        paires = {f"{a} moins {b}": {n: Z.ecart(a, b) for n, Z in x.items()} for a, b in itertools.combinations(L.e, 2)}
        p = holm({k: v["principale"]["p_difference"] for k, v in paires.items()})
        for k in paires: paires[k]["p_corrigee"] = p[k]
        res["langues"][l] = dict(extra[l], taux={n: {m: Z.taux(m) for m in Z.e} for n, Z in x.items()},
                                 par_genre={g: {m: L.sous(L.genres == g).taux(m) for m in L.e} for g in ("MALE", "FEMALE") if (L.genres == g).any()},
                                 lecture=lire_cas(l, x, extra[l]["vides_pct"]), toutes_les_paires_secondaire=paires)
    return res


def niveau_brut(brut, brut_niveau, sons=None, niveaux=None):
    """Ce que Soufflé fait d'une voix très faible : le même son au niveau d'origine, puis remonté. Ne mesure pas les modèles."""
    sons = sons or {l: list(F.lignes(l)) for l in ("en", "fr")}
    niveaux = niveaux or {x["id"]: x["rms_avant"] for x in json.load(open(os.path.join(F.D, "sons-prepares.json")))}
    A, B, out = lire_brut(brut), lire_brut(brut_niveau), {}
    assert set(B) == {(s["id"], m) for l in sons for s in sons[l] for m in temoins(l)}, "mesures manquantes ou imprévues"
    for l in sons:
        S, out[l] = sons[l], {}
        faible = np.array([20 * np.log10(max(niveaux[s["id"]], 1e-9)) < -45 for s in S])
        for m in temoins(l):
            e = {n: [r.noter(s["brut"], l, R[s["id"], m])[0] for s in S] for n, R in (("origine", B), ("remonte", A))}
            L = Langue([s["phrase"] for s in S], [s["genre"] for s in S], [len(r.mots(s["brut"], l)) for s in S], e)
            for nom, g in (("tous", faible | True), ("sous -45 dB", faible), ("-45 dB et plus", ~faible)):
                if g.any():
                    Z = L.sous(g)
                    out[l].setdefault(m, {})[nom] = {"origine": Z.taux("origine"), "remonte": Z.taux("remonte"), "origine_moins_remonte": Z.ecart("origine", "remonte"),
                                                    "vides_origine_pct": 100 * sum(not r.mots(B[s["id"], m], l) for s, k in zip(S, g) if k) / int(g.sum())}
    return out


def essai():
    rng = np.random.default_rng(1)
    phr = np.repeat(np.arange(330), 2); gen = np.where(np.arange(660) % 2, "MALE", "FEMALE"); m = np.full(660, 20)
    def b(p): return rng.binomial(20, p, 660)
    commun = b(.04)
    def monde(l, **k):
        L = Langue(phr, gen, m, k)
        return lire_cas(l, {"principale": L, "stricte": L, "sans nombres": L.sous(phr % 5 > 0), "sans références douteuses": L}, {})
    mt, pu = "whisper-turbo", "parakeet-ultra"
    assert monde("fr", **{"nano": commun, pu: commun, mt: commun})["cas"] == "accord"
    d = monde("fr", **{"nano": commun + b(.03), pu: commun + b(.03), mt: commun})
    assert d["nettement_meilleurs"] == [mt] and d["ouvre_une_revision"] and d["cas"].startswith("désaccord"), d
    lourd = commun.copy(); lourd[phr < 4] += 40
    d = monde("fr", **{"nano": lourd, pu: commun, mt: commun})
    assert d["cas"] == "non départagé" and not d["ouvre_une_revision"], d
    une = commun + ((gen == "MALE") & (phr % 3 > 0)) - ((gen == "FEMALE") & (commun > 0) & (phr % 5 == 0))
    d = monde("fr", nano=une, **{pu: commun, mt: commun})
    assert not d["nettement_meilleurs"] and d["cas"] == "non départagé : écart fragile", ("écart porté par un seul genre", d["cas"])
    nb = commun + 8 * (phr % 5 == 0)
    assert not monde("fr", nano=nb, **{pu: commun, mt: commun})["nettement_meilleurs"], "écart porté par les nombres"
    L = Langue(phr, gen, m, {"nano": commun, pu: commun, mt: commun})
    assert lire_cas("fr", {"principale": L, "stricte": L, "sans nombres": L, "sans références douteuses": L}, {"nano": 3.0})["ouvre_une_revision"]
    # Deux rivaux nets, chacun solide dans une seule des deux règles : pas de révision. Le même dans les deux : révision.
    pire = commun + b(.02)  # environ 2 points, donc pas « pire de 2 points » sur tout l'intervalle
    assert Langue(phr, gen, m, {"nano": pire, mt: commun}).ecart("nano", mt)["bas"] < MARGE
    A, B = (Langue(phr, gen, m, {"nano": pire, pu: x, mt: y}) for x, y in ((commun, pire), (pire, commun)))
    P = Langue(phr, gen, m, {"nano": pire, pu: commun, mt: commun}); jeu = {"principale": P, "sans nombres": P, "stricte": A, "sans références douteuses": B}
    assert not lire_cas("fr", jeu, {})["ouvre_une_revision"]
    assert lire_cas("fr", dict(jeu, **{"sans références douteuses": A}), {})["ouvre_une_revision"]
    # Un rival qui n'est pas témoin n'a besoin que de la règle stricte : le signal peut effacer son avantage réel.
    def cas_rival(nom, strict, doute):
        w = lambda y: Langue(phr, gen, m, {"nano": pire, pu: pire, mt: pire, **{nom: y}})
        q = w(commun)
        return lire_cas("fr", {"principale": q, "sans nombres": q, "stricte": w(strict), "sans références douteuses": w(doute)}, {})
    for nom in ("whisper-q5", "parakeet-v3-nouveau", "kyutai-1b"):
        assert cas_rival(nom, commun, pire)["ouvre_une_revision"], nom
        assert not cas_rival(nom, pire, commun)["ouvre_une_revision"], nom
    for nom in (mt, pu): assert not cas_rival(nom, commun, pire)["ouvre_une_revision"] and cas_rival(nom, commun, commun)["ouvre_une_revision"], nom
    assert temoins("uk") == [mt, pu] and temoins("ru") == [mt, pu, "gigaam"] and "gigaam" not in temoins("en")
    # Des textes vides ouvrent toujours une révision, même si un rival net échoue au contrôle strict.
    assert lire_cas("fr", {"principale": P, "sans nombres": P, "stricte": Langue(phr, gen, m, {"nano": pire, pu: pire, mt: pire}), "sans références douteuses": P}, {"nano": 3.0})["ouvre_une_revision"]
    # « Accord » : borne haute sous la marge = non-infériorité à 0,025 pour chaque repère, avant Holm.
    for k in range(6):
        z = Langue(phr, gen, m, {"a": commun + b(.004 * k + .008), "b": commun}).ecart("a", "b")
        assert (z["haut"] < MARGE) == (z["p_non_inferiorite"] < .025), z
    # Le tirage par phrase doit donner un intervalle plus large que le tirage par son quand les lectures se ressemblent.
    dur = np.repeat(rng.binomial(20, .1, 330), 2); z = np.zeros(660)
    g = Langue(phr, gen, m, {"a": dur, "b": z}).ecart("a", "b"); h = Langue(np.arange(660), gen, m, {"a": dur, "b": z}).ecart("a", "b")
    assert (g["haut"] - g["bas"]) > 1.25 * (h["haut"] - h["bas"])
    assert holm({"a": .01, "b": .04, "c": .03}) == {"a": .03, "c": .06, "b": .06}
    # Chaîne complète sur des phrases inventées.
    import os, tempfile
    T = {"fr": ["Le train part à 7 h 30.", "Une phrase inventée sans chiffre.", "Il pleut sur la colline verte."], "ru": ["Поезд уходит в 7 часов.", "Сегодня идёт дождь."], "uk": ["Сьогодні йде дощ.", "Потяг о 12 годині."]}
    sons = {l: [{"id": f"{l}_{i}_{k}", "langue": l, "phrase": i, "brut": t, "genre": "MALE"} for i, t in enumerate(T[l]) for k in range(2)] for l in T}
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "b.jsonl")
        def ecrire(fausser):
            with open(f, "w", encoding="utf-8") as g:
                for l in sons:
                    for s in sons[l]:
                        for mo in modeles(l):
                            y = {"id": s["id"], "modele": mo, "texte": fausser(s, mo)}
                            if y["texte"] is not None: g.write(json.dumps(y) + "\n")
        ecrire(lambda s, mo: s["brut"].replace("7 h 30", "sept heures trente").replace("inventée", "éventée") + (" merci" if mo == "whisper-q5" else ""))
        z = tout(f, sons)["langues"]["fr"]
        assert z["references_douteuses"] == ["fr_1_0", "fr_1_1"] and z["taux"]["principale"]["nano"]["erreurs"] == 2, z["taux"]["principale"]["nano"]
        assert z["taux"]["principale"]["whisper-q5"]["erreurs"] == 8 and z["mots_en_trop_a_la_fin_pct"]["whisper-q5"] == 100
        assert z["taux"]["stricte"]["nano"]["erreurs"] > 2 and z["phrases_a_nombres"] == 1
        ecrire(lambda s, mo: None if (s["id"], mo) == ("ru_0_0", "gigaam") else s["brut"])
        try: tout(f, sons)
        except AssertionError as e: assert "manquantes" in str(e)
        else: raise SystemExit("une mesure manquante doit arrêter le calcul")
        ecrire(lambda s, mo: s["brut"]); open(f, "a").write(json.dumps({"id": "fr_0_0", "modele": "nano", "texte": "x"}) + "\n")
        try: tout(f, sons)
        except AssertionError as e: assert "double" in str(e)
        else: raise SystemExit("un doublon doit arrêter le calcul")
        sf = {"fr": sons["fr"]}
        ecrire(lambda s, mo: s["brut"])
        h = os.path.join(d, "n.jsonl")
        with open(h, "w", encoding="utf-8") as g:
            for s in sons["fr"]:
                for mo in temoins("fr"): g.write(json.dumps({"id": s["id"], "modele": mo, "texte": "" if s["id"] == "fr_2_0" and mo == mt else s["brut"]}) + "\n")
            g.write('{"id": "fr_0_0", "mod')
        n = niveau_brut(f, h, sf, {s["id"]: .001 if s["phrase"] == 2 else .05 for s in sf["fr"]})["fr"][mt]
        assert n["sous -45 dB"]["vides_origine_pct"] == 50 and n["tous"]["origine"]["erreurs"] == 6 and n["tous"]["remonte"]["erreurs"] == 0, n
    print("OK : cas inventés justes")


if __name__ == "__main__":
    if sys.argv[1:] == ["essai"]: essai()
    elif sys.argv[1] == "niveau-brut": json.dump(niveau_brut(*sys.argv[2:4]), open(sys.argv[4], "w"), ensure_ascii=False, indent=1)
    else:
        z = tout(sys.argv[1])
        json.dump(z, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
        for l, x in z["langues"].items(): print(l, x["lecture"]["modele_conseille"], "|", x["lecture"]["cas"], "| révision" if x["lecture"]["ouvre_une_revision"] else "")
