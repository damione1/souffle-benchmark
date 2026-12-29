"""Checks every fingerprint, runs the frozen analysis again and compares it with the published results.

python3 -B verify.py            everything
python3 -B verify.py --quick    fingerprints and main result only
python3 -B verify.py --second   everything, plus the separate program of verification/

Needs Python 3.12 and numpy (see requirements.txt). Nothing is downloaded and nothing in this folder is changed.
"""
import gzip, hashlib, json, math, os, re, shutil, subprocess, sys, tempfile, time

sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.abspath(__file__))
F, JS = ROOT + "/frozen", ROOT + "/results/json"
BAD = []


def read(f):
    with open(f, "rb") as h:
        return h.read()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def say(ok, name, detail=""):
    print("OK  " if ok else "FAIL", name, detail, flush=True)
    if not ok:
        BAD.append(name)


def pairs(f):
    return [(m[1], m[2]) for m in re.finditer(r"^([0-9a-f]{64})  (.+)$", read(f).decode("utf-8"), re.M)]


def same(a, b, exact=()):
    """Equal, except tiny float differences. Keys in exact are ignored."""
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) - set(exact) == set(b) - set(exact) and all(same(a[k], b[k]) for k in a if k not in exact)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(same, a, b))
    if isinstance(a, float) or isinstance(b, float):
        return isinstance(a, (int, float)) and isinstance(b, (int, float)) and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-12)
    return a == b


def compare(name, new, ignore=()):
    old = read(JS + "/" + name)
    new = read(new)
    if old == new:
        say(True, name, "identical, byte for byte")
    else:
        say(same(json.loads(old), json.loads(new), ignore), name, "same values" if same(json.loads(old), json.loads(new), ignore) else "DIFFERENT VALUES")


def run(*c, env=None):
    p = subprocess.run([sys.executable, "-B", *c], env=dict(os.environ, **(env or {})), capture_output=True, text=True)
    if p.returncode:
        print(p.stdout[-2000:], p.stderr[-2000:])
        say(False, "run " + os.path.basename(c[0]))
    return p


def fingerprints():
    listed = pairs(ROOT + "/checksums/SHA256SUMS")
    wrong = [f for h, f in listed if not os.path.exists(ROOT + "/" + f) or sha(read(ROOT + "/" + f)) != h]
    present = {os.path.relpath(os.path.join(d, f), ROOT) for d, ds, fs in os.walk(ROOT) if ".git" not in d.split(os.sep) and "__pycache__" not in d and os.path.relpath(d, ROOT).split(os.sep)[0] != "studies" for f in fs}
    extra = present - {f for _, f in listed} - {"checksums/SHA256SUMS", "RESULTS_STATUS.md"}
    say(not wrong and bool(listed), "published files", "%d files" % len(listed) + (", wrong: %s" % wrong if wrong else ""))
    if extra:
        print("note: files not in the list:", sorted(extra)[:10])

    orig = {}
    for l in read(ROOT + "/checksums/originals.tsv").decode("utf-8").splitlines()[1:]:
        pub, _, before, after, kind = l.split("\t")
        b = read(ROOT + "/" + pub)
        orig[pub] = (before, after, kind)
        if sha(gzip.decompress(b) if pub.endswith(".gz") else b) != after:
            say(False, "published copy", pub)
    gel, plans = pairs(F + "/GEL.txt"), 0
    for h, f in gel:
        before, after, kind = orig["frozen/" + f]
        if kind == "verbatim":
            if sha(read(F + "/" + f)) != h:
                say(False, "frozen file", f)
        else:
            plans += 1
            say(before == h, "frozen file, cleaned copy", f + " (only the fingerprint of the original can be compared)")
    say(len(gel) == 20 and plans == 2, "frozen protocol", "%d files, %d unchanged" % (len(gel), len(gel) - plans))
    byname = {}
    for l in read(ROOT + "/checksums/originals.tsv").decode("utf-8").splitlines()[1:]:
        c = l.split("\t")
        if c[0].split("/")[0] in ("programs", "memory-protocols", "verification"):
            byname[os.path.basename(c[0])] = c[2]
    lists = [ROOT + "/memory-protocols/GEL-%s.txt" % x for x in ("MEMOIRE", "DICTEE", "REECRITURE")] + [ROOT + "/verification/GEL-V1.txt"]
    seen = [(os.path.basename(f), h) for g in lists for h, f in pairs(g) if os.path.basename(f) in byname]
    wrong = [f for f, h in seen if byname[f] != h]
    say(not wrong, "memory protocols and programs", "%d original fingerprints equal to their freeze lists" % len(seen) if not wrong else str(wrong))
    texts = [os.path.join(d, f) for d in (ROOT + "/translations", ROOT + "/deviations", ROOT + "/verification") for f in sorted(os.listdir(d)) if f.endswith(".en.md")]
    src = [re.search(r"\[`(.+?)`\]\(.+?\), sha256 `([0-9a-f]{64})`", read(f).decode("utf-8")) for f in texts]
    say(all(m and sha(read(ROOT + "/" + m[1])) == m[2] for m in src), "translations", "%d, each names the French text it was made from" % len(src))
    raw = pairs(F + "/empreintes-phase-b.txt")
    say(len(raw) == 8 and all(orig["data/outputs/" + f + ".gz"][0] == h for h, f in raw), "raw outputs", "original fingerprints as noted before the results were opened")

    sys.path[:0] = [F + "/petit-jeu", F + "/scripts"]
    import regles as r
    lines = lambda n: [json.loads(l) for l in read(F + "/petit-jeu/" + n).decode("utf-8").splitlines()]
    want = [dict(x, id=x["cle"], fichier="wav/%s/%s.wav" % (l, x["cle"])) for l in r.LANGUES for x in r.sons(l)]
    key = lambda x: x["id"]
    say(sorted(lines("plan-propre.jsonl"), key=key) == sorted(want, key=key), "clean plan", "rebuilt from the frozen sentences")
    want = [dict(x, id=x["cle"] + s, fichier="variantes/%s/%s%s.wav" % (l, x["cle"], s)) for l in r.LANGUES for x in r.sons(l) if x["principal"] for s in ("__bas", "__bruit")]
    say(sorted(lines("plan-variantes.jsonl"), key=key) == sorted(want, key=key), "variant plan", "rebuilt from the frozen sentences")


def main_result(T):
    P, S = F + "/petit-jeu/plan-propre.jsonl", F + "/petit-jeu/signales.json"
    run(F + "/scripts/calcul.py", "essai")
    p = run(F + "/scripts/calcul.py", P, T + "/phase-b/brut/propre.jsonl", T + "/resultats-precision.json", S)
    print(p.stdout.replace("à égalité", "not worse by 2 points or more").replace("lignes manquantes", "missing lines").rstrip())
    compare("resultats-precision.json", T + "/resultats-precision.json")


def others(T):
    P, S = F + "/petit-jeu/plan-propre.jsonl", F + "/petit-jeu/signales.json"
    import secondaires as s
    # Its own command line wants the original paths. Same function, same data.
    res = s.tout(P, T + "/phase-b/brut/propre.jsonl", list(json.load(open(S, encoding="utf-8"))), json.load(open(T + "/resultats-precision.json", encoding="utf-8")))
    json.dump(res, open(T + "/resultats-secondaires.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    compare("resultats-secondaires.json", T + "/resultats-secondaires.json", ("empreintes",))

    env = {"SOUFFLE_BENCHMARK": F, "SOUFFLE_QA_AUDIO": T + "/qa"}
    shutil.copytree(F + "/petit-jeu", T + "/qa/petit-jeu")
    os.makedirs(T + "/journal")
    shutil.copy(ROOT + "/data/ecritures-oubliees.json", T + "/journal")
    shutil.copytree(ROOT + "/programs/memory", T + "/scripts")
    for f in os.listdir(ROOT + "/programs/analysis"):
        shutil.copy(ROOT + "/programs/analysis/" + f, T + "/scripts")
    for n in ("descriptions", "erreurs"):
        run(T + "/scripts/precision_%s.py" % n, env=env)
        compare("resultats-precision-%s.json" % n, T + "/resultats-precision-%s.json" % n)

    for serie in ("memoire", "dictee", "reecriture"):
        os.makedirs(T + "/brut/" + serie)
        for l in open(ROOT + "/data/memory/%s.jsonl" % serie, encoding="utf-8"):
            x = json.loads(l)
            json.dump(x["mesure"], open(T + "/brut/%s/%s" % (serie, x["fichier"]), "w", encoding="utf-8"), ensure_ascii=False)
    for serie in ("memoire", "dictee", "reecriture"):
        run(T + "/scripts/analyse_%s.py" % serie, env=env)
        compare("resultats-%s.json" % serie, T + "/resultats-%s.json" % serie)

    os.makedirs(T + "/tables")
    run(ROOT + "/tools/make_tables.py", T, T + "/tables")
    for n in sorted(os.listdir(T + "/tables")):
        say(read(T + "/tables/" + n) == read(ROOT + "/results/" + n), "table results/" + n)


def second(T):
    """The program written separately, on the same raw outputs. Its outputs were frozen before it saw the results."""
    qa = T + "/second"
    shutil.copytree(F + "/petit-jeu", qa + "/petit-jeu")
    shutil.copytree(T + "/phase-b/brut", qa + "/resultats/2026-12-25-cbeee7b6-etude2/phase-b/brut")
    shutil.copy(ROOT + "/verification/verif.py", qa)
    run(qa + "/verif.py", env={"SOUFFLE_BENCHMARK": F, "SOUFFLE_QA_AUDIO": qa})
    for h, f in pairs(ROOT + "/verification/GEL-V1.txt"):
        if f in ("sorties-v1.json", "phrases-v1.tsv"):
            print("note:", f, "identical to the frozen output" if sha(read(qa + "/" + f)) == h else "not identical, byte for byte, to the frozen output")
    mine = json.load(open(qa + "/sorties-v1.json", encoding="utf-8"))["principale"]
    pub = json.load(open(JS + "/resultats-precision.json", encoding="utf-8"))["langues"]
    say(all((mine[l]["mot"], mine[l]["choix"]) == (pub[l]["decision"]["conclusion"], pub[l]["decision"]["choix"]) for l in pub), "second program", "same decision in %d languages" % len(pub))


if __name__ == "__main__":
    t0 = time.time()
    import numpy
    print("Python %s, numpy %s" % (sys.version.split()[0], numpy.__version__))
    fingerprints()
    with tempfile.TemporaryDirectory() as T:
        os.makedirs(T + "/phase-b/brut")
        for f in os.listdir(ROOT + "/data/outputs"):
            with open(T + "/phase-b/brut/" + f[:-3], "wb") as h:
                h.write(gzip.decompress(read(ROOT + "/data/outputs/" + f)))
        main_result(T)
        if "--quick" not in sys.argv:
            others(T)
        if "--second" in sys.argv:
            second(T)
    print("Everything matches (%d s)." % (time.time() - t0) if not BAD else "PROBLEMS: " + ", ".join(BAD))
    print(read(ROOT + "/RESULTS_STATUS.md").decode("utf-8").splitlines()[0])
    sys.exit(bool(BAD))
