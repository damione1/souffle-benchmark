"""Calcul de la série réécriture, depuis brut/reecriture/ et brut/dictee/. Écrit resultats-reecriture.json et TABLEAUX-REECRITURE.md. python3 -B analyse_reecriture.py"""
import glob, json, os, statistics as st
from serie_reecriture import essai_ok, plan
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
v, exclus, etats, serveur, lib, ctrl = {}, [], {}, {}, {"empreinte": [], "rss": [], "delai_s": []}, {"auteur_inchangee": True, "presse_papiers_remis": True, "swapouts": 0, "pression_max": 1}
fs = sorted(glob.glob(D + "/brut/reecriture/*.json"))
for f in fs:
    x = json.load(open(f)); n = os.path.basename(f); c, on = x["condition"], x["reecriture_demandee"]; e = x.get("etats", {}).get("dictee_" + c, {})
    q = e.get("reecriture") or {}; cle = f"{c} {x['modele']} {'allumée' if on else 'éteinte'}"
    if "autres_avant" in x:
        ctrl["auteur_inchangee"] &= x["autres_avant"] == x["autres_apres"]; ctrl["presse_papiers_remis"] &= x.get("presse_papiers_remis") == [True]
        ctrl["swapouts"] = max(ctrl["swapouts"], x["mac_apres"]["swapouts"] - x["mac_avant"]["swapouts"]); ctrl["pression_max"] = max(ctrl["pression_max"], x["mac_apres"]["pression"])
    if not x.get("interrompu"): etats.setdefault(cle, []).append([q.get("etat"), q.get("raison"), q.get("duree_ms")])
    if not essai_ok(x, on, c): exclus.append([n, x.get("interrompu") or x["erreur"] or q]); continue
    a = v.setdefault(cle, {"app chargée": [], "app pic dictée": [], "app pic avec réécriture": []})
    for k, o in (("app chargée", x["etats"]["charge"]["empreinte_mediane"]), ("app pic dictée", e["pic_phase"]), ("app pic avec réécriture", e["pic_avec_reecriture"])): a[k].append(o / 1e6)
    o = x["ollama"]; s = serveur.setdefault("allumée" if on else "éteinte", {})
    m = o["apres_dictee"]["api_ps"]["models"]
    for k, w in (("repos sans modèle, empreinte", o["repos_sans_modele"]["empreinte_mediane"]), ("pic, empreinte", o["pic_app"]), ("pic, RSS", o["rss_pic_app"]), ("modèle chargé au repos, empreinte", o["apres_dictee"]["empreinte_mediane"]),
                 ("modèle chargé au repos, RSS", o["apres_dictee"]["rss_mediane"]), ("taille dite par Ollama", sum(i["size"] for i in m)), ("part GPU dite par Ollama", sum(i["size_vram"] for i in m))): s.setdefault(k, []).append(w / 1e6)
    if "libere" in o: lib["empreinte"].append(o["libere"]["empreinte_mediane"] / 1e6); lib["rss"].append(o["libere"]["rss_mediane"] / 1e6); lib["delai_s"].append(o["libere_apres_s"])
for f in sorted(glob.glob(D + "/brut/dictee/609s-*.json")):
    x = json.load(open(f))
    if x["modele"] in ("nano", "whisper-turbo") and not x["erreur"] and not x.get("interrompu"):
        a = v.setdefault(f"609s {x['modele']} éteinte (autre série)", {"app chargée": [], "app pic dictée": [], "app pic avec réécriture": []})
        a["app chargée"].append(x["etats"]["charge"]["empreinte_mediane"] / 1e6); a["app pic dictée"].append(x["etats"]["dictee_609s"]["pic_phase"] / 1e6)
r = lambda l: {"n": len(l), "valeurs": [round(i) for i in l], "mediane": round(st.median(l), 1), "min": round(min(l), 1), "max": round(max(l), 1)} if l else None
t = lambda q: f"{q['mediane']:.0f} ({q['min']:.0f} à {q['max']:.0f})" if q else "non mesuré"
R = {k: {c: r(l) for c, l in q.items()} for k, q in v.items()}; S = {k: {c: r(l) for c, l in q.items()} for k, q in serveur.items()}
effet = {}
for m in ("nano", "whisper-turbo"):
    a, b = (R[f"35s {m} {k}"]["app pic avec réécriture"] for k in ("allumée", "éteinte")); d = a["mediane"] - b["mediane"]
    effet[m] = {"ecart_mo": round(d, 1), "different": abs(d) >= 100 and (a["min"] > b["max"] or b["min"] > a["max"])}
out = {"prevues": len(plan()), "fichiers": len(fs), "exclus": exclus, "etats": etats, "app": R, "ollama": S, "ollama_libere": {k: r(l) for k, l in lib.items()}, "effet_sur_app_35s": effet, "controles": ctrl}
md = ["# Mémoire avec la réécriture par IA (Mo)", "", "Écrit par scripts/analyse_reecriture.py. Médiane (plus petite à plus grande).", "", "## L'app", "", "| Condition | Essais | Chargée | Pic dictée | Pic jusqu'à la fin de la réécriture | Valeurs du pic |", "|---|---|---|---|---|---|"]
for k in sorted(R): q = R[k]; p = q["app pic avec réécriture"] or q["app pic dictée"]; md.append(f"| {k} | {p['n']} | {t(q['app chargée'])} | {t(q['app pic dictée'])} | {t(q['app pic avec réécriture'])} | {', '.join(map(str, p['valeurs']))} |")
md += ["", "Effet de la réécriture sur l'app à 35 s : " + "; ".join(f"{m} {e['ecart_mo']:+.0f} Mo, {'différent' if e['different'] else 'à égalité'}" for m, e in effet.items()) + ".", "", "## Ollama, à part", "", "| Mesure | Réécriture allumée | Réécriture éteinte |", "|---|---|---|"]
md += [f"| {k} | {t(S['allumée'][k])} | {t(S['éteinte'][k])} |" for k in S["allumée"]]
L = out["ollama_libere"]; md += [f"| après libération, empreinte ({L['empreinte']['n'] if L['empreinte'] else 0} essais) | {t(L['empreinte'])} | |", f"| après libération, RSS | {t(L['rss'])} | |", f"| délai depuis la fin de la dictée, s | {t(L['delai_s'])} | |"]
md += ["", "## État de la réécriture enregistré par l'app", "", "| Condition | [état, raison, durée en ms] |", "|---|---|"] + [f"| {k} | {'; '.join(str(i) for i in q)} |" for k, q in sorted(etats.items())]
md += ["", f"Mesures prévues {len(plan())}, fichiers {len(fs)}, hors calcul {len(exclus)}."] + [f"- {n} : {w}" for n, w in exclus] + ["", "Contrôles : " + json.dumps(ctrl, ensure_ascii=False)]
json.dump(out, open(D + "/resultats-reecriture.json", "w"), ensure_ascii=False, indent=1); open(D + "/TABLEAUX-REECRITURE.md", "w").write("\n".join(md) + "\n")
