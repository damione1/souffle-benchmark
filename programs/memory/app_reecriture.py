"""Une dictée avec la réécriture éteinte ou allumée, app et serveur Ollama d'essai mesurés à part. Voir PROTOCOLE-REECRITURE.md.

python3 -B app_reecriture.py --installer                                  télécharge qwen2.5:7b dans le dossier d'essai
python3 -B app_reecriture.py MODELE oui|non 35s|609s SORTIE.json [--liberation]
"""
import json, os, socket, statistics as st, subprocess, sys, threading, time, urllib.request
import app_commun as a, app_dictee as d, app_run as r, mem
OLLAMA, PORT, MODELE = "/opt/homebrew/opt/ollama/bin/ollama", 11435, "qwen2.5:7b"
DOSSIER = a.AS + "/com.souffle.desktop.bancmemoire-ollama"
URL = f"http://127.0.0.1:{PORT}"
SONS = {"35s": r.COURT, "609s": r.LONG}
ENV = {**os.environ, "OLLAMA_HOST": f"127.0.0.1:{PORT}", "OLLAMA_MODELS": DOSSIER + "/models", "HOME": DOSSIER}
REGLAGES, BASE = {}, {"rowid": 0}
regler0, dicter0 = a.regler, r.dicter


def api(chemin):
    return json.load(urllib.request.urlopen(URL + chemin, timeout=5))


class Serveur(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", PORT)) == 0: raise RuntimeError("port 11435 déjà pris")
        os.makedirs(DOSSIER + "/models", exist_ok=True)
        self.log = open(DOSSIER + "/serveur.log", "a")
        self.p = subprocess.Popen([OLLAMA, "serve"], env=ENV, stdout=self.log, stderr=subprocess.STDOUT)
        self.t0, self.phase, self.pts, self.pics, self.fini = time.time(), "demarrage", [], {}, False
        for _ in range(100):
            try: api("/api/version"); break
            except OSError: time.sleep(.1)
        else:
            self.p.terminate(); raise RuntimeError("serveur d'essai non démarré")
        self.start()

    def run(self):
        n, fils = 0, {}
        while not self.fini:
            t = time.time()
            if n % 10 == 0: fils = mem.arbre(self.p.pid)
            q = {p: x for p in fils if (x := mem.lire(p))}
            for p, x in q.items(): self.pics[str(p)] = {"nom": os.path.basename(fils[p]), "pic": x["pic"], "rss_max": max(x["rss"], self.pics.get(str(p), {}).get("rss_max", 0))}
            self.pts.append([round(t - self.t0, 2), self.phase, sum(x["empreinte"] for x in q.values()), sum(x["rss"] for x in q.values()), len(q)])
            n += 1; time.sleep(max(0, .1 - (time.time() - t)))

    def etat(self, nom):
        self.phase = nom + ":pose"; time.sleep(30); self.phase = nom; time.sleep(30); self.phase = nom + ":outils"
        x = [p for p in self.pts if p[1] == nom]
        return {"empreinte_mediane": st.median(p[2] for p in x), "rss_mediane": st.median(p[3] for p in x), "processus": x[-1][4], "api_ps": api("/api/ps"),
                "footprint": {os.path.basename(c): mem.footprint(p)[1] for p, c in mem.arbre(self.p.pid).items()}}

    def arreter(self):
        self.fini = True; self.join(5); self.p.terminate()
        try: self.p.wait(20)
        except subprocess.TimeoutExpired: self.p.kill(); self.p.wait()
        self.log.close()


def regler(profil, **k):
    regler0(profil, **{**k, **REGLAGES})


def ligne(app):
    x = r.app_sql(app, "SELECT rowid, text, raw_text, polish_outcome, polish_reason, polish_style, polish_provider, polish_duration_ms FROM dictation_entries ORDER BY rowid DESC LIMIT 1")
    return x[0] if x else (0,) + (None,) * 7


def dernier(app):
    """Attend que l'app ait fini la réécriture. Rend le texte copié et son état."""
    fin = time.time() + 180
    while time.time() < fin and app.pid in a.instances():
        x = ligne(app)
        if x[0] > BASE["rowid"] and x[3]: time.sleep(1.5); break
        time.sleep(.2)
    x = ligne(app)
    return (x[1], x[3]) if x[0] > BASE["rowid"] else (None, None)


def dicter(app, s, out, nom, wav):
    BASE["rowid"] = ligne(app)[0]
    dicter0(app, s, out, nom, wav)
    x, l = mem.lire(app.pid), ligne(app)
    out["etats"]["dictee_" + nom].update(pic_avec_reecriture=x["pic_phase"], empreinte_fin=x["empreinte"], texte_brut=l[2] or l[1], texte_final=l[1],
                                         reecriture={"etat": l[3], "raison": l[4], "style": l[5], "fournisseur": l[6], "duree_ms": l[7]})


a.regler, r.dicter, d.dernier = regler, dicter, dernier


def mesurer(m, allumee, duree, liberation=False):
    REGLAGES.update(dictation_polish_enabled=allumee, summary_provider="ollama", ollama_url=URL, ollama_model=MODELE)
    s = Serveur()
    try:
        if MODELE not in [x["name"] for x in api("/api/tags")["models"]]: raise RuntimeError("modèle absent du serveur d'essai")
        o = {"repos_sans_modele": s.etat("repos_sans_modele")}
        s.phase = "app"
        x = d.mesurer(m, [(duree, SONS[duree])], False)
        o["apres_dictee"] = s.etat("apres_dictee")
        if liberation and not x["erreur"] and not x.get("interrompu"):
            s.phase = "attente"; t = time.time()
            while api("/api/ps")["models"] and time.time() - t < 1200: time.sleep(5)
            o["libere_apres_s"] = round(time.time() - t + 60)
            o["libere"] = s.etat("libere")
        q = [p for p in s.pts if p[1] == "app"]
        o.update(pic_app=max(p[2] for p in q), rss_pic_app=max(p[3] for p in q), processus=s.pics, points=s.pts)
        x.update(ollama=o, reecriture_demandee=allumee)
        return x
    finally:
        s.arreter()


if __name__ == "__main__":
    if "--installer" in sys.argv:
        if subprocess.run(["pgrep", "-f", "serie_(dictee|memoire)[.]py"], capture_output=True).returncode == 0: sys.exit("une série tourne : rien n'est téléchargé")
        s = Serveur()
        try:
            subprocess.run([OLLAMA, "pull", MODELE], env=ENV, check=True)
            i = {"modele": [x for x in api("/api/tags")["models"] if x["name"] == MODELE][0], "version_ollama": api("/api/version"), "dossier": DOSSIER + "/models",
                 "taille_disque": sum(os.path.getsize(os.path.join(p, f)) for p, _, fs in os.walk(DOSSIER + "/models") for f in fs), "date": time.strftime("%FT%T%z")}
        finally:
            s.arreter()
        json.dump(i, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "empreinte-modele-ollama.json"), "w"), ensure_ascii=False, indent=1); print(json.dumps(i, indent=1)); sys.exit()
    m, on, duree, f = sys.argv[1:5]
    x = mesurer(m, on == "oui", duree, "--liberation" in sys.argv)
    json.dump(x, open(f, "w"), ensure_ascii=False)
    mo = lambda v: round(v / 1e6)
    e = x["etats"].get("dictee_" + duree, {})
    print(json.dumps({"erreur": x["erreur"], "interrompu": x.get("interrompu"), "micro": x["micro"], "presse_papiers_remis": x["presse_papiers_remis"], "app_pic_dictee": mo(e.get("pic_phase", 0)),
                      "app_pic_avec_reecriture": mo(e.get("pic_avec_reecriture", 0)), "reecriture": e.get("reecriture"), "texte_final": e.get("texte_final"), "ollama_pic": mo(x["ollama"]["pic_app"]),
                      "ollama_rss_pic": mo(x["ollama"]["rss_pic_app"]), "api_ps": x["ollama"]["apres_dictee"]["api_ps"]}, ensure_ascii=False, indent=1))
