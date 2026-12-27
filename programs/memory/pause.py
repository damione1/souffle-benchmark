"""Lance un script de mesure sans le modifier, avec une pause à la demande : le fichier PAUSE dans le dossier de l'étude.

python3 -B pause.py [--calme] SCRIPT [arguments]
Toutes les mesures prennent le verrou commun : l'attente se place juste avant, donc entre deux mesures, verrou non pris.
--calme : à la reprise, attend 5 minutes sans clavier ni souris. FICHIER_PAUSE remplace le chemin, pour les essais.
Pour la phase B, chaine.py coupe en plus entre deux sons.
"""
import fcntl, os, runpy, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(ICI)
FICHIER = os.environ.get("FICHIER_PAUSE", D + "/PAUSE")
TEMOINS = D + "/journal/en-pause"


def attendre(calme=False):
    """Dort tant que le fichier PAUSE existe."""
    if not os.path.exists(FICHIER): return
    os.makedirs(TEMOINS, exist_ok=True); t = f"{TEMOINS}/{os.getpgrp()}"; open(t, "w").close()
    print(time.strftime("%F %T"), "PAUSE DEMANDÉE", flush=True)
    try:
        while os.path.exists(FICHIER): time.sleep(2)
        if calme:
            sys.path.insert(0, ICI); import app_commun as a
            while a.inactif_s() < 300: time.sleep(20)
    finally: os.unlink(t)
    print(time.strftime("%F %T"), "REPRISE", flush=True)


if __name__ == "__main__":
    q = sys.argv[1:]; calme = q[0] == "--calme"; q = q[calme:]
    vrai = fcntl.flock

    def flock(f, op):
        if op == fcntl.LOCK_EX: attendre(calme)
        return vrai(f, op)
    fcntl.flock = flock
    sys.argv = q; sys.path.insert(0, os.path.dirname(os.path.abspath(q[0])))
    runpy.run_path(q[0], run_name="__main__")
