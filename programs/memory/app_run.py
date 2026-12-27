"""Une mesure de l'app : lancement, modèle chargé, (dictées), libération après 5 min, fin. python3 -B app_run.py MODELE SORTIE.json [--dictee] [--sans-liberation]"""
import json, os, statistics as st, subprocess, sys, threading, time
import app_commun as a, mem
BANQUE = os.environ["SOUFFLE_QA_AUDIO"]
COURT, LONG = BANQUE + "/wav/J03-antoine.wav", BANQUE + "/longues/U-10min.wav"


class Suivi(threading.Thread):
    """10 lectures par seconde de l'app, et des processus enfants (liste refaite chaque seconde)."""
    def __init__(self, app):
        super().__init__(daemon=True); self.app, self.pts, self.enfants, self.fini, self.phase = app, [], {}, False, "demarrage"
    def run(self):
        n, fils = 0, {}
        while not self.fini:
            t = time.time()
            if n % 10 == 0:
                fils = {p: os.path.basename(c) for p, c in mem.arbre(self.app.pid).items() if p != self.app.pid}
            r = mem.lire(self.app.pid)
            if r is None: break
            e = {}
            for p in fils:
                x = mem.lire(p)
                if x:
                    e[p] = x["empreinte"]; k = self.enfants.setdefault(str(p), {"nom": fils[p], "pic": 0, "phase": self.phase}); k["pic"] = max(k["pic"], x["pic"])
            self.pts.append([round(t - self.app.t0, 2), self.phase, r["empreinte"], r["pic"], r["pic_phase"], r["rss"], r["pageins"], sum(e.values())])
            n += 1; time.sleep(max(0, .1 - (time.time() - t)))


class Interrompu(Exception):
    pass


GARDE = {"t": 0.0}


def garde():
    """Arrête la mesure si quelqu'un touche au clavier ou à la souris (ce script n'en simule que pendant une dictée)."""
    if GARDE["t"] and time.time() - GARDE.get("vu", 0) > 2:
        GARDE["vu"] = time.time()
        if a.inactif_s() < time.time() - GARDE["t"] - 1: raise Interrompu("activité au clavier ou à la souris")


def dormir(s):
    fin = time.time() + s
    while (r := fin - time.time()) > 0:
        garde(); time.sleep(min(r, .5))


def attendre(cond, s):
    fin = time.time() + s
    while time.time() < fin:
        if cond(): return True
        garde(); time.sleep(.1)
    return False


def mesurer(m, dictees=(), liberation=True, jeter=None):
    mot, mod, sup, prof = a.MODELES[m]
    out = {"modele": m, "debut": time.strftime("%FT%T%z"), "autres_avant": a.autres(), "inactif_avant_s": round(a.inactif_s()), "mac_avant": mem.mac(), "etats": {}, "erreur": None}
    plus = {}
    if dictees:
        plus = {"shortcut_toggle": "Control+Alt+Shift+K", "input_priority": {"priorities": ["MSLoopbackDriverDevice_UID"]}}
    a.regler(prof, transcription_engine_id=mot, transcription_model_id=mod, transcription_backend_id=sup, **plus)
    app = a.App(prof); s = Suivi(app); s.start(); GARDE['t'] = 0.0 if dictees else app.t0

    def etat(nom, pose=30, fenetre=30, detail=True):
        """Attend que tout se pose, puis garde toutes les lectures d'une fenêtre fixe. Les deux autres outils passent après la fenêtre."""
        s.phase = nom + ":pose"; dormir(pose); s.phase = nom; dormir(fenetre); s.phase = nom + ":outils"
        x = [p for p in s.pts if p[1] == nom]
        out["etats"][nom] = {"n": len(x), "empreinte_mediane": st.median(p[2] for p in x), "empreinte_min": min(p[2] for p in x), "empreinte_max": max(p[2] for p in x),
                             "rss_mediane": st.median(p[5] for p in x), "enfants_mediane": st.median(p[7] for p in x), "pic_depuis_lancement": x[-1][3], "mac": mem.mac()}
        if detail:
            avant = mem.lire(app.pid)["empreinte"]; f, t = mem.footprint(app.pid)
            out["etats"][nom].update(lecture_avant_footprint=avant, footprint_octets=f, footprint_texte=t, vmmap_texte=mem.vmmap(app.pid))
    try:
        temoin = m == "sans-modele"
        signe = "Transcription model error" if temoin else "Model loaded, engine ready"
        if not attendre(lambda: signe in app.journal(), 120): raise RuntimeError("modèle non chargé")
        out["charge_a_s"] = round(time.time() - app.t0, 2)
        out["pic_chargement"] = mem.lire(app.pid)["pic"]
        etat("sans_modele" if temoin else "charge")
        for nom, wav in dictees:
            dicter(app, s, out, nom, wav)
        if liberation and not temoin:
            s.phase = "attente_liberation"
            if not attendre(lambda: "Unloading idle transcription model" in app.journal(), 400): raise RuntimeError("modèle non libéré")
            out["libere_a_s"] = round(time.time() - app.t0, 2)
            etat("libere")
    except Interrompu as e:
        out["interrompu"] = str(e)
    except Exception as e:
        out["erreur"] = repr(e)
    finally:
        s.fini = True; s.join(5)
        out["fermeture"] = app.fermer()
    j = app.journal()
    out.update(fin=time.strftime("%FT%T%z"), points=s.pts, enfants=s.enfants, autres_apres=a.autres(), inactif_apres_s=round(a.inactif_s()), mac_apres=mem.mac(), journal=j)
    return out


def dicter(app, s, out, nom, wav):
    """Vraie dictée : raccourci à part, son joué dans le micro virtuel. L'app copie le texte dans le presse-papiers : il est remis après."""
    import re
    presse = subprocess.run(["pbpaste"], capture_output=True).stdout
    touche = lambda: subprocess.run(["osascript", "-e", 'tell application "System Events" to key code 40 using {control down, option down, shift down}'], check=True)
    n = lambda motif: len(re.findall(motif, app.journal()))
    deb, fin = n("Streaming transcription active"), n("Streaming transcription stopped")
    mem.remettre(app.pid); s.phase = "dictee_" + nom; touche()
    try:
        if not attendre(lambda: n("Streaming transcription active") > deb, 15): raise RuntimeError("dictée non démarrée")
        time.sleep(.4)
        subprocess.run([sys.executable, BANQUE + "/scripts/jouer.py", wav, "--attente-ms", "0"], check=True, stdout=subprocess.DEVNULL)
        time.sleep(.3)
    finally:
        if n("Streaming transcription active") > n("Streaming transcription stopped"): touche()
    ok = attendre(lambda: n("Streaming transcription stopped") > fin, 90); time.sleep(3)
    r = mem.lire(app.pid)
    x = app_sql(app, "SELECT raw_text, polish_outcome FROM dictation_entries ORDER BY rowid DESC LIMIT 1")
    out["etats"]["dictee_" + nom] = {"pic_phase": r["pic_phase"], "fini": ok, "texte_brut": x[0][0] if x else None, "reecriture": x[0][1] if x else None}
    subprocess.run(["pbcopy"], input=presse)


def app_sql(app, q):
    import sqlite3
    with sqlite3.connect(f"file:{app.d}/souffle.db?mode=ro", uri=True) as b:
        return b.execute(q).fetchall()


if __name__ == "__main__":
    m, f = sys.argv[1:3]
    d = [("35s", COURT), ("609s", LONG)] if "--dictee" in sys.argv else [("35s", COURT)] if "--dictee-courte" in sys.argv else []
    r = mesurer(m, d, "--sans-liberation" not in sys.argv)
    json.dump(r, open(f, "w"), ensure_ascii=False)
    mo = lambda o: None if o is None else round(o / 1e6, 1)
    print(time.strftime("%T"), m, {k: mo(v.get("empreinte_mediane", v.get("pic_phase"))) for k, v in r["etats"].items()}, "pic", mo(r["points"][-1][3]) if r["points"] else None, "erreur", r["erreur"], r["fermeture"], flush=True)
