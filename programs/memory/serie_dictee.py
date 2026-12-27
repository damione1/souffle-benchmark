"""Série des vraies dictées. python3 -B serie_dictee.py 35s (5 blocs) ou 609s (3 blocs). Reprend après une coupure.

Une erreur est gardée et refaite une fois (-essai2). Une mesure interrompue par une personne est gardée (-interrompu-HEURE) et refaite.
"""
import json, os, random, subprocess, sys, time
import app_commun as a, app_dictee as d, app_run as r
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = D + "/brut/dictee"
os.makedirs(B, exist_ok=True)
duree = sys.argv[1]
wav, blocs, graine = {"35s": (r.COURT, 5, 20261226), "609s": (r.LONG, 3, 20261227)}[duree]
h = random.Random(graine); noms = [m for m in a.MODELES if m != "sans-modele"]
ordre = [h.sample(noms, len(noms)) for _ in range(blocs)]
if "--plan" in sys.argv: print(json.dumps(ordre)); sys.exit()
veille = subprocess.Popen(["/usr/bin/caffeinate", "-i", "-w", str(os.getpid())])
for b, ms in enumerate(ordre, 1):
    for rang, m in enumerate(ms):
        base = f"{B}/{duree}-b{b}-{rang}-{m}"
        for essai in ("", "-essai2"):
            f = base + essai + ".json"
            if os.path.exists(f):
                if json.load(open(f)).get("erreur"): continue
                break
            while True:
                dit = False
                while a.inactif_s() < 300 or a.capture_en_cours() or not d.jouer_liste.present():
                    # La touche simulée de la mesure d'avant compte aussi comme une activité pour macOS.
                    if d.r.GARDE["t"] and a.inactif_s() > time.time() - d.r.GARDE["t"] - 1 and not a.capture_en_cours() and d.jouer_liste.present(): break
                    if not dit: print(time.strftime("%F %T"), "PAUSE : Mac utilisé, capture en cours ou micro virtuel pris", flush=True); dit = True
                    d.r.GARDE["t"] = 0.0
                    time.sleep(20)
                try: x = d.mesurer(m, [(duree, wav)], False)
                except Exception as e: x = {"modele": m, "erreur": "avant la mesure : " + repr(e)}
                x.update(bloc=b, rang=rang, genre="app-dictee", condition=duree)
                if not x.get("interrompu"): break
                d.r.GARDE["t"] = 0.0
                json.dump(x, open(f"{base}-interrompu-{time.strftime('%H%M%S')}.json", "w"), ensure_ascii=False); print("INTERROMPU", base, x["interrompu"], flush=True)
            json.dump(x, open(f + ".partiel", "w"), ensure_ascii=False); os.replace(f + ".partiel", f)
            e = x.get("etats", {}).get("dictee_" + duree, {})
            print(time.strftime("%F %T"), duree, b, rang, m, "pic", round(e.get("pic_phase", 0) / 1e6), "Mo, micro", x.get("micro"), "presse-papiers", x.get("presse_papiers_remis"), "erreur", x["erreur"], flush=True)
            if not x["erreur"]: break
print("FINI", duree, flush=True)
