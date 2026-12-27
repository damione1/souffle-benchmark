"""Builds the published copies from the private working folders. Reads only, writes only under --out.

python3 -B tools/clean.py --benchmark DIR --qa DIR --study DIR --verification DIR --bench-tool DIR --name NAME --out DIR

Three kinds of file:
  verbatim   byte for byte the original
  text       fixed replacements only (paths, first name, internal ticket numbers, wording for automated tools)
  fields     only the listed fields are kept, everything else is dropped
checksums/originals.tsv gives, for each file, the sha256 of the original and of the published copy, before compression.
"""
import argparse, glob, gzip, hashlib, io, json, os, re

DASH = chr(0x2014)
p = argparse.ArgumentParser()
for x in ("benchmark", "qa", "study", "verification", "bench-tool", "out"):
    p.add_argument("--" + x, required=True)
p.add_argument("--name", required=True, help="first name to replace by \"the author\"")
A = p.parse_args()
ROWS = []


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(f):
    with open(f, "rb") as h:
        return h.read()


def put(dst, data, src_label, original, how, gz=False):
    f = os.path.join(A.out, dst)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    out = data
    if gz:
        b = io.BytesIO()
        with gzip.GzipFile(filename="", mode="wb", fileobj=b, mtime=0) as z:
            z.write(data)
        out = b.getvalue()
    with open(f, "wb") as h:
        h.write(out)
    ROWS.append((dst, src_label, original, sha(data), how))


# ---------------------------------------------------------------- text rules

HOME = r"/Users/[^/\s\"']+"


def text(s, ext):
    env = {"souffle-benchmark": "SOUFFLE_BENCHMARK", "souffle-qa-audio": "SOUFFLE_QA_AUDIO"}
    for folder, var in env.items():
        if ext == ".py":
            s = re.sub("([\"'])" + HOME + "/Projects/" + folder + r"\1", 'os.environ["' + var + '"]', s)
            s = re.sub("([\"'])" + HOME + "/Projects/" + folder + "/", lambda m: 'os.environ["' + var + '"] + ' + m[1] + "/", s)
        if ext == ".sh":
            s = re.sub(HOME + "/Projects/" + folder, "$" + var, s)
    if "os.environ" in s and ext == ".py" and not re.search(r"^import .*\bos\b", s, re.M):
        s = s.replace("import ", "import os, ", 1)
    if ext == ".toml":
        s = re.sub('"' + HOME + r'/Projects/[^"]+/app"', '"../../../souffle/app"', s)
    s = re.sub(HOME + "/Library", "~/Library", s)
    s = re.sub(HOME + "/Projects/souffle-benchmark-verification/v1", ".", s)
    s = re.sub(HOME + "/Projects/", "", s)
    s = re.sub(r"~/Library/Caches/[\w-]+/souffle/heavy\.lock", "~/Library/Caches/souffle-bench/heavy.lock", s)
    s = s.replace(A.name.lower() + "_inchangee", "auteur_inchangee")
    s = re.sub(r"(^|[.!?] |\| |\*\*)" + A.name + r"\b", lambda m: m[1] + "L'auteur", s, flags=re.M)
    s = re.sub(r"\b" + A.name + r"\b", "l'auteur", s)
    s = re.sub(r"\bl'agent\b", "l'outil automatique", s)
    s = re.sub(r"\bagent\b", "outil automatique", s)
    s = re.sub(r"\bSOU-\d+\b", "ticket interne", s)
    return s


def verbatim(src, dst, label):
    b = read(src)
    put(dst, b, label, sha(b), "verbatim")


def cleaned(src, dst, label):
    b = read(src)
    c = text(b.decode("utf-8"), os.path.splitext(src)[1]).encode("utf-8")
    put(dst, c, label, sha(b), "verbatim" if b == c else "text")


# ---------------------------------------------------------------- frozen tree

B, Q, E = A.benchmark, A.qa, A.study
GEL = read(B + "/GEL.txt").decode("utf-8")
frozen = {}
for line in GEL.splitlines():
    h, _, f = line.partition("  ")
    if re.fullmatch(r"[0-9a-f]{64}", h):
        frozen["petit-jeu/" + os.path.basename(f) if f.startswith("/") else f] = (h, f if f.startswith("/") else os.path.join(B, f))
assert len(frozen) == 20
for rel, (h, src) in frozen.items():
    assert sha(read(src)) == h, ("frozen file changed", rel)
    if rel.startswith("petit-jeu/plan-"):
        out = []
        for l in read(src).decode("utf-8").splitlines():
            x = json.loads(l)
            x["fichier"] = x["fichier"].split("/petit-jeu/")[1]
            out.append(json.dumps(x, ensure_ascii=False))
        put("frozen/" + rel, ("\n".join(out) + "\n").encode("utf-8"), rel, h, "fields")
    else:
        verbatim(src, "frozen/" + rel, rel)
        assert ROWS[-1][3] == h
cleaned_gel = re.sub(HOME + r"/Projects/souffle-qa-audio/", "", GEL)
put("frozen/GEL.txt", cleaned_gel.encode("utf-8"), "GEL.txt", sha(GEL.encode("utf-8")), "text")
verbatim(B + "/scripts/secondaires.py", "frozen/scripts/secondaires.py", "scripts/secondaires.py")
verbatim(E + "/empreintes-phase-b.txt", "frozen/empreintes-phase-b.txt", "study/empreintes-phase-b.txt")
verbatim(E + "/empreintes-precision.txt", "frozen/empreintes-precision.txt", "study/empreintes-precision.txt")
cleaned(E + "/ECARTS.md", "deviations/ECARTS.md", "study/ECARTS.md")

# ---------------------------------------------------------------- model outputs

KEEP = ["id", "modele", "passe", "voie", "serie", "langue_imposee", "langues", "texte", "erreur", "code", "audio_s", "ms_total"]
raw = dict(l.split("  ")[::-1] for l in read(E + "/empreintes-phase-b.txt").decode().splitlines() if re.match(r"[0-9a-f]{64}  ", l))
assert len(raw) == 8
for name, h in raw.items():
    b = read(E + "/phase-b/brut/" + name)
    assert sha(b) == h, ("raw file changed", name)
    out = []
    for l in b.decode("utf-8").splitlines():
        x = json.loads(l)
        y = {k: x[k] for k in KEEP if k in x}
        # Same JSON value, but the long dash some models write is stored as an escape sequence.
        z = json.dumps(y, ensure_ascii=False).replace(DASH, "\\u%04x" % ord(DASH))
        assert json.loads(z) == y
        out.append(z)
    put("data/outputs/" + name + ".gz", ("\n".join(out) + "\n").encode("utf-8"), "study/phase-b/brut/" + name, h, "fields", gz=True)

cleaned(E + "/journal/ecritures-oubliees.json", "data/ecritures-oubliees.json", "study/journal/ecritures-oubliees.json")
cleaned(E + "/journal/integrite-phase-b.txt", "data/integrite-phase-b.txt", "study/journal/integrite-phase-b.txt")

# ---------------------------------------------------------------- sounds: no audio, no request identifier, no credit

b = read(Q + "/petit-jeu/manifeste.json")
cols = ["id", "langue", "phrase", "voix", "duree_s", "creation", "groupe", "position", "taille_groupe", "coupe_debut_s", "coupe_fin_s", "sha256", "original_sha256", "signes_techniques"]
rows = ["\t".join(cols)]
for x in json.loads(b)["sons"]:
    if "creation" in x:
        rows.append("\t".join("; ".join(x[c]) if c == "signes_techniques" else "" if x.get(c) is None else str(x[c]) for c in cols))
assert len(rows) == 1641
put("data/sounds.tsv", ("\n".join(rows) + "\n").encode("utf-8"), "petit-jeu/manifeste.json", sha(b), "fields")

# ---------------------------------------------------------------- memory: light records

MAC = ("pression", "secteur", "swapouts", "comprimee_occupe")
STATE = ("n", "empreinte_mediane", "empreinte_min", "empreinte_max", "rss_mediane", "enfants_mediane", "pic_depuis_lancement", "lecture_avant_footprint",
         "footprint_octets", "pic_phase", "empreinte_apres", "fini", "pic_avec_reecriture", "empreinte_fin")
TOP = ("modele", "genre", "condition", "bloc", "rang", "erreur", "interrompu", "son", "mode", "attendu_octets", "pic_chargement", "charge_a_s", "fermeture",
       "pic_transcription", "pic_total", "pic_time_l", "rss_max_time_l", "footprint_octets", "presse_papiers_remis", "micro", "reecriture_demandee", "libere_apres_s")
READING = ("empreinte", "pic", "pic_phase", "rss")


def pick(d, keys):
    return {k: d[k] for k in keys if k in d}


def reclaimable(t):
    """Sum of the "Reclaimable" column of Apple's footprint tool, in bytes."""
    return sum(int(v) for l in t.splitlines() if "TOTAL" not in l for v in re.findall(r"\d+ B\s+\d+ B\s+(\d+) B", l))


def state(e):
    y = pick(e, STATE)
    if "mac" in e:
        y["mac"] = pick(e["mac"], MAC)
    if "footprint_texte" in e:
        y["recuperable_octets"] = reclaimable(e["footprint_texte"])
    for k in ("texte_brut", "texte_final"):
        if k in e:
            y[k] = "[text removed, %d characters]" % len(e[k]) if (e[k] or "").strip() else ""
    if "reecriture" in e:
        q = e["reecriture"]
        y["reecriture"] = pick(q, ("etat", "raison", "style", "fournisseur", "duree_ms")) if isinstance(q, dict) else q
    return y


def light(x):
    y = pick(x, TOP)
    for k in ("mac_avant", "mac_apres", "mac"):
        if k in x:
            y[k] = pick(x[k], MAC)
    if "etats" in x:
        y["etats"] = {k: state(e) for k, e in x["etats"].items()}
    if isinstance(x.get("charge"), dict):
        y["charge"] = state(x["charge"])
    for k in ("avant", "apres"):
        if k in x:
            y[k] = pick(x[k], READING) or pick(x[k], STATE)
    if "enfants" in x:
        assert not x["enfants"]
        y["enfants"] = {}
    if "autres_avant" in x:
        # Process numbers of the author's own app: only "same before and after" is kept.
        y["autres_avant"] = ["other instances, before"]
        y["autres_apres"] = y["autres_avant"] if x["autres_avant"] == x.get("autres_apres") else ["other instances, changed"]
    if "ollama" in x:
        o = x["ollama"]
        z = pick(o, ("pic_app", "rss_pic_app", "libere_apres_s"))
        for k in ("repos_sans_modele", "apres_dictee", "libere"):
            if k in o:
                z[k] = pick(o[k], ("empreinte_mediane", "rss_mediane", "processus"))
                z[k]["api_ps"] = {"models": [pick(m, ("name", "size", "size_vram")) for m in o[k]["api_ps"]["models"]]}
        y["ollama"] = z
    return y


for serie in ("memoire", "dictee", "reecriture"):
    out, h = [], hashlib.sha256()
    for f in sorted(glob.glob(E + "/brut/" + serie + "/*.json")):
        b = read(f)
        h.update((sha(b) + "  " + os.path.basename(f) + "\n").encode())
        x = light(json.loads(b))
        out.append(json.dumps({"fichier": os.path.basename(f), "sha256_original": sha(b), "mesure": x}, ensure_ascii=False))
    put("data/memory/" + serie + ".jsonl", ("\n".join(out) + "\n").encode("utf-8"), "study/brut/%s/ (%d files, sha256 of the list)" % (serie, len(out)), h.hexdigest(), "fields")

# ---------------------------------------------------------------- results, protocols, programs

for n in ("resultats-precision.json", "resultats-secondaires.json", "resultats-precision-descriptions.json", "resultats-precision-erreurs.json",
          "resultats-memoire.json", "resultats-dictee.json", "resultats-reecriture.json"):
    cleaned(E + "/" + n, "results/json/" + n, "study/" + n)
for n in ("PROTOCOLE-MEMOIRE.md", "PROTOCOLE-DICTEE.md", "PROTOCOLE-REECRITURE.md", "GEL-MEMOIRE.txt", "GEL-DICTEE.txt", "GEL-REECRITURE.txt", "plan-memoire.json"):
    verbatim(E + "/" + n, "memory-protocols/" + n, "study/" + n)
for n in ("empreintes-modeles.txt", "empreintes-programmes.txt", "empreinte-modele-ollama.json"):
    cleaned(E + "/" + n, "checksums/tested-files/" + n, "study/" + n)
PROGRAMS = [
    ("sounds", B + "/scripts/", "benchmark/scripts/", "preparer.py decouper.py assembler_lots.py manifeste.py"),
    ("sounds", Q + "/scripts/", "bank/scripts/", "audio.py"),
    ("precision", E + "/scripts/phase_b/", "study/scripts/phase_b/", "commun.py passe1.py serie.py langue_imposee.py nuit.sh"),
    ("precision", B + "/scripts/", "benchmark/scripts/", "a_blanc.py"),
    ("memory", E + "/scripts/", "study/scripts/", "mem.py app_commun.py app_run.py app_dictee.py app_reecriture.py outil_run.py serie_memoire.py serie_dictee.py serie_reecriture.py "
     "plan.py valider_outil.py profil_memoire.sh presse.py jouer_liste.py pause.py analyse_memoire.py analyse_dictee.py analyse_reecriture.py creuser_memoire.py"),
    ("memory", Q + "/scripts/", "bank/scripts/", "jouer.py"),
    ("analysis", E + "/scripts/", "study/scripts/", "precision_descriptions.py precision_erreurs.py integrite_phase_b.py"),
]
for folder, src, label, names in PROGRAMS:
    for n in names.split():
        cleaned(src + n, "programs/%s/%s" % (folder, n), label + n)

for n in ("Cargo.toml", "Cargo.lock", "build.rs", "src/main.rs"):
    cleaned(A.bench_tool + "/" + n, "programs/bench-tool/" + n, "bench-tool/" + n)

W = A.verification
cleaned(W + "/RAPPORT-VERIFICATION.md", "verification/RAPPORT-VERIFICATION.md", "verification/RAPPORT-VERIFICATION.md")
for n in ("GEL-V1.txt", "v1/verif.py", "memoire/memoire.py", "simulation/simulation.py", "simulation/simulation.txt"):
    cleaned(W + "/" + n, "verification/" + os.path.basename(n), "verification/" + n)

os.makedirs(A.out + "/checksums", exist_ok=True)
with open(A.out + "/checksums/originals.tsv", "w", encoding="utf-8") as f:
    f.write("published file\toriginal\tsha256 of the original\tsha256 of the published copy (uncompressed)\tkind\n")
    for r in ROWS:
        f.write("\t".join(r) + "\n")
print(len(ROWS), "files written")
