"""Lance le petit programme du banc sur une liste de sons : modèle chargé une fois par bloc.

from serie import lancer ; lancer(modele, jobs, sortie, serie="...", langue=, apercus=, dictee=, details=)
jobs : [{"id", "fichier", "passe", "duree_s"}]. Reprend tout seul. Un plantage ou un blocage est noté
comme erreur sur le son en cours, puis la suite repart dans un processus neuf.
"""
import json, os, selectors, subprocess, tempfile, time
import commun as c


def lancer(modele, jobs, sortie, serie, langue="auto", apercus=True, dictee=False, details=False, prendre_verrou=True, temps_reel=False, prefixe=()):
    os.makedirs(os.path.dirname(sortie), exist_ok=True)
    mot, mod, sup, _, _ = c.MODELES[modele]
    base = {"modele": modele, "voie": "outil", "serie": serie, "langue_imposee": langue, "apercus": apercus, "dictee": dictee, "temps_reel": temps_reel}
    queue = []
    durees = {j["id"]: j["duree_s"] for j in jobs}
    for _ in range(200):
        fait = {(x["id"], x["passe"]) for x in c.lignes(sortie)}
        reste = [j for j in jobs if (j["id"], j["passe"]) not in fait]
        if not reste:
            return queue
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t:
            json.dump({"moteur": mot, "modele": mod, "support": sup, "langue": langue, "apercus": apercus, "dictee": dictee,
                       "details": details, "temps_reel": temps_reel, "sortie": sortie, "sons": reste, "base": base}, t)
        def tourner():
            pr = subprocess.Popen([*prefixe, c.OUTIL, t.name], env=c.env(modele), stderr=subprocess.PIPE)
            sel = selectors.DefaultSelector(); sel.register(pr.stderr, selectors.EVENT_READ)
            en_cours, limite, queue, buf = None, time.time() + 300, [], b""
            while True:
                if sel.select(5):
                    d = os.read(pr.stderr.fileno(), 65536)
                    if not d:
                        break
                    buf += d
                    *ls, buf = buf.split(b"\n")
                    for l in ls:
                        l = l.decode(errors="replace")
                        if l.startswith("debut "):
                            en_cours = l[6:]; limite = time.time() + 120 + 6 * durees.get(en_cours, 0)
                        else:
                            queue = (queue + [l])[-40:]
                if time.time() > limite:
                    pr.kill(); queue.append("délai dépassé"); break
            return pr.wait(), en_cours, queue
        if prendre_verrou:
            with c.verrou():
                code, en_cours, queue = tourner()
        else:
            code, en_cours, queue = tourner()
        os.unlink(t.name)
        if code:
            j = next((j for j in reste if j["id"] == en_cours and (j["id"], j["passe"]) not in
                      {(x["id"], x["passe"]) for x in c.lignes(sortie)}), None)
            if not j:
                raise RuntimeError(f"{modele} : arrêt {code} hors d'un son : {queue}")
            with open(sortie, "a") as f:
                f.write(json.dumps(dict(base, id=j["id"], passe=j["passe"], erreur=f"arrêt {code} : " + " / ".join(queue)[-600:]), ensure_ascii=False) + "\n")
