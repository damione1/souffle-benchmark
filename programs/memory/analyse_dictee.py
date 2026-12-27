"""Calcul de la série de dictées, depuis brut/dictee/. python3 -B analyse_dictee.py [DOSSIER_BRUT SORTIE] écrit resultats-dictee.json et TABLEAUX-DICTEE.md"""
import glob, itertools, json, os, statistics as st, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
brut, sortie = (sys.argv[1:3] + [D + "/brut/dictee", D])[:2] if len(sys.argv) > 2 else (D + "/brut/dictee", D)
val, exclus = {}, []
for f in sorted(glob.glob(brut + "/*.json")):
    x, n = json.load(open(f)), os.path.basename(f)
    c = x["condition"]; e = x.get("etats", {}).get("dictee_" + c)
    raison = x["erreur"] or x.get("interrompu") or (None if e and e["fini"] and (e["texte_brut"] or "").strip() else "dictée non finie ou texte vide")
    if not raison and any("Microsoft Teams Audio" not in m for m in x["micro"]): raison = "mauvais micro"
    if raison: exclus.append({"fichier": n, "raison": raison}); continue
    v = val.setdefault(c, {}).setdefault(x["modele"], {"charge": [], "pic": [], "apres": []})
    v["charge"].append(x["etats"]["charge"]["empreinte_mediane"] / 1e6); v["pic"].append(e["pic_phase"] / 1e6); v["apres"].append(e["empreinte_apres"] / 1e6)
res = lambda l: {"n": len(l), "valeurs": [round(i, 1) for i in l], "mediane": round(st.median(l), 1), "min": round(min(l), 1), "max": round(max(l), 1)}
out = {"exclus": exclus, "conditions": {}}; md = ["# Pic de mémoire pendant une vraie dictée (Mo)", "", "Fichier écrit par scripts/analyse_dictee.py. Médiane, puis plus petite et plus grande valeur."]
for c, ms in val.items():
    r = {m: {k: res(l) for k, l in v.items()} for m, v in ms.items()}
    eg = [[a, b] for a, b in itertools.combinations(r, 2) if abs(r[a]["pic"]["mediane"] - r[b]["pic"]["mediane"]) < 100
          or not (r[a]["pic"]["max"] < r[b]["pic"]["min"] or r[b]["pic"]["max"] < r[a]["pic"]["min"])]
    out["conditions"][c] = {"modeles": r, "paires_a_egalite": eg}
    md += ["", f"## Dictée de {c}", "", "| Modèle | Essais | Chargé, avant | Pic pendant la dictée | 3 s après | Toutes les valeurs du pic |", "|---|---|---|---|---|---|"]
    t = lambda q: f"{q['mediane']:.0f} ({q['min']:.0f} à {q['max']:.0f})"
    for m, q in sorted(r.items(), key=lambda i: i[1]["pic"]["mediane"]):
        md.append(f"| {m} | {q['pic']['n']} | {t(q['charge'])} | {t(q['pic'])} | {t(q['apres'])} | {', '.join('%.0f' % i for i in q['pic']['valeurs'])} |")
    md += ["", "Paires à égalité : " + ("; ".join(" et ".join(p) for p in eg) or "aucune") + "."]
md += ["", f"Mesures hors calcul : {len(exclus)}."] + [f"- {e['fichier']} : {e['raison']}" for e in exclus]
json.dump(out, open(sortie + "/resultats-dictee.json", "w"), ensure_ascii=False, indent=1); open(sortie + "/TABLEAUX-DICTEE.md", "w").write("\n".join(md) + "\n")
