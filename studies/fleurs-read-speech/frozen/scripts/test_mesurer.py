"""Reprise, pause, délai, erreurs et niveau des sons, avec une fausse app et des sons inventés. python3 -I -B test_mesurer.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import contextlib, json, os, sys, tempfile, threading, time
import numpy as np
import commun_etude2 as c
import mesurer
import preparer_sons as s

FAUSSE = """#!/usr/bin/env python3
import json, sys, time
f = sys.argv[sys.argv.index("--transcribe-file") + 1]
if "casse" in f: sys.exit("erreur inventee")
if "lent" in f: time.sleep(30)
g = lambda n: sys.argv[sys.argv.index(n) + 1]
print(json.dumps({"engine": g("--engine"), "model": g("--model"), "backend": g("--backend"), "text": "texte " + f, "runs": [{"wall_ms": 1}], "audio_seconds": 1}))
"""

with tempfile.TemporaryDirectory() as d:
    app = os.path.join(d, "app"); open(app, "w").write(FAUSSE); os.chmod(app, 0o755)
    c.APP, mesurer.PAUSE, mesurer.autres = app, os.path.join(d, "PAUSE"), lambda: False
    prises = []
    @contextlib.contextmanager
    def verrou(): prises.append(1); yield
    c.verrou = verrou
    J = [{"id": f"fr_{i}", "langue": "fr", "modele": "nano", "fichier": os.path.join(d, "casse" if i == 3 else "lent" if i == 4 else f"s{i}"), "duree_s": -19.8 if i == 4 else 1} for i in range(8)]
    for j in J: open(j["fichier"], "w").close()
    plan, sortie = os.path.join(d, "p"), os.path.join(d, "o", "b")
    open(plan, "w").write("".join(json.dumps(j) + "\n" for j in J))
    def lancer(*o): sys.argv = ["mesurer.py", plan, sortie, "--sans-empreintes", *o]; mesurer.main()
    lancer("--limite", "3")
    open(sortie, "a").write('{"id": "fr_3", "modele": "na')  # coupure au milieu d'une ligne
    open(mesurer.PAUSE, "w").close(); t0 = time.time()
    threading.Timer(4, lambda: os.remove(mesurer.PAUSE)).start()
    lancer("--tenue", "0.01")
    assert time.time() - t0 > 4, "la pause doit retenir la mesure"
    R = list(c.lignes(sortie))
    assert sorted(x["id"] for x in R) == [j["id"] for j in J], [x["id"] for x in R]
    E = {x["id"]: x.get("erreur") for x in R if x.get("erreur")}
    assert set(E) == {"fr_3", "fr_4"} and "inventee" in E["fr_3"] and E["fr_4"] == "délai dépassé", E
    assert len(prises) >= 5, "le verrou doit être rendu entre les lots"
    os.rename(J[7]["fichier"], J[7]["fichier"] + "x")
    try: lancer()
    except AssertionError as e: assert "absents" in str(e)
    else: raise SystemExit("un son absent doit arrêter avant la première mesure")
    os.rename(J[7]["fichier"] + "x", J[7]["fichier"])
    open(plan, "a").write(json.dumps(J[0]) + "\n")
    try: lancer()
    except AssertionError: pass
    else: raise SystemExit("un doublon dans le plan doit arrêter")
    # Panne générale : dix échecs de suite, même sur plusieurs lots, arrêtent sans rien écrire dans les résultats.
    K = [dict(J[3], id=f"fr_p{i}") for i in range(12)]; s2 = os.path.join(d, "o", "c")
    open(plan, "w").write("".join(json.dumps(j) + "\n" for j in K))
    sys.argv = ["mesurer.py", plan, s2, "--sans-empreintes", "--tenue", "0.01"]
    try: mesurer.main()
    except SystemExit as e: assert e.code == 3
    else: raise SystemExit("la panne générale doit arrêter")
    assert not list(c.lignes(s2)) and len(list(c.lignes(s2 + ".pannes"))) == 10
    # Niveau : son faible remonté à 0,05 ; crête jamais au-dessus de 0,98 ; rien d'ajouté ni coupé.
    t = np.arange(16000) / 16000; x = 0.002 * np.sin(2 * np.pi * 200 * t); f = os.path.join(d, "x.wav")
    s.ecrire(f, x, flottant=True); y = s.lire(f); assert abs(y - x).max() < 1e-7
    s.ecrire(f, y * s.gain(y)); z = s.lire(f)
    assert len(z) == len(x) and abs(s.rms_parole(z) - .05) < 1e-3
    x = 10 * x; x[100] = 0.5; assert abs(abs(x * s.gain(x)).max() - .98) < 1e-9
    assert s.gain(np.zeros(1000)) == 1.0
print("OK : reprise, pause, délai, erreurs, verrou et niveau")
