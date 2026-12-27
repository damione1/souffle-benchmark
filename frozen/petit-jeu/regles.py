"""Règles de comptage du petit jeu. À geler (sha256) avant toute mesure.

python3 regles.py verifier   : contrôle les fichiers et les cas connus
python3 regles.py compter    : sons, caractères, crédits, minutes
python3 regles.py exporter DOSSIER_SONS [variantes] : une ligne JSON par son, clé unique et chemin
"""
import itertools, json, os, re, sys, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
LANGUES = ["fr", "en", "de", "es", "it", "nl", "pl", "pt-BR", "ru", "uk"]
VOIX = ["F1", "H1", "F2", "H2"]
NOMBRES = {"C": 32, "L": 32, "N": 32, "P": 24, "A": 20, "V": 20, "D": 4}
CREDITS_PAR_CARACTERE = 0.5
CARACTERES_PAR_SECONDE = 13.0
APOSTROPHE_COUPE = {"fr", "it"}
MOINS, DECIMALE = "−", "·"


def lire(langue):
    with open(os.path.join(ICI, langue + ".md"), encoding="utf-8") as f:
        return dict(re.findall(r"^([CLNPAVD]\d\d) (.+)$", f.read(), re.M))


def formes(ligne):
    """Toutes les écritures acceptées. La première est le texte lu par la voix."""
    morceaux = re.split(r"\{([^}]*)\}", ligne)
    choix = [m.split("|") if i % 2 else [m] for i, m in enumerate(morceaux)]
    return ["".join(c) for c in itertools.product(*choix)]


def normaliser(texte, langue):
    t = re.sub("[’‘ʼ´`′]", "'", texte.replace("½", " 1/2"))
    t = re.sub(r"º(?=\s?C\b)", "°", t)
    t = unicodedata.normalize("NFKC", t).lower().replace("ё", "е").replace("ß", "ss")
    if langue in ("ru", "uk"):
        t = t.replace("\N{COMBINING ACUTE ACCENT}", "")  # accent tonique, jamais une lettre
    if langue == "it":
        t = re.sub(r"\be'(?=\s)", "è", t)
    t = t.replace("'", " " if langue in APOSTROPHE_COUPE else "")
    t = re.sub(r"(^|\s)[-−–](?=\d)", r"\1 − ", t)
    t = re.sub(r"(?<=\d)[ .,](?=\d{3}(?!\d))", "", t)
    t = re.sub(r"(?<=\d)[.,:](?=\d)", DECIMALE, t)
    t = re.sub(r"(?<=\d)(?=[^\W\d_])|(?<=[^\W\d_])(?=\d)", " ", t)
    garde = []
    for c in t:
        cat = unicodedata.category(c)
        if cat[0] in "LMN" or c == DECIMALE:
            garde.append(c)
        elif cat == "Sc" or c in "%°" + MOINS:
            garde.append(" " + c + " ")
        else:
            garde.append(" ")
    return "".join(garde).split()


def distance(a, b):
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prec, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            prec, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, prec + (x != y))
    return d[-1]


def noter(ligne, langue, entendu):
    """Erreurs (règle principale), erreurs (règle stricte), mots de la forme lue."""
    refs = [normaliser(f, langue) for f in formes(ligne)]
    hyp = normaliser(entendu, langue)
    return min(distance(r, hyp) for r in refs), distance(refs[0], hyp), len(refs[0])


def voix_de(ident):
    return VOIX[(int(ident[1:]) - 1 + (2 if ident[0] == "V" else 0)) % 4]


def sons(langue):
    """Une seule voix par phrase. Les textes longs (D) ne comptent pas dans le résultat principal."""
    for ident, ligne in lire(langue).items():
        v = voix_de(ident)
        yield {"cle": f"{langue}_{ident}_{v}", "langue": langue, "phrase": ident, "voix": v,
               "principal": ident[0] != "D", "texte": formes(ligne)[0]}


def exporter(dossier, variantes):
    """Sons propres, ou variantes des seuls sons principaux."""
    vus = set()
    for l in LANGUES:
        for x in sons(l):
            for suffixe in ("__bas", "__bruit") if variantes else ("",):
                if variantes and not x["principal"]:
                    continue
                cle = x["cle"] + suffixe
                assert cle not in vus
                vus.add(cle)
                print(json.dumps(dict(x, id=cle, fichier=os.path.join(dossier, l, cle + ".wav")), ensure_ascii=False))


CAS = [
    ("fr", "N06", "Nous avons vendu 1 200 billets", 0), ("fr", "N06", "nous avons vendu 1.200 billets.", 0),
    ("fr", "N01", "Le rendez-vous est à 14h30.", 0), ("fr", "N07", "La température est descendue à 5 degrés.", 1),
    ("fr", "N05", "Le colis pèse 25 kilos.", 1), ("fr", "C03", "C’est parfait pour moi", 0), ("fr", "C03", "", 5),
    ("fr", "C01", "Merci, à demain. Merci.", 1), ("fr", "N14", "Le vol dure six heures et 20 minutes.", 0),
    ("fr", "N25", "La ville compte 34\N{NARROW NO-BREAK SPACE}000 habitants.", 0), ("fr", "N22", "Le taux est passé de 3 à 45 %.", 1),
    ("fr", "N27", "Le match s'est terminé 3-1.", 0), ("fr", "N26", "Il faut 500g de farine et 6 oeufs.", 0),
    ("en", "N02", "The bill is $125.", 0), ("en", "C02", "I`ll call you right back", 0), ("en", "N25", "The town has 34,000 inhabitants.", 0),
    ("en", "N29", "She was born on February 14, 2003.", 0), ("en", "N22", "The rate went from 3% to 4.5%.", 0), ("en", "N17", "The 8:45 train is full", 0),
    ("de", "N01", "Der Termin ist um 14.30 Uhr.", 0), ("de", "L08", "Der Wind hat einen Ast auf das Autodach geworfen, aber zum Glück war niemand auf der Strasse.", 0),
    ("de", "N16", "Sie kommen am 21. Juni um 9 Uhr an.", 0), ("de", "N25", "Die Stadt hat 34.000 Einwohner.", 0), ("de", "C02", "Ich rufe dich gleich zuruck.", 1),
    ("es", "N07", "La temperatura bajó a -5 ºC.", 0), ("es", "N13", "Es la 3.ª vez esta semana.", 0), ("es", "N23", "La sala está en la 6ª planta, puerta 18.", 0),
    ("es", "N18", "El alquiler sube a 980€ al mes.", 0), ("es", "C10", "Donde están mis llaves", 1),
    ("it", "C13", "Annulla l’appuntamento.", 0), ("it", "V10", "E' tutto pronto? Sì, quasi tutto.", 0), ("it", "N25", "La città conta 34.000 abitanti.", 0),
    ("it", "N16", "Arrivano il 21 giugno alle 9.", 0), ("it", "N06", "Abbiamo venduto 1200 biglietti.", 0),
    ("nl", "N02", "De rekening is €125.", 0), ("nl", "N01", "De afspraak is om 14.30 uur.", 0),
    ("nl", "N24", "Het concert is op 15 november om 8 uur ’s avonds.", 0), ("nl", "N05", "Het pakket weegt 2,5 kilo.", 0), ("nl", "N05", "Het pakket weegt 25 kilo.", 1),
    ("pl", "N03", "Potrzebuję 12 krzeseł i 3 stołów.", 0), ("pl", "N03", "Potrzebuję dwanaście krzeseł i trzy stoły.", 3),
    ("pl", "N12", "Dom zbudowano w 1968 r.", 0), ("pl", "A10", "Zainstaluj najnowszą wersję software’u.", 0), ("pl", "N18", "Czynsz wzrośnie do 2 400 zł miesięcznie.", 0),
    ("pl", "N22", "Stopa wzrosła z 3 do 4,5 procent.", 0), ("pl", "N27", "Mecz skończył się wynikiem 3:1.", 0),
    ("pt-BR", "N02", "A conta é de R$125,00.", 0), ("pt-BR", "N18", "O aluguel vai para R$ 1.800 por mês.", 0), ("pt-BR", "N16", "Eles chegam no dia 21 de junho às 9h.", 0),
    ("pt-BR", "N07", "A temperatura caiu para -5°C.", 0), ("pt-BR", "N07", "A temperatura caiu para 5°C.", 1),
    ("ru", "C09", "Дождь все еще идет", 0), ("ru", "N04", "Совещание будет 8-го марта.", 0), ("ru", "N04", "Совещание будет восьмое марта.", 1),
    ("ru", "N06", "Мы продали 1200 билетов.", 0), ("ru", "N18", "Аренда подорожает до 38 000 ₽ в месяц.", 0), ("ru", "N12", "Дом построили в 1968 г.", 0),
    ("ru", "N08", "Около 30% ответов положительные.", 0), ("ru", "A05", "Deadline в пятницу.", 0), ("ru", "C10", "Где мои ключи\N{COMBINING ACUTE ACCENT}?", 0),
    ("ru", "N07", "Температура упала до −5 градусов.", 0), ("ru", "N22", "Ставка выросла с 3 до 4,5%.", 0),
    ("uk", "N05", "Посилка важить 2,5 кг.", 0), ("uk", "N02", "Рахунок на сто двадцять пʼять гривень.", 0), ("uk", "N02", "Рахунок на сто двадцять п’ять гривень.", 0),
    ("uk", "N16", "Вони приїжджають 21 червня о 9:00.", 0), ("uk", "N18", "Оренда подорожчає до 14 000 грн на місяць.", 0),
    ("uk", "N21", "Моєму дідусеві 93 роки.", 0), ("uk", "N29", "Вона народилася 14-го лютого 2003 року.", 0), ("uk", "N03", "Мені потрібно 12 стільців і 3 столи.", 0),
]


def verifier():
    modele = list(lire("fr"))
    assert {t: sum(i[0] == t for i in modele) for t in NOMBRES} == NOMBRES
    for t in NOMBRES:
        assert len({sum(i[0] == t and voix_de(i) == v for i in modele) for v in VOIX}) == 1, ("voix inégales", t)
    for l in LANGUES:
        p = lire(l)
        assert list(p) == modele, l
        assert len({" ".join(normaliser(formes(x)[0], l)) for x in p.values()}) == len(p), ("phrase en double", l)
        for i, ligne in p.items():
            assert ligne.count("{") == ligne.count("}") and chr(8212) not in ligne, (l, i)
            for x in re.findall(r"\{([^}]*)\}", ligne):
                if len({tuple(normaliser(y, l)) for y in x.split("|")}) < 2:
                    print("choix sans effet :", l, i, x)
            assert all(noter(ligne, l, f)[0] == 0 for f in formes(ligne)), (l, i)
    rates = [(l, i, e, a, noter(lire(l)[i], l, e)) for l, i, e, a in CAS if noter(lire(l)[i], l, e)[0] != a]
    assert not rates, rates
    print("OK :", len(LANGUES), "langues,", len(modele), "textes,", len(CAS), "cas connus")


def compter():
    tot = [0, 0, 0, 0.0]
    print("langue | mots | sons | caractères | crédits | minutes")
    for l in LANGUES:
        s = list(sons(l))
        mots = sum(len(normaliser(x["texte"], l)) for x in s if x["principal"])
        car = sum(len(x["texte"]) for x in s)
        v = [mots, len(s), car, car * CREDITS_PAR_CARACTERE]
        tot = [a + b for a, b in zip(tot, v)]
        print(l, "|", " | ".join(str(round(x)) for x in v), "|", round(car / CARACTERES_PAR_SECONDE / 60, 1))
    print("total |", " | ".join(str(round(x)) for x in tot), "|", round(tot[2] / CARACTERES_PAR_SECONDE / 60, 1))


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "verifier"
    if action == "exporter":
        exporter(os.path.abspath(sys.argv[2]), "variantes" in sys.argv[3:])
    else:
        {"verifier": verifier, "compter": compter}[action]()
