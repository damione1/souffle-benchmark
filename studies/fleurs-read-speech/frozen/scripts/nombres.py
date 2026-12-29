"""Nombres écrits en lettres, dans les 10 langues : lexique et lecture d'une suite de mots.

lire_nombres(mots, langue) remplace chaque suite de mots qui forme un nombre par ce nombre en chiffres.
« un » seul reste un mot (c'est aussi un article) : regles3.egaux dit que « 1 » et « un » sont pareils.
Les ordinaux prennent la valeur du nombre. Mots déjà passés par regles_etude2.normaliser.
"""
import functools, re

DEC = "·"


def _table(texte, debut):
    """« a/b c d » : valeurs qui montent de 1 depuis debut, variantes séparées par /."""
    return {v: debut + i for i, g in enumerate(texte.split()) for v in g.split("/")}


def _dizaines(texte, debut=20):
    return {v: debut + 10 * i for i, g in enumerate(texte.split()) for v in g.split("/")}


def _centaines(texte):
    return {v: 100 * (i + 1) for i, g in enumerate(texte.split()) for v in g.split("/")}


UNS = {
    "en": "one first", "fr": "un une premier première", "de": "ein eine einen einem einer eines eins erste ersten erster erstes erstem",
    "es": "un una uno primer primero primera", "it": "un uno una primo prima", "nl": "een één eerste",
    "pl": "jeden jedna jedno jednego jednej jednym jedną pierwszy pierwsza pierwsze pierwszego pierwszej pierwszym",
    "pt-BR": "um uma primeiro primeira", "ru": "один одна одно одного одной одну одним одном первый первая первое первого первой первом первую",
    "uk": "один одна одно одне одного однієї одну одним одному перший перша перше першого першої першому першу"}
UNS = {l: set(t.split()) for l, t in UNS.items()}
DEUXIEMES = {"en": "second", "fr": "second seconde", "de": "", "es": "segundo segunda", "it": "secondo seconda", "nl": "", "pl": "drugi druga drugie drugiego drugiej drugim",
             "pt-BR": "segundo segunda", "ru": "второй вторая второе второго втором вторую", "uk": "другий друга друге другого другої другому другу"}
DEUXIEMES = {l: set(t.split()) for l, t in DEUXIEMES.items()}

N, H = {}, {}
N["en"] = _table("zero _ two three/third four/fourth five/fifth six/sixth seven/seventh eight/eighth nine/ninth ten/tenth eleven/eleventh twelve/twelfth thirteen/thirteenth fourteen/fourteenth fifteen/fifteenth sixteen/sixteenth seventeen/seventeenth eighteen/eighteenth nineteen/nineteenth", 0) | \
    _dizaines("twenty/twentieth thirty/thirtieth forty/fortieth fifty/fiftieth sixty/sixtieth seventy/seventieth eighty/eightieth ninety/ninetieth")
N["fr"] = _table("zéro _ deux/deuxième trois/troisième quatre/quatrième cinq/cinquième six/sixième sept/septième huit/huitième neuf/neuvième dix/dixième onze/onzième douze/douzième treize/treizième quatorze/quatorzième quinze/quinzième seize/seizième", 0) | \
    _dizaines("vingt/vingts/vingtième trente/trentième quarante/quarantième cinquante/cinquantième soixante/soixantième septante huitante/octante nonante")
N["es"] = _table("cero _ dos tres/tercer/tercero/tercera cuatro/cuarto/cuarta cinco/quinto/quinta seis/sexto/sexta siete/séptimo/séptima ocho/octavo/octava nueve/noveno/novena diez/décimo/décima once/undécimo/undécima doce/duodécimo trece catorce quince dieciséis diecisiete dieciocho diecinueve veinte/vigésimo veintiuno/veintiún/veintiuna veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve", 0) | \
    _dizaines("treinta cuarenta cincuenta sesenta setenta ochenta noventa", 30)
H["es"] = _centaines("cien/ciento doscientos/doscientas trescientos/trescientas cuatrocientos/cuatrocientas quinientos/quinientas seiscientos/seiscientas setecientos/setecientas ochocientos/ochocientas novecientos/novecientas")
N["pt-BR"] = _table("zero _ dois/duas três/terceiro/terceira quatro/quarto/quarta cinco/quinto/quinta seis/sexto/sexta sete/sétimo/sétima oito/oitavo/oitava nove/nono/nona dez/décimo/décima onze doze treze quatorze/catorze quinze dezesseis/dezasseis dezessete/dezassete dezoito dezenove/dezanove", 0) | \
    _dizaines("vinte/vigésimo trinta/trigésimo quarenta cinquenta/cinqüenta sessenta setenta oitenta noventa")
H["pt-BR"] = _centaines("cem/cento duzentos/duzentas trezentos/trezentas quatrocentos/quatrocentas quinhentos/quinhentas seiscentos/seiscentas setecentos/setecentas oitocentos/oitocentas novecentos/novecentas")
N["pl"] = _table("zero _ dwa/dwie/dwóch/dwu/dwom/dwoma/dwaj/dwoje trzy/trzech/trzem/trzema/trzej/troje cztery/czterech/czterem/czterema/czterej/czworo pięć/pięciu/pięcioma sześć/sześciu/sześcioma siedem/siedmiu/siedmioma osiem/ośmiu/ośmioma dziewięć/dziewięciu/dziewięcioma dziesięć/dziesięciu/dziesięcioma jedenaście/jedenastu dwanaście/dwunastu trzynaście/trzynastu czternaście/czternastu piętnaście/piętnastu szesnaście/szesnastu siedemnaście/siedemnastu osiemnaście/osiemnastu dziewiętnaście/dziewiętnastu", 0) | \
    _dizaines("dwadzieścia/dwudziestu trzydzieści/trzydziestu czterdzieści/czterdziestu pięćdziesiąt/pięćdziesięciu sześćdziesiąt/sześćdziesięciu siedemdziesiąt/siedemdziesięciu osiemdziesiąt/osiemdziesięciu dziewięćdziesiąt/dziewięćdziesięciu")
H["pl"] = _centaines("sto/stu dwieście/dwustu trzysta/trzystu czterysta/czterystu pięćset/pięciuset sześćset/sześciuset siedemset/siedmiuset osiemset/ośmiuset dziewięćset/dziewięciuset")
N["ru"] = _table("ноль/нуль _ два/две/двух/двум/двумя/двое/двоих три/трех/трем/тремя/трое/троих четыре/четырех/четырем/четырьмя пять/пяти/пятью шесть/шести/шестью семь/семи/семью восемь/восьми/восемью девять/девяти/девятью десять/десяти/десятью одиннадцать/одиннадцати двенадцать/двенадцати тринадцать/тринадцати четырнадцать/четырнадцати пятнадцать/пятнадцати шестнадцать/шестнадцати семнадцать/семнадцати восемнадцать/восемнадцати девятнадцать/девятнадцати", 0) | \
    _dizaines("двадцать/двадцати/двадцатью тридцать/тридцати/тридцатью сорок/сорока пятьдесят/пятидесяти шестьдесят/шестидесяти семьдесят/семидесяти восемьдесят/восьмидесяти девяносто/девяноста")
H["ru"] = _centaines("сто/ста двести/двухсот/двумстам триста/трехсот четыреста/четырехсот пятьсот/пятисот шестьсот/шестисот семьсот/семисот восемьсот/восьмисот девятьсот/девятисот")
N["uk"] = _table("нуль/ноль _ два/дві/двох/двом/двома/двоє три/трьох/трьом/трьома/троє чотири/чотирьох/чотирьом/чотирма пять/пяти/пятьох/пятьма шість/шести/шістьох сім/семи/сімох вісім/восьми/вісьмох девять/девяти/девятьох десять/десяти/десятьох одинадцять/одинадцяти дванадцять/дванадцяти тринадцять/тринадцяти чотирнадцять/чотирнадцяти пятнадцять/пятнадцяти шістнадцять/шістнадцяти сімнадцять/сімнадцяти вісімнадцять/вісімнадцяти девятнадцять/девятнадцяти", 0) | \
    _dizaines("двадцять/двадцяти тридцять/тридцяти сорок/сорока пятдесят/пятдесяти шістдесят/шістдесяти сімдесят/сімдесяти вісімдесят/вісімдесяти девяносто/девяноста")
H["uk"] = _centaines("сто/ста двісті/двохсот триста/трьохсот чотириста/чотирьохсот пятсот/пятисот шістсот/шестисот сімсот/семисот вісімсот/восьмисот девятсот/девятисот")
for _l in N:
    N[_l].pop("_", None)

# Ordinaux des langues slaves : radical, puis une fin d'adjectif.
_ORD = {
    "pl": (r"(y|a|e|ego|ej|emu|ym|ych|ymi|i|iego|iej|iemu|im|ich|imi|ia|ie|ią|ą)", {"trzec": 3, "czwart": 4, "piąt": 5, "szóst": 6, "siódm": 7, "ósm": 8, "dziewiąt": 9, "dziesiąt": 10, "jedenast": 11, "dwunast": 12,
        "trzynast": 13, "czternast": 14, "piętnast": 15, "szesnast": 16, "siedemnast": 17, "osiemnast": 18, "dziewiętnast": 19, "dwudziest": 20, "trzydziest": 30, "czterdziest": 40, "pięćdziesiąt": 50,
        "sześćdziesiąt": 60, "siedemdziesiąt": 70, "osiemdziesiąt": 80, "dziewięćdziesiąt": 90}),
    "ru": (r"(ый|ий|ой|ая|ое|ые|ого|его|ьего|ому|ьему|ым|ьим|ом|ьем|ем|ую|ью|ых|ьих|ыми|ья|ье|ьи|ьей|ей)", {"трет": 3, "четверт": 4, "пят": 5, "шест": 6, "седьм": 7, "восьм": 8, "девят": 9, "десят": 10, "одиннадцат": 11,
        "двенадцат": 12, "тринадцат": 13, "четырнадцат": 14, "пятнадцат": 15, "шестнадцат": 16, "семнадцат": 17, "восемнадцат": 18, "девятнадцат": 19, "двадцат": 20, "тридцат": 30, "сороков": 40,
        "пятидесят": 50, "шестидесят": 60, "семидесят": 70, "восьмидесят": 80, "девяност": 90}),
    "uk": (r"(ий|ій|а|я|е|є|і|ого|ього|ої|ьої|ому|ьому|им|ім|ою|ьою|у|ю|их|іх|ими|іми)", {"трет": 3, "четверт": 4, "пят": 5, "шост": 6, "сьом": 7, "восьм": 8, "девят": 9, "десят": 10, "одинадцят": 11,
        "дванадцят": 12, "тринадцят": 13, "чотирнадцят": 14, "пятнадцят": 15, "шістнадцят": 16, "сімнадцят": 17, "вісімнадцят": 18, "девятнадцят": 19, "двадцят": 20, "тридцят": 30, "сороков": 40,
        "пятдесят": 50, "шістдесят": 60, "сімдесят": 70, "вісімдесят": 80, "девяност": 90}),
}
_MULT = {  # cent multiplicateur, mille, million, milliard
    "en": ("hundred|hundredth", "thousand|thousandth", "million", "billion"), "fr": ("cent|cents|centième", "mille|mil|millième", "millions?", "milliards?"),
    "de": ("hundert", "tausend", "million(en)?", "milliarden?"), "nl": ("honderd", "duizend", "miljoen", "miljard"),
    "es": (None, "mil", "mill(ón|ones)", None), "it": (None, "mila", "milion[ei]", "miliard[oi]"), "pt-BR": (None, "mil", "milh(ão|ões)", "bilh(ão|ões)"),
    "pl": (None, "tysi(ąc|ące|ęcy|ąca|ącu|ącom|ącami|ącach)", "milion(y|ów|a|om|ami|ach)?", "miliard(y|ów|a|om|ami|ach)?"),
    "ru": (None, "тысяч(а|и|у|е|ей|ам|ами|ах)?", "миллион(а|ов|ы|у|ам|ами|ах)?", "миллиард(а|ов|ы|у|ам|ами|ах)?"),
    "uk": (None, "тисяч(а|і|у|ею|ам|ами|ах)?", "мільйон(а|ів|и|у|ам|ами|ах)?", "мільярд(а|ів|и|у|ам|ами|ах)?")}
LIAISON = {"en": {"and"}, "fr": {"et"}, "es": {"y"}, "pt-BR": {"e"}}
VIRGULE = {"en": {"point"}, "fr": {"virgule"}, "de": {"komma"}, "es": {"coma"}, "it": {"virgola"}, "nl": {"komma"}, "pl": {"przecinek"}, "pt-BR": {"vírgula"}, "ru": {"целых", "целая"}, "uk": {"цілих", "ціла"}}
_FIN_DECIMALE = {"ru": r"десят(ых|ая)|сот(ых|ая)", "uk": r"десят(их|а)|сот(их|а)"}


def _composes(langue):
    """Nombres écrits en un seul mot : allemand, néerlandais, italien. Mot -> valeur."""
    if langue == "de":
        u = "_ ein zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn".split()
        d = "_ _ zwanzig dreissig vierzig fünfzig sechzig siebzig achtzig neunzig".split()
        def b100(n):
            return [u[n]] if n < 20 else [d[n // 10]] if n % 10 == 0 else [u[n % 10] + "und" + d[n // 10]]
        cent, mille = "hundert", "tausend"
    elif langue == "nl":
        u = "_ een twee drie vier vijf zes zeven acht negen tien elf twaalf dertien veertien vijftien zestien zeventien achttien negentien".split()
        d = "_ _ twintig dertig veertig vijftig zestig zeventig tachtig negentig".split()
        def b100(n):
            if n < 20: return [u[n]]
            if n % 10 == 0: return [d[n // 10]]
            return [u[n % 10] + j + d[n // 10] for j in ("en", "ën")]
        cent, mille = "honderd", "duizend"
    else:
        u = "_ uno due tre quattro cinque sei sette otto nove dieci undici dodici tredici quattordici quindici sedici diciassette diciotto diciannove".split()
        d = "_ _ venti trenta quaranta cinquanta sessanta settanta ottanta novanta".split()
        def b100(n):
            if n < 20: return [u[n]]
            a, r = d[n // 10], n % 10
            if r == 0: return [a]
            base = (a[:-1] if r in (1, 8) else a) + u[r]
            return [base] + ([base[:-1] + "é"] if r == 3 else []) + ([base[:-1]] if r == 1 else [])
        cent, mille = "cento", "mila"
    out = {}

    def poser(w, n):
        out.setdefault(w, n)
        if langue == "de":
            f = n % 100
            r = (w[:-4] + "dritt" if f == 3 else w[:-6] + "siebt" if f == 7 else w if f == 8 else w + ("t" if 0 < f < 20 else "st"))
            for x in ("e", "en", "er", "es", "em"): out.setdefault(r + x, n)
        elif langue == "nl":
            f = n % 100
            out.setdefault(w[:-4] + "derde" if f == 3 else w + ("de" if 0 < f < 20 and f != 8 else "ste"), n)
        elif n > 10:
            r = w if w.endswith(("tre", "sei")) else w[:-1] + "e" if w.endswith("tré") else w[:-1]
            for x in "oaie": out.setdefault(r + "esim" + x, n)

    def b1000(n):
        if n < 100: return b100(n)
        c, r = divmod(n, 100)
        if langue == "it":
            t = (u[c] if c > 1 else "") + cent
            q = b100(r) + (["tré"] if r == 3 else []) if r else [""]
            return [t + x for x in q] + ([t[:-1] + x for x in q] if r and (r == 8 or 80 <= r < 90) else [])
        tetes = [cent, u[1] + cent] if c == 1 else [u[c] + cent]
        return [t + x for t in tetes for x in (b100(r) if r else [""])]
    for n in range(2, 1000):
        for w in b1000(n): poser(w, n)
    if langue != "it":
        for c in range(11, 20):
            for r in range(100):
                for x in (b100(r) if r else [""]): poser(u[c] + cent + x, 100 * c + r)
    for m in range(1, 1000):
        if langue == "it": tetes = ["mille"] if m == 1 else [x + mille for x in b1000(m)]
        else: tetes = [mille, u[1] + mille] if m == 1 else [x + mille for x in b1000(m)]
        for t in tetes:
            out.setdefault(t, 1000 * m)
            if m <= 3:
                for r in range(1, 1000):
                    for x in b1000(r) + (["tré"] if langue == "it" and r == 3 else []): poser(t + x, 1000 * m + r)
    if langue == "de": out.update(null=0, zwo=2)
    if langue == "nl": out.update(nul=0)
    if langue == "it":
        out.update(zero=0, cento=100, mille=1000)
        for i, w in enumerate("terz quart quint sest settim ottav non decim".split(), 3):
            for f in ("o", "a", "i", "e"): out.setdefault(w + f, i)
        for w in ("none", "noni", "sesti"): out.pop(w, None)
    for w in UNS[langue] | {""}: out.pop(w, None)
    return out


COMPOSES = {l: _composes(l) for l in ("de", "nl", "it")}


@functools.lru_cache(None)
def genre(mot, langue):
    """(sorte, valeur) : n moins de 100, h centaine fixe, H cent, T mille, M million, B milliard, c mot composé, u un, d chiffres."""
    if re.fullmatch(r"\d+(" + DEC + r"\d+)?", mot): return "d", mot
    if mot in UNS[langue]: return "u", 1
    for sorte, motif in zip("HTMB", _MULT[langue]):
        if motif and re.fullmatch(motif, mot): return sorte, {"H": 100, "T": 1000, "M": 10**6, "B": 10**9}[sorte]
    if langue in COMPOSES:
        v = COMPOSES[langue].get(mot)
        return ("", 0) if v is None else ("n", v) if v < 100 else ("c", v)
    if mot in H.get(langue, ()): return "h", H[langue][mot]
    if mot in N[langue]: return "n", N[langue][mot]
    if langue in _ORD:
        fin, rad = _ORD[langue]
        for r in sorted(rad, key=len, reverse=True):
            if mot.startswith(r) and re.fullmatch(fin, mot[len(r):]): return "n", rad[r]
    return "", 0


def _sous100(g, i, l):
    """(valeur, position suivante) d'un nombre de 0 à 99, ou None."""
    s, v = g(i)
    if s == "u": return 1, i + 1
    if s != "n": return None
    if l == "fr":
        if v == 4 and g(i + 1) == ("n", 20): v, i = 80, i + 1
        s2, v2 = g(i + 1)
        if v == 10 and s2 == "n" and v2 in (7, 8, 9): return v + v2, i + 2
        if v in (60, 80) and s2 == "n" and 10 <= v2 <= 16:
            s3, v3 = g(i + 2)
            return (v + 10 + v3, i + 3) if v2 == 10 and s3 == "n" and v3 in (7, 8, 9) else (v + v2, i + 2)
        if v == 60 and s2 == "&" and g(i + 2) == ("n", 11): return 71, i + 3
    if v >= 20 and v % 10 == 0:
        s2, v2 = g(i + 1)
        if s2 in ("n", "u") and 1 <= v2 <= 9: return v + v2, i + 2
        if s2 == "&":
            s3, v3 = g(i + 2)
            if (s3 == "u" and l in ("fr", "es", "pt-BR")) or (s3 == "n" and 2 <= v3 <= 9 and l in ("es", "pt-BR")): return v + v3, i + 3
    return v, i + 1


def _sous1000(g, i, l):
    s, v = g(i)
    if s == "c":
        if v % 100 == 0 and g(i + 1)[0] == "n":
            r = _sous100(g, i + 1, l)
            return v + r[0], r[1]
        return v, i + 1
    if s in ("h", "H"):
        tete, j = v, i + 1
    else:
        r = _sous100(g, i, l)
        if not r: return None
        if g(r[1])[0] != "H" or r[0] == 0: return r
        tete, j = r[0] * 100, r[1] + 1
    k = j + 1 if g(j)[0] == "&" and l in ("en", "pt-BR") else j
    r = _sous100(g, k, l)
    if r and r[0] and g(r[1])[0] != "H": return tete + r[0], r[1]
    return tete, j


def _nombre(g, i, l):
    """(texte en chiffres, position suivante) du plus long nombre qui commence en i, ou None."""
    s, v = g(i)
    if s == "d":
        j, x = i + 1, float(v.replace(DEC, "."))
        while g(j)[0] in ("T", "M", "B"):
            x *= g(j)[1]; j += 1
        return (str(round(x)), j) if j > i + 1 else None
    total, j, plafond, lus = 0, i, 10**12, 0
    while True:
        k = j + 1 if lus and g(j)[0] == "&" and l in ("en", "pt-BR") else j
        s, v = g(k)
        if s in ("T", "M", "B"):
            groupe, fin = 1, k
        else:
            r = _sous1000(g, k, l)
            if not r: break
            groupe, fin = r
        s2, m = g(fin)
        if s2 in ("T", "M", "B") and m < plafond and groupe < 1000:
            total += groupe * m; plafond = m; j = fin + 1; lus += 1
            continue
        if fin == k or (lus and groupe >= plafond): break
        total += groupe; j = fin; lus += 1
        if groupe >= 1000 and groupe % 1000 == 0 and plafond > 1000:
            plafond = 1000
            continue
        break
    if not lus or (j == i + 1 and g(i)[0] == "u"): return None
    return str(total), j


def lire_nombres(mots, l):
    mots = list(mots)
    lien = LIAISON.get(l, set())

    def g(i):
        if i >= len(mots): return "", 0
        return ("&", 0) if mots[i] in lien else genre(mots[i], l)
    out, i, lettres = [], 0, []
    while i < len(mots):
        r = _nombre(g, i, l)
        if not r:
            out.append(mots[i]); lettres.append(False); i += 1
            continue
        out.append(r[0]); lettres.append(True); i = r[1]
    # années « nineteen ninety », heures « eleven thirty five », décimales en lettres
    k, z = 0, []
    while k < len(out):
        a, b = out[k], out[k + 1] if k + 1 < len(out) else ""
        deux = lettres[k] and k + 1 < len(out) and lettres[k + 1] and len(b) == 2 and len(a) <= 2
        if deux and 13 <= int(a) <= 20 and l in ("en", "nl"):
            z.append(a + b); k += 2
        elif deux and int(a) <= 24 and 10 <= int(b) <= 59:
            z.append(a + DEC + b); k += 2
        elif b in VIRGULE[l] and a.isdigit() and k + 2 < len(out) and out[k + 2].isdigit():
            j, d = k + 3, out[k + 2]
            while j < len(out) and lettres[j] and len(out[j]) == 1:
                d += out[j]; j += 1
            if l in _FIN_DECIMALE and j < len(out) and (out[j] == "10" or re.fullmatch(_FIN_DECIMALE[l], out[j])): j += 1
            z.append(a + DEC + d); k = j
        else:
            z.append(a); k += 1
    return z
