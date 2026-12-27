"""Prépare et contrôle les sons du petit jeu, sans réseau ni crédit. Ne modifie rien hors de petit-jeu/.

python3 -B preparer.py wav          originaux/* -> wav/*.wav (24 kHz, mono, 16 bits, RMS 0,05, 0,3 s et 0,7 s de silence)
python3 -B preparer.py controle     mesures techniques -> controle-technique.json
python3 -B preparer.py variantes    sons à -30 dB et bruit rose à 10 dB sous la voix
Saute ce qui existe déjà.
"""
import json, os, statistics as st, sys, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np
BANQUE = os.environ.get("BANQUE", os.environ["SOUFFLE_QA_AUDIO"])
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(BANQUE, "scripts"))
import audio as a

FILS = int(os.environ.get("FILS", 8))
JEU = os.environ.get("JEU", os.path.join(BANQUE, "petit-jeu"))


def plan(nom):
    return [json.loads(l) for l in open(os.path.join(JEU, nom), encoding="utf-8")]


def original(x):
    """MP3 créé seul, ou WAV découpé dans une création groupée."""
    f = os.path.join(JEU, "originaux", x["langue"], x["cle"])
    return f + ".wav" if os.path.exists(f + ".wav") else f + ".mp3"


def poser(fichier, x):
    os.makedirs(os.path.dirname(fichier), exist_ok=True)
    partiel = fichier[:-4] + ".partiel.wav"
    a.write(partiel, x)
    os.replace(partiel, fichier)


def faire_wav(x):
    if os.path.exists(x["fichier"]) or not os.path.exists(original(x)):
        return 0
    s = a.set_rms(a.read(original(x)), 0.05)
    poser(x["fichier"], np.concatenate([a.silence(300), s, a.silence(700)]))
    return 1


def faire_variante(x):
    propre = os.path.join(JEU, "wav", x["langue"], x["cle"] + ".wav")
    if os.path.exists(x["fichier"]) or not os.path.exists(propre):
        return 0
    s = a.read(propre)
    if x["id"].endswith("__bas"):
        poser(x["fichier"], s * 10 ** (-30 / 20))
    else:
        b = a.noise("rose", len(s))
        poser(x["fichier"], s + b * (a.speech_rms(s) / 10 ** (10 / 20) / np.sqrt(np.mean(b ** 2))))
    return 1


def controle():
    out = {}
    lignes = [x for x in plan("plan-propre.jsonl") if os.path.exists(x["fichier"])]
    with ThreadPoolExecutor(FILS) as p:
        mes = list(p.map(lambda x: (x, a.analyse(x["fichier"]), a.analyse(original(x))), lignes))
    for x, w, o in mes:
        with wave.open(x["fichier"]) as f:
            fmt = (f.getframerate(), f.getnchannels(), f.getsampwidth())
        parole = w["duree_s"] - (w["silence_debut_ms"] + w["silence_fin_ms"]) / 1000
        out[x["id"]] = {"format": fmt, "duree_s": w["duree_s"], "parole_s": round(parole, 2), "rms": w["rms_parole"], "crete": w["crete"],
                        "ecretes_origine": o["ecretes"], "silence_debut_ms": w["silence_debut_ms"], "silence_fin_ms": w["silence_fin_ms"],
                        "pause_max_ms": max(w["pauses_ms"] or [0]), "car_s": round(len(x["texte"]) / max(parole, .01), 1), "signes": []}
    groupes = {}
    for x, _, _ in mes:
        groupes.setdefault((x["langue"], x["voix"], len(x["texte"]) > 60), []).append(out[x["id"]]["car_s"])
    for x, _, _ in mes:
        r, g = out[x["id"]], groupes[x["langue"], x["voix"], len(x["texte"]) > 60]
        m = st.median(g)
        s = r["signes"]
        if r["format"] != (24000, 1, 2): s.append("format")
        if r["ecretes_origine"] > 0: s.append("saturation dans l'original")
        if abs(r["rms"] - 0.05) > 0.004: s.append("niveau")
        if r["silence_debut_ms"] > 1500 or r["silence_fin_ms"] > 2500: s.append("long silence au bord")
        if r["pause_max_ms"] > 1500: s.append("longue pause")
        if r["parole_s"] < 0.3: s.append("presque vide")
        if len(g) >= 8 and r["car_s"] > 1.6 * m: s.append("trop rapide, texte peut-être coupé")
        if len(g) >= 8 and r["car_s"] < 0.55 * m: s.append("trop lent, ajout ou pause possible")
    json.dump(out, open(os.path.join(JEU, "controle-technique.json"), "w"), ensure_ascii=False, indent=1)
    sig = {i: r["signes"] for i, r in out.items() if r["signes"]}
    print(len(out), "sons,", round(sum(r["duree_s"] for r in out.values()) / 60, 1), "minutes,", len(sig), "signalés")
    for i, s in sig.items():
        print(i, "; ".join(s), {k: out[i][k] for k in ("parole_s", "car_s", "crete", "ecretes_origine", "pause_max_ms", "silence_debut_ms", "silence_fin_ms", "rms")})


if __name__ == "__main__":
    if sys.argv[1] == "controle":
        controle()
    else:
        f, p = (faire_wav, plan("plan-propre.jsonl")) if sys.argv[1] == "wav" else (faire_variante, plan("plan-variantes.jsonl"))
        with ThreadPoolExecutor(FILS) as ex:
            print(sum(ex.map(f, p)), "fichiers créés")
