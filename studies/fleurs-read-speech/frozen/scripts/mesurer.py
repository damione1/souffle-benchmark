"""Mesure un plan : un processus neuf de l'app « Soufflé banc » par son (--transcribe-file), comme l'étude 2.

python3 -I -B mesurer.py PLAN.jsonl SORTIE.jsonl [--tenue 60] [--limite N] [--sans-empreintes]
PLAN : lignes {id, langue, modele, fichier, duree_s}, faites dans l'ordre du plan. Reprend après une coupure.
Le verrou commun est rendu après --tenue secondes. Avant de le reprendre, on laisse passer tout « lockf » qui l'attend.
Panne générale : 10 échecs de suite arrêtent tout (code 3). Ces échecs vont dans SORTIE.pannes, pas dans SORTIE, et seront refaits après réparation.
Pause propre : créer le fichier PAUSE dans le dossier de l'étude ; la mesure en cours finit, le verrou est rendu. Le retirer pour reprendre.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argparse, json, os, signal, subprocess, sys, time
import commun_etude2 as c

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAUSE = os.environ.get("FICHIER_PAUSE", os.path.join(D, "PAUSE"))
ETUDE2 = os.path.join(c.BANQUE, "resultats/2026-12-25-cbeee7b6-etude2")
STOP, PANNE = [], 10


def autres():
    """Une autre tâche tient ou attend le verrou commun par lockf."""
    return subprocess.run(["/usr/bin/pgrep", "-f", r"lockf .*heavy\.lock"], capture_output=True).returncode == 0


def controler_empreintes():
    for nom, dossier in (("empreintes-modeles.txt", os.path.expanduser("~/Library/Application Support")), ("empreintes-programmes.txt", os.path.dirname(c.APP))):
        p = subprocess.run(["/usr/bin/shasum", "-a", "256", "-c", os.path.join(ETUDE2, nom)], cwd=dossier, capture_output=True, text=True)
        if p.returncode:
            sys.exit("ARRÊT, empreintes différentes : " + "; ".join(l for l in p.stdout.splitlines() if not l.endswith("OK")))
    print("empreintes des modèles et de l'app : identiques à l'étude 2", flush=True)
    for f in ("GEL.txt", "sons-prepares.sha256"):
        p = subprocess.run(["/usr/bin/shasum", "-a", "256", "-c", f], cwd=D, capture_output=True, text=True)
        if p.returncode: sys.exit("ARRÊT, " + f + " : " + "; ".join(l for l in p.stdout.splitlines() if not l.endswith("OK"))[:600])
    print("gel et sons préparés : identiques", flush=True)


def transcrire(j):
    mot, mod, sup, _, _ = c.MODELES[j["modele"]]
    t0, x = time.time(), {"id": j["id"], "langue": j["langue"], "modele": j["modele"], "passe": 1, "voie": "app"}
    try:
        r = subprocess.run([c.APP, "--transcribe-file", j["fichier"], "--engine", mot, "--model", mod, "--backend", sup, "--json"],
                           env=c.env(j["modele"]), capture_output=True, text=True, timeout=120 + 6 * j["duree_s"], start_new_session=True)
        if r.returncode:
            x.update(erreur=r.stderr[-600:], code=r.returncode)
        else:
            z = json.loads(r.stdout.strip().splitlines()[-1])
            assert (z["engine"], z["model"], z["backend"]) == (mot, mod, sup)
            x.update(texte=z["text"], ms_total=z["runs"][0]["wall_ms"], audio_s=z["audio_seconds"])
    except subprocess.TimeoutExpired:
        x["erreur"] = "délai dépassé"
    x["processus_s"] = round(time.time() - t0, 3)
    x["heure"] = time.strftime("%F %T")
    return x


def main():
    p = argparse.ArgumentParser()
    p.add_argument("plan"); p.add_argument("sortie")
    p.add_argument("--tenue", type=float, default=60); p.add_argument("--limite", type=int); p.add_argument("--sans-empreintes", action="store_true")
    a = p.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: STOP.append(1)); signal.signal(signal.SIGINT, lambda *_: STOP.append(1))
    if not a.sans_empreintes: controler_empreintes()
    plan = [json.loads(l) for l in open(a.plan, encoding="utf-8")]
    cles = [(j["id"], j["modele"]) for j in plan]
    assert len(set(cles)) == len(cles), "doublon dans le plan"
    absents = {j["fichier"] for j in plan if not os.path.exists(j["fichier"])}
    assert not absents, (len(absents), "sons absents, par exemple", sorted(absents)[:2])
    os.makedirs(os.path.dirname(os.path.abspath(a.sortie)), exist_ok=True)
    if os.path.exists(a.sortie) and os.path.getsize(a.sortie):  # ligne coupée par une panne : on la ferme, elle sera ignorée puis refaite
        with open(a.sortie, "rb+") as f:
            f.seek(-1, 2)
            if f.read(1) != b"\n": f.write(b"\n")
    fait = {(x["id"], x["modele"]) for x in c.lignes(a.sortie)}
    reste = [j for j in plan if (j["id"], j["modele"]) not in fait][:a.limite]
    print(time.strftime("%F %T"), len(plan), "prévues,", len(fait), "faites,", len(reste), "à faire", flush=True)
    i, suite = 0, []
    def ecrire(f, xs): f.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in xs)); f.flush()
    while i < len(reste) and not STOP:
        while (os.path.exists(PAUSE) or autres()) and not STOP: time.sleep(3)
        if STOP: break
        with c.verrou(), open(a.sortie, "a", encoding="utf-8") as f:
            t0 = time.time()
            while i < len(reste) and time.time() - t0 < a.tenue and not os.path.exists(PAUSE) and not STOP:
                x = transcrire(reste[i]); i += 1
                suite.append(x)
                if "erreur" not in x: ecrire(f, suite); suite = []
                elif len(suite) >= PANNE:
                    with open(a.sortie + ".pannes", "a", encoding="utf-8") as g: ecrire(g, suite)
                    print("PANNE GÉNÉRALE :", suite[-1]["erreur"][-300:], flush=True); sys.exit(3)
        print(time.strftime("%F %T"), f"{i}/{len(reste)}", flush=True)
        time.sleep(2)
    with open(a.sortie, "a", encoding="utf-8") as f: ecrire(f, suite)
    print("ARRÊT DEMANDÉ" if STOP else "FINI", flush=True)
    if STOP: sys.exit(2)


if __name__ == "__main__":
    main()
