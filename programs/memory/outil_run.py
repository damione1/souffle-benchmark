"""Une mesure du petit programme du banc. python3 -B outil_run.py MODELE 35s|609s fichier|dictee SORTIE.json

Le son passe par un tube nommé : le programme attend dessus, modèle chargé, sans rien calculer. On lit alors la mémoire « modèle chargé »,
puis on donne le son. Un second tube tient le programme en vie après le texte pour lire l'état d'après ; il reçoit un faux fichier, donc une erreur attendue.
"""
import json, os, re, statistics as st, subprocess, sys, tempfile, threading, time
import app_commun as a, mem
BANQUE = os.environ["SOUFFLE_QA_AUDIO"]
SONS = {"35s": ("J03-antoine", BANQUE + "/wav/J03-antoine.wav"), "609s": ("U-10min", BANQUE + "/longues/U-10min.wav")}
OUTIL = a.PAQUET + "/Contents/MacOS/outil-banc"


def mesurer(m, son, mode):
    mot, mod, sup, prof = a.MODELES[m]
    ident, wav = SONS[son]
    out = {"modele": m, "son": son, "mode": mode, "debut": time.strftime("%FT%T%z"), "mac_avant": mem.mac(), "inactif_avant_s": round(a.inactif_s()), "erreur": None}
    with tempfile.TemporaryDirectory() as d:
        tubes = [d + "/son.wav", d + "/fin.wav"]
        for t in tubes: os.mkfifo(t)
        tache = {"moteur": mot, "modele": mod, "support": sup, "langue": "auto", "apercus": True, "dictee": mode == "dictee", "details": False, "temps_reel": mode == "dictee",
                 "sortie": d + "/r.jsonl", "sons": [{"id": ident, "fichier": tubes[0], "passe": 1}, {"id": "fin", "fichier": tubes[1], "passe": 1}], "base": {"modele": m}}
        json.dump(tache, open(d + "/t.json", "w"))
        # Mêmes modèles que la phase B, lecture seule.
        env = dict(os.environ, SOUFFLE_APP_IDENTIFIER=prof.replace("bancmemoire", "banc"))
        p = subprocess.Popen(["/usr/bin/time", "-l", OUTIL, d + "/t.json"], env=env, stderr=subprocess.PIPE, text=True, errors="replace")
        err, vus = [], {}
        def lire():
            for l in p.stderr:
                err.append(l.rstrip()); vus[l.split()[0] + (" " + l.split()[1] if l.startswith("debut") else "") if l.split() else ""] = time.time()
        th = threading.Thread(target=lire, daemon=True); th.start()
        def attendre(cle, s):
            fin = time.time() + s
            while cle not in vus:
                if p.poll() is not None or time.time() > fin: raise RuntimeError(f"pas de « {cle} » : {err[-5:]}")
                time.sleep(.02)
        pid = None
        try:
            attendre("debut " + ident, 120)
            pid = next(q for q in mem.arbre(p.pid) if q != p.pid)
            def fenetre(s, pas=.1):
                xs = []
                fin = time.time() + s
                while time.time() < fin: xs.append(mem.lire(pid)); time.sleep(pas)
                return xs
            time.sleep(5); xs = fenetre(5)
            out["pic_chargement"] = xs[-1]["pic"]
            out["charge"] = {"empreintes": [x["empreinte"] for x in xs], "empreinte_mediane": st.median(x["empreinte"] for x in xs), "rss_mediane": st.median(x["rss"] for x in xs)}
            f, t = mem.footprint(pid); out["charge"].update(footprint_octets=f, footprint_texte=t, lecture_avant_footprint=xs[-1]["empreinte"])
            mem.remettre(pid)
            with open(tubes[0], "wb") as h: h.write(open(wav, "rb").read())
            attendre("debut fin", 3600)
            r = mem.lire(pid); out["pic_transcription"] = r["pic_phase"]; out["pic_total"] = r["pic"]
            time.sleep(5); xs = fenetre(5)
            out["apres"] = {"empreinte_mediane": st.median(x["empreinte"] for x in xs), "rss_mediane": st.median(x["rss"] for x in xs)}
            with open(tubes[1], "wb") as h: h.write(b"fin")
            p.wait(60)
        except Exception as e:
            out["erreur"] = repr(e)
            if pid: subprocess.run(["kill", "-9", str(pid)])
            p.kill()
        th.join(5)
        out["stderr"] = err
        x = re.search(r"(\d+)\s+peak memory footprint", "\n".join(err)); out["pic_time_l"] = int(x[1]) if x else None
        x = re.search(r"(\d+)\s+maximum resident set size", "\n".join(err)); out["rss_max_time_l"] = int(x[1]) if x else None
        ls = [json.loads(l) for l in open(d + "/r.jsonl")] if os.path.exists(d + "/r.jsonl") else []
        out["resultat"] = next((l for l in ls if l["id"] == ident), None)
        if not out["erreur"] and (not out["resultat"] or "erreur" in out["resultat"]): out["erreur"] = "transcription en erreur"
    out["fin"], out["mac_apres"] = time.strftime("%FT%T%z"), mem.mac()
    return out


if __name__ == "__main__":
    m, son, mode, f = sys.argv[1:5]
    r = mesurer(m, son, mode); json.dump(r, open(f, "w"), ensure_ascii=False)
    mo = lambda o: None if o is None else round(o / 1e6, 1)
    print(time.strftime("%T"), m, son, mode, "chargé", mo(r.get("charge", {}).get("empreinte_mediane")), "pic transcription", mo(r.get("pic_transcription")), "pic total", mo(r.get("pic_total")),
          "time -l", mo(r["pic_time_l"]), "après", mo(r.get("apres", {}).get("empreinte_mediane")), "erreur", r["erreur"], (r["resultat"] or {}).get("texte", "")[:60], flush=True)
