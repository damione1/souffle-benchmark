"""Règles de comptage de l'étude 3 (FLEURS). À geler avant toute mesure.

noter(reference, langue, entendu) -> (fautes règle principale, mots attendus, fautes règle stricte, mots attendus stricts)

Règle stricte : normalisation de l'étude 2 et rien d'autre. Un nombre en lettres et le même en chiffres sont différents.
Règle principale : la même transformation est faite sur la référence et sur le texte du modèle. Nombres, ordinaux,
chiffres romains, heures, unités, monnaies et abréviations courantes prennent une écriture unique ; une différence
d'espace ou de trait d'union seule n'est pas une faute quand un seul mot, d'un côté, en vaut deux à quatre de l'autre.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re
import regles_etude2 as e2
from nombres import DEC, DEUXIEMES, UNS, genre, lire_nombres

ROMAIN = re.compile(r"X{0,3}(IX|IV|V?I{0,3})")
_R = {"I": 1, "V": 5, "X": 10}
ORDINAL = {"en": "st|nd|rd|th|s", "fr": "er|re|ère|ers|e|è|ème|eme|ième|es|èmes|nd|nde", "de": "er|ern|ste|sten|te|ten", "es": "er|ro|ra|do|da|to|ta|mo|ma|vo|va|no|na|o|a", "it": "o|a|esimo|esima",
           "nl": "e|de|ste", "pl": "y|ego|ym|e|go|tego|tych|sty|stym|stego", "pt-BR": "o|a|os|as", "ru": "й|ый|ой|го|ого|м|ом|ым|му|я|ая|е|ое|ые|х|ых|ти|ми|и|мя", "uk": "й|ий|ій|го|ого|м|му|ому|а|я|е|і|ї|х|их|ти|ми|и|ма"}
# Abréviations écrites avec des points : motif sur le texte en minuscules, forme commune.
ABREV = {
    "en": [(r"\ba\.? ?d\.(?=\W|$)|\bad\b", " anno domini "), (r"\bb\.? ?c\.(?=\W|$)|\bbc\b", " before christ "), (r"\bdr\b\.?", "doctor"), (r"\bmr\b\.?", "mister"), (r"\bmrs\b\.?", "missus"), (r"\bst\. ", "saint "),
           (r"\b([ap])\.? ?m\b\.?", r" \1m "), (r"(?<=\d)([ap])\.? ?m\b\.?", r" \1m "), (r"\bo'clock\b", " "), (r"&", " and ")],
    "fr": [(r"\bm\. ", "monsieur "), (r"\bmme\b\.?", "madame"), (r"\bdr\b\.?", "docteur"), (r"\bst[.-] ?", "saint "), (r"\bap(r\.?|\.) ?j\.?-?c\b\.?", "après jésus christ"), (r"\bav\.? ?j\.?-?c\b\.?", "avant jésus christ"), (r"\betc\b\.?", "et cetera"), (r"&", " et ")],
    "de": [(r"\bn\.? ?chr\b\.?", "nach christus"), (r"\bv\.? ?chr\b\.?", "vor christus"), (r"\bu\. ?a\.", "unter anderem"), (r"\busw\b\.?", "und so weiter"), (r"\bbzw\b\.?", "beziehungsweise"), (r"\bz\. ?b\.", "zum beispiel"), (r"\bca\.", "circa"), (r"\bdr\b\.?", "doktor"), (r"\bst\. ", "sankt "), (r"&", " und ")],
    "es": [(r"\bd\.? ?c\b\.?", "después de cristo"), (r"\ba\.? ?c\b\.?", "antes de cristo"), (r"\bee\. ?uu\b\.?|\beeuu\b", "estados unidos"), (r"\b([ap])\. ?m\b\.?", r" \1m "), (r"\bdr\b\.?", "doctor"), (r"\bsr\b\.?", "señor"), (r"\betc\b\.?", "etcétera"), (r"&", " y ")],
    "it": [(r"\bd\.? ?c\b\.?", "dopo cristo"), (r"\ba\.? ?c\b\.?", "avanti cristo"), (r"\bdott?\b\.", "dottor"), (r"\becc\b\.?", "eccetera"), (r"\bs\. (?=\w)", "san "), (r"&", " e ")],
    "nl": [(r"\bn\.? ?chr\b\.?", "na christus"), (r"\bv\.? ?chr\b\.?", "voor christus"), (r"\be\. ?d\b\.?", "en dergelijke"), (r"\benz\b\.?", "enzovoort"), (r"\bbijv\b\.?|\bbv\b\.?", "bijvoorbeeld"), (r"\bdr\b\.?", "dokter"), (r"&", " en ")],
    "pl": [(r"\bp\. ?n\. ?e\b\.?", "przed naszą erą"), (r"\bn\. ?e\b\.?", "naszej ery"), (r"\bm\. ?in\b\.?", "między innymi"), (r"\bnp\b\.?", "na przykład"), (r"\btzn\b\.?", "to znaczy"), (r"\bitd\b\.?", "i tak dalej"), (r"\bitp\b\.?", "i tym podobne"), (r"\bok\.", "około"),
           (r"\bds\.", "do spraw"), (r"\bim\.", "imienia"), (r"\bśw\.", "świętego"), (r"\bgodz\.", "godziny"), (r"(?<=\d) r\.", " roku"), (r"\bw\. (?=przed|naszej)", "wieku "), (r"\bdr\b\.?", "doktor"), (r"&", " i ")],
    "pt-BR": [(r"\bd\.? ?c\b\.?", "depois de cristo"), (r"\ba\.? ?c\b\.?", "antes de cristo"), (r"\bdr\b\.?", "doutor"), (r"\bsr\b\.?", "senhor"), (r"\betc\b\.?", "etcetera"), (r"&", " e ")],
    "ru": [(r"\bн\. ?э\b\.?", "нашей эры"), (r"(?<=\d) ?гг\.", " годах"), (r"(?<=\d) ?г\.", " года"), (r"\bт\. ?д\b\.?", "так далее"), (r"\bт\. ?п\b\.?", "тому подобное"), (r"\bт\. ?е\b\.?", "то есть"), (r"№", " номер "), (r"&", " и ")],
    "uk": [(r"\bн\. ?е\b\.?", "нашої ери"), (r"(?<=\d) ?рр\.", " роках"), (r"(?<=\d) ?р\.", " року"), (r"\bт\. ?д\b\.?", "так далі"), (r"\bсв\.", "святого"), (r"№", " номер "), (r"&", " і ")],
}
# Unités et monnaies, seulement après un nombre. Motif sur des mots, forme commune.
PAR_HEURE = {"en": r"(per|an) hour", "fr": r"(par|à l) heure|heure", "de": r"pro stunde|in der stunde", "es": r"por hora", "it": r"all ora|orari|l ora", "nl": r"per uur", "pl": r"na godzinę", "pt-BR": r"por hora", "ru": r"в час", "uk": r"на годину|за годину|год"}
UNITES = {
    "en": {"km": r"km|kilomet(er|re)s?", "m": r"m|met(er|re)s?", "mm": r"mm|millimet(er|re)s?", "mile": r"mi|miles?", "pouce": r"inch(es)?", "%": r"%|percent|per cent", "dollar": r"\$|dollars?", "ghz": r"ghz|gigahertz"},
    "fr": {"km": r"km|kilomètres?", "m": r"m|mètres?", "mm": r"mm|millimètres?", "mile": r"miles?|mi", "pouce": r"pouces?", "%": r"%|pour cent|pourcents?", "dollar": r"\$|dollars?", "ghz": r"ghz|gigahertz", "": r"h|heures?"},
    "de": {"km": r"km|kilometern?", "m": r"m|metern?", "mm": r"mm|millimetern?", "mile": r"meilen?", "pouce": r"zoll", "%": r"%|prozent", "dollar": r"\$|dollars?", "ghz": r"ghz|gigahertz", "": r"uhr"},
    "es": {"km": r"km|kilómetros?", "m": r"m|metros?", "mm": r"mm|milímetros?", "mile": r"millas?|mi", "pouce": r"pulgadas?", "%": r"%|por ciento", "dollar": r"\$|dólar(es)?", "ghz": r"ghz|gigahercios?|gigahertz", "": r"h|horas?"},
    "it": {"km": r"km|chilometr[oi]", "m": r"m|metr[oi]", "mm": r"mm|millimetr[oi]", "mile": r"migli[ao]|mi", "pouce": r"pollic[ei]", "%": r"%|per cento|percento", "dollar": r"\$|dollar[oi]", "ghz": r"ghz|gigahertz"},
    "nl": {"km": r"km|kilometers?", "m": r"m|meters?", "mm": r"mm|millimeters?", "mile": r"mijl(en)?", "pouce": r"inch(es)?", "%": r"%|procent", "dollar": r"\$|dollars?", "ghz": r"ghz|gigahertz", "": r"uur"},
    "pl": {"rok": r"rok(u|iem)?|r", "km": r"km|kilomet(r|ry|rów|ra|rach|rami)", "m": r"m|met(r|ry|rów|ra|rach|rami)", "mm": r"mm|milimet(r|ry|rów|rowy|rowym|rowego)", "mile": r"mil(e|i|a)?", "pouce": r"cal(e|i|a)?", "%": r"%|procent(a|ów)?", "dollar": r"\$|dolar(y|ów)", "ghz": r"ghz|gigaherc(a|ów)?"},
    "pt-BR": {"km": r"km|quil[ôó]metros?", "m": r"m|metros?", "mm": r"mm|milímetros?", "mile": r"milhas?|mi", "pouce": r"polegadas?", "%": r"%|por cento", "dollar": r"\$|dólar(es)?", "ghz": r"ghz|gigahertz", "": r"h|horas?"},
    "ru": {"год": r"год(а|у|ы|ах|ом)?|гг?", "km": r"км|километр(а|ов|ах|ами|е)?", "m": r"м|метр(а|ов|ах|ами)?", "mm": r"мм|миллиметр(а|ов|овый|ового)?", "mile": r"мил(я|и|ь|ях)", "pouce": r"дюйм(а|ов|ах)?", "%": r"%|процент(а|ов|ах|ами)?", "dollar": r"\$|доллар(а|ов|ы)?", "ghz": r"ггц|гигагерц(а|ов)?", "": r"час(а|ов|ам)?"},
    "uk": {"рік": r"рік|рок(у|и|ах|ом)|році|рр?", "km": r"км|кілометр(а|ів|и|ах|ами)?", "m": r"м|метр(а|ів|и|ах)?", "mm": r"мм|міліметр(а|ів|и|ова|ової)?", "mile": r"мил(я|і|ь|ях)", "pouce": r"дюйм(а|ів|и|ах)?", "%": r"%|відсот(ок|ка|ки|ків|ках)", "dollar": r"\$|долар(а|ів|и|ах)?", "ghz": r"ггц|гігагерц(а|ів|и)?", "": r"годин(а|і|и|у)?"},
}
_PLUS = {  # kilo, gramme, millilitre, euro et monnaie locale
    "en": (r"kg|kilos?|kilograms?", r"g|grams?", r"ml|millilit(er|re)s?", r"€|euros?", None), "fr": (r"kg|kilos?|kilogrammes?", r"g|grammes?", r"ml|millilitres?", r"€|euros?", None),
    "de": (r"kg|kilos?|kilogramm", r"g|gramm", r"ml|milliliter", r"€|euros?", None), "es": (r"kg|kilos?|kilogramos?", r"g|gramos?", r"ml|mililitros?", r"€|euros?", None),
    "it": (r"kg|chil[oi]|chilogramm[oi]", r"g|gramm[oi]", r"ml|millilitr[oi]", r"€|euro", None), "nl": (r"kg|kilo('?s)?|kilogram", r"g|gram", r"ml|milliliter", r"€|euro('?s)?", None),
    "pl": (r"kg|kilo|kilogram(y|ów|a|ach)?", r"g|gram(y|ów|a|ach)?", r"ml|mililitr(y|ów|a|ach)?", r"€|euro", r"zł|złot(ych|e|y|ego)"),
    "pt-BR": (r"kg|quilos?|quilogramas?", r"g|gramas?", r"ml|mililitros?", r"€|euros?", r"real|reais"),
    "ru": (r"кг|кило|килограмм(а|ов|ы|ах)?", r"г|грамм(а|ов|ы|ах)?", r"мл|миллилитр(а|ов|ы|ах)?", r"€|евро", r"₽|руб|рубл(ь|я|ей|и|ях)"),
    "uk": (r"кг|кіло|кілограм(а|и|ів|ах|ми)?", r"г|грам(а|и|ів|ах)?", r"мл|мілілітр(а|и|ів|ах)?", r"€|євро", r"₴|грн|грив(ня|ні|ень|нях)")}
for _l, _v in _PLUS.items():
    UNITES[_l].update({k: m for k, m in zip(("kg", "g", "ml", "€", "monnaie"), _v) if m})
UNITES["ru"]["год"] = r"год(а|у|ы|ах|ом)?|гг"  # « г » seul est ambigu : « г. » est lu avant comme année, sinon gramme
COLLE = {"de": r"(\w+)einhalb", "nl": r"(\w+?)[eë]nhal(?:f|ve)"}

ENTRE = {"en": "to", "fr": "à", "de": "bis|zu", "es": "a", "it": "a|al", "nl": "tot", "pl": "do", "pt-BR": "a", "ru": "до", "uk": "до"}
DEMI = {"en": r"and a half|and one half", "fr": r"et demie?", "de": r"einhalb", "es": r"y medi[oa]", "it": r"e mezz[oa]", "nl": r"en een half|en een halve", "pl": r"i pół", "pt-BR": r"e mei[oa]", "ru": r"с половиной", "uk": r"з половиною"}
QUARTS = {"en": r"(and )?(three|3) (quarters|fourths)", "fr": r"(et )?(trois|3) quarts", "de": r"dreiviertel|(drei|3) viertel", "es": r"(y )?(tres|3) cuartos", "it": r"(e )?(tre|3) quarti", "nl": r"(en )?(drie|3) ?kwart", "pl": r"(i )?(trzy|3) czwarte",
          "pt-BR": r"(e )?(três|3) quartos", "ru": r"(и )?(три|3) четверти", "uk": r"(і )?(три|3) чверті"}


def _romain(m):
    r = m.group(1)
    if len(r) < 2 or not ROMAIN.fullmatch(r): return m.group(0)
    v = [_R[c] for c in r]
    return str(sum(-x if i + 1 < len(v) and x < v[i + 1] else x for i, x in enumerate(v)))


def mots(texte, langue):
    """Suite de mots sous leur écriture commune."""
    l = langue
    t = texte.replace("’", "'").replace("ʼ", "'")
    for c, f in (("½", " 1/2"), ("¾", " 3/4"), ("¼", " 1/4")): t = t.replace(c, f)
    t = re.sub(r"\b([IVX]+)(er|e|è|ème|eme|ième|th|º|ª)?\b", _romain, t)
    t = t.lower().replace("œ", "oe").replace("æ", "ae").replace("\N{NO-BREAK SPACE}", " ").replace("\N{NARROW NO-BREAK SPACE}", " ").replace("\N{NON-BREAKING HYPHEN}", "-")
    for a, b in ABREV[l]: t = re.sub(a, b, t)
    t = re.sub(r"(\d)[ºª]", r"\1", t)
    t = re.sub(r"(\d)['-]?(" + ORDINAL[l] + r")(?!\w)", r"\1", t)
    if l in ("de", "pl"): t = re.sub(r"\b(\d{1,2})\.(?=\s|,|$)", r"\1 ", t)
    for f, d in (("3/4", "75"), ("1/2", "5"), ("1/4", "25")): t = re.sub(r"(\d) " + f + r"(?!\d)", r"\1." + d, t)
    t = re.sub(r"\b0?(\d{1,2}) ?[h:] ?(\d{2})(?!\d)", r"\1:\2", t)
    t = re.sub(r"\b(\d+):(\d)(?!\d)", r"\1 \2", t)
    t = re.sub(r"(\d) ?[-–~] ?(?=\d)", r"\1 ; ", t)
    t = re.sub(r"\br ?\$ ?(\d+(?:[.,]\d+)*)", r"\1 reais", t)
    t = re.sub(r"([$€]) ?(\d+(?:[.,]\d+)*)", r"\2 \1", t)
    s = " ".join(e2.normaliser(t, l))
    s = re.sub(r"(?<!\S)(pour cent|por ciento|per cento|por cento|per cent)(?!\S)", "%", s)  # sinon « cent » serait lu comme 100
    s = re.sub(r"(?<!\S)(\d+)" + DEC + r"00(?!\S)", r"\1", s)
    if l in COLLE:  # « zweieinhalb », « tweeënhalve »
        s = re.sub(r"(?<!\S)" + COLLE[l] + r"(?!\S)", lambda m: str(genre(m.group(1), l)[1]) + DEC + "5" if genre(m.group(1), l)[0] == "n" else m.group(0), s)
    s = " ".join(lire_nombres(s.split(), l)) if not re.search(QUARTS[l] + "|" + DEMI[l], s) else _fractions(s, l)
    s = re.sub(r"(?<!\S)(?:moins|minus|menos|meno|min|минус|мінус) (?=\d)", "− ", s)
    if l in ("it", "es", "pt-BR"):  # « alle quattordici e trenta »
        s = re.sub(r"(?<!\S)(alle|delle|dalle|le|las|às|as|das) (\d|1\d|2[0-4]) [ey] ([1-5]\d)(?!\S)", r"\1 \2" + DEC + r"\3", s)
    nb = r"(?<!\S)(\d+(?:" + DEC + r"\d+)?) "
    for forme, motif in UNITES[l].items():
        if forme == "km":
            s = re.sub(nb + r"(?:" + motif + r")(?: (?:" + PAR_HEURE[l] + r"|h|ч|год|st))(?!\S)", r"\1 km/h", s)
        s = re.sub(nb + r"(?:" + motif + r")(?!\S)", (r"\1 " + forme).rstrip(), s)
    if "" in UNITES[l] and re.search(r"\d ?h\b|heure|uhr|uur|час|годин|hora", t):  # « 7 heures 30 » : l'unité vient d'être retirée
        s = re.sub(r"(?<!\S)([01]?\d|2[0-4]) ([0-5]\d)(?!\S)", r"\1" + DEC + r"\2", s) if not re.search(r"\d ;", t) else s
    s = re.sub(nb + r"(?:" + ENTRE[l] + r") (?=\d|(?:" + "|".join(UNS[l]) + r")(?!\S))", r"\1 ", s)
    return s.split()


def _fractions(s, l):
    """« vingt neuf et trois quarts » : la fraction est mise de côté, le nombre est lu, puis réuni."""
    s = re.sub(r" (?:" + QUARTS[l] + r")(?!\S)", " @75", s)
    s = re.sub(r" (?:" + DEMI[l] + r")(?!\S)", " @5", s)
    s = " ".join(lire_nombres(s.split(), l))
    s = re.sub(r"(?<!\S)(\d+) @(\d+)", r"\1" + DEC + r"\2", s)
    s = re.sub(r"(?<!\S)(\d+) (\S+) @(\d+)", r"\1" + DEC + r"\3 \2", s)  # « deux kilos et demi »
    return s.replace("@75", "3 4").replace("@5", "1 2")


def egaux(a, b, langue):
    if a == b: return True
    if b in ("1", "2"): a, b = b, a
    return a == "1" and b in UNS[langue] or a == "2" and b in DEUXIEMES[langue]


def _code(ws, langue):
    """« 4 7 un 9 » : chiffres dictés un par un."""
    s = "".join("1" if w in UNS[langue] else w for w in ws)
    return s if s.isdigit() and s.isascii() else None


def aligner(r, h, langue):
    """Fautes minimales et opérations [(sorte, début réf, fin réf, début texte, fin texte)]. Sortes : = s (remplacé) o (oublié) a (ajouté)."""
    n, m = len(r), len(h)
    d = [[0] * (m + 1) for _ in range(n + 1)]
    p = [[None] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        for j in range(m + 1):
            if not i and not j: continue
            c = []
            if i and j:
                e = egaux(r[i - 1], h[j - 1], langue)
                c.append((d[i - 1][j - 1] + (not e), 0 if e else 1, "=" if e else "s", 1, 1))
                nombre = (r[i - 1][-1].isdigit() or r[i - 1] in UNS[langue]) and (h[j - 1][-1].isdigit() or h[j - 1] in UNS[langue])
                fin = nombre or r[i - 1][-1] == h[j - 1][-1]
                for a in range(1, min(4, i) + 1) if fin else ():
                    for b in range(1, min(4, j) + 1):
                        if a + b > 2 and 1 in (a, b) and ("".join(r[i - a:i]) == "".join(h[j - b:j]) or nombre and _code(r[i - a:i], langue) is not None and _code(r[i - a:i], langue) == _code(h[j - b:j], langue)):
                            c.append((d[i - a][j - b], 0, "=", a, b))
            if i: c.append((d[i - 1][j] + 1, 2, "o", 1, 0))
            if j: c.append((d[i][j - 1] + 1, 3, "a", 0, 1))
            x = min(c); d[i][j] = x[0]; p[i][j] = x[2:]
    ops, i, j = [], n, m
    while i or j:
        s, a, b = p[i][j]
        ops.append((s, i - a, i, j - b, j)); i -= a; j -= b
    return d[n][m], ops[::-1]


def noter(reference, langue, entendu):
    r, s = mots(reference, langue), e2.normaliser(reference, langue)
    return aligner(r, mots(entendu, langue), langue)[0], len(r), e2.distance(s, e2.normaliser(entendu, langue)), len(s)


def a_nombre(reference, langue):
    """Phrase à nombres, d'après la référence seule : chiffre, chiffre romain ou nombre en lettres à partir de deux."""
    return bool(re.search(r"\d", reference)) or any(x[0].isdigit() for x in mots(reference, langue))
