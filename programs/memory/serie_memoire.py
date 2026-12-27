"""Toute la série de la phase A, dans l'ordre de plan-memoire.json. Relancer la même commande après une coupure : ce qui est fini est sauté.

Une mesure en erreur est gardée et refaite une seule fois (fichier -essai2). Une mesure interrompue par une personne est gardée (-interrompu-N) et refaite.
"""
import fcntl, json, os, subprocess, sys, time
import app_commun as a, app_run, mem, outil_run
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(ICI); B = D + "/brut/memoire"
VERROU = os.path.expanduser("~/Library/Caches/souffle-bench/heavy.lock")
os.makedirs(B, exist_ok=True)


def temoin():
    import valider_outil as v
    return v.un("hasard", 500)


def une(kind, m, cond):
    if kind == "temoin-outil": return temoin()
    if kind == "outil": son, mode = cond.split("-"); return outil_run.mesurer(m, son, mode)
    dit = False
    while a.inactif_s() < 300 or a.capture_en_cours():
        if not dit: print(time.strftime("%F %T"), "PAUSE : Mac utilisé ou capture en cours", flush=True); dit = True
        time.sleep(20)
    return app_run.mesurer(m, (), cond == "liberation")


for b in json.load(open(D + "/plan-memoire.json"))["blocs"]:
    for rang, (kind, m, cond) in enumerate(b["mesures"]):
        base = f"{B}/b{b['bloc']}-{rang:02d}-{kind}-{m}-{cond}"; n = 0
        for essai in ("", "-essai2"):
            f = base + essai + ".json"
            if os.path.exists(f):
                if json.load(open(f)).get("erreur"): continue
                break
            while True:
                veille = subprocess.Popen(["/usr/bin/caffeinate", "-i", "-w", str(os.getpid())])
                v = os.open(VERROU, os.O_RDWR | os.O_CREAT, 0o666); fcntl.flock(v, fcntl.LOCK_EX)
                try: r = une(kind, m, cond)
                except Exception as e: r = {"modele": m, "erreur": "avant la mesure : " + repr(e)}
                finally: os.close(v); veille.terminate(); veille.wait()
                r.update(bloc=b["bloc"], rang=rang, genre=kind, condition=cond)
                if not r.get("interrompu"): break
                n += 1; json.dump(r, open(f"{base}-interrompu-{n}.json", "w"), ensure_ascii=False); print("INTERROMPU", base, flush=True)
            json.dump(r, open(f + ".partiel", "w"), ensure_ascii=False); os.replace(f + ".partiel", f)
            mo = lambda o: None if o is None else round(o / 1e6)
            print(time.strftime("%F %T"), b["bloc"], rang, kind, m, cond, {k: mo(e.get("empreinte_mediane")) for k, e in r.get("etats", {}).items()} or [mo(r.get("charge", {}).get("empreinte_mediane")), mo(r.get("pic_transcription")), mo(r.get("pic_total"))], "ERREUR " + r["erreur"] if r.get("erreur") else "ok", flush=True)
            time.sleep(3)
            if not r.get("erreur"): break
print("FINI", flush=True)
