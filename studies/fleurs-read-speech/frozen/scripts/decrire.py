"""Décrit le jeu FLEURS : textes, sons, manques, défauts. N'ouvre aucun texte de modèle.

python3 -I decrire.py SORTIE.json
"""
import collections, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import fleurs as F


def decrire(langue):
    L = list(F.lignes(langue))
    r = collections.OrderedDict(sons=len(L))
    par = collections.defaultdict(list)
    for x in L:
        par[x["phrase"]].append(x)
    r["phrases"] = len(par)
    r["textes_differents"] = len({x["brut"] for x in L})
    r["phrases_avec_plusieurs_textes"] = [p for p, v in par.items() if len({x["brut"] for x in v}) > 1]
    t = collections.defaultdict(set)
    for x in L:
        t[x["brut"]].add(x["phrase"])
    r["textes_sous_plusieurs_numeros"] = [sorted(v) for v in t.values() if len(v) > 1]
    r["lectures_par_phrase"] = dict(sorted(collections.Counter(map(len, par.values())).items()))
    r["genre"] = dict(collections.Counter(x["genre"] for x in L))
    r["lignes_en_double"] = len(L) - len({x["fichier"] for x in L})
    presents = set(os.listdir(os.path.dirname(F.chemin_son(langue, "x"))))
    r["sons_absents"] = sorted({x["fichier"] for x in L} - presents)
    r["sons_sans_ligne"] = sorted(presents - {x["fichier"] for x in L})
    r["textes_vides"] = [x["id"] for x in L if not x["brut"].strip() or not x["simple"].strip()]
    r["phrases_avec_chiffre"] = sum(any(c.isdigit() for c in v[0]["brut"]) for v in par.values())
    r["brut_et_simple_chiffres_differents"] = sum([c for c in x["brut"] if c.isdigit()] != [c for c in x["simple"] if c.isdigit()] for x in L)
    durees, rms, crete, formats, defauts, sha, fin = [], [], [], collections.Counter(), [], collections.Counter(), []
    for x in L:
        try:
            hz, voies, bits, fmt, data = F.lire_wav(F.chemin_son(langue, x["fichier"]))
        except (OSError, ValueError) as e:
            defauts.append([x["id"], str(e)]); continue
        formats[f"{hz} Hz, {voies} voie, {bits} bits, format {fmt}"] += 1
        a = np.frombuffer(data, "<f4" if fmt == 3 else "<i2").astype(float)
        if fmt == 1:
            a = a / 32768
        sha[hashlib.sha256(data).hexdigest()] += 1
        if not len(a) or not np.isfinite(a).all():
            defauts.append([x["id"], "vide ou valeurs invalides"]); continue
        durees.append(len(a) / hz); rms.append(float(np.sqrt((a * a).mean()))); crete.append(float(abs(a).max()))
        if len(a) != x["echantillons"]:
            defauts.append([x["id"], f"longueur annoncée {x['echantillons']}, trouvée {len(a)}"])
        if crete[-1] < 0.01:
            defauts.append([x["id"], f"presque muet, crête {crete[-1]:.4f}"])
        if (abs(a) >= 0.999).mean() > 0.001:
            defauts.append([x["id"], "saturé"])
        parole = (np.sqrt((a[:len(a) // 320 * 320].reshape(-1, 320) ** 2).mean(1)) > 0.05 * crete[-1]).sum() * 0.02
        mots = len(x["brut"].split())
        if parole and mots / durees[-1] > 6:
            defauts.append([x["id"], f"débit de {mots / durees[-1]:.1f} mots par seconde"])
        if durees[-1] < 1.5:
            defauts.append([x["id"], f"durée {durees[-1]:.2f} s"])
    d = np.array(durees)
    r["duree"] = dict(total_h=d.sum() / 3600, mediane_s=float(np.median(d)), moyenne_s=d.mean(), min_s=d.min(), max_s=d.max(), p95_s=float(np.quantile(d, .95)), moins_de_7s=int((d < 7).sum()), plus_de_28s=int((d > 28).sum()))
    m = [len(x["brut"].split()) for x in L]
    r["mots_bruts"] = dict(total=sum(m), mediane=float(np.median(m)), min=min(m), max=max(m), uniques=sum(len(v[0]["brut"].split()) for v in par.values()))
    q = np.quantile(rms, [0, .05, .5, .95, 1]); r["niveau_rms_min_p5_med_p95_max"] = [round(float(z), 4) for z in q]
    r["formats"] = dict(formats); r["defauts"] = defauts; r["sons_identiques"] = sum(v - 1 for v in sha.values() if v > 1)
    signes = collections.Counter(c for v in par.values() for c in v[0]["brut"] if not (c.isalnum() or c.isspace()))
    r["signes"] = "".join(c for c, _ in signes.most_common())
    return r


if __name__ == "__main__":
    out = {l: decrire(l) for l in F.LANGUES}
    json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
    for l, r in out.items():
        print(l, json.dumps({k: (v if len(str(v)) < 700 else str(v)[:700]) for k, v in r.items()}, ensure_ascii=False))
