"""Écrit le manifeste du petit jeu dans petit-jeu/ (celui de la banque n'est pas touché). python3 -B manifeste.py"""
import datetime, hashlib, json, os
JEU = os.environ.get("JEU", os.environ["SOUFFLE_QA_AUDIO"] + "/petit-jeu")


def lire(nom, defaut):
    f = os.path.join(JEU, nom)
    return json.load(open(f, encoding="utf-8")) if os.path.exists(f) else defaut


def sha(f):
    return hashlib.sha256(open(f, "rb").read()).hexdigest()


voix, ctl = lire("voix.json", {}), lire("controle-technique.json", {})
decoupe, groupes = lire("decoupe.json", {}), lire("groupes.json", {})
relu, juge = lire("relecture-automatique.json", {}), lire("signales.json", {})
credits, flux = {}, {}
for x in map(json.loads, open(os.path.join(JEU, "creation.jsonl"), encoding="utf-8")):
    if x["ev"] == "lance":
        credits[x["id"]] = x.get("credits")
    if x["ev"] == "recu":
        flux[x["id"]] = x.get("generation_id")
sons, manque = [], 0
for nom in ("plan-propre.jsonl", "plan-variantes.jsonl"):
    for x in map(json.loads, open(os.path.join(JEU, nom), encoding="utf-8")):
        if not os.path.exists(x["fichier"]):
            manque += 1
            continue
        v = voix["voix"][x["langue"]][x["voix"]]
        s = {"id": x["id"], "langue": x["langue"], "phrase": x["phrase"], "voix": x["voix"], "voix_id": v["id"], "voix_nom": v["nom"],
             "texte_attendu": x["texte"], "fichier": os.path.relpath(x["fichier"], JEU), "sha256": sha(x["fichier"])}
        if x["id"] == x["cle"]:
            d = decoupe.get(x["id"])
            o = f"originaux/{x['langue']}/{x['cle']}" + (".wav" if d else ".mp3")
            s.update(principal=x["principal"], original=o, original_sha256=sha(os.path.join(JEU, o)), generation_id=groupes[d["groupe"]]["generation_id"] if d else flux.get(x["id"]), credits=None if d else credits.get(x["id"]),
                     duree_s=ctl[x["id"]]["duree_s"], signes_techniques=ctl[x["id"]]["signes"], relecture_outil=relu.get(x["id"], {}).get("entendu"),
                     doute=juge.get(x["id"]), ecoute_par_une_personne=False)
            if d:
                s.update(creation="groupée" if d["taille"] > 1 else "seule", groupe=d["groupe"], fichier_groupe=f"groupes/{x['langue']}/{d['groupe']}.mp3",
                         credits_groupe=groupes[d["groupe"]]["credits"], position=d["position"], taille_groupe=d["taille"], coupe_debut_s=d["debut_s"], coupe_fin_s=d["fin_s"])
            else:
                s["creation"] = "seule"
        else:
            s["traitement"] = "volume -30 dB" if x["id"].endswith("__bas") else "bruit rose, 10 dB sous la voix"
        sons.append(s)
json.dump({"date": datetime.date.today().isoformat(), "modele": voix["modele"], "reglages": voix["reglages"], "sons_synthetiques": True,
           "note": "Sons privés, à garder sur ce Mac. Aucune écoute par une personne.", "sons": sons},
          open(os.path.join(JEU, "manifeste.json"), "w"), ensure_ascii=False, indent=1)
with open(os.path.join(JEU, "sons.sha256"), "w") as f:
    for s in sons:
        f.write(f"{s['sha256']}  {s['fichier']}\n")
print(len(sons), "sons au manifeste,", manque, "pas encore créés")
