"""Contrôle les noms dans chaque archive FLEURS, puis extrait les WAV dans un dossier neuf.

python3 -I extraire.py ARCHIVES SONS      n'accepte que des fichiers ordinaires nommés test/NOMBRE.wav
"""
import json, os, re, shutil, sys, tarfile
RESERVE = 25e9
NOM = re.compile(r"(?:\./)?test/(\d+\.wav)")


def controler(membres):
    """Noms acceptés, ou arrêt. Un lien, un chemin qui sort du dossier ou un doublon arrête tout."""
    vus, bons = set(), []
    for m in membres:
        if m.isdir() and m.name.strip("./") in ("", "test"):
            continue
        ok = NOM.fullmatch(m.name)
        if not (m.isreg() and ok):
            raise ValueError(f"membre refusé : {m.name!r}")
        if ok[1] in vus:
            raise ValueError(f"nom en double : {m.name!r}")
        vus.add(ok[1]); bons.append((m, ok[1]))
    return bons


def main(archives, sons):
    bilan = {}
    for l in sorted(x for x in os.listdir(archives) if os.path.isdir(os.path.join(archives, x))):
        dest = os.path.join(sons, l)
        with tarfile.open(os.path.join(archives, l, "test.tar.gz")) as t:
            bons = controler(t.getmembers())
            taille = sum(m.size for m, _ in bons)
            assert shutil.disk_usage(archives).free - taille > RESERVE, "place insuffisante"
            os.makedirs(dest)
            for m, nom in bons:
                with t.extractfile(m) as src, open(os.path.join(dest, nom), "xb") as f:
                    shutil.copyfileobj(src, f)
        bilan[l] = {"fichiers": len(bons), "octets": taille}
        print(l, bilan[l], flush=True)
    json.dump(bilan, open(os.path.join(sons, "extraction.json"), "w"), indent=1)


if __name__ == "__main__":
    main(*map(os.path.abspath, sys.argv[1:3]))
