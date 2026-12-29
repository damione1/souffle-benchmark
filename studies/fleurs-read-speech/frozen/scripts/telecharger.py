"""Télécharge le jeu de test FLEURS (10 langues) à une révision fixée et contrôle tailles et empreintes.

python3 -I telecharger.py DOSSIER      reprend un téléchargement coupé, ne prend ni train ni dev
"""
import hashlib, json, os, shutil, subprocess, sys, time, urllib.request
REVISION = "70bb2e84b976b7e960aa89f1c648e09c59f894dd"
LANGUES = ["fr_fr", "en_us", "de_de", "es_419", "it_it", "nl_nl", "pl_pl", "pt_br", "ru_ru", "uk_ua"]
BASE = "https://huggingface.co"
RESERVE = 25e9


def empreintes(chemin):
    s, g = hashlib.sha256(), hashlib.sha1(b"blob %d\0" % os.path.getsize(chemin))
    with open(chemin, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            s.update(b); g.update(b)
    return s.hexdigest(), g.hexdigest()


def main(dossier):
    bilan = []
    for l in LANGUES:
        arbre = json.load(urllib.request.urlopen(f"{BASE}/api/datasets/google/fleurs/tree/{REVISION}/data/{l}?recursive=true", timeout=60))
        for nom in ("test.tsv", "audio/test.tar.gz"):
            x = next(z for z in arbre if z["path"] == f"data/{l}/{nom}")
            ici = os.path.join(dossier, l, os.path.basename(nom)); os.makedirs(os.path.dirname(ici), exist_ok=True)
            assert shutil.disk_usage(dossier).free - x["size"] > RESERVE, "place insuffisante"
            if not os.path.exists(ici) or os.path.getsize(ici) != x["size"]:
                subprocess.run(["/usr/bin/curl", "-sSfL", "--retry", "5", "-C", "-", "-o", ici, f"{BASE}/datasets/google/fleurs/resolve/{REVISION}/data/{l}/{nom}"], check=True)
            s, g = empreintes(ici)
            attendu = x["lfs"]["oid"] if "lfs" in x else x["oid"]
            ok = os.path.getsize(ici) == x["size"] and attendu == (s if "lfs" in x else g)
            bilan.append({"fichier": f"{l}/{os.path.basename(nom)}", "octets": x["size"], "sha256": s, "conforme_au_depot": ok})
            print(time.strftime("%H:%M:%S"), l, nom, x["size"], ok, flush=True)
            assert ok, "empreinte différente"
    json.dump({"depot": "google/fleurs", "revision": REVISION, "licence": "CC BY 4.0", "fichiers": bilan}, open(os.path.join(dossier, "telechargement.json"), "w"), indent=1)


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
