"""Avant les mesures : app d'essai, modèles du banc, programmes et sons identiques aux empreintes. python3 -I -B verifier.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hashlib, json, subprocess
import commun as c


def controler(liste, dossier):
    p = subprocess.run(["/usr/bin/shasum", "-a", "256", "-c", liste], cwd=dossier, capture_output=True, text=True)
    faux = [l for l in p.stdout.splitlines() if not l.endswith("OK")]
    print(os.path.basename(liste), "identique" if p.returncode == 0 else ("DIFFÉRENT", faux[:5]))
    return p.returncode == 0


ok = [controler(os.path.join(c.E3, "empreintes-modeles.txt"), os.path.expanduser("~/Library/Application Support")),
      controler(os.path.join(c.D, "GEL.txt"), c.D), controler(os.path.join(c.D, "GEL-APP.txt"), os.path.dirname(c.ESSAI)),
      controler(os.path.join(c.E3, "GEL.txt"), c.E3), controler(os.path.join(c.E3, "sons-prepares.sha256"), c.E3)]
sys.exit(0 if all(ok) else 1)
