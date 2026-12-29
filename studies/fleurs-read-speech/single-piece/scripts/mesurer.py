"""Fait un lot de mesures : un processus neuf de l'app d'essai par son, comme l'étude FLEURS.

Le verrou commun est pris par lancer.sh avec lockf. Un lot dure --tenue secondes, puis rend la main.
python3 -I -B mesurer.py PLAN SORTIE [--tenue 180]
Codes : 0 tout est fait, 10 il en reste, 3 dix échecs de suite.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argparse, json, re, subprocess, time
import commun as c

PANNE = 10


def journal(texte):
    """Lignes « essai ... » de l'app : une liste de dictionnaires, dans l'ordre."""
    out = []
    for l in texte.splitlines():
        if l.startswith("essai "):
            sorte, *reste = l[6:].split()
            out.append(dict({"sorte": sorte}, **{k: (float(v) if re.fullmatch(r"-?[\d.]+", v) else v) for k, v in (x.split("=", 1) for x in reste)}))
    return out


def transcrire(j):
    mot, mod, sup, _, _ = c.c2.MODELES[j["modele"]]
    t0, x = time.time(), {k: j[k] for k in ("id", "langue", "modele", "condition")}
    try:
        r = subprocess.run([c.ESSAI, "--transcribe-file", j["fichier"], "--engine", mot, "--model", mod, "--backend", sup, "--json"],
                           env=c.env(j["modele"], j["condition"]), capture_output=True, text=True, timeout=120 + 6 * j["duree_s"], start_new_session=True)
        if r.returncode:
            x.update(erreur=r.stderr[-600:], code=r.returncode)
        else:
            z = json.loads(r.stdout.strip().splitlines()[-1])
            assert (z["engine"], z["model"], z["backend"]) == (mot, mod, sup)
            x.update(texte=z["text"], ms_total=z["runs"][0]["wall_ms"], audio_s=z["audio_seconds"], journal=journal(r.stderr))
            autres = [l for l in r.stderr.splitlines() if "WARN" in l or "ERROR" in l]
            if autres: x["alertes"] = autres[:5]
    except subprocess.TimeoutExpired:
        x["erreur"] = "délai dépassé"
    x["processus_s"], x["heure"] = round(time.time() - t0, 3), time.strftime("%F %T")
    return x


def main():
    p = argparse.ArgumentParser()
    p.add_argument("plan"); p.add_argument("sortie"); p.add_argument("--tenue", type=float, default=180)
    a = p.parse_args()
    plan = [json.loads(l) for l in open(a.plan, encoding="utf-8")]
    cle = lambda j: (j["id"], j["modele"], j["condition"])
    assert len({cle(j) for j in plan}) == len(plan), "doublon dans le plan"
    os.makedirs(os.path.dirname(os.path.abspath(a.sortie)), exist_ok=True)
    if os.path.exists(a.sortie) and os.path.getsize(a.sortie):
        with open(a.sortie, "rb+") as f:
            f.seek(-1, 2)
            if f.read(1) != b"\n": f.write(b"\n")
    fait = {cle(x) for x in c.lire(a.sortie)}
    reste, suite, n, t0 = [j for j in plan if cle(j) not in fait], [], 0, time.time()
    with open(a.sortie, "a", encoding="utf-8") as f:
        def ecrire(g, xs): g.write("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in xs)); g.flush()
        for j in reste:
            if time.time() - t0 >= a.tenue: break
            x = transcrire(j); n += 1; suite.append(x)
            if "erreur" not in x: ecrire(f, suite); suite = []
            elif len(suite) >= PANNE:
                with open(a.sortie + ".pannes", "a", encoding="utf-8") as g: ecrire(g, suite)
                print("PANNE GÉNÉRALE :", suite[-1]["erreur"][-300:], flush=True); sys.exit(3)
        ecrire(f, suite)
    print(time.strftime("%F %T"), f"{len(fait) + n}/{len(plan)}", flush=True)
    sys.exit(10 if n < len(reste) else 0)


if __name__ == "__main__":
    main()
