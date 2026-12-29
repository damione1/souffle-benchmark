"""Tests de compter.py. Lancer : python3 -m unittest test_compter (dans ce dossier)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

import compter as c

ICI = os.path.dirname(os.path.abspath(__file__))
TIRET_DEMI, TIRET_CADRATIN = chr(0x2013), chr(0x2014)


def f(lang, a, b):
    return c.compte(c.normalise(a, lang), c.normalise(b, lang))


# ---- Nombres en lettres, écrits par un second programme propre aux tests.
def simple(n, u, d, cent, mille, lien=" "):
    """Langues où l'on enchaîne les mots : milliers, centaines, dizaines, unités."""
    p = []
    if n >= 1000:
        p.append(mille(n // 1000))
        n %= 1000
    if n >= 100:
        p.append(cent[n // 100])
        n %= 100
    if n >= 20:
        p.append(d[n // 10] + (lien + u[n % 10] if n % 10 else ""))
    elif n:
        p.append(u[n])
    return " ".join(p)


def en(n, et=" and "):
    u = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
         "eighteen nineteen").split()
    d = "- - twenty thirty forty fifty sixty seventy eighty ninety".split()
    if n >= 1000:
        r = n % 1000
        return en(n // 1000, et) + " thousand" + ((et if r < 100 else " ") + en(r, et) if r else "")
    if n >= 100:
        return u[n // 100] + " hundred" + (et + en(n % 100, et) if n % 100 else "")
    return u[n] if n < 20 else d[n // 10] + ("-" + u[n % 10] if n % 10 else "")


def fr(n):
    u = "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf".split()
    d = "- - vingt trente quarante cinquante soixante soixante quatre-vingt quatre-vingt".split()
    if n >= 1000:
        return ("" if n < 2000 else fr(n // 1000) + " ") + "mille" + (" " + fr(n % 1000) if n % 1000 else "")
    if n >= 100:
        k, r = divmod(n, 100)
        return ("" if k == 1 else u[k] + " ") + ("cents" if k > 1 and not r else "cent") + (" " + fr(r) if r else "")
    if n < 20:
        return u[n]
    t, r = divmod(n, 10)
    if t in (7, 9):
        r += 10
    if r == 0:
        return "quatre-vingts" if n == 80 else d[t]
    return d[t] + (" et " if r in (1, 11) and t < 8 else "-") + u[r]


def germ(n, u, d, liant, cent, mille):
    if n >= 1000:
        k, r = divmod(n, 1000)
        return ("" if k == 1 else germ(k, u, d, liant, cent, mille)) + mille + (germ(r, u, d, liant, cent, mille) if r else "")
    if n >= 100:
        k, r = divmod(n, 100)
        return ("" if k == 1 else u[k]) + cent + (germ(r, u, d, liant, cent, mille) if r else "")
    if n < 20:
        return u[n]
    return (liant(u[n % 10]) if n % 10 else "") + d[n // 10]


def de(n):
    u = "null ein zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn".split()
    return germ(n, u, "- - zwanzig dreißig vierzig fünfzig sechzig siebzig achtzig neunzig".split(), lambda x: x + "und", "hundert", "tausend") + ("s" if n % 100 == 1 else "")


def nl(n):
    u = "nul een twee drie vier vijf zes zeven acht negen tien elf twaalf dertien veertien vijftien zestien zeventien achttien negentien".split()
    return germ(n, u, "- - twintig dertig veertig vijftig zestig zeventig tachtig negentig".split(),
                lambda x: x + ("ën" if x[-1] == "e" else "en"), "honderd", "duizend")


def it(n):
    u = "zero uno due tre quattro cinque sei sette otto nove dieci undici dodici tredici quattordici quindici sedici diciassette diciotto diciannove".split()
    d = "- - venti trenta quaranta cinquanta sessanta settanta ottanta novanta".split()
    if n >= 1000:
        return ("mille" if n < 2000 else it(n // 1000) + "mila") + (it(n % 1000) if n % 1000 else "")
    if n >= 100:
        return ("" if n < 200 else u[n // 100]) + "cento" + (it(n % 100) if n % 100 else "")
    if n < 20:
        return u[n]
    t, r = d[n // 10], n % 10
    return t if not r else (t[:-1] if r in (1, 8) else t) + ("tré" if r == 3 else u[r])


def es(n):
    u = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve "
         "veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis veintisiete veintiocho veintinueve").split()
    d = "- - - treinta cuarenta cincuenta sesenta setenta ochenta noventa".split()
    h = "- ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos".split()
    if n >= 1000:
        return ("mil" if n < 2000 else es(n // 1000) + " mil") + (" " + es(n % 1000) if n % 1000 else "")
    if n >= 100:
        return "cien" if n == 100 else h[n // 100] + (" " + es(n % 100) if n % 100 else "")
    return u[n] if n < 30 else d[n // 10] + (" y " + u[n % 10] if n % 10 else "")


def pt(n):
    u = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete dezoito dezenove".split()
    d = "- - vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()
    h = "- cento duzentos trezentos quatrocentos quinhentos seiscentos setecentos oitocentos novecentos".split()
    if n >= 1000:
        r = n % 1000
        return ("mil" if n < 2000 else pt(n // 1000) + " mil") + ((" e " if r < 100 or r % 100 == 0 else " ") + pt(r) if r else "")
    if n >= 100:
        return "cem" if n == 100 else h[n // 100] + (" e " + pt(n % 100) if n % 100 else "")
    return u[n] if n < 20 else d[n // 10] + (" e " + u[n % 10] if n % 10 else "")


def pl(n):
    u = ("- jeden dwa trzy cztery pięć sześć siedem osiem dziewięć dziesięć jedenaście dwanaście trzynaście czternaście piętnaście szesnaście "
         "siedemnaście osiemnaście dziewiętnaście").split()
    d = "- - dwadzieścia trzydzieści czterdzieści pięćdziesiąt sześćdziesiąt siedemdziesiąt osiemdziesiąt dziewięćdziesiąt".split()
    h = "- sto dwieście trzysta czterysta pięćset sześćset siedemset osiemset dziewięćset".split()
    return simple(n, u, d, h, lambda k: "tysiąc" if k == 1 else u[k] + (" tysiące" if k < 5 else " tysięcy"))


def pl_gen(n):
    u = ("- jednego dwóch trzech czterech pięciu sześciu siedmiu ośmiu dziewięciu dziesięciu jedenastu dwunastu trzynastu czternastu piętnastu "
         "szesnastu siedemnastu osiemnastu dziewiętnastu").split()
    d = ("- - dwudziestu trzydziestu czterdziestu pięćdziesięciu sześćdziesięciu siedemdziesięciu osiemdziesięciu dziewięćdziesięciu").split()
    h = "- stu dwustu trzystu czterystu pięciuset sześciuset siedmiuset ośmiuset dziewięciuset".split()
    return simple(n, u, d, h, lambda k: "jednego tysiąca" if k == 1 else u[k] + " tysięcy")


def ru(n):
    u = ("- один два три четыре пять шесть семь восемь девять десять одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать "
         "семнадцать восемнадцать девятнадцать").split()
    d = "- - двадцать тридцать сорок пятьдесят шестьдесят семьдесят восемьдесят девяносто".split()
    h = "- сто двести триста четыреста пятьсот шестьсот семьсот восемьсот девятьсот".split()
    return simple(n, u, d, h, lambda k: "тысяча" if k == 1 else ("две" if k == 2 else u[k]) + (" тысячи" if k < 5 else " тысяч"))


def ru_gen(n):
    u = ("- одного двух трёх четырёх пяти шести семи восьми девяти десяти одиннадцати двенадцати тринадцати четырнадцати пятнадцати шестнадцати "
         "семнадцати восемнадцати девятнадцати").split()
    d = "- - двадцати тридцати сорока пятидесяти шестидесяти семидесяти восьмидесяти девяноста".split()
    h = "- ста двухсот трёхсот четырёхсот пятисот шестисот семисот восьмисот девятисот".split()
    return simple(n, u, d, h, lambda k: "одной тысячи" if k == 1 else u[k] + " тысяч")


def uk(n):
    u = ("- один два три чотири п'ять шість сім вісім дев'ять десять одинадцять дванадцять тринадцять чотирнадцять п'ятнадцять шістнадцять "
         "сімнадцять вісімнадцять дев'ятнадцять").split()
    d = "- - двадцять тридцять сорок п'ятдесят шістдесят сімдесят вісімдесят дев'яносто".split()
    h = "- сто двісті триста чотириста п'ятсот шістсот сімсот вісімсот дев'ятсот".split()
    return simple(n, u, d, h, lambda k: "тисяча" if k == 1 else ("дві" if k == 2 else u[k]) + (" тисячі" if k < 5 else " тисяч"))


def uk_gen(n):
    u = ("- одного двох трьох чотирьох п'яти шести семи восьми дев'яти десяти одинадцяти дванадцяти тринадцяти чотирнадцяти п'ятнадцяти "
         "шістнадцяти сімнадцяти вісімнадцяти дев'ятнадцяти").split()
    d = "- - двадцяти тридцяти сорока п'ятдесяти шістдесяти сімдесяти вісімдесяти дев'яноста".split()
    h = "- ста двохсот трьохсот чотирьохсот п'ятисот шестисот семисот восьмисот дев'ятисот".split()
    return simple(n, u, d, h, lambda k: "однієї тисячі" if k == 1 else u[k] + " тисяч")


ECRITURES = {"en": [en, lambda n: en(n, " ")], "fr": [fr], "de": [de], "nl": [nl], "it": [it], "es": [es], "pt-BR": [pt], "pl": [pl, pl_gen],
             "ru": [ru, ru_gen], "uk": [uk, uk_gen]}


class Nombres(unittest.TestCase):
    def test_1_a_9999(self):
        for lang, ecritures in ECRITURES.items():
            for e in ecritures:
                rates = [(n, e(n), c.normalise(e(n), lang)) for n in range(1, 10000) if f(lang, "x %d x" % n, "x %s x" % e(n))]
                self.assertEqual(rates[:5], [], "%s : %d ratés" % (lang, len(rates)))

    def test_grands_nombres(self):
        cas = {
            "fr": ["trois cent trente mille", "trente mille", "deux millions cinq cent mille", "2,5 millions", "un million"],
            "en": ["three hundred and thirty thousand", "thirty thousand", "two million five hundred thousand", "2.5 million", "a million"],
            "de": ["dreihundertdreißigtausend", "dreißigtausend", "zwei Millionen fünfhunderttausend", "2,5 Millionen", "eine Million"],
            "es": ["trescientos treinta mil", "treinta mil", "dos millones quinientos mil", "2,5 millones", "un millón"],
            "it": ["trecentotrentamila", "trentamila", "due milioni cinquecentomila", "2,5 milioni", "un milione"],
            "nl": ["driehonderddertigduizend", "dertigduizend", "twee miljoen vijfhonderdduizend", "2,5 miljoen", "één miljoen"],
            "pl": ["trzysta trzydzieści tysięcy", "trzydzieści tysięcy", "dwa miliony pięćset tysięcy", "2,5 miliona", "jeden milion"],
            "pt-BR": ["trezentos e trinta mil", "trinta mil", "dois milhões e quinhentos mil", "2,5 milhões", "um milhão"],
            "ru": ["триста тридцать тысяч", "тридцать тысяч", "два миллиона пятьсот тысяч", "2,5 миллиона", "один миллион"],
            "uk": ["триста тридцять тисяч", "тридцять тисяч", "два мільйони п'ятсот тисяч", "2,5 мільйона", "один мільйон"]}
        for lang, mots in cas.items():
            for a, b in zip(["330000", "30000", "2500000", "2500000", "1000000"], mots):
                self.assertEqual(f(lang, a, b), 0, (lang, a, c.normalise(b, lang)))
            nb = chr(0xA0)
            for x in (["30,000"] if lang == "en" else ["30.000", "30 000", "30" + nb + "000", "30" + chr(0x2009) + "000", "30" + chr(0x202F) + "000"]):
                self.assertEqual(f(lang, x, "30000"), 0, (lang, x))

    def test_nombres_voisins_restent_separes(self):
        for lang, a, b in [("fr", "5 et 100 dollars", "cinq et cent dollars"), ("en", "AD 1000%s1300" % TIRET_DEMI, "AD one thousand%sone thousand three hundred" % TIRET_DEMI), ("ru", "1000 2000", "тысяча две тысячи"),
                           ("fr", "de 25 à 30 ans", "de vingt-cinq à trente ans"),
                           ("en", "between 150 and 200 copies", "between one hundred and fifty and two hundred copies"),
                           ("en", "between 100 and 200", "between one hundred and two hundred"),
                           ("en", "10%s60 minutes" % TIRET_DEMI, "10 60 minutes"), ("ru", "150%s200 копий" % TIRET_DEMI, "150-200 копий"),
                           ("es", "entre 1000 y 1300", "entre mil y mil trescientos"), ("pt-BR", "de 5 e 100", "de cinco e cem"),
                           ("en", "11th, 12th, and 13th", "eleventh twelfth and thirteenth"), ("es", "siglos XI, XII y XIII", "siglos once doce y trece"),
                           ("de", "zwischen 150 und 200", "zwischen hundertfünfzig und zweihundert"), ("ru", "от 20-ти до 30-ти", "от двадцати до тридцати")]:
            self.assertEqual(f(lang, a, b), 0, (a, c.normalise(a, lang), c.normalise(b, lang)))
        self.assertEqual(len(c.normalise("cinq et cent dollars", "fr")), 4)


class Regles(unittest.TestCase):
    ZERO = {
        "fr": [("à 7 h 30", "à sept heures trente"), ("7h30", "7:30"), ("7 h 30", "7 h trente"), ("vers 12 h 00 GMT", "vers 12h GMT"), ("à 23 h 35.", "à vingt-trois heures trente-cinq"),
               ("du XIe au XIIIe siècle", "du onzième au 13ème siècle"), ("Ier siècle", "premier siècle"), ("en 200 av. J.-C.", "en 200 avant Jésus-Christ"),
               ("son œuvre", "son oeuvre"), ("le week-end", "le weekend"), ("le week-end", "le week end"), ("20 % de l'eau", "vingt pour cent de l'eau"),
               ("cent pour cent", "100%"), ("1 chien et 1 tasse", "un chien et une tasse"), ("le 2e set", "le second set"), ("29 pouces trois quarts", "29¾ pouces"),
               ("24 pouces et demi", "24½ pouces"), ("70km/h", "soixante-dix kilomètres à l'heure"), ("35 mm", "trente-cinq millimètres"), ("6,5", "six virgule cinq"),
               ("5,0 GHz", "5 gigahertz"), ("l'homme " + TIRET_CADRATIN + " seul", "l%shomme seul" % chr(0x2019)), ("la 10ème tempête", "la dixième tempête"),
               ("à 7 h 30 150 personnes", "à 7:30, 150 personnes"), ("¾ de tasse", "trois quarts de tasse"), ("29¾ 100", "29,75 et 100".replace(" et", ",")), ("½ litre", "1/2 litre"),
               ("dix-neuf cent quarante", "1940"), ("quatre-vingt-dix-neuf", "99"), ("5 $", "cinq dollars"), ("p. 109", "page 109"), ("l'XI", "l'onzième")],
        "en": [("11:35 pm", "eleven thirty-five p.m."), ("400 A.D.", "AD 400"), ("nineteen ninety", "1990"), ("the 1960s", "the nineteen sixties"), ("the 1800s", "the eighteen hundreds"),
               ("his 20s", "his twenties"), ("$5 and $100 bills", "five dollar and one hundred dollar bills"), ("2.4Ghz", "2.4 GHz"), ("in 2017", "in twenty seventeen"),
               ("a 100-run partnership", "a hundred-run partnership"), ("a thousand years", "1,000 years"), ("20%", "twenty percent"), ("29¾ inches", "twenty nine and three quarters inches"),
               ("half past six", "6:30"), ("10:00-11:00 pm", "10 to 11 pm".replace(" to ", " ")), ("1200 GMT", "12:00 GMT"), ("1200 GMT", "twelve hundred GMT"), ("Formula-1", "Formula One"), ("the 20th century", "the twentieth century"),
               ("bus 403", "bus four oh three"), ("one third", "1/3"), ("Dr. Smith", "Doctor Smith"), ("the U.S. army", "the US army"), ("two and a half million", "2,500,000"),
               ("the 1st and 2nd", "the first and second"), ("6.5", "six point five"), ("35mm", "35 millimeters"), ("1905", "nineteen oh five")],
        "de": [("am 15. August", "am fünfzehnten August"), ("23", "dreiundzwanzig"), ("400 n. Chr.", "400 nach Christus"), ("um 23:35 Uhr", "um dreiundzwanzig Uhr fünfunddreißig"),
               ("halb sieben", "6:30"), ("die 1920er-Jahre", "die neunzehnhundertzwanziger Jahre"), ("100-Dollarnoten", "hundert Dollarnoten"), ("mit 100-prozentiger", "mit hundertprozentiger"),
               ("29¾ Zoll", "neunundzwanzig drei viertel Zoll".replace("neunundzwanzig ", "29 und ")), ("dreißig Prozent", "30 %"), ("zweieinhalb Millionen", "2.500.000"), ("1940", "neunzehnhundertvierzig"),
               ("Wolfs- oder", "wolfs oder"), ("das XI. Jahrhundert", "das elfte Jahrhundert"), ("z. B. so", "zum Beispiel so"), ("ein Hund", "1 Hund"), ("Formel-1-Motorsport", "Formel-eins-Motorsport"), ("2,4 GHz", "zwei Komma vier Gigahertz")],
        "es": [("11:35 p. m.", "once treinta y cinco p.m."), ("a las 6:30", "a las seis y media"), ("1100 d. C.", "1100 después de Cristo"), ("el siglo XX", "el siglo veinte"), ("el 11º lugar", "el undécimo lugar"),
               ("800 mil", "ochocientos mil"), ("el treinta por ciento", "el 30%"), ("las 7:30 h", "las 7:30 horas"), ("1920", "mil novecientos veinte"), ("en 400 a. C y", "en 400 a.C. y")],
        "it": [("il XII secolo", "il dodicesimo secolo"), ("400 d.C.", "quattrocento dopo Cristo"), ("5 $", "cinque dollari"), ("il 30%", "il trenta per cento"), ("nel 1990", "nel millenovecentonovanta"),
               ("alle 23:35", "alle ventitré e trentacinque"), ("anni '20", "anni venti"), ("l'undicesimo", "l'11º"), ("70 km/h", "settanta chilometri all'ora"), ("un terzo", "1/3")],
        "nl": [("22", "tweeëntwintig"), ("de 12e eeuw", "de twaalfde eeuw"), ("tussen 6.30 en 7.30 uur", "tussen 6:30 en 7:30 uur"), ("om 11:35 uur", "om elf uur vijfendertig"),
               ("1300 n.Chr.", "1300 na Christus"), ("half zeven", "6:30"), ("1 dag", "één dag"), ("100%", "honderd procent"), ("F1-motorracen", "F1 motorracen"), ("24½ inch", "vierentwintig en een half inch")],
        "pl": [("400 n.e.", "400 naszej ery"), ("III w. p.n.e.", "3 wiek p.n.e."), ("w 1537 r.", "w tysiąc pięćset trzydziestym siódmym roku"), ("np. złoto", "na przykład złoto"), ("XX wieku", "dwudziestego wieku"),
               ("23:35", "dwudziesta trzecia trzydzieści pięć"), ("40 tysięcy", "40 000"), ("53-letni", "pięćdziesięciotrzyletni"), ("stuprocentową", "100-procentową"), ("6,5", "sześć i pół"),
               ("20% wód", "dwadzieścia procent wód"), ("dwóch", "2"), ("roku 1940", "roku tysiąca dziewięćset czterdziestego"), ("ponad tysiąca lat", "ponad 1000 lat"), ("16.", "szesnasty")],
        "pt-BR": [("400 d.C.", "quatrocentos depois de Cristo"), ("11º lugar", "décimo primeiro lugar"), ("800 mil", "oitocentos mil"), ("R$ 5", "cinco reais"), ("às 12h GMT", "às 12:00 GMT"),
                  ("22h e 23h", "vinte e duas horas e vinte e três horas"), ("às 23:35", "às vinte e três e trinta e cinco"), ("1920", "mil novecentos e vinte"), ("quarta-feira", "quarta feira"), ("cem por cento", "100%")],
        "ru": [("400 г. н. э.", "400 года нашей эры"), ("20-ти", "двадцати"), ("1960-х гг.", "тысяча девятьсот шестидесятых годов"), ("53-летний", "пятидесятитрёхлетний"), ("XI века", "одиннадцатого века"),
               ("30%", "тридцать процентов"), ("6,5 балла", "шесть целых пять десятых балла"), ("и т. д.", "и так далее"), ("70 км/ч", "семьдесят километров в час"), ("в 12:00", "в двенадцать часов"), ("№ 403", "номер четыреста три"),
               ("2,5", "два с половиной"), ("2000 году", "двухтысячном году")],
        "uk": [("400 р. н. е.", "400 року нашої ери"), ("20-ти років", "двадцяти років"), ("78-ми", "сімдесяти восьми"), ("п'ять", "5"), ("п%sять" % chr(0x2019), "п'ять"), ("о 12 годині", "о дванадцятій годині"), ("о 12 годині", "о 12:00"),
               ("ХХ століття", "двадцяте століття"), ("70 км/год", "сімдесят кілометрів на годину"), ("тридцять відсотків", "30 %"), ("53-річний", "п'ятдесятитрирічний"), ("2,4 ГГц", "2.4 гігагерца")],
    }
    FAUTES = [("en", "ferry to Nantucket", "Ferryton Antucket", 3), ("fr", "près de là", "prés de la", 2), ("en", "it isn't", "it is not", 2), ("en", "the color", "the colour", 1),
              ("fr", "une tasse", "un tasse", 1), ("de", "eine", "einen", 1), ("fr", "M. Trump", "M Trump", 0), ("fr", "de XI'an", "de xi'an", 0), ("en", "Xi Jinping", "xi jinping", 0),
              ("uk", "це не так", "це так", 1), ("en", "I am here", "I here", 1), ("en", "first half of it", "first of it", 1), ("fr", "à 7 h 30", "à 7 h 40", 1),
              ("fr", "il a 5 ans", "il a 6 ans", 1), ("ru", "первый и второй", "первый", 2), ("fr", "", "deux mots", 2), ("fr", "deux mots", "", 2), ("en", "20 05", "2005", 2), ("fr", "4 h 30 et 5 h", "4 h 30 et 5 h 10", 1),
              ("en", "in 1976 one third", "in 1976 one half", 1), ("pl", "w 1976 jedna trzecia miasta", "w 1976 1/3 miasta", 0), ("ru", "его ещё нет", "его еще нет", 1),
              ("es", "vi al hombre", "6 al hombre", 1), ("fr", "802.11a, b et g", "802.11b, b et g", 1)]

    def test_meme_ecriture(self):
        for lang, cas in self.ZERO.items():
            for a, b in cas:
                with self.subTest(lang=lang, a=a, b=b):
                    self.assertEqual(f(lang, a, b), 0, (c.normalise(a, lang), c.normalise(b, lang)))
                    self.assertEqual(f(lang, b, a), 0)

    def test_fautes(self):
        for lang, a, b, n in self.FAUTES:
            with self.subTest(a=a, b=b):
                self.assertEqual(f(lang, a, b), n, (c.normalise(a, lang), c.normalise(b, lang)))

    def test_espace_un_contre_plusieurs(self):
        self.assertEqual(f("en", "a b c d", "abcd"), 0)
        self.assertEqual(f("en", "ab cd", "abc d"), 2)
        self.assertEqual(f("en", "a b c d e", "abcde"), 5)


class Programme(unittest.TestCase):
    def test_ligne_de_commande(self):
        with tempfile.TemporaryDirectory(dir=ICI) as d:
            r, s, o = (os.path.join(d, x) for x in ("r.jsonl", "s.jsonl", "o.json"))
            with open(r, "w", encoding="utf-8") as h:
                h.write(json.dumps({"id": "a", "langue": "es", "reference": "Tiene 2 hijos."}) + "\n\n")
            with open(s, "w", encoding="utf-8") as h:
                for i, m, t in (("a", "m1", "tiene dos hijos"), ("a", "m2", None), ("a", "m1", "doble"), ("z", "m1", "inconnu"), ("a", "m3", "tiene tres hijos y")):
                    h.write(json.dumps({"id": i, "langue": "es_419", "modele": m, "texte": t}) + "\n")
            p = subprocess.run([sys.executable, os.path.join(ICI, "compter.py"), r, s, o], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(o, encoding="utf-8") as h:
                self.assertEqual(json.load(h), {"es_419": {"m1": {"fautes": 0, "mots": 3}, "m2": {"fautes": 3, "mots": 3}, "m3": {"fautes": 2, "mots": 3}}})
            with open(o + ".par_son.jsonl", encoding="utf-8") as h:
                self.assertEqual(json.loads(h.readline()), {"id": "a", "modele": "m1", "fautes": 0, "mots": 3})


if __name__ == "__main__":
    unittest.main()
