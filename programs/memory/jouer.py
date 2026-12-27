"""Joue des WAV dans un micro virtuel déjà installé. Ne change aucun réglage du Mac.

python3 jouer.py x.wav [y.wav ...] [--peripherique "Microsoft Teams Audio"] [--attente-ms 300]
python3 jouer.py x.wav --verifier recu.wav      joue, enregistre l'entrée du même périphérique et compare
python3 jouer.py --liste

Le numéro du périphérique est cherché par nom à chaque fois. Refuse de jouer si Teams est ouvert.
"""
import argparse, json, os, re, subprocess, sys, time

FF = ["ffmpeg", "-hide_banner", "-nostdin"]


def sorties():
    r = subprocess.run(FF + ["-f", "lavfi", "-i", "anullsrc", "-t", "0.01", "-f", "audiotoolbox", "-list_devices", "true", "-"],
                       capture_output=True, text=True)
    return {n.strip(): int(i) for i, n in re.findall(r"\[(\d+)\]\s+(.+?)(?:,\s*\S+)?\s*$", r.stderr, re.M)}


def entrees():
    r = subprocess.run(FF + ["-f", "avfoundation", "-list_devices", "true", "-i", ""], capture_output=True, text=True)
    bloc = r.stderr.split("audio devices")[-1]
    return {n.strip(): int(i) for i, n in re.findall(r"\[(\d+)\]\s+(.+)$", bloc, re.M)}


def enregistreur():
    """ffmpeg -f avfoundation perd des morceaux de son : on enregistre avec AVAudioEngine."""
    ici = os.path.dirname(os.path.abspath(__file__))
    binaire = os.path.join(ici, "bin", "enregistrer")
    if not os.path.exists(binaire):
        os.makedirs(os.path.dirname(binaire), exist_ok=True)
        subprocess.run(["swiftc", os.path.join(ici, "enregistrer.swift"), "-o", binaire], check=True)
    return binaire


def comparer(source, recu):
    import numpy as np
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from audio import SR, read, speech_rms
    a, b = read(source), read(recu)
    n = len(a) + len(b)
    c = np.fft.irfft(np.fft.rfft(b, n) * np.conj(np.fft.rfft(a, n)), n)
    d = int(np.argmax(np.abs(c)))
    d = d if d < len(b) else d - n
    s = b[max(d, 0): max(d, 0) + len(a)]
    a = a[max(-d, 0): max(-d, 0) + len(s)]
    k = float(np.dot(a, s) / (np.linalg.norm(a) * np.linalg.norm(s) + 1e-12))
    return {"decalage_ms": round(d / SR * 1000), "ressemblance": round(k, 3), "complet": len(s) >= 0.99 * len(a),
            "niveau_source": round(speech_rms(a), 4), "niveau_recu": round(speech_rms(s), 4)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("wavs", nargs="*")
    p.add_argument("--peripherique", default="Microsoft Teams Audio")
    p.add_argument("--attente-ms", type=int, default=300)
    p.add_argument("--verifier")
    p.add_argument("--liste", action="store_true")
    a = p.parse_args()
    if a.liste:
        print(json.dumps({"sorties": sorties(), "entrees": entrees()}, ensure_ascii=False, indent=1)); return
    if "Teams" in a.peripherique and subprocess.run(["pgrep", "-x", "MSTeams"], capture_output=True).returncode == 0:
        sys.exit("Teams est ouvert : il peut utiliser ce périphérique. Rien n'a été joué.")
    so = next((i for n, i in sorties().items() if a.peripherique in n), None)
    if so is None:
        sys.exit(f"sortie introuvable : {a.peripherique}")
    for w in a.wavs:
        enr = None
        if a.verifier:
            if not any(a.peripherique in n for n in entrees()):
                sys.exit(f"entrée introuvable : {a.peripherique}")
            duree = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", w],
                                         capture_output=True, text=True).stdout)
            enr = subprocess.Popen([enregistreur(), a.peripherique, str(duree + 3), a.verifier], stderr=subprocess.DEVNULL)
            time.sleep(1.2)
        time.sleep(a.attente_ms / 1000)
        t = time.time()
        subprocess.run(FF + ["-v", "error", "-i", w, "-f", "audiotoolbox", "-audio_device_index", str(so), "-"], check=True)
        r = {"wav": os.path.basename(w), "joue_s": round(time.time() - t, 2)}
        if enr:
            enr.wait(timeout=60)
            r.update(comparer(w, a.verifier))
        print(json.dumps(r, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
