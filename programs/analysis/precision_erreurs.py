"""Étude 2 : erreurs des sons propres par modèle, pour les expliquer. Ne change ni le comptage ni la décision. Script écrit après l'ouverture.

python3 -B precision_erreurs.py      écrit ../resultats-precision-erreurs.json et ../journal/erreurs-par-modele.tsv

« après relecture » : le quatrième chiffre du protocole, avec ../journal/ecritures-oubliees.json. Tout le reste est exploratoire.
"""
import collections, json, os, re, sys
sys.dont_write_bytecode = True
E2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ["SOUFFLE_BENCHMARK"] + "/scripts")
import calcul as k
import regles as r

JEU = os.environ["SOUFFLE_QA_AUDIO"] + "/petit-jeu/"
P = {x["id"]: x for x in map(json.loads, open(JEU + "plan-propre.jsonl", encoding="utf-8"))}
T = {l: r.lire(l) for l in r.LANGUES}
R = {(x["id"], x["modele"]): x.get("texte") or "" for x in map(json.loads, open(E2 + "/phase-b/brut/propre.jsonl", encoding="utf-8"))}
SURES = json.load(open(E2 + "/journal/ecritures-oubliees.json", encoding="utf-8"))["sures"]


def apres(l, p, texte, e, douteuses):
    """Erreurs après relecture : jamais plus que la règle principale."""
    m = [e] + [r.noter(f, l, texte)[0] for f in SURES.get(l, {}).get(p, [])]
    if douteuses:
        ligne, t = T[l][p], re.sub(r"(\d) :(\d\d)", r"\1:\2", texte)
        if l == "uk":
            def egal(s):
                return re.sub(r"\bйти\b", "іти", re.sub(r"\bй\b", "і", s))
            ligne, t = egal(ligne), egal(t)
        if (l, p) == ("fr", "N22"):
            t = t.replace("pourcent", "pour cent")
        m.append(r.noter(ligne, l, t)[0])
    return min(m)


res, lignes = {"apres_relecture": {}, "exploratoire": {}}, []
expl = collections.defaultdict(collections.Counter)
fins = collections.defaultdict(collections.Counter)
for l in r.LANGUES:
    mods = [m for m in k.MODELES if l in k.CONNUS.get(m, r.LANGUES)]
    ids = [i for i, x in P.items() if x["langue"] == l and x["principal"]]
    tab = {n: {m: [] for m in mods} for n in ("principale", "sures", "sures et douteuses")}
    for i in ids:
        p = P[i]["phrase"]
        for m in mods:
            t = R[i, m]
            e, _, n = r.noter(T[l][p], l, t)
            tab["principale"][m].append(e)
            tab["sures"][m].append(apres(l, p, t, e, False))
            tab["sures et douteuses"][m].append(apres(l, p, t, e, True))
            c = expl[m]
            c["phrases"] += 1
            c["erreurs"] += e
            c["phrases fausses"] += e > 0
            if "<unk>" in t:
                c["textes avec <unk>"] += 1
            if not e:
                continue
            hyp = r.normaliser(t, l)
            trop = min((len(hyp) - len(f) for f in (r.normaliser(z, l) for z in r.formes(T[l][p])) if len(hyp) > len(f) and hyp[:len(f)] == f), default=0)
            if trop:
                c["phrases justes avec des mots ajoutés à la fin"] += 1
                c["erreurs de ces mots ajoutés"] += trop
                fins[m][" ".join(hyp[-trop:])] += 1
                c["mots ajoutés, " + l] += trop
            c["erreurs type " + p[0]] += e
            lignes.append((l, p, m, e, trop, T[l][p], t.replace("\n", " ").replace("\t", " ")))
    mots = [r.noter(T[l][P[i]["phrase"]], l, "")[2] for i in ids]
    res["apres_relecture"][l] = {}
    for nom, x in tab.items():
        L = k.Langue([P[i]["phrase"] for i in ids], mots, x)
        d = k.decider(l, L, {})
        res["apres_relecture"][l][nom] = {"erreurs": {m: int(sum(v)) for m, v in x.items()}, "taux": {m: 100 * sum(v) / sum(mots) for m, v in x.items()}, "choix": d["choix"], "conclusion": d["conclusion"]}
# Mots ajoutés à la fin, sur les trois conditions.
par_cond = collections.defaultdict(collections.Counter)
for nom in ("propre", "variantes"):
    for x in map(json.loads, open(f"{E2}/phase-b/brut/{nom}.jsonl", encoding="utf-8")):
        i, _, c = x["id"].partition("__")
        l, p, t = P[i]["langue"], P[i]["phrase"], x.get("texte") or ""
        if not P[i]["principal"] or not r.noter(T[l][p], l, t)[0]:
            continue
        hyp = r.normaliser(t, l)
        if any(len(hyp) > len(f) and hyp[:len(f)] == f for f in (r.normaliser(z, l) for z in r.formes(T[l][p]))):
            par_cond[x["modele"]][c or "propre"] += 1
            if not c:
                par_cond[x["modele"]]["propre, sons de 4,5 s ou plus"] += x["audio_s"] >= 4.5
res["exploratoire"] = {"phrases_avec_mots_ajoutes_a_la_fin": {m: dict(c) for m, c in par_cond.items()}, "par_modele": {m: dict(c) for m, c in expl.items()}, "mots_ajoutes_a_la_fin": {m: dict(c.most_common()) for m, c in fins.items()}}
json.dump(res, open(E2 + "/resultats-precision-erreurs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(E2 + "/journal/erreurs-par-modele.tsv", "w", encoding="utf-8") as f:
    f.write("langue\tphrase\tmodèle\terreurs\tmots ajoutés à la fin\tréférence\ttexte du modèle\n")
    for x in lignes:
        f.write("\t".join(map(str, x)) + "\n")
