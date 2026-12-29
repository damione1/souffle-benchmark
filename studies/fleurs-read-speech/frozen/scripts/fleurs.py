"""Lecture du jeu FLEURS : lignes des test.tsv et en-têtes des sons. Rien d'autre n'est interprété."""
import os, struct
ICI = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(ICI)
LANGUES = {"fr": "fr_fr", "en": "en_us", "de": "de_de", "es": "es_419", "it": "it_it", "nl": "nl_nl", "pl": "pl_pl", "pt-BR": "pt_br", "ru": "ru_ru", "uk": "uk_ua"}
COLONNES = ("phrase", "fichier", "brut", "simple", "lettres", "echantillons", "genre")


def lignes(langue, racine=os.path.join(D, "fleurs")):
    """Une ligne par son. Pas de guillemets spéciaux : le fichier n'en utilise pas comme séparateurs."""
    with open(os.path.join(racine, "archives", LANGUES[langue], "test.tsv"), encoding="utf-8", newline="") as f:
        for n, l in enumerate(f.read().split("\n"), 1):
            if l:
                c = l.rstrip("\r").split("\t")
                if len(c) != 7:
                    raise ValueError(f"{langue} ligne {n} : {len(c)} colonnes")
                x = dict(zip(COLONNES, c))
                x["echantillons"] = int(x["echantillons"])
                x["id"] = f"{langue}_{x['fichier'][:-4]}"
                x["langue"] = langue
                yield x


def chemin_son(langue, fichier, racine=os.path.join(D, "fleurs")):
    return os.path.join(racine, "sons", LANGUES[langue], fichier)


def lire_wav(chemin):
    """(fréquence, voies, bits, format, octets des données). format 1 = entier, 3 = virgule flottante."""
    with open(chemin, "rb") as f:
        b = f.read()
    if b[:4] != b"RIFF" or b[8:12] != b"WAVE":
        raise ValueError("pas un WAV")
    i, fmt, data = 12, None, None
    while i + 8 <= len(b):
        nom, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if nom == b"fmt ":
            fmt = struct.unpack("<HHIIHH", b[i + 8:i + 24])
        elif nom == b"data":
            data = b[i + 8:i + 8 + n]
            if len(data) != n:
                raise ValueError("données coupées")
        i += 8 + n + n % 2
    if not fmt or data is None:
        raise ValueError("bloc manquant")
    return fmt[2], fmt[1], fmt[5], fmt[0], data
