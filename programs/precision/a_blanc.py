"""Contrôle à blanc : rien n'est transcrit, ni l'app ni l'outil de mesure ne sont lancés.

[LANGUES=fr,en] python3 -B a_blanc.py [--empreintes]    --empreintes relit aussi les fichiers des modèles (quelques minutes, lecture seule)
"""
import collections, hashlib, json, os, subprocess, sys
sys.dont_write_bytecode = True
os.environ.setdefault("PLAN", os.environ["SOUFFLE_QA_AUDIO"] + "/petit-jeu/plan-propre.jsonl")
import commun as c

mal = []


def voir(nom, ok, detail=""):
    print("OK " if ok else "NON", nom, detail)
    if not ok:
        mal.append(nom)


for f in (c.APP, c.OUTIL):
    voir("programme présent et exécutable", os.access(f, os.X_OK), f)
for nom in ("empreintes.txt", "empreintes-programmes.txt"):
    voir(nom, os.path.exists(os.path.join(c.ETUDE1, nom)))
voir("verrou commun", os.path.isdir(os.path.dirname(c.VERROU)), c.VERROU)
gel = os.path.join(c.BM, "GEL.txt")
if os.path.exists(gel):
    lignes = [l.split("  ", 1) for l in open(gel, encoding="utf-8").read().splitlines() if len(l.split("  ", 1)[0]) == 64]
    faux = [f for h, f in lignes if hashlib.sha256(open(os.path.join(c.BM, f), "rb").read()).hexdigest() != h]
    voir("statut du gel", any(l.startswith("Statut : gelé") for l in open(gel, encoding="utf-8")))
    voir("gel respecté", bool(lignes) and not faux, f"{len(lignes)} fichiers {faux}")
else:
    voir("GEL.txt", False)
man = {x["id"]: x for x in json.load(open(os.path.join(c.JEU, "manifeste.json"), encoding="utf-8"))["sons"]}
LG = set(filter(None, os.environ.get("LANGUES", "").split(",")))
voir("langues", LG <= {"fr", "en", "de", "es", "it", "nl", "pl", "pt-BR", "ru", "uk"}, ",".join(sorted(LG)) or "les 10")
for plan, par_langue in (("plan-propre.jsonl", 164), ("plan-variantes.jsonl", 320)):
    attendu_sons = par_langue * (len(LG) or 10)
    os.environ["PLAN"] = os.path.join(c.JEU, plan)
    absents = sum(not os.path.exists(x["fichier"]) for x in map(json.loads, open(os.environ["PLAN"], encoding="utf-8")) if not LG or x["langue"] in LG)
    if absents:
        voir(plan, False, f"{absents} sons pas encore créés")
        continue
    tous = c.sons()
    faux = [s["id"] for s in tous if hashlib.sha256(open(s["fichier"], "rb").read()).hexdigest() != man[s["id"]]["sha256"]]
    n = collections.Counter({m: len(c.sons(m)) for m in c.MODELES})
    voir(plan, len(tous) == attendu_sons and not faux, f"{len(tous)} sons, {sum(n.values())} lignes de résultats attendues, {len(faux)} empreintes fausses")
    print("   ", dict(n))
man1 = {c.id_son(s) for s in c.manifeste()}
relu = json.load(open(os.path.join(c.JEU, "relecture-automatique.json"), encoding="utf-8"))
nr = [x["id"] for x in man.values() if "original" in x and (not LG or x["langue"] in LG) and x["id"] not in relu]
voir("texte de chaque son contrôlé par l'outil d'écoute", not nr, f"{len(nr)} sons sans contrôle")
voir("sons de mémoire", {"J03-antoine", "U-10min"} <= man1)
libre = os.statvfs(c.BM); voir("place sur le disque", libre.f_bavail * libre.f_frsize > 5e9, f"{libre.f_bavail * libre.f_frsize / 1e9:.0f} Go")
if "--empreintes" in sys.argv:
    for nom, dossier in (("empreintes.txt", os.path.expanduser("~/Library/Application Support")), ("empreintes-programmes.txt", os.path.dirname(c.APP))):
        p = subprocess.run(["/usr/bin/shasum", "-a", "256", "-c", os.path.join(c.ETUDE1, nom)], cwd=dossier, capture_output=True, text=True)
        voir(nom + " vérifié", p.returncode == 0, "; ".join(l for l in p.stdout.splitlines() if not l.endswith("OK"))[:400])
print("TOUT EST PRÊT" if not mal else "À RÉGLER : " + ", ".join(mal))
sys.exit(bool(mal))
