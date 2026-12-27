"""Tous les chiffres de la phase A, depuis brut/memoire/*.json seulement. Écrit resultats-memoire.json et TABLEAUX-MEMOIRE.md. python3 -B analyse_memoire.py [DOSSIER_BRUT] [DOSSIER_SORTIE]"""
import glob, itertools, json, os, re, statistics as st, sys
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = sys.argv[1] if len(sys.argv) > 1 else D + "/brut/memoire"
S = sys.argv[2] if len(sys.argv) > 2 else D
MARGE = 100.0  # Mo, fixée dans le protocole
M = ["whisper-turbo", "whisper-q5", "parakeet-ultra", "parakeet-v3-nouveau", "nano", "gigaam", "kyutai-1b", "kyutai-2.6b-en"]
val, erreurs, interrompus, fichiers, enfants, controle, mac, autres = {}, [], [], 0, [], [], [], []


def met(serie, m, bloc, o):
    if o is not None: val.setdefault(serie, {}).setdefault(m, {})[bloc] = o / 1e6


for f in sorted(glob.glob(B + "/*.json")):
    r = json.load(open(f)); fichiers += 1; n = os.path.basename(f)
    if "-interrompu-" in n: interrompus.append(n); continue
    if r.get("erreur"): erreurs.append({"fichier": n, "erreur": r["erreur"]}); continue
    b, m, g = r["bloc"], r["modele"] if "modele" in r else "-", r["genre"]
    for k in ("mac_avant", "mac_apres", "mac"):
        if k in r: mac.append(r[k])
    if g == "temoin-outil":
        met("temoin_500", "-", b, r["apres"]["empreinte"] - r["avant"]["empreinte"])
        controle.append(abs(r["apres"]["empreinte"] - r["footprint_octets"]) / 1e6)
    elif g == "app":
        met("app_pic_chargement", m, b, r["pic_chargement"])
        for e, x in r["etats"].items():
            met("app_" + e, m, b, x["empreinte_mediane"]); met("app_" + e + "_rss", m, b, x["rss_mediane"])
            met("app_" + e + "_enfants", m, b, x["enfants_mediane"])
            if x.get("footprint_octets"): controle.append(abs(x["footprint_octets"] - x["lecture_avant_footprint"]) / 1e6)
        for x in r["enfants"].values(): enfants.append({"fichier": n, **x})
        autres.append(r["autres_avant"] == r["autres_apres"])
    else:
        c = r["condition"]
        met("outil_charge_" + c, m, b, r["charge"]["empreinte_mediane"]); met("outil_charge_rss_" + c, m, b, r["charge"]["rss_mediane"])
        met("outil_pic_" + c, m, b, r["pic_transcription"]); met("outil_pic_total_" + c, m, b, r["pic_total"]); met("outil_time_l_" + c, m, b, r["pic_time_l"])
        met("outil_ajout_" + c, m, b, r["pic_transcription"] - r["charge"]["empreinte_mediane"])
        if r["charge"].get("footprint_octets"): controle.append(abs(r["charge"]["footprint_octets"] - r["charge"]["lecture_avant_footprint"]) / 1e6)


def resume(d):
    v = [d[k] for k in sorted(d)]
    return {"n": len(v), "mediane": round(st.median(v), 1), "min": round(min(v), 1), "max": round(max(v), 1), "valeurs": {str(k): round(d[k], 1) for k in sorted(d)}}


out = {"unite": "Mo, 1 Mo = 1 000 000 octets", "marge_mo": MARGE, "series": {s: {m: resume(d) for m, d in x.items()} for s, x in val.items()}}


def med(s, m): return st.median(val[s][m].values()) if m in val.get(s, {}) else None


def verdict(s, x, y):
    u, v = list(val[s][x].values()), list(val[s][y].values())
    ecart = st.median(u) - st.median(v); separes = max(u) < min(v) or max(v) < min(u)
    return {"ecart_mo": round(ecart, 1), "verdict": "différents" if abs(ecart) >= MARGE and separes else "à égalité"}


out["paires_app_charge"] = {f"{x} - {y}": verdict("app_charge", x, y) for x, y in itertools.combinations([m for m in M if m in val.get("app_charge", {})], 2)}
out["paires_outil_609s"] = {f"{x} - {y}": verdict("outil_pic_609s-fichier", x, y) for x, y in itertools.combinations([m for m in M if m in val.get("outil_pic_609s-fichier", {})], 2)}
repos = med("app_sans_modele", "sans-modele"); out["repos_mo"] = repos
out["surcout_app"], out["reste_apres_liberation"], out["pic_app_deduit"] = {}, {}, {}
for m in M:
    if m not in val.get("app_charge", {}): continue
    ch, o = med("app_charge", m), med("outil_charge_35s-fichier", m)
    if o is not None: out["surcout_app"][m] = {"mo": round(ch - o, 1), "moins_repos_mo": round(ch - o - repos, 1), "additif": abs(ch - o - repos) < MARGE}
    if m in val.get("app_libere", {}): l = med("app_libere", m); out["reste_apres_liberation"][m] = {"mo": round(l - repos, 1), "revient_au_repos": abs(l - repos) < MARGE, "rendu_pour_cent": round(100 * (ch - l) / (ch - repos), 1)}
    out["pic_app_deduit"][m] = {c: round(ch + med("outil_ajout_" + c, m), 1) for c in ("35s-dictee", "609s-fichier") if med("outil_ajout_" + c, m) is not None}
out["effet_duree"] = {m: {"mo": round(med("outil_pic_609s-fichier", m) - med("outil_pic_35s-fichier", m), 1)} for m in M if med("outil_pic_609s-fichier", m) is not None and med("outil_pic_35s-fichier", m) is not None}
out["derive_repos_par_bloc"] = out["series"].get("app_sans_modele", {}).get("sans-modele")
out["controles"] = {"fichiers": fichiers, "erreurs": erreurs, "interrompus": interrompus, "ecart_max_footprint_mo": round(max(controle), 3) if controle else None, "processus_enfants": enfants,
                    "autre_souffle_inchangee": all(autres), "pression_max": max((x["pression"] for x in mac), default=None), "toujours_secteur": all(x["secteur"] for x in mac),
                    "comprimee_occupe_mo": [round(min(x["comprimee_occupe"] for x in mac) / 1e6), round(max(x["comprimee_occupe"] for x in mac) / 1e6)] if mac else None,
                    "swapouts": max(x["swapouts"] for x in mac) - min(x["swapouts"] for x in mac) if mac else None}
json.dump(out, open(S + "/resultats-memoire.json", "w"), ensure_ascii=False, indent=1)


def c(s, m):
    x = out["series"].get(s, {}).get(m)
    return f"{x['mediane']:.0f} [{x['min']:.0f} ; {x['max']:.0f}] n={x['n']}" if x else "non mesuré"


L = ["# Mémoire : tableaux produits par analyse_memoire.py", "", "Mo (1 000 000 octets), médiane [plus petit ; plus grand]. Empreinte physique (la valeur du Moniteur d'activité).", "",
     f"App au repos, sans modèle : {c('app_sans_modele', 'sans-modele')}", "",
     "| Modèle | Programme, chargé | Programme, pic 35 s | Programme, pic 609 s | App, pic au chargement | App, modèle chargé | App, après libération | Pic de dictée dans l'app, DÉDUIT 35 s / 609 s |", "|---|---|---|---|---|---|---|---|"]
for m in M:
    p = out["pic_app_deduit"].get(m, {})
    L.append(f"| {m} | {c('outil_charge_35s-fichier', m)} | {c('outil_pic_35s-fichier', m)} | {c('outil_pic_609s-fichier', m)} | {c('app_pic_chargement', m)} | {c('app_charge', m)} | {c('app_libere', m)} | {' / '.join(f'{p[k]:.0f}' if k in p else 'non mesuré' for k in ('35s-dictee', '609s-fichier'))} |")
L += ["", "| Modèle | App chargée moins programme chargé | Écart restant sans l'app au repos | Reste après libération, au-dessus du repos | Part rendue |", "|---|---|---|---|---|"]
for m in M:
    s, l = out["surcout_app"].get(m), out["reste_apres_liberation"].get(m)
    if s and l: L.append(f"| {m} | {s['mo']:.0f} | {s['moins_repos_mo']:.0f} | {l['mo']:.0f} | {l['rendu_pour_cent']:.0f} % |")
L += ["", "RSS (autre grandeur, avec les fichiers partagés et sans la mémoire compressée) :", "", "| Modèle | App chargée, empreinte | App chargée, RSS |", "|---|---|---|"] + [f"| {m} | {c('app_charge', m)} | {c('app_charge_rss', m)} |" for m in M]
eg = [k for k, v in out["paires_app_charge"].items() if v["verdict"] == "à égalité"]
L += ["", "Paires à égalité, app avec modèle chargé : " + (", ".join(eg) or "aucune") + ".", "", "Contrôles : " + json.dumps({k: v for k, v in out["controles"].items() if k != "processus_enfants"}, ensure_ascii=False), f"Processus enfants vus : {len(enfants)}."]
open(S + "/TABLEAUX-MEMOIRE.md", "w").write("\n".join(L) + "\n")
print("\n".join(L))
