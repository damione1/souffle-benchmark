"""Prépare les WAV et fabrique les variantes. Tout est local, aucun crédit dépensé.

python3 audio.py prepare SRC.mp3 OUT.wav
python3 audio.py analyse X.wav [...]
python3 audio.py variante IN.wav OUT.wav [--rms 0.012] [--bruit rose|souffle|brouhaha --snr 15]
                 [--echo 0.5] [--vitesse 1.3] [--debut-ms 2000] [--fin-ms 3000]
                 [--pause-ms 1000 --pause-no 1] [--brouhaha a.wav,b.wav]
                 [--arret-ms 20] [--sans-pause 60] [--fond cafe.mp3 --snr 10] [--sature 20]
                 [--passe-bas 3400 --passe-haut 300] [--volume-variable 3] [--debut-net] [--fondu-ms 600]
                 [--hauteur 1.35]
python3 audio.py reunion PLAN.json DOSSIER_WAV DOSSIER_SORTIE NOM
python3 audio.py coller OUT.wav A.wav 300 B.wav 1000 C.wav     (nombres : silences en ms)

Niveau : RMS de la parole seule. Dans Soufflé, une voix normale vaut 0,05 (NORMAL_VOICE_RMS)
et le silence commence sous 0,01 (SILENCE_FRAME_RMS), voir app/src/engine/batch_windows.rs.
"""
import argparse, json, subprocess, sys
import numpy as np

SR = 24000
FRAME = SR // 50


def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def write(path, x):
    peak = float(np.max(np.abs(x))) if len(x) else 0.0
    if peak > 0.98:
        x = x * (0.98 / peak)
    pcm = np.round(x * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s16le", "-bitexact", path], input=pcm, check=True)


def frames(x):
    n = len(x) // FRAME
    return np.sqrt(np.mean(x[: n * FRAME].reshape(n, FRAME) ** 2, axis=1)) if n else np.zeros(0)


def speech_mask(x):
    f = frames(x)
    return f, f > (f.max() * 0.06 if len(f) else 0)


def speech_rms(x):
    f, m = speech_mask(x)
    return float(np.sqrt(np.mean(f[m] ** 2))) if m.any() else 0.0


def gaps(x, min_ms=80):
    f, m = speech_mask(x)
    idx = np.flatnonzero(m)
    if not len(idx):
        return []
    out, start = [], None
    for i in range(idx[0], idx[-1] + 1):
        if not m[i] and start is None:
            start = i
        elif m[i] and start is not None:
            if (i - start) * 20 >= min_ms:
                out.append((start * FRAME, i * FRAME))
            start = None
    return out


def analyse(path):
    x = read(path)
    f, m = speech_mask(x)
    idx = np.flatnonzero(m)
    return {"fichier": path, "duree_s": round(len(x) / SR, 2), "rms_parole": round(speech_rms(x), 4),
            "crete": round(float(np.max(np.abs(x))), 3), "ecretes": int(np.sum(np.abs(x) > 0.999)),
            "silence_debut_ms": int(idx[0] * 20) if len(idx) else None,
            "silence_fin_ms": int((len(f) - 1 - idx[-1]) * 20) if len(idx) else None,
            "derniere_trame": round(float(f[-1]), 4) if len(f) else 0,
            "pauses_ms": [round((b - a) / SR * 1000) for a, b in gaps(x)]}


def silence(ms):
    return np.zeros(int(SR * ms / 1000), dtype=np.float32)


def reunion(plan, wavs, dossier, nom):
    """Assemble les tours de parole. Sort le mélange, une piste par côté et la liste des temps."""
    tours, t = [], 0.3
    for voix, _, ecart, fichier, *niveau in plan:
        x = read(f"{wavs}/{fichier}")
        if niveau:
            x = set_rms(x, niveau[0])
        f, m = speech_mask(x)
        i = np.flatnonzero(m)
        x = x[max(0, i[0] - 2) * FRAME : (i[-1] + 6) * FRAME]
        t = max(0.0, t + ecart / 1000)
        tours.append((voix, fichier, t, x))
        t += len(x) / SR
    n = int((t + 1.5) * SR)
    pistes = {"moi": np.zeros(n, np.float32), "autres": np.zeros(n, np.float32)}
    moi = plan[0][0]
    temps = []
    for voix, fichier, debut, x in tours:
        a = int(debut * SR)
        p = "moi" if voix == moi else "autres"
        pistes[p][a : a + len(x)] += x
        temps.append({"voix": voix, "piste": p, "fichier": fichier, "debut_s": round(debut, 2),
                      "fin_s": round(debut + len(x) / SR, 2)})
    write(f"{dossier}/{nom}.wav", pistes["moi"] + pistes["autres"])
    write(f"{dossier}/{nom}__moi.wav", pistes["moi"])
    write(f"{dossier}/{nom}__autres.wav", pistes["autres"])
    json.dump(temps, open(f"{dossier}/{nom}__temps.json", "w"), ensure_ascii=False, indent=1)


def set_rms(x, target):
    r = speech_rms(x)
    return x * (target / r) if r else x


def noise(kind, n, babble=None):
    rng = np.random.default_rng(7)
    if kind == "brouhaha":
        out = np.zeros(n, dtype=np.float32)
        for i, p in enumerate(babble):
            b = set_rms(read(p), 0.05)
            b = np.tile(b, n // len(b) + 2)
            out += np.roll(b, i * 7919)[:n]
        return out
    w = rng.standard_normal(n)
    s = np.fft.rfft(w)
    k = np.arange(len(s)) + 1.0
    s *= k ** (-0.5 if kind == "rose" else -0.9)
    return np.fft.irfft(s, n).astype(np.float32)


def echo(x, rt60):
    rng = np.random.default_rng(11)
    n = int(SR * rt60)
    ir = rng.standard_normal(n) * 10 ** (-3 * np.arange(n) / n)
    ir *= 0.5 / np.sqrt(np.sum(ir ** 2))
    ir[0] += 1.0
    size = len(x) + n
    return np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:size].astype(np.float32)


def variante(a):
    x = read(a.entree)
    if a.vitesse:
        x = np.frombuffer(subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
             f"atempo={a.vitesse}", "-f", "f32le", "-"], input=x.tobytes(), check=True,
            stdout=subprocess.PIPE).stdout, dtype=np.float32).copy()
    if a.arret_ms is not None:
        f, m = speech_mask(x)
        x = x[: min(len(x), (np.flatnonzero(m)[-1] + 1) * FRAME + int(SR * a.arret_ms / 1000))]
    if a.hauteur:
        x = np.frombuffer(subprocess.run(
            ["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af",
             f"rubberband=pitch={a.hauteur}", "-f", "f32le", "-"], input=x.tobytes(), check=True,
            stdout=subprocess.PIPE).stdout, dtype=np.float32).copy()
    if a.debut_net:
        x = x[np.flatnonzero(speech_mask(x)[1])[0] * FRAME :]
    if a.fondu_ms:
        fin = (np.flatnonzero(speech_mask(x)[1])[-1] + 1) * FRAME
        n = int(SR * a.fondu_ms / 1000)
        x[fin - n : fin] *= np.linspace(1, 0.25, n, dtype=np.float32)
        x[fin:] *= 0.25
    if a.pause_ms:
        g = sorted(gaps(x), key=lambda s: s[0] - s[1])
        if not g:
            sys.exit(f"aucun silence naturel où couper : {a.entree}")
        g = sorted(g[: max(a.pause_no, 1)])[-1] if a.pause_no > 1 else g[0]
        cut = (g[0] + g[1]) // 2
        add = max(0, a.pause_ms - round((g[1] - g[0]) / SR * 1000))
        x = np.concatenate([x[:cut], silence(add), x[cut:]])
    if a.sans_pause:
        for d, f in reversed(gaps(x, a.sans_pause + 20)):
            garde = int(SR * a.sans_pause / 1000)
            x = np.concatenate([x[: d + garde // 2], x[f - garde // 2 :]])
    if a.echo:
        x = echo(x, a.echo)
    if a.passe_bas:
        X = np.fft.rfft(x)
        hz = np.fft.rfftfreq(len(x), 1 / SR)
        X *= 1 / (1 + (hz / a.passe_bas) ** 8) * (hz > a.passe_haut)
        x = np.fft.irfft(X, len(x)).astype(np.float32)
    if a.volume_variable:
        x = x * (0.6 + 0.4 * np.sin(2 * np.pi * np.arange(len(x)) / SR / a.volume_variable)).astype(np.float32)
    x = np.concatenate([silence(a.debut_ms), x, silence(a.fin_ms)])
    if a.rms:
        x = set_rms(x, a.rms)
    if a.fond:
        b = read(a.fond)
        b = np.tile(b, len(x) // len(b) + 1)[: len(x)]
        x = x + b * (speech_rms(x) / 10 ** (a.snr / 20) / np.sqrt(np.mean(b ** 2)))
    if a.sature:
        x = np.clip(x * a.sature, -0.9, 0.9)
    if a.bruit:
        b = noise(a.bruit, len(x), a.brouhaha.split(",") if a.brouhaha else None)
        level = speech_rms(x) / 10 ** (a.snr / 20)
        x = x + b * (level / np.sqrt(np.mean(b ** 2)))
    write(a.sortie, x)


def main():
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("prepare"); q.add_argument("entree"); q.add_argument("sortie")
    q.add_argument("--rms", type=float, default=0.05)
    q = s.add_parser("analyse"); q.add_argument("fichiers", nargs="+")
    q = s.add_parser("coller"); q.add_argument("sortie"); q.add_argument("morceaux", nargs="+")
    q = s.add_parser("variante"); q.add_argument("entree"); q.add_argument("sortie")
    q.add_argument("--rms", type=float); q.add_argument("--bruit", choices=["rose", "souffle", "brouhaha"])
    q.add_argument("--snr", type=float, default=15); q.add_argument("--echo", type=float)
    q.add_argument("--vitesse", type=float); q.add_argument("--debut-ms", type=int, default=0)
    q.add_argument("--fin-ms", type=int, default=0); q.add_argument("--pause-ms", type=int, default=0)
    q.add_argument("--pause-no", type=int, default=1); q.add_argument("--brouhaha")
    q.add_argument("--fond", help="WAV ou MP3 mis derrière la voix, au niveau --snr")
    q.add_argument("--sature", type=float, help="gain avant écrêtage"); q.add_argument("--volume-variable", type=float, help="période en s")
    q.add_argument("--passe-bas", type=float); q.add_argument("--passe-haut", type=float, default=80)
    q.add_argument("--sans-pause", type=int, help="réduit chaque silence interne à N ms")
    q.add_argument("--hauteur", type=float, help="multiplie la hauteur de la voix, 1.35 pour une voix d'enfant approchée")
    q.add_argument("--debut-net", action="store_true", help="retire le silence avant le premier mot")
    q.add_argument("--fondu-ms", type=int, help="baisse de 12 dB sur les N dernières ms de parole")
    q.add_argument("--arret-ms", type=int, help="coupe le son N ms après le dernier mot")
    q = s.add_parser("reunion"); q.add_argument("plan"); q.add_argument("wavs"); q.add_argument("dossier"); q.add_argument("nom")
    a = p.parse_args()
    if a.cmd == "prepare":
        write(a.sortie, np.concatenate([silence(300), set_rms(read(a.entree), a.rms), silence(700)]))
    elif a.cmd == "analyse":
        for f in a.fichiers:
            print(json.dumps(analyse(f), ensure_ascii=False))
    elif a.cmd == "reunion":
        reunion(json.load(open(a.plan)), a.wavs, a.dossier, a.nom)
    elif a.cmd == "coller":
        write(a.sortie, np.concatenate([silence(int(m)) if m.isdigit() else read(m) for m in a.morceaux]))
    else:
        variante(a)


if __name__ == "__main__":
    main()
