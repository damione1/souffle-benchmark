"""Série réécriture, voir PROTOCOLE-REECRITURE.md. python3 -B serie_reecriture.py [--pilote | --plan]. Reprend après une coupure."""
import json, os, random, sys, time
import app_commun as a, app_dictee as d, app_reecriture as z, pause
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = D + "/brut/reecriture"
REPONDU = ("changed", "unchanged", "rejected")


def calme():
    dit = False
    while True:
        pause.attendre(True)
        if a.inactif_s() >= 300 and not a.capture_en_cours() and d.jouer_liste.present(): return
        # La touche simulée de la mesure d'avant compte aussi comme une activité pour macOS.
        if d.r.GARDE["t"] and a.inactif_s() > time.time() - d.r.GARDE["t"] - 1 and not a.capture_en_cours() and d.jouer_liste.present(): return
        d.r.GARDE["t"] = 0.0
        if not dit: print(time.strftime("%F %T"), "ATTENTE : Mac utilisé, capture en cours ou micro virtuel pris", flush=True); dit = True
        time.sleep(20)


def essai_ok(x, allumee, duree):
    e = x.get("etats", {}).get("dictee_" + duree, {}); q = e.get("reecriture") or {}
    return not x["erreur"] and not x.get("interrompu") and bool(x["micro"]) and all("Microsoft Teams Audio" in m for m in x["micro"]) and bool(e.get("texte_brut")) and \
        ((q.get("etat") in REPONDU and q.get("fournisseur") == "ollama") if allumee else q.get("etat") == "skipped")


def une(f, m, allumee, duree, liberation, infos):
    while True:
        calme()
        try: x = z.mesurer(m, allumee, duree, liberation)
        except Exception as e: x = {"modele": m, "erreur": "hors dictée : " + repr(e)}
        x.update(infos, genre="app-reecriture", condition=duree, reecriture_demandee=allumee)
        if not x.get("interrompu"): break
        d.r.GARDE["t"] = 0.0
        json.dump(x, open(f"{f[:-5]}-interrompu-{time.strftime('%H%M%S')}.json", "w"), ensure_ascii=False); print("INTERROMPU", f, flush=True)
    json.dump(x, open(f + ".partiel", "w"), ensure_ascii=False); os.replace(f + ".partiel", f)
    e = x.get("etats", {}).get("dictee_" + duree, {})
    print(time.strftime("%F %T"), os.path.basename(f), "app", round(e.get("pic_avec_reecriture", 0) / 1e6), "ollama", round(x.get("ollama", {}).get("pic_app", 0) / 1e6), e.get("reecriture"), "erreur", x["erreur"], flush=True)
    return x


def plan():
    h, k = random.Random(20261228), random.Random(20261229); p = []
    for b in range(1, 6):
        q = [(m, on) for m in ("nano", "whisper-turbo") for on in (False, True)]; h.shuffle(q)
        p += [("35s", b, i, m, on, m == "nano" and on and b in (1, 3, 5)) for i, (m, on) in enumerate(q)]
    for b in range(1, 4):
        p += [("609s", b, i, m, True, False) for i, m in enumerate(k.sample(["nano", "whisper-turbo"], 2))]
    return p


if __name__ == "__main__":
    if "--plan" in sys.argv: print(json.dumps(plan())); sys.exit()
    if "--pilote" in sys.argv:
        for on in (False, True):
            n = 1
            while os.path.exists(f := f"{D}/brut/pilote/reecriture-nano-{'oui' if on else 'non'}-{n}.json"): n += 1
            if not essai_ok(une(f, "nano", on, "35s", False, {}), on, "35s"): sys.exit("pilote raté : " + f)
        print("PILOTE OK"); sys.exit()
    os.makedirs(B, exist_ok=True)
    for duree, b, i, m, on, lib in plan():
        for essai in ("", "-essai2"):
            f = f"{B}/{duree}-b{b}-{i}-{m}-{'oui' if on else 'non'}{essai}.json"
            x = json.load(open(f)) if os.path.exists(f) else une(f, m, on, duree, lib, {"bloc": b, "rang": i})
            if not x["erreur"]: break
    print("FINI reecriture", flush=True)
