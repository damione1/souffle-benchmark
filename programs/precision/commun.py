"""Ce que partagent les scripts de mesure du petit jeu. Repris du banc du 24 décembre 2026, sans toucher à l'original.

PLAN : liste des sons (jsonl). LANGUES : codes séparés par des virgules, toutes par défaut.
"""
import contextlib, fcntl, json, os, subprocess, wave

BM = os.environ["SOUFFLE_BENCHMARK"]
RES = os.environ.get("RES", os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "phase-b"))
BANQUE = os.environ["SOUFFLE_QA_AUDIO"]
ETUDE1 = os.path.join(BANQUE, "resultats/2026-12-24-cbeee7b6-banc")
JEU = os.path.join(BANQUE, "petit-jeu")
APP = os.path.join(ETUDE1, "app/Soufflé banc.app/Contents/MacOS/souffle")
OUTIL = os.path.join(ETUDE1, "app/Soufflé banc.app/Contents/MacOS/outil-banc")
VERROU = os.path.expanduser("~/Library/Caches/souffle-bench/heavy.lock")
P, P2 = "com.souffle.desktop.banc", "com.souffle.desktop.banc-v3nouveau"
EURO = {"fr", "en", "mixte", "de", "es", "it", "pt-BR", "nl", "pl", "none"}
TOUT = EURO | {"ru", "uk"}
# étiquette : moteur, modèle, support, profil, langues connues de la banque
MODELES = {
    "whisper-turbo": ("whisper", "turbo", "whisper-rs", P, TOUT),
    "whisper-q5": ("whisper", "turbo-q5", "whisper-rs", P, TOUT),
    "parakeet-ultra": ("parakeet", "parakeet-ultra", "onnx-ort", P, TOUT),
    "parakeet-v3-nouveau": ("parakeet", "parakeet-tdt-0.6b-v3", "onnx-ort", P2, TOUT),
    "nano": ("cohere", "transcribe-2.0-nano", "onnx-ort", P, EURO),
    "gigaam": ("gigaam", "gigaam-v4-e2e-rnnt", "onnx-ort", P, {"ru", "en", "none"}),
    "kyutai-1b": ("kyutai", "stt-1b-en_fr", "candle", P, {"fr", "en", "mixte", "none"}),
    "kyutai-2.6b-en": ("kyutai", "stt-2.6b-en", "candle", P, {"en", "none"}),
}


def env(modele):
    ident = MODELES[modele][3]
    assert ident.startswith("com.souffle.desktop.banc")
    return dict(os.environ, SOUFFLE_APP_IDENTIFIER=ident)


def manifeste():
    return json.load(open(os.path.join(BANQUE, "manifest.json")))["sons"]


def id_son(s):
    return os.path.basename(s["fichier"])[:-4]


def sons(modele=None):
    """Les sons du plan que le modèle connaît, dans l'ordre du plan."""
    garde = set(filter(None, os.environ.get("LANGUES", "").split(",")))
    out = []
    with open(os.environ["PLAN"], encoding="utf-8") as f:
        for x in map(json.loads, f):
            if (not garde or x["langue"] in garde) and (modele is None or x["langue"] in MODELES[modele][4]):
                with wave.open(x["fichier"]) as w:
                    duree = w.getnframes() / w.getframerate()
                out.append({"id": x["id"], "fichier": x["fichier"], "langue": x["langue"], "duree_s": duree, "principal": x["principal"]})
    return out


@contextlib.contextmanager
def verrou():
    veille = subprocess.Popen(["/usr/bin/caffeinate", "-i", "-w", str(os.getpid())])
    f = os.open(VERROU, os.O_RDWR | os.O_CREAT, 0o666)
    try:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield
    finally:
        os.close(f)
        veille.terminate()
        veille.wait()


def lignes(chemin):
    out = []
    if os.path.exists(chemin):
        for l in open(chemin):
            try:
                out.append(json.loads(l))
            except json.JSONDecodeError:
                pass  # ligne coupée par une interruption : le son sera refait
    return out
