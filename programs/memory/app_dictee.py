"""Vraie dictée dans l'app, avec le micro virtuel et une voix de synthèse. Complète app_run.py, qui est figé.

python3 -B app_dictee.py MODELE SORTIE.json [--courte] [--present]
--courte : 35 s seulement. --present : essai demandé par l'auteur devant le Mac, sans arrêt sur activité.
Trois gardes en plus : l'app s'arrête si elle ouvre un autre micro que le virtuel, la mesure s'arrête si une personne
touche au Mac, et le presse-papiers entier est remis seulement s'il contient encore le texte de la dictée.
"""
import fcntl, json, os, re, subprocess, sys, time
import app_commun as a, app_run as r, jouer_liste, mem, presse
UID = "MSLoopbackDriverDevice_UID"
VERROU = os.path.expanduser("~/Library/Caches/souffle-bench/heavy.lock")
PRESENT = "--present" in sys.argv
ETAT = {"app": None, "presse": None, "remis": []}
regler0 = a.regler


def regler(profil, **k):
    k["input_priority"] = {"priorities": [UID], "known": []}
    regler0(profil, **k)


class App(a.App):
    def __init__(self, profil):
        super().__init__(profil); ETAT["app"] = self


def dernier(app):
    x = r.app_sql(app, "SELECT raw_text, polish_outcome FROM dictation_entries ORDER BY rowid DESC LIMIT 1")
    return x[0] if x else (None, None)


def rendre(app):
    """Remet le presse-papiers. Si une personne a copié autre chose entre-temps, n'y touche pas."""
    if ETAT["presse"] is None: return
    t = (dernier(app)[0] or "").strip()
    colle = subprocess.run(["pbpaste"], capture_output=True, text=True).stdout.strip()
    ETAT["remis"].append(presse.remettre(ETAT["presse"]) if t and colle == t else "pas touché")
    ETAT["presse"] = None


def garde_micro(app):
    m = re.findall(r"Using input device: (.+)", app.journal())
    if m and "Microsoft Teams Audio" not in m[-1]: raise RuntimeError("mauvais micro : " + m[-1])


def touche():
    subprocess.run(["osascript", "-e", 'tell application "System Events" to key code 40 using {control down, option down, shift down}'], check=True, capture_output=True)
    if not PRESENT: r.GARDE["t"] = time.time()


def dicter(app, s, out, nom, wav):
    n = lambda motif: len(re.findall(motif, app.journal()))
    if not PRESENT and not r.GARDE["t"] and a.inactif_s() < 60: raise r.Interrompu("activité avant la dictée")
    if not jouer_liste.present(): raise RuntimeError("micro virtuel absent ou Teams ouvert")
    pris, fin = n("Audio capture started on"), n("Streaming transcription stopped")
    ETAT["presse"] = presse.garder()
    mem.remettre(app.pid); s.phase = "dictee_" + nom; touche()
    if not r.attendre(lambda: garde_micro(app) or n("Audio capture started on") > pris, 15): raise RuntimeError("dictée non démarrée")
    garde_micro(app); time.sleep(.4)
    son = subprocess.Popen([sys.executable, r.BANQUE + "/scripts/jouer.py", wav, "--attente-ms", "0"], stdout=subprocess.DEVNULL)
    try:
        while son.poll() is None: r.garde(); garde_micro(app); time.sleep(.2)
    finally:
        if son.poll() is None: son.terminate()
    if son.returncode: raise RuntimeError("son non joué")
    time.sleep(.3); touche()
    ok = r.attendre(lambda: n("Streaming transcription stopped") > fin, 90); r.dormir(3)
    x, (brut, pol) = mem.lire(app.pid), dernier(app)
    out["etats"]["dictee_" + nom] = {"pic_phase": x["pic_phase"], "empreinte_apres": x["empreinte"], "fini": ok, "texte_brut": brut, "reecriture": pol}
    rendre(app)


a.regler, a.App, r.dicter = regler, App, dicter


def mesurer(m, dictees, liberation):
    r.GARDE["t"] = 0.0
    v = os.open(VERROU, os.O_RDWR | os.O_CREAT, 0o666); fcntl.flock(v, fcntl.LOCK_EX)
    try:
        x = r.mesurer(m, dictees, liberation)
    finally:
        if ETAT["app"]:
            if ETAT["app"].pid in a.instances(): ETAT["app"].fermer()
            rendre(ETAT["app"])
        os.close(v)
    x["presse_papiers_remis"], x["micro"] = ETAT["remis"], re.findall(r"Using input device: (.+)", x["journal"])
    ETAT["remis"] = []
    return x


if __name__ == "__main__":
    m, f = sys.argv[1:3]
    x = mesurer(m, [("35s", r.COURT)] + ([] if "--courte" in sys.argv else [("609s", r.LONG)]), "--courte" not in sys.argv)
    json.dump(x, open(f, "w"), ensure_ascii=False)
    print(json.dumps({"erreur": x["erreur"], "interrompu": x.get("interrompu"), "micro": x["micro"], "presse_papiers_remis": x["presse_papiers_remis"], "fermeture": x["fermeture"],
                      "etats": {k: {c: e.get(c) for c in ("empreinte_mediane", "pic_phase", "empreinte_apres", "fini", "reecriture", "texte_brut") if c in e} for k, e in x["etats"].items()},
                      "auteur_inchangee": x["autres_avant"] == x["autres_apres"]}, ensure_ascii=False, indent=1))
