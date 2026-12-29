"""Builds the published copies of the FLEURS study from the private working folders. Reads only, writes only under --out.

python3 -B tools/clean.py --main DIR --single DIR --second DIR --site DIR --cuts FILE --name NAME --out DIR

Kinds of file, as written in checksums/originals.tsv:
  verbatim   byte for byte the original
  text       fixed replacements only (paths, first name, clock times of the freeze lists), and in the main protocol
             three notes on organisation removed by hand, each marked in place. FILE lists them and is not published
  fields     only the listed fields are kept, everything else is dropped
"""
import argparse, gzip, hashlib, io, json, os, re

DASH = chr(0x2014)
p = argparse.ArgumentParser()
for x in ("main", "single", "second", "site", "cuts", "name", "out"):
    p.add_argument("--" + x, required=True)
A = p.parse_args()
CUTS = json.load(open(A.cuts, encoding="utf-8"))
HOME = r"/Users/[^/\s\"']+"
ROWS = []


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(f):
    with open(f, "rb") as h:
        return h.read()


def put(dst, data, label, original, kind):
    f = os.path.join(A.out, dst)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    out = data
    if dst.endswith(".gz"):
        b = io.BytesIO()
        with gzip.GzipFile(filename="", mode="wb", fileobj=b, mtime=0) as z:
            z.write(data)
        out = b.getvalue()
    with open(f, "wb") as h:
        h.write(out)
    ROWS.append((dst, label, original, sha(data), kind))


def text(s, ext):
    if ext == ".py":
        for folder, var in (("souffle-benchmark", "SOUFFLE_BENCHMARK"), ("souffle-qa-audio", "SOUFFLE_QA_AUDIO")):
            s = re.sub("([\"'])" + HOME + "/Projects/" + folder + r"\1", 'os.environ["' + var + '"]', s)
            s = re.sub("([\"'])" + HOME + "/Projects/" + folder + "/", lambda m: 'os.environ["' + var + '"] + ' + m[1] + "/", s)
        s = re.sub(r"'/private/tmp/[^']*/recalcul'", 'os.environ["SECOND_COUNT"]', s)
        s = re.sub(r"'/private/tmp/[^']*/([^'/]+)'", r"'\1'", s)
        if "os.environ" in s and not re.search(r"^import [^;\n]*\bos\b", s, re.M):
            s = re.sub(r"^import ", "import os, ", s, count=1, flags=re.M)
    s = re.sub(HOME + "/Projects/", "", s)
    s = re.sub(r"(~|\$HOME)/Library/Caches/[\w-]+/souffle/heavy\.lock", r"\1/Library/Caches/souffle-bench/heavy.lock", s)
    s = re.sub(r"(^|[.!?] |\| |\*\*)" + A.name + r"\b", lambda m: m[1] + "L'auteur", s, flags=re.M)
    s = re.sub(r"à " + A.name + r"\b", "à l'auteur", s)
    return re.sub(r"\b" + A.name + r"\b", "l'auteur", s)


def copy(root, src, dst, label=""):
    b = read(os.path.join(root, src))
    s = b.decode("utf-8")
    if root == A.main:
        for old, new in CUTS.get(src, []):
            assert s.count(old) == 1, ("passage to remove", src, old[:40])
            s = s.replace(old, new)
    if os.path.basename(src).startswith("GEL"):
        s = re.sub(r"(\d{4}-\d\d-\d\d) \d\d:\d\d:\d\d( [A-Z]{3,4})?", r"\1 [heure retirée]", s)
    c = text(s, os.path.splitext(src)[1]).encode("utf-8")
    put(dst, c, label + src, sha(b), "verbatim" if b == c else "text")


def lines(root, src, dst, keep, label=""):
    """JSON lines. Same values for the kept fields. The long dash some models write is stored as an escape sequence."""
    b, out = read(os.path.join(root, src)), []
    for l in b.decode("utf-8").splitlines():
        x = json.loads(l)
        y = {k: x[k] for k in keep if k in x}
        if "fichier" in y:
            y["fichier"] = re.sub("^" + HOME + "/Projects/souffle-qa-audio/resultats/2026-12-27-fleurs-etude3/", "", y["fichier"])
            y["fichier"] = re.sub("^" + HOME + "/Projects/souffle-qa-audio/", "../", y["fichier"])
            assert not y["fichier"].startswith("/"), y["fichier"]
        z = json.dumps(y, ensure_ascii=False).replace(DASH, "\\u%04x" % ord(DASH))
        assert json.loads(z) == y
        out.append(z)
    put(dst, ("\n".join(out) + "\n").encode("utf-8"), label + src, sha(b), "fields")


# ---------------------------------------------------------------- frozen files of the main study

M = A.main
OUTPUT = ["id", "langue", "modele", "passe", "voie", "condition", "texte", "erreur", "code", "audio_s", "ms_total", "journal"]
PLAN = ["id", "langue", "modele", "fichier", "duree_s", "condition"]
for f in ("GEL.txt", "PROTOCOLE.md", "description-jeu.json", "empreintes-modeles.txt", "empreintes-programmes.txt", "brut.sha256", "resultats.sha256",
          "fleurs/archives/telechargement.json", "fleurs/sons/extraction.json"):
    copy(M, f, "frozen/" + f)
for f in sorted(os.listdir(M + "/scripts")):
    if f.endswith(".py"):
        copy(M, "scripts/" + f, "frozen/scripts/" + f)
for f in ("sons-prepares.json", "sons-prepares.sha256"):
    copy(M, f, "frozen/" + f + ".gz")
for f in ("plan-principal.jsonl", "plan-niveau-brut.jsonl", "essai/plan.jsonl"):
    lines(M, f, "frozen/" + f + ".gz", PLAN)
lines(M, "essai/brut.jsonl", "frozen/essai/brut.jsonl.gz", OUTPUT)

# ---------------------------------------------------------------- texts from FLEURS: references and outputs

for d in sorted(os.listdir(M + "/fleurs/archives")):
    if os.path.isdir(M + "/fleurs/archives/" + d):
        b = read(M + "/fleurs/archives/" + d + "/test.tsv")
        put("fleurs-texts/references/" + d + "/test.tsv.gz", b, "fleurs/archives/" + d + "/test.tsv", sha(b), "verbatim")
for f in ("principal", "niveau-brut"):
    lines(M, "brut/" + f + ".jsonl", "fleurs-texts/outputs/" + f + ".jsonl.gz", OUTPUT)

# ---------------------------------------------------------------- results and exploratory programs

for f in ("resultats.json", "resultats-niveau-brut.json"):
    copy(M, f, "results/json/" + f)
for f in sorted(os.listdir(M + "/exploration")):
    if f.endswith((".py", ".md")):
        copy(M, "exploration/" + f, "exploration/" + f)
for f in ("fleurs-exploratory.py", "fleurs-published.json"):
    copy(A.site, "scripts/" + f, "exploration/" + f, "site/")

# ---------------------------------------------------------------- single-piece test

S, L = A.single, "single-piece/"
for f in ("GEL.txt", "GEL-APP.txt", "PROTOCOLE.md", "ECARTS.md", "essai.diff", "brut.sha256", "resultats.sha256", "exploration/regarder.py"):
    copy(S, f, L + f, L)
for f in sorted(os.listdir(S + "/scripts")):
    if f.endswith((".py", ".sh")):
        copy(S, "scripts/" + f, L + "scripts/" + f, L)
copy(S, "resultats.json", "results/json/resultats-un-seul-morceau.json", L)
for f in ("plan-principal.jsonl", "plan-controle.jsonl"):
    lines(S, f, L + f + ".gz", PLAN, L)
for f in ("principal", "controle"):
    lines(S, "brut/" + f + ".jsonl", "fleurs-texts/outputs/un-seul-morceau-" + f + ".jsonl.gz", OUTPUT, L)

# ---------------------------------------------------------------- second count of the main rule

for f in ("compter.py", "test_compter.py", "CHOIX.md", "REGLES.md", "resultat.json", "resultat-russe-e.json", "tirages.py", "tirages.json"):
    copy(A.second, f, "second-count/" + f, "second-count/")

os.makedirs(A.out + "/checksums", exist_ok=True)
with open(A.out + "/checksums/originals.tsv", "w", encoding="utf-8", newline="\n") as f:
    f.write("published file\toriginal\tsha256 of the original\tsha256 of the published copy (uncompressed)\tkind\n")
    for r in ROWS:
        f.write("\t".join(r) + "\n")
print(len(ROWS), "files written:", {k: sum(r[4] == k for r in ROWS) for k in ("verbatim", "text", "fields")})
