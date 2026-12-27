"""Lancer et suivre l'app du banc dans un profil d'essai. Ne touche qu'à ce qu'elle a lancé."""
import glob, json, os, re, signal, sqlite3, subprocess, sys, time, unicodedata
sys.dont_write_bytecode = True
import mem
ETUDE1 = os.environ["SOUFFLE_QA_AUDIO"] + "/resultats/2026-12-24-cbeee7b6-banc"
PAQUET = ETUDE1 + "/app/Soufflé banc.app"
EXE = PAQUET + "/Contents/MacOS/souffle"
AS = os.path.expanduser("~/Library/Application Support")
P, P2 = "com.souffle.desktop.bancmemoire", "com.souffle.desktop.bancmemoire-v3nouveau"
MODELES = {"whisper-turbo": ("whisper", "turbo", "whisper-rs", P), "whisper-q5": ("whisper", "turbo-q5", "whisper-rs", P),
           "parakeet-ultra": ("parakeet", "parakeet-ultra", "onnx-ort", P), "parakeet-v3-nouveau": ("parakeet", "parakeet-tdt-0.6b-v3", "onnx-ort", P2),
           "nano": ("cohere", "transcribe-2.0-nano", "onnx-ort", P), "gigaam": ("gigaam", "gigaam-v4-e2e-rnnt", "onnx-ort", P),
           "kyutai-1b": ("kyutai", "stt-1b-en_fr", "candle", P), "kyutai-2.6b-en": ("kyutai", "stt-2.6b-en", "candle", P),
           "sans-modele": ("whisper", "turbo", "whisper-rs", "com.souffle.desktop.bancmemoire-sansmodele")}
nfc = lambda t: unicodedata.normalize("NFC", t)


def sortie(*c):
    return subprocess.run(c, capture_output=True, text=True).stdout


def instances():
    ls = [l.split(None, 2) for l in sortie("ps", "-axo", "pid=,ppid=,comm=").splitlines()]
    q = {int(l[0]): int(l[1]) for l in ls if len(l) == 3 and nfc(l[2]) == nfc(EXE)}
    return [p for p, pp in q.items() if pp not in q]


def autres():
    """Les autres Soufflé (celle de l'auteur) : leurs numéros et heures de départ, pour vérifier qu'elles ne bougent pas."""
    return sorted(l.split(None, 1)[0] + " " + " ".join(l.split()[1:6]) for l in sortie("ps", "-axo", "pid=,lstart=,comm=").splitlines()
                  if l.rstrip().endswith("/souffle") and nfc(EXE) not in nfc(l))


def inactif_s():
    return min(int(x) for x in re.findall(r'"HIDIdleTime" = (\d+)', sortie("ioreg", "-c", "IOHIDSystem"))) / 1e9


def capture_en_cours():
    """Au démarrage, l'app détruit les prises de son système laissées par une autre Soufflé : ne rien lancer s'il y en a une."""
    return "ouffl" in sortie("system_profiler", "SPAudioDataType")


def regler(profil, **r):
    assert profil.startswith("com.souffle.desktop.bancmemoire") and not instances()
    base = {"shortcut_toggle": "", "shortcut_push_to_talk": "", "auto_paste": False, "auto_update_check_enabled": False, "autostart_enabled": False,
            "calendar_integration_enabled": False, "meeting_summaries_enabled": False, "dictation_polish_enabled": False, "feedback_sounds_enabled": False,
            "dictionary_learning_mode": "disabled", "model_unload_timeout_minutes": 5, "locale": "en", "window_width": 1040, "window_height": 1280, "theme": "light"}
    with sqlite3.connect(f"{AS}/{profil}/souffle.db") as b:
        for k, v in {**base, **r}.items():
            b.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?,?)", (k, json.dumps(v)))
    b.close()


class App:
    def __init__(self, profil):
        self.profil, self.d = profil, f"{AS}/{profil}"
        if instances(): raise RuntimeError("une app du banc tourne déjà")
        if capture_en_cours(): raise RuntimeError("une capture du son système Soufflé existe")
        self.rep = {f: os.path.getsize(f) for f in self.journaux()}
        self.t0 = time.time()
        subprocess.run(["/usr/bin/open", "-n", PAQUET, "--env", "SOUFFLE_APP_IDENTIFIER=" + profil], check=True)
        while not (i := instances()):
            if time.time() - self.t0 > 20: raise RuntimeError("l'app ne démarre pas")
            time.sleep(.02)
        self.pid = i[0]

    def journaux(self):
        return sorted(glob.glob(self.d + "/logs/souffle.log.*"))

    def journal(self):
        t = ""
        for f in self.journaux():
            with open(f, "rb") as h:
                h.seek(self.rep.get(f, 0)); t += h.read().decode("utf-8", "replace")
        return t

    def fermer(self):
        if mem.lire(self.pid):
            os.kill(self.pid, signal.SIGTERM)
            for _ in range(150):
                if self.pid not in instances(): return "SIGTERM"
                time.sleep(.1)
            os.kill(self.pid, signal.SIGKILL); time.sleep(1); return "SIGKILL"
        return "déjà fini"
