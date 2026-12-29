"""Checks every fingerprint of the FLEURS study, runs its frozen programs again and compares with the published results.

python3 -B verify.py            everything except the second count
python3 -B verify.py --second   also runs the program of second-count/

Needs Python 3.12 and numpy (see requirements.txt at the root). Nothing is downloaded and nothing in this folder is changed.
"""
import gzip, hashlib, json, math, os, re, shutil, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.abspath(__file__))
MAIN, SINGLE = "2026-12-27-fleurs-etude3", "2026-12-28-sans-decoupage"
BAD = []


def read(f):
    with open(f, "rb") as h:
        return h.read()


def plain(f):
    return gzip.decompress(read(f)) if f.endswith(".gz") else read(f)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def say(ok, name, detail=""):
    print("OK  " if ok else "FAIL", name, detail, flush=True)
    if not ok:
        BAD.append(name)


def pairs(f):
    return re.findall(r"^([0-9a-f]{64})  (.+)$", read(f).decode("utf-8"), re.M)


def same(a, b):
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, float) or isinstance(b, float):
        return isinstance(a, (int, float)) and isinstance(b, (int, float)) and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    return a == b


def compare(name, new, old):
    a, b = read(new), read(old)
    ok = a == b or same(json.loads(a), json.loads(b))
    say(ok, name, "identical, byte for byte" if a == b else "same values" if ok else "DIFFERENT VALUES")


def run(*c, env):
    p = subprocess.run([sys.executable, "-B", *c], env=dict(os.environ, **env), capture_output=True, text=True)
    if p.returncode:
        print(p.stdout[-2000:], p.stderr[-2000:])
        say(False, "run " + os.path.basename(c[0]))
    return p.stdout


def fingerprints():
    listed = pairs(ROOT + "/checksums/SHA256SUMS")
    wrong = [f for h, f in listed if not os.path.exists(ROOT + "/" + f) or sha(read(ROOT + "/" + f)) != h]
    say(not wrong and bool(listed), "published files", "%d files" % len(listed) + (", wrong: %s" % wrong if wrong else ""))
    orig, wrong = {}, []
    for l in read(ROOT + "/checksums/originals.tsv").decode("utf-8").splitlines()[1:]:
        pub, label, before, after, kind = l.split("\t")
        orig[label] = (pub, before, kind)
        if sha(plain(ROOT + "/" + pub)) != after or (kind == "verbatim") != (before == after):
            wrong.append(pub)
    say(not wrong, "published copies", "%d files made from an original" % len(orig) + (", wrong: %s" % wrong if wrong else ""))
    for name, gel, prefix, other in (("main protocol", "frozen/GEL.txt", "", ()), ("single-piece protocol", "single-piece/GEL.txt", "single-piece/", ("../" + MAIN + "/",))):
        n, cleaned, wrong = 0, [], []
        for h, f in pairs(ROOT + "/" + gel):
            label = f[len(other[0]):] if other and f.startswith(other[0]) else prefix + f
            pub, before, kind = orig.get(label, ("", "", ""))
            n += 1
            if before != h:
                wrong.append(f)
            elif kind != "verbatim":
                cleaned.append(f)
        say(not wrong, "frozen list, " + name, "%d files, %d unchanged, %d cleaned: %s" % (n, n - len(cleaned), len(cleaned), ", ".join(cleaned)) if not wrong else str(wrong))
    print("     For a cleaned file, only the fingerprint of the original is compared: you cannot check the original yourself.")
    for name, f, prefix in (("main results", "frozen/resultats.sha256", ""), ("main outputs", "frozen/brut.sha256", ""), ("single-piece results", "single-piece/resultats.sha256", "single-piece/"), ("single-piece outputs", "single-piece/brut.sha256", "single-piece/")):
        say(all(orig[prefix + g][1] == h for h, g in pairs(ROOT + "/" + f)), "list of the time, " + name)
    d = {x["fichier"]: x["sha256"] for x in json.loads(read(ROOT + "/frozen/fleurs/archives/telechargement.json"))["fichiers"]}
    refs = sorted(os.listdir(ROOT + "/fleurs-texts/references"))
    say(len(refs) == 10 and all(sha(plain(ROOT + "/fleurs-texts/references/%s/test.tsv.gz" % r)) == d[r + "/test.tsv"] for r in refs), "FLEURS references", "10 files, unchanged since the download")


def tree(T):
    """Puts the files back where the frozen programs expect them."""
    a, b = T + "/resultats/" + MAIN, T + "/resultats/" + SINGLE

    def put(src, dst):
        for d, _, fs in os.walk(ROOT + "/" + src):
            for f in fs:
                p = os.path.join(d, f)
                q = os.path.join(dst, os.path.relpath(p, ROOT + "/" + src))
                os.makedirs(os.path.dirname(q), exist_ok=True)
                with open(q[:-3] if q.endswith(".gz") else q, "wb") as h:
                    h.write(plain(p))
    put("frozen", a)
    put("fleurs-texts/references", a + "/fleurs/archives")
    put("exploration", a + "/exploration")
    put("single-piece", b)
    os.makedirs(a + "/brut"), os.makedirs(b + "/brut")
    for f in os.listdir(ROOT + "/fleurs-texts/outputs"):
        name = f[:-3]
        q = b + "/brut/" + name.removeprefix("un-seul-morceau-") if name.startswith("un-seul-morceau-") else a + "/brut/" + name
        with open(q, "wb") as h:
            h.write(plain(ROOT + "/fleurs-texts/outputs/" + f))
    shutil.copy(ROOT + "/results/json/resultats.json", a)
    shutil.copy(ROOT + "/results/json/resultats-un-seul-morceau.json", b + "/resultats.json")
    return a, b


def second(T, a, env):
    w = T + "/second"
    refs, outs = [], []
    codes = {"fr": "fr_fr", "en": "en_us", "de": "de_de", "es": "es_419", "it": "it_it", "nl": "nl_nl", "pl": "pl_pl", "pt-BR": "pt_br", "ru": "ru_ru", "uk": "uk_ua"}
    for l, d in codes.items():
        for x in read(a + "/fleurs/archives/%s/test.tsv" % d).decode("utf-8").split("\n"):
            if x:
                c = x.rstrip("\r").split("\t")
                refs.append({"id": l + "_" + c[1][:-4], "langue": l, "phrase": c[0], "reference": c[2], "reference_sans_ponctuation": c[3]})
    for l in read(a + "/brut/principal.jsonl").decode("utf-8").splitlines():
        x = json.loads(l)
        outs.append({k: x.get(k) or "" for k in ("id", "langue", "modele", "texte")})
    yo = lambda x: {k: v.replace("ё", "е").replace("Ё", "Е") if k in ("reference", "reference_sans_ponctuation", "texte") else v for k, v in x.items()}
    for d, out, keep, published in (("entree", "sortie", lambda x: x, "resultat.json"), ("russe", "russe", yo, "resultat-russe-e.json")):
        os.makedirs(w + "/" + d, exist_ok=True), os.makedirs(w + "/" + out, exist_ok=True)
        for name, rows in (("references", refs), ("sorties", outs)):
            with open(w + "/%s/%s.jsonl" % (d, name), "w", encoding="utf-8") as h:
                h.writelines(json.dumps(keep(x), ensure_ascii=False) + "\n" for x in rows if d == "entree" or x["langue"] == "ru")
        run(ROOT + "/second-count/compter.py", w + "/%s/references.jsonl" % d, w + "/%s/sorties.jsonl" % d, w + "/%s/resultat.json" % out, env=env)
        compare("second count, " + published, w + "/%s/resultat.json" % out, ROOT + "/second-count/" + published)
    run(ROOT + "/second-count/tirages.py", env=dict(env, SECOND_COUNT=w))
    compare("second count, intervals", w + "/tirages.json", ROOT + "/second-count/tirages.json")


if __name__ == "__main__":
    t0 = time.time()
    import numpy
    print("Python %s, numpy %s" % (sys.version.split()[0], numpy.__version__))
    fingerprints()
    with tempfile.TemporaryDirectory() as T:
        T = os.path.realpath(T)
        a, b = tree(T)
        env, J = {"SOUFFLE_QA_AUDIO": T, "SOUFFLE_BENCHMARK": T}, ROOT + "/results/json/"
        os.makedirs(T + "/json"), os.makedirs(T + "/tables")
        for name, args in (("principal", ()), ("niveau-brut", ("en", "fr"))):
            old = [json.loads(l) for l in read(a + "/plan-%s.jsonl" % name).splitlines()]
            run(a + "/scripts/plan3.py", name, *args, env=env)
            new = [json.loads(l) for l in read(a + "/plan-%s.jsonl" % name).splitlines()]
            for x in new:
                x["fichier"] = os.path.relpath(x["fichier"], a)
            say(new == old, "plan " + name, "%d lines, rebuilt in the same order" % len(new))
        run(a + "/scripts/test_regles3.py", env=env)
        run(a + "/scripts/calcul3.py", "essai", env=env)
        run(a + "/scripts/calcul3.py", a + "/brut/principal.jsonl", T + "/json/resultats.json", env=env)
        compare("resultats.json", T + "/json/resultats.json", J + "resultats.json")
        run(a + "/scripts/calcul3.py", "niveau-brut", a + "/brut/principal.jsonl", a + "/brut/niveau-brut.jsonl", T + "/json/resultats-niveau-brut.json", env=env)
        compare("resultats-niveau-brut.json", T + "/json/resultats-niveau-brut.json", J + "resultats-niveau-brut.json")
        run(b + "/scripts/calcul.py", T + "/json/resultats-un-seul-morceau.json", env=env)
        compare("resultats-un-seul-morceau.json", T + "/json/resultats-un-seul-morceau.json", J + "resultats-un-seul-morceau.json")
        for c, n in (("controle", 180), ("temoin", 300)):
            out = run(b + "/scripts/controle.py", c, env=env)
            say("différents : 0" in out and sum(map(int, re.findall(r": (\d+)[,}]", out.splitlines()[0]))) == n, "trial app, " + c, "%d texts equal to those of the main study" % n)
        with open(T + "/json/exploratory.json", "w", encoding="utf-8") as h:
            h.write(run(a + "/exploration/fleurs-exploratory.py", a, b, env=env))
        compare("exploratory.json", T + "/json/exploratory.json", J + "exploratory.json")
        run(ROOT + "/tools/make_tables.py", T + "/json", ROOT + "/second-count", T + "/tables", env=env)
        for n in sorted(os.listdir(T + "/tables")):
            say(read(T + "/tables/" + n) == read(ROOT + "/results/" + n), "table results/" + n)
        if "--second" in sys.argv:
            second(T, a, env)
    print("Everything matches (%d s)." % (time.time() - t0) if not BAD else "PROBLEMS: " + ", ".join(BAD))
    sys.exit(bool(BAD))
