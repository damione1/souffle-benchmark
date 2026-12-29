"""Met chaque son au niveau de l'étude 2 : parole à 0,05 RMS, crête sous 0,98, WAV mono 16 kHz 16 bits. Un seul gain par son.

Rien n'est coupé, filtré ni ajouté. La règle est celle de souffle-qa-audio/scripts/audio.py, à 16 kHz.
python3 -I -B preparer_sons.py plan          prépare tout FLEURS : sons-prepares/, sons-prepares.json, sons-prepares.sha256
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hashlib, json, os, struct, sys
import numpy as np
import fleurs as F

CIBLE, CRETE, HZ = 0.05, 0.98, 16000
SORTIE = os.path.join(F.D, "fleurs", "sons-prepares")


def lire(chemin):
    hz, voies, bits, fmt, data = F.lire_wav(chemin)
    assert (hz, voies) == (HZ, 1) and (fmt, bits) in ((3, 32), (1, 16)), (chemin, hz, voies, bits, fmt)
    return np.frombuffer(data, "<f4").astype(float) if fmt == 3 else np.frombuffer(data, "<i2") / 32767


def rms_parole(x):
    f = np.sqrt((x[:len(x) // 320 * 320].reshape(-1, 320) ** 2).mean(1))
    return float(np.sqrt((f[f > 0.06 * f.max()] ** 2).mean())) if len(f) and f.max() > 0 else 0.0


def gain(x):
    r = rms_parole(x)
    g = CIBLE / r if r else 1.0
    return min(g, CRETE / float(abs(x).max())) if len(x) and abs(x).max() > 0 else g


def ecrire(chemin, x, flottant=False):
    d = x.astype("<f4").tobytes() if flottant else np.round(x * 32767).astype("<i2").tobytes()
    o = 4 if flottant else 2
    t = b"RIFF" + struct.pack("<I", 36 + len(d)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 3 if flottant else 1, 1, HZ, HZ * o, o, 8 * o) + b"data" + struct.pack("<I", len(d))
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin + ".partiel", "wb") as f: f.write(t + d)
    os.replace(chemin + ".partiel", chemin)


def tout():
    bilan = []
    for l in F.LANGUES:
        for s in F.lignes(l):
            x = lire(F.chemin_son(l, s["fichier"])); g = gain(x)
            c = os.path.join(SORTIE, l, s["id"] + ".wav")
            ecrire(c, x * g)
            bilan.append({"id": s["id"], "gain_db": round(20 * float(np.log10(g)), 2), "rms_avant": round(rms_parole(x), 5), "rms_apres": round(rms_parole(x * g), 5),
                          "limite_par_la_crete": g * rms_parole(x) < CIBLE * 0.999, "duree_s": len(x) / HZ, "sha256": hashlib.sha256(open(c, "rb").read()).hexdigest()})
    json.dump(bilan, open(os.path.join(F.D, "sons-prepares.json"), "w"), indent=0)
    with open(os.path.join(F.D, "sons-prepares.sha256"), "w") as f:
        for b in bilan: f.write(f"{b['sha256']}  fleurs/sons-prepares/{b['id'].split('_')[0]}/{b['id']}.wav\n")
    print(len(bilan), "sons préparés,", sum(b["limite_par_la_crete"] for b in bilan), "limités par la crête")


if __name__ == "__main__" and sys.argv[1:] == ["plan"]:
    tout()
