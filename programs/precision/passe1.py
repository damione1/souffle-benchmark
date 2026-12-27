"""Passe 1 : chaque son dans un processus neuf du programme de l'app (--transcribe-file).

python3 passe1.py [--modeles a,b] [--ids x,y] [--sortie f] [--bloc 40]
Reprend là où il s'est arrêté. Les modèles alternent par blocs de sons ; le verrou est rendu entre les blocs.
"""
import argparse, json, os, subprocess, time
import commun as c

p = argparse.ArgumentParser()
p.add_argument("--modeles", default=",".join(c.MODELES))
p.add_argument("--ids")
p.add_argument("--sortie", default=os.path.join(c.RES, "brut/propre.jsonl"))
p.add_argument("--bloc", type=int, default=40)
a = p.parse_args()
os.makedirs(os.path.dirname(a.sortie), exist_ok=True)
fait = {(x["id"], x["modele"]) for x in c.lignes(a.sortie)}
modeles = a.modeles.split(",")
tous = [s for s in c.sons() if not a.ids or s["id"] in a.ids.split(",")]
for n, i in enumerate(range(0, len(tous), a.bloc)):
    for m in modeles[n % len(modeles):] + modeles[:n % len(modeles)]:
        mot, mod, sup, _, langues = c.MODELES[m]
        reste = [s for s in tous[i:i + a.bloc] if str(s["langue"] or "none") in langues and (s["id"], m) not in fait]
        if not reste:
            continue
        with c.verrou(), open(a.sortie, "a") as f:
            for s in reste:
                t0 = time.time()
                x = {"id": s["id"], "modele": m, "passe": 1, "voie": "app"}
                try:
                    r = subprocess.run([c.APP, "--transcribe-file", s["fichier"], "--engine", mot, "--model", mod, "--backend", sup, "--json"],
                                       env=c.env(m), capture_output=True, text=True, timeout=120 + 6 * s["duree_s"])
                    if r.returncode:
                        x.update(erreur=r.stderr[-600:], code=r.returncode)
                    else:
                        j = json.loads(r.stdout.strip().splitlines()[-1])
                        assert (j["engine"], j["model"], j["backend"]) == (mot, mod, sup)
                        x.update(texte=j["text"], ms_total=j["runs"][0]["wall_ms"], audio_s=j["audio_seconds"])
                        if r.stderr.strip():
                            x["journal"] = r.stderr[-300:]
                except subprocess.TimeoutExpired:
                    x["erreur"] = "délai dépassé"
                x["processus_s"] = round(time.time() - t0, 3)
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
                f.flush()
        print(time.strftime("%H:%M:%S"), m, i, len(reste), flush=True)
print("FINI", flush=True)
