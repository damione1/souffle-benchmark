#!/usr/bin/env python3
"""Compte les fautes de mots entre des références et des textes de modèles.

Usage : python3 compter.py references.jsonl sorties.jsonl resultat.json

Chaque texte devient une suite de mots (classe Mot). Deux mots sont égaux si
leur clé est la même, ou si l'un est une écriture courte de l'autre
(« km » et « kilomètres », « 1 » et « une »). Les choix sont dans CHOIX.md.
"""
import json
import multiprocessing
import os
import re
import sys
import unicodedata
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache

LANGUES = ("fr", "en", "de", "es", "it", "nl", "pl", "pt-BR", "ru", "uk")
MILLE, MILLION, MILLIARD, BILLION = 10**3, 10**6, 10**9, 10**12


def L(s):
    return s.split()


# ---------------------------------------------------------------- nombres
# NOMBRES[langue][mot] = (genre, valeur, ordinal)
#   "n" : valeur à ajouter ; "c" : cent multiplicateur ("cu" : jamais seul) ;
#   "m" : échelle (mille) ; "u" : échelle qui exige un nombre devant.
NOMBRES = {l: {} for l in LANGUES}
UN = {
    "fr": L("un une"), "en": L("one"),
    "de": L("ein eins eine einen einem einer eines"),
    "es": L("un uno una"), "it": L("un uno una"), "nl": L("een één eén"),
    "pl": L("jeden jedna jedno jednego jednej jednemu jednym jedną"),
    "pt-BR": L("um uma"),
    "ru": L("один одна одно одного одной одному одним одном одну одною"),
    "uk": L("один одна одне одно одного однієї одної одному однією одною одним одну однім"),
}
UN = {l: frozenset(v) for l, v in UN.items()}


def ajoute(lang, mots, valeur, genre="n", ordinal=False):
    for m in L(mots) if isinstance(mots, str) else mots:
        NOMBRES[lang].setdefault(m, (genre, valeur, ordinal))


def suite(lang, mots, debut, pas=1, ordinal=False):
    """Une entrée par mot ; « a/b » donne deux écritures de la même valeur."""
    for i, m in enumerate(L(mots)):
        ajoute(lang, m.split("/"), debut + i * pas, "n", ordinal)


def flechis(lang, radicaux, fins, debut, pas=1):
    """Ordinaux fléchis ; « - » saute une valeur."""
    for i, r in enumerate(L(radicaux)):
        if r != "-":
            for x in r.split("/"):
                ajoute(lang, [x + f for f in L(fins)], debut + i * pas, "n", True)


for _l in LANGUES:
    ajoute(_l, UN[_l], 1)

# français
suite("fr", "zéro/zero", 0)
suite("fr", "deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize", 2)
suite("fr", "vingt/vingts trente quarante cinquante soixante septante octante/huitante nonante", 20, 10)
ajoute("fr", "cent", 100, "c")
ajoute("fr", "cents", 100, "cu")
ajoute("fr", "mille mil", MILLE, "m")
ajoute("fr", "million millions", MILLION, "u")
ajoute("fr", "milliard milliards", MILLIARD, "u")
ajoute("fr", "billion billions", BILLION, "u")
ajoute("fr", "premier première premiers premières unième", 1, "n", True)
ajoute("fr", "second seconde", 2, "n", True)
suite("fr", "deuxième troisième quatrième cinquième sixième septième huitième neuvième dixième onzième "
      "douzième treizième quatorzième quinzième seizième", 2, 1, True)
suite("fr", "vingtième trentième quarantième cinquantième soixantième", 20, 10, True)
ajoute("fr", "centième", 100, "c", True)
ajoute("fr", "millième", MILLE, "m", True)

# anglais
suite("en", "zero", 0)
suite("en", "two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
      "seventeen eighteen nineteen", 2)
suite("en", "twenty thirty forty/fourty fifty sixty seventy eighty ninety", 20, 10)
ajoute("en", "hundred", 100, "c")
ajoute("en", "thousand", MILLE, "m")
ajoute("en", "million", MILLION, "u")
ajoute("en", "billion bn", MILLIARD, "u")
ajoute("en", "trillion", BILLION, "u")
suite("en", "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth "
      "fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth", 1, 1, True)
suite("en", "twentieth thirtieth fortieth fiftieth sixtieth seventieth eightieth ninetieth", 20, 10, True)
ajoute("en", "hundredth", 100, "c", True)
ajoute("en", "thousandth", MILLE, "m", True)

# espagnol
suite("es", "cero", 0)
suite("es", "dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis/dieciseis "
      "diecisiete dieciocho diecinueve veinte/veintes veintiuno/veintiún/veintiun/veintiuna veintidós/veintidos "
      "veintitrés/veintitres veinticuatro veinticinco veintiséis/veintiseis veintisiete veintiocho veintinueve", 2)
suite("es", "treinta cuarenta cincuenta sesenta setenta ochenta noventa cien/ciento", 30, 10)
suite("es", "doscientos/doscientas trescientos/trescientas cuatrocientos/cuatrocientas quinientos/quinientas "
      "seiscientos/seiscientas setecientos/setecientas ochocientos/ochocientas novecientos/novecientas", 200, 100)
ajoute("es", "mil", MILLE, "m")
ajoute("es", "millón millones", MILLION, "u")
ajoute("es", "billón billones", BILLION, "u")
flechis("es", "primer segund tercer cuart quint sext séptim/sétim octav noven décim undécim/decimoprimer "
        "duodécim/decimosegund decimotercer decimocuart decimoquint decimosext decimoséptim decimoctav decimonoven",
        "o a os as", 1)
ajoute("es", "primer", 1, "n", True)
ajoute("es", "tercer", 3, "n", True)
del NOMBRES["es"]["segundos"]
flechis("es", "vigésim trigésim cuadragésim quincuagésim sexagésim septuagésim octogésim nonagésim centésim",
        "o a os as", 20, 10)

# portugais
suite("pt-BR", "zero", 0)
suite("pt-BR", "dois/duas três quatro cinco seis sete oito nove dez onze doze treze quatorze/catorze quinze "
      "dezesseis/dezasseis dezessete/dezassete dezoito dezenove/dezanove", 2)
suite("pt-BR", "vinte trinta quarenta cinquenta/cinqüenta sessenta setenta oitenta noventa cem/cento", 20, 10)
suite("pt-BR", "duzentos/duzentas trezentos/trezentas quatrocentos/quatrocentas quinhentos/quinhentas "
      "seiscentos/seiscentas setecentos/setecentas oitocentos/oitocentas novecentos/novecentas", 200, 100)
ajoute("pt-BR", "mil", MILLE, "m")
ajoute("pt-BR", "milhão milhões", MILLION, "u")
ajoute("pt-BR", "bilhão bilhões bilião biliões", MILLIARD, "u")
ajoute("pt-BR", "trilhão trilhões", BILLION, "u")
flechis("pt-BR", "primeir segund terceir quart quint sext sétim oitav non décim", "o a os as", 1)
del NOMBRES["pt-BR"]["segundos"]
flechis("pt-BR", "vigésim trigésim quadragésim quinquagésim sexagésim septuagésim octogésim nonagésim centésim",
        "o a os as", 20, 10)


# italien : tous les nombres jusqu'à 999 en un mot
def nombres_italiens():
    u = L("zero uno due tre quattro cinque sei sette otto nove dieci undici dodici tredici quattordici quindici "
          "sedici diciassette diciotto diciannove")
    d = L("- - venti trenta quaranta cinquanta sessanta settanta ottanta novanta")
    tout = {}
    for n in range(100):
        t, r = d[n // 10], n % 10
        if n < 20:
            f = [u[n]]
        elif r == 0:
            f = [t]
        elif r == 1:
            f = [t[:-1] + "uno", t[:-1] + "un", t + "uno"]
        elif r == 8:
            f = [t[:-1] + "otto", t + "otto"]
        elif r == 3:
            f = [t + "tre", t + "tré"]
        else:
            f = [t + u[r]]
        tout[n] = f
    for c in range(1, 10):
        base = ("" if c == 1 else u[c]) + "cento"
        tout[c * 100] = [base]
        for n in range(1, 100):
            f = tout[n] + (["tré"] if n == 3 else ["un"] if n == 1 else [])
            tout[c * 100 + n] = [base + x for x in f] + [base[:-1] + x for x in f if x[0] in "ou"]
    return tout


for _n, _f in nombres_italiens().items():
    if _n != 1:
        ajoute("it", _f, _n)
    if _n > 10:
        for _x in _f:
            if _x.endswith("un"):
                continue
            _r = _x[:-1] + "e" if _x.endswith("tré") else _x if _x.endswith(("tre", "sei")) else _x[:-1]
            ajoute("it", [_r + "esim" + v for v in "oaie"], _n, "n", True)
flechis("it", "prim second terz quart quint sest settim ottav non decim", "o a i e", 1)
del NOMBRES["it"]["secondi"]
ajoute("it", "mille", MILLE, "m")
ajoute("it", "mila", MILLE, "u")
ajoute("it", "millesimo millesima", MILLE, "m", True)
ajoute("it", "milione milioni mln", MILLION, "u")
ajoute("it", "miliardo miliardi mld", MILLIARD, "u")


# allemand et néerlandais : nombres en un mot jusqu'à 1999
def nombres_germaniques(u, d, liants, cent, et):
    """liants(unité) : débuts possibles devant une dizaine (« dreiund »)."""
    moins100 = {}
    for n in range(100):
        t, r = d[n // 10], n % 10
        moins100[n] = [u[n]] if n < 20 else [t] if r == 0 else [x + t for x in liants(u[r])]
    tout = dict(moins100)
    for c in range(1, 20):
        if c == 10:
            continue
        bases = [u[c] + cent] if c > 1 else [cent, u[1] + cent]
        for n in range(100):
            fins = [""] if n == 0 else moins100[n] + [et + x for x in moins100[n]]
            tout[c * 100 + n] = [b + s for b in bases for s in fins]
    return tout


_u = L("null ein zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn "
       "siebzehn achtzehn neunzehn")
_fins = L("e en er es em")
for _n, _f in nombres_germaniques(_u, L("- - zwanzig dreißig vierzig fünfzig sechzig siebzig achtzig neunzig"),
                                  lambda x: [x + "und"], "hundert", "und").items():
    for _y in {z for x in _f for z in (x, x.replace("ß", "ss"))}:
        _r = _n % 100
        if _y == "hundert":
            ajoute("de", _y, 100, "c")
        elif _n != 1:
            ajoute("de", _y, _n)
        if _r == 1:
            if _n > 1:
                ajoute("de", _y + "s", _n)
            ajoute("de", [_y[:-3] + "erst" + e for e in _fins], _n, "n", True)
        elif _r == 3:
            ajoute("de", [_y[:-4] + "dritt" + e for e in _fins], _n, "n", True)
        elif _r == 7:
            ajoute("de", [_y[:-6] + s + e for s in ("siebt", "siebent") for e in _fins], _n, "n", True)
        elif _r == 8:
            ajoute("de", [_y + e for e in _fins], _n, "n", True)
        elif _n:
            ajoute("de", [_y + ("t" if 2 <= _r <= 19 else "st") + e for e in _fins], _n, "n", True)
ajoute("de", "zwo zweien", 2)
ajoute("de", "dreien", 3)
ajoute("de", "tausend", MILLE, "m")
ajoute("de", "tsd", MILLE, "u")
ajoute("de", "million millionen mio", MILLION, "u")
ajoute("de", "milliarde milliarden mrd", MILLIARD, "u")
ajoute("de", "billion billionen", BILLION, "u")

_u = L("nul een twee drie vier vijf zes zeven acht negen tien elf twaalf dertien veertien vijftien zestien "
       "zeventien achttien negentien")
_o = L("- eerste tweede derde vierde vijfde zesde zevende achtste negende tiende elfde twaalfde")
for _n, _f in nombres_germaniques(_u, L("- - twintig dertig veertig vijftig zestig zeventig tachtig negentig"),
                                  lambda x: [x + "ën", x + "en"] if x.endswith("e") else [x + "en"], "honderd", "en").items():
    _r = _n % 100
    for _x in _f:
        if _x == "honderd":
            ajoute("nl", _x, 100, "c")
        elif _n != 1:
            ajoute("nl", _x, _n)
        if 1 <= _r <= 12:
            ajoute("nl", _x[:len(_x) - len(_u[_r])] + _o[_r], _n, "n", True)
        elif _n:
            ajoute("nl", _x + ("de" if 13 <= _r <= 19 else "ste"), _n, "n", True)
ajoute("nl", "duizend", MILLE, "m")
ajoute("nl", "miljoen miljoenen mln", MILLION, "u")
ajoute("nl", "miljard miljarden mld", MILLIARD, "u")

# polonais
_FIN_PL = "y a e ego ej emu ym ą ych ymi"
suite("pl", "zero", 0)
for _v, _m in ((2, "dwa dwie dwóch dwu dwom dwóm dwoma dwiema dwaj dwoje dwojga"), (3, "trzy trzech trzem trzema trzej troje trojga"),
               (4, "cztery czterech czterem czterema czterej czworo czworga"), (5, "pięć pięciu pięcioma pięcioro pięciorga"),
               (6, "sześć sześciu sześcioma sześcioro sześciorga"), (7, "siedem siedmiu siedmioma siedmioro siedmiorga"),
               (8, "osiem ośmiu ośmioma ośmioro ośmiorga"), (9, "dziewięć dziewięciu dziewięcioma dziewięcioro dziewięciorga"),
               (10, "dziesięć dziesięciu dziesięcioma dziesięcioro dziesięciorga"), (100, "sto stu stoma"), (200, "dwieście dwustu"),
               (300, "trzysta trzystu"), (400, "czterysta czterystu")):
    ajoute("pl", _m, _v)
for _i, _r in enumerate(L("jedena dwana trzyna czterna piętna szesna siedemna osiemna dziewiętna")):
    ajoute("pl", _r + "ście", 11 + _i)
    _r = "dwuna" if _r == "dwana" else _r
    ajoute("pl", [_r + "stu", _r + "stoma"], 11 + _i)
    ajoute("pl", [_r + "st" + e for e in L(_FIN_PL)], 11 + _i, "n", True)
suite("pl", "dwadzieścia/dwudziestu/dwudziestoma trzydzieści/trzydziestu/trzydziestoma czterdzieści/czterdziestu/czterdziestoma "
      "pięćdziesiąt/pięćdziesięciu/pięćdziesięcioma sześćdziesiąt/sześćdziesięciu/sześćdziesięcioma "
      "siedemdziesiąt/siedemdziesięciu/siedemdziesięcioma osiemdziesiąt/osiemdziesięciu/osiemdziesięcioma "
      "dziewięćdziesiąt/dziewięćdziesięciu/dziewięćdziesięcioma", 20, 10)
suite("pl", "pięćset/pięciuset sześćset/sześciuset siedemset/siedmiuset osiemset/ośmiuset dziewięćset/dziewięciuset", 500, 100)
flechis("pl", "pierwsz - - czwart piąt szóst siódm ósm dziewiąt dziesiąt", _FIN_PL, 1)
ajoute("pl", "pierwsi", 1, "n", True)
ajoute("pl", ["drug" + e for e in L("i a ie iego iej iemu im ą ich imi")] + ["drudzy"], 2, "n", True)
ajoute("pl", ["trzec" + e for e in L("i ia ie iego iej iemu im ią ich imi")], 3, "n", True)
flechis("pl", "dwudziest trzydziest czterdziest pięćdziesiąt sześćdziesiąt siedemdziesiąt osiemdziesiąt dziewięćdziesiąt setn",
        _FIN_PL, 20, 10)
flechis("pl", "tysięczn dwutysięczn", _FIN_PL, 1000, 1000)
ajoute("pl", "tysiąc", MILLE, "m")
ajoute("pl", "tysiące tysięcy tysiąca tysiącem tysiącowi tysiącu tysiącami tysiącom tysiącach tys", MILLE, "u")
ajoute("pl", ["milion" + e for e in ["", *L("y ów a em owi ie ami om ach")]] + ["mln"], MILLION, "u")
ajoute("pl", ["miliard" + e for e in ["", *L("y ów a em owi zie ami om ach")]] + ["mld"], MILLIARD, "u")

# russe
_FIN_RU = "ый ой ая ое ые ого ому ым ом ую ых ыми ою"
suite("ru", "ноль/нуль/ноля/нуля", 0)
for _v, _m in ((2, "два две двух двум двумя двое двоих двоим"), (3, "три трёх трех трём трем тремя трое троих троим"),
               (4, "четыре четырёх четырех четырём четырем четырьмя четверо четверых"), (5, "пять пяти пятью пятеро пятерых"),
               (6, "шесть шести шестью шестеро шестерых"), (7, "семь семи семью семеро семерых"),
               (8, "восемь восьми восемью восьмью"), (9, "девять девяти девятью"), (10, "десять десяти десятью"),
               (30, "тридцать тридцати тридцатью"), (40, "сорок сорока"), (90, "девяносто девяноста"), (100, "сто ста"),
               (200, "двести двухсот двумстам двумястами двухстах"), (300, "триста трёхсот трехсот трёмстам тремстам тремястами трёхстах трехстах"),
               (400, "четыреста четырёхсот четырехсот четырёмстам четыремстам четырьмястами четырёхстах четырехстах")):
    ajoute("ru", _m, _v)
for _i, _r in enumerate(L("одиннадцат двенадцат тринадцат четырнадцат пятнадцат шестнадцат семнадцат восемнадцат девятнадцат двадцат")):
    ajoute("ru", [_r + e for e in L("ь и ью")], 11 + _i)
    ajoute("ru", [_r + e for e in L(_FIN_RU)], 11 + _i, "n", True)
for _v, _a, _b in ((5, "пять", "пяти"), (6, "шесть", "шести"), (7, "семь", "семи"), (8, "восемь", "восьми"), (9, "девять", "девяти")):
    if _v < 9:
        ajoute("ru", [_a + "десят", _b + "десяти", _a + "юдесятью"], _v * 10)
        ajoute("ru", [_b + "десят" + e for e in L(_FIN_RU)], _v * 10, "n", True)
    ajoute("ru", [_a + "сот", _b + "сот", _b + "стам", _b + "стах", _a + "юстами"], _v * 100)
    ajoute("ru", [_b + "сот" + e for e in L(_FIN_RU)], _v * 100, "n", True)
flechis("ru", "перв втор - четверт/четвёрт пят шест седьм восьм девят десят", _FIN_RU, 1)
ajoute("ru", ["трет" + e for e in L("ий ья ье ьего ьей ьему ьим ьем ью ьи ьих ьими")], 3, "n", True)
flechis("ru", "тридцат сороков", _FIN_RU, 30, 10)
flechis("ru", "девяност сот", _FIN_RU, 90, 10)
flechis("ru", "двухсот трёхсот/трехсот четырёхсот/четырехсот", _FIN_RU, 200, 100)
flechis("ru", "тысячн двухтысячн", _FIN_RU, 1000, 1000)
ajoute("ru", "тысяча тысячу", MILLE, "m")
ajoute("ru", "тысячи тысяч тысячей тысячью тысяче тысячам тысячами тысячах тыс", MILLE, "u")
ajoute("ru", ["миллион" + e for e in ["", *L("а ов у ом е ы ам ами ах")]] + ["млн"], MILLION, "u")
ajoute("ru", ["миллиард" + e for e in ["", *L("а ов у ом е ы ам ами ах")]] + ["млрд"], MILLIARD, "u")

# ukrainien
_FIN_UK = "ий а е ого ої ому ій им у ою і их ими"
suite("uk", "нуль/нуля/ноль", 0)
for _v, _m in ((2, "два дві двох двом двома двоє"), (3, "три трьох трьом трьома троє"), (4, "чотири чотирьох чотирьом чотирма четверо"),
               (5, "п'ять п'яти п'ятьох п'ятьом п'ятьма п'ятьома п'ятеро"), (6, "шість шести шістьох шістьом шістьма шістьома шестеро"),
               (7, "сім семи сімох сімом сьома сімома семеро"), (8, "вісім восьми вісьмох вісьмом вісьма вісьмома"),
               (9, "дев'ять дев'яти дев'ятьох дев'ятьом дев'ятьма дев'ятьома"), (10, "десять десяти десятьох десятьом десятьма десятьома"),
               (30, "тридцять тридцяти тридцятьох тридцятьом тридцятьма тридцятьома"),
               (40, "сорок сорока"), (90, "дев'яносто дев'яноста"), (100, "сто ста"), (200, "двісті двохсот двомстам двомастами двохстах"),
               (300, "триста трьохсот трьомстам трьомастами трьохстах"), (400, "чотириста чотирьохсот чотирьомстам чотирмастами чотирьохстах")):
    ajoute("uk", _m, _v)
for _i, _r in enumerate(L("одинадцят дванадцят тринадцят чотирнадцят п'ятнадцят шістнадцят сімнадцят вісімнадцят дев'ятнадцят двадцят")):
    ajoute("uk", [_r + e for e in L("ь и ьох ьом ьма ьома")], 11 + _i)
    ajoute("uk", [_r + e for e in L(_FIN_UK)], 11 + _i, "n", True)
for _v, _a, _c in ((5, "п'ят", "п'яти"), (6, "шіст", "шести"), (7, "сім", "семи"), (8, "вісім", "восьми"), (9, "дев'ят", "дев'яти")):
    if _v < 9:
        ajoute("uk", [_a + "десят" + e for e in ["", *L("и ьох ьом ьма ьома")]], _v * 10)
        ajoute("uk", [_a + "десят" + e for e in L(_FIN_UK)], _v * 10, "n", True)
    ajoute("uk", [_a + "сот", _c + "сот", _c + "стам", _c + "стах"], _v * 100)
    ajoute("uk", [_c + "сот" + e for e in L(_FIN_UK)], _v * 100, "n", True)
flechis("uk", "перш друг - четверт п'ят шост сьом восьм дев'ят десят", _FIN_UK, 1)
ajoute("uk", ["трет" + e for e in L("ій я є ього ьої ьому ім ю і іх іми ьою")], 3, "n", True)
flechis("uk", "тридцят сороков", _FIN_UK, 30, 10)
flechis("uk", "дев'яност сот", _FIN_UK, 90, 10)
flechis("uk", "двохсот трьохсот чотирьохсот", _FIN_UK, 200, 100)
flechis("uk", "тисячн двотисячн", _FIN_UK, 1000, 1000)
ajoute("uk", "тисяча тисячу", MILLE, "m")
ajoute("uk", "тисячі тисяч тисячею тисячам тисячами тисячах тис", MILLE, "u")
ajoute("uk", ["мільйон" + e for e in ["", *L("а ів у ом і и ам ами ах")]] + ["млн"], MILLION, "u")
ajoute("uk", ["мільярд" + e for e in ["", *L("а ів у ом і и ам ами ах")]] + ["млрд"], MILLIARD, "u")

ALIAS_MILLE = {l: frozenset(m for m, r in t.items() if r[0] in "mu" and r[1] == MILLE) for l, t in NOMBRES.items()}

# « tysiąca dziewięćset », « тысячи девятисот » : mille au génitif, au début d'un nombre.
MILLE_GENITIF = frozenset(L("tysiąca тысячи тисячі"))

# Nombres collés à un autre mot : « hundertprozentig », « пятидесятитрёхлетний ».
SECONDS_ELEMENTS = {
    "de": r"(?:prozentig|jährig|tägig|stündig|minütig|wöchig|monatig|köpfig|stellig|fach|mal|dollar|euro|meter|kilometer)\w*",
    "nl": r"(?:jarig|daags|procents|voudig|maal|dollar|euro)\w*",
    "pl": r"(?:procentow|letni|dniow|dolarow|metrow|kilometrow|godzinn|minutow|osobow|miesięczn|krotn)\w*",
    "ru": r"(?:процентн|летн|летий|летия|летию|дневн|долларов|метров|километров|часов|минутн|матчев|кратн|месячн)\w*",
    "uk": r"(?:відсотков|річн|річч|денн|доларов|метров|кілометров|годинн|хвилинн|матчев|кратн|місячн)\w*",
}
SECONDS_ELEMENTS = {l: re.compile(p) for l, p in SECONDS_ELEMENTS.items()}
PREFIXES = {
    "pl": (L("- - dwu trzy/trój cztero pięcio sześcio siedmio ośmio dziewięcio dziesięcio jedenasto dwunasto trzynasto czternasto "
             "piętnasto szesnasto siedemnasto osiemnasto dziewiętnasto"),
           L("- - dwudziesto trzydziesto czterdziesto pięćdziesięcio sześćdziesięcio siedemdziesięcio osiemdziesięcio dziewięćdziesięcio stu")),
    "ru": (L("- - двух трёх/трех четырёх/четырех пяти шести семи восьми девяти десяти одиннадцати двенадцати тринадцати четырнадцати "
             "пятнадцати шестнадцати семнадцати восемнадцати девятнадцати"),
           L("- - двадцати тридцати сорока пятидесяти шестидесяти семидесяти восьмидесяти девяносто сто")),
    "uk": (L("- - дво/двох три/трьох чотири/чотирьох п'яти шести семи восьми дев'яти десяти одинадцяти дванадцяти тринадцяти чотирнадцяти "
             "п'ятнадцяти шістнадцяти сімнадцяти вісімнадцяти дев'ятнадцяти"),
           L("- - двадцяти тридцяти сорока п'ятдесяти шістдесяти сімдесяти вісімдесяти дев'яносто сто")),
}
VALEUR_PREFIXE = {l: {} for l in SECONDS_ELEMENTS}
for _l, (_u, _d) in PREFIXES.items():
    for _i, _x in enumerate(_u):
        for _y in _x.split("/"):
            VALEUR_PREFIXE[_l][_y] = _i
            for _j, _t in enumerate(_d):
                VALEUR_PREFIXE[_l][_t] = _j * 10
                if _i < 10 and _j >= 2:
                    VALEUR_PREFIXE[_l][_t + _y] = _j * 10 + _i
    del VALEUR_PREFIXE[_l]["-"]
MILLE_COLLE = {"de": "tausend", "nl": "duizend", "it": "mila"}


@lru_cache(maxsize=None)
def lit_nombre(lang, mot):
    """(genre, valeur, ordinal) ou None. Genre "g" : nombre collé d'au moins mille."""
    r = NOMBRES[lang].get(mot)
    m = MILLE_COLLE.get(lang)
    if r or not m or len(mot) <= len(m):
        return r
    tab = NOMBRES[lang]
    coupes = [tuple(mot.split(m, 1))] if m in mot else []
    if lang == "it" and mot.startswith("mille"):
        coupes.append(("", mot[5:]))
    for a, b in coupes:
        va = 1 if a in ("", "ein", "een", "één") else tab[a][1] if a in tab and not tab[a][2] else 0
        if not 0 < va < 1000:
            continue
        if b == "":
            return ("g", va * 1000, False)
        if b in ("ste", "sten", "ster", "stes", "stem"):
            return ("g", va * 1000, True)
        for liant in {"de": ("", "und"), "nl": ("", "en", "ën"), "it": ("", "e")}[lang]:
            c = b[len(liant):] if b.startswith(liant) else ""
            if c in tab and tab[c][0] in "nc" and 0 < tab[c][1] < 1000:
                return ("g", va * 1000 + tab[c][1], tab[c][2])
    return None


@lru_cache(maxsize=None)
def coupe_compose(lang, mot):
    """« hundertprozentig » donne ("100", "prozentig")."""
    p = SECONDS_ELEMENTS.get(lang)
    if p:
        for i in range(2, len(mot) - 2):
            if p.fullmatch(mot, i):
                a = mot[:i]
                v = VALEUR_PREFIXE[lang].get(a)
                if v is None and lang in ("de", "nl") and a not in UN[lang]:
                    r = lit_nombre(lang, a)
                    v = r[1] if r and not r[2] and r[0] in "ncg" else None
                if v:
                    return str(v), mot[i:]
    return None


# ---------------------------------------------------------------- vocabulaire
VIRGULE = {"fr": L("virgule point"), "en": L("point"), "de": L("komma punkt"), "es": L("coma punto"), "it": L("virgola punto"),
           "nl": L("komma punt"), "pl": L("przecinek"), "pt-BR": L("vírgula ponto"), "ru": L("запятая"), "uk": L("кома")}
ET = {"fr": L("et"), "en": L("and"), "de": L("und"), "es": L("y"), "it": L("e ed"), "nl": L("en"), "pl": L("i"),
      "pt-BR": L("e"), "ru": L("и"), "uk": L("і й та")}
DEMI = {"fr": ["et demi", "et demie"], "en": ["and a half", "and one half"], "de": ["und ein halb", "und eine halbe"],
        "es": ["y medio", "y media"], "it": ["e mezzo", "e mezza"], "nl": ["en een half", "en een halve"],
        "pl": ["i pół"], "pt-BR": ["e meio", "e meia"], "ru": ["с половиной"], "uk": ["з половиною", "із половиною"]}
DEMI = {l: [tuple(x.split()) for x in v] for l, v in DEMI.items()}
DEMI_SEUL = {"fr": L("demi demie"), "en": L("half"), "de": L("halb halbe halben halbes halber"), "es": L("medio media"), "it": L("mezzo mezza"),
             "nl": L("half halve"), "pl": L("pół"), "pt-BR": L("meio meia"), "ru": L("половина половину половины"), "uk": L("половина половину пів")}
UN_ET_DEMI = {"de": L("anderthalb eineinhalb"), "nl": L("anderhalf anderhalve"), "pl": L("półtora półtorej"),
              "ru": L("полтора полторы полутора"), "uk": L("півтора півтори")}
DENOMINATEURS = {
    "fr": {"tiers": 3, "quart": 4, "quarts": 4, "cinquièmes": 5, "dixièmes": 10},
    "en": {"half": 2, "halves": 2, "third": 3, "thirds": 3, "quarter": 4, "quarters": 4, "fifths": 5, "tenths": 10},
    "de": {"drittel": 3, "dritteln": 3, "viertel": 4, "vierteln": 4, "fünftel": 5, "zehntel": 10},
    "es": {"tercio": 3, "tercios": 3, "cuartos": 4, "quintos": 5, "décimas": 10},
    "it": {"terzo": 3, "terzi": 3, "quarto": 4, "quarti": 4, "quinti": 5, "decimi": 10},
    "nl": {"derde": 3, "derden": 3, "kwart": 4, "vierde": 4, "vijfde": 5, "tiende": 10},
    "pl": {"trzecia": 3, "trzecie": 3, "trzecią": 3, "trzeciej": 3, "trzecich": 3, "czwarta": 4, "czwarte": 4, "czwartą": 4, "czwartej": 4,
           "czwartych": 4, "piąte": 5, "piątych": 5, "dziesiąte": 10, "dziesiątych": 10},
    "pt-BR": {"terço": 3, "terços": 3, "quartos": 4, "quintos": 5, "décimos": 10},
    "ru": {"треть": 3, "трети": 3, "третью": 3, "третьих": 3, "четверть": 4, "четверти": 4, "четвертей": 4, "пятых": 5,
           "десятых": 10, "десятая": 10, "сотых": 100},
    "uk": {"третина": 3, "третини": 3, "третину": 3, "третіх": 3, "чверть": 4, "чверті": 4, "п'ятих": 5,
           "десятих": 10, "десята": 10, "сотих": 100},
}
ENTIERS = L("целых целые целая цілих цілі ціла")
POURCENT = {
    "fr": L("pourcent"), "en": L("percent"), "de": L("prozent prozents prozenten"), "es": [], "it": [], "nl": L("procent"),
    "pl": L("procent procenta procentów procentom procentami procentach procentu procentem proc"), "pt-BR": [],
    "ru": L("процент процента процентов проценту процентом проценте проценты процентам процентами процентах"),
    "uk": L("відсоток відсотка відсотків відсотку відсотком відсотки відсоткам відсотками відсотках процент процента процентів процентами процентах"),
}
POURCENT2 = {"fr": ("pour", L("cent")), "en": ("per", L("cent")), "es": ("por", L("ciento cien")), "it": ("per", L("cento")), "pt-BR": ("por", L("cento"))}
HEURE = {"fr": L("heure heures h"), "en": L("o'clock oclock"), "de": L("uhr h"), "es": L("hora horas h hs hrs"), "it": L("h"), "nl": L("uur u h"),
         "pl": L("h"), "pt-BR": L("hora horas h hs"), "ru": L("час часа часов часам часах часу ч"),
         "uk": L("година годину години годині годин годиною год")}
MINUTE = {"fr": L("minute minutes min"), "es": L("minutos minuto min"), "pt-BR": L("minutos minuto min"), "ru": L("минут минуты минута мин"),
          "uk": L("хвилин хвилини хвилина хв")}
DEVANT_HEURE = {"es": L("las la"), "it": L("le alle dalle ore"), "pt-BR": L("às as das")}
ELISION = {"fr": r"(l|d|qu|n|s|jusqu|lorsqu|puisqu|c|j|m|t)", "it": r"(l|d|dell|all|dall|nell|sull|un|quell|quest|c)"}
ELISION = {l: re.compile(p + r"'(.+)") for l, p in ELISION.items()}
DIZAINES_EN = {"twenties": 20, "thirties": 30, "forties": 40, "fifties": 50, "sixties": 60, "seventies": 70, "eighties": 80, "nineties": 90}


def table(texte):
    """« km : kilomètre kilomètres » : l'écriture courte vaut chacune des longues."""
    r = {}
    for ligne in texte.strip().split(";"):
        a, b = ligne.split(":")
        for x in a.split():
            r[x] = frozenset(b.split()) | frozenset(a.split())
    return r


UNITES = {
    "fr": table("km : kilomètre kilomètres; mm : millimètre millimètres; cm : centimètre centimètres; kg : kilogramme kilogrammes kilo kilos; "
                "ghz : gigahertz; mhz : mégahertz; dr : docteur; mme : madame; mlle : mademoiselle; st : saint; ste : sainte; "
                "№ : numéro; §p : page pages"),
    "en": table("km kms : kilometer kilometers kilometre kilometres; mm : millimeter millimeters millimetre millimetres; "
                "cm : centimeter centimeters centimetre centimetres; kg kgs : kilogram kilograms kilo kilos; ghz : gigahertz; mhz : megahertz; "
                "ft : foot feet; lb lbs : pound pounds; dr : doctor; mr : mister; mrs : missus missis; st : saint street; vs : versus; "
                "№ : number; & : and; prof : professor; §p : page pages"),
    "de": table("km : kilometer kilometern kilometers; mm : millimeter millimetern millimeters; cm : zentimeter zentimetern; kg : kilogramm kilo; "
                "ghz : gigahertz; mhz : megahertz; dr : doktor; № nr : nummer; st : sankt; ca : circa zirka; prof : professor; & : und; "
                "bzw : beziehungsweise; §p s : seite seiten"),
    "es": table("km kms : kilómetro kilómetros; mm : milímetro milímetros; cm : centímetro centímetros; kg : kilogramo kilogramos kilo kilos; "
                "ghz : gigahercio gigahercios gigahertz; mhz : megahercio megahercios megahertz; dr : doctor; dra : doctora; sr : señor; "
                "sra : señora; st : santo san; etc : etcétera; № : número; §p : página páginas"),
    "it": table("km : chilometro chilometri; mm : millimetro millimetri; cm : centimetro centimetri; kg : chilogrammo chilogrammi chilo chili; "
                "ghz : gigahertz; mhz : megahertz; dr dott : dottor dottore; dottssa : dottoressa; sig : signor signore; ecc : eccetera; "
                "№ : numero; §p : pagina pagine"),
    "nl": table("km : kilometer kilometers; mm : millimeter millimeters; cm : centimeter centimeters; kg : kilogram kilo; ghz : gigahertz; "
                "mhz : megahertz; dr : dokter doctor; № nr : nummer; st : sint; ca : circa; §p : pagina pagina's"),
    "pl": table("km : kilometr kilometry kilometrów kilometra kilometrach kilometrami kilometrem; mm : milimetr milimetry milimetrów milimetra milimetrowy; "
                "cm : centymetr centymetry centymetrów centymetra; kg : kilogram kilogramy kilogramów kilograma; "
                "ghz : gigaherc gigaherce gigaherców gigaherca gigahercach; mhz : megaherc megaherce megaherców megaherca; "
                "godz : godzina godziny godzinie godzinę godziną godzin; ok : około; dr : doktor doktora doktorem; № nr : numer numeru numerem; "
                "zob : zobacz; §p : strona strony stronie stron; św : święty święta świętego świętej"),
    "pt-BR": table("km : quilômetro quilômetros quilómetro quilómetros; mm : milímetro milímetros; cm : centímetro centímetros; "
                   "kg : quilograma quilogramas quilo quilos; ghz : gigahertz; mhz : megahertz; dr : doutor; dra : doutora; sr : senhor; sra : senhora; "
                   "st : santo são; etc : etcétera; № : número; §p : página páginas"),
    "ru": table("км : километр километра километров километрах километры километрам километрами километре; мм : миллиметр миллиметра миллиметров миллиметровый миллиметры; "
                "см : сантиметр сантиметра сантиметров смотри смотрите; кг : килограмм килограмма килограммов; ггц ghz : гигагерц гигагерца гигагерцах; "
                "мгц mhz : мегагерц мегагерца; гг : годы годов годах годам годами; вв : века веков веках; № : номер номера номером номере; "
                "др : другие других другое; св : святой святого святая святые; §p : страница страницы странице страниц; д-р : доктор доктора"),
    "uk": table("км : кілометр кілометра кілометрів кілометрах кілометри кілометрам кілометрами; мм : міліметр міліметра міліметрів міліметри міліметровий; "
                "см : сантиметр сантиметра сантиметрів; кг : кілограм кілограма кілограмів; ггц ghz : гігагерц гігагерца гігагерців; "
                "мгц mhz : мегагерц мегагерца мегагерців; рр : роки років роках рокам роками; № : номер номера номером номері; ін : інші інших інше; "
                "св : святий святого свята святі; див : дивись дивіться; §p : сторінка сторінки сторінці сторінок; д-р : доктор доктора"),
}
# Valables seulement juste après un nombre.
UNITES_APRES = {
    "fr": table("m : mètre mètres; g : gramme grammes; l : litre litres; mi : mile miles mille milles; ft : pied pieds; t : tonne tonnes"),
    "en": table("m : meter meters metre metres; g : gram grams; l : liter liters litre litres; mi : mile miles; t : ton tons tonne tonnes"),
    "de": table("m : meter metern; g : gramm; l : liter litern; mi : meile meilen; t : tonne tonnen"),
    "es": table("m : metro metros; g : gramo gramos; l : litro litros; mi : milla millas; t : tonelada toneladas"),
    "it": table("m : metro metri; g : grammo grammi; l : litro litri; mi : miglio miglia; t : tonnellata tonnellate"),
    "nl": table("m : meter meters; g : gram; l : liter liters; mi : mijl mijlen"),
    "pl": table("m : metr metry metrów metra metrach; g : gram gramy gramów; l : litr litry litrów; mi : mila mile mil; r : rok roku rokiem; w : wiek wieku wiekiem"),
    "pt-BR": table("m : metro metros; g : grama gramas; l : litro litros; mi : milha milhas; t : tonelada toneladas"),
    "ru": table("м : метр метра метров метрах метры; л : литр литра литров; мин : минута минуты минут; "
                "г : год года году годом годе грамм грамма граммов; в : век века веке веком"),
    "uk": table("м : метр метра метрів метрах метри; л : літр літра літрів; хв : хвилина хвилини хвилин; р : рік року році роком; ст : століття столітті століттям"),
}
_MESURE = {"fr": "pouce pouces pied pieds", "en": "inch inches foot feet", "de": "zoll fuß", "es": "pulgada pulgadas pie pies", "it": "pollice pollici piede piedi",
           "nl": "inch inches voet", "pl": "cal cala cale cali", "pt-BR": "polegada polegadas pé pés", "ru": "дюйм дюйма дюймов фут фута футов", "uk": "дюйм дюйма дюймів фут фута футів"}
MESURES = {l: (frozenset(L(_MESURE[l])) | frozenset(x for k in L("m mi l м л") for x in UNITES_APRES[l].get(k, ()))
               | frozenset(x for k in L("km mm cm kg км мм см кг") for x in UNITES[l].get(k, ()))) - UN[l] - frozenset(NOMBRES[l]) for l in LANGUES}

_DOLLAR = L("dollar dollars dollarn dólar dólares dollaro dollari dolar dolary dolarów dolara dolarach dolarami доллар доллара доллары долларов "
            "долларах долларами долар долара долари доларів доларах доларами usd")
MONNAIES = {"$": _DOLLAR, "€": L("euro euros euri евро євро eur"),
            "£": L("pound pounds livre livres pfund libra libras sterlina sterline pond funt funty funtów funta фунт фунта фунтов фунти фунтів gbp"),
            "¥": L("yen yens yenes jen jeny jenów иена иены иен єна єни єн iene ienes"),
            "r$": L("real reais reales réal réaux reals"), "usd": ["$", *_DOLLAR], "eur": L("€ euro euros euri евро євро"), "gbp": L("£ pound pounds"), "cdf": []}
MONNAIES = {k: frozenset(v) for k, v in MONNAIES.items()}
DEGRES = frozenset(L("degré degrés degree degrees grad grado grados gradi graad graden stopień stopnie stopni grau graus "
                     "градус градуса градусов градуси градусів"))

# ---------------------------------------------------------------- abréviations de plusieurs mots
# Les ères et les formes déclinées deviennent un seul mot « §nom ».
# Les autres (remplacement qui commence par « = ») sont écrites en entier.
_JC = r"j(?:\.|ésus)?[\s-]*c(?:hrist|\.)?(?!\w)\.?"
ABREV = {
    "fr": [(r"av(?:ant|\.)?\s*(?:%s|notre ère)" % _JC, "avjc"), (r"apr?(?:ès|\.)?\s*%s" % _JC, "apjc"), (r"c\.\s?-?\s?à\s?\.?\s?-?\s?d\.?", "=c'est à dire"),
           (r"p\.\s?ex\.?", "=par exemple"), (r"et c[aæ]e?tera", "=etc")],
    "en": [(r"b\.\s?c\.(?:\s?e\.?)?|before christ", "bc"), (r"a\.\s?d\.?|anno domini", "ad"), (r"e\.\s?g\.?", "=for example"),
           (r"i\.\s?e\.?", "=that is"), (r"et cetera", "=etc"), (r"a\.\s?m\.?", "am"), (r"p\.?\s?m\.?", "pm")],
    "de": [(r"v\.?\s?chr\.?|vor christus|vor christi geburt", "vchr"), (r"n\.?\s?chr\.?|nach christus|nach christi geburt", "nchr"), (r"z\.?\s?b\.?", "=zum beispiel"),
           (r"u\.?\s?a\.?", "=unter anderem"), (r"d\.?\s?h\.?", "=das heißt"), (r"usw\.?", "=und so weiter"), (r"et cetera", "=etc")],
    "es": [(r"a\.?\s?c\.?|antes de (?:jesu)?cristo", "ac"), (r"d\.?\s?c\.?|después de (?:jesu)?cristo", "dc"), (r"a\.?\s?m\.?", "am"), (r"p\.?\s?m\.?", "pm"),
           (r"p\.\s?ej\.?", "=por ejemplo"), (r"ee\.?\s?uu\.?", "=estados unidos")],
    "it": [(r"a\.?\s?c\.?|avanti cristo|prima di cristo", "ac"), (r"d\.?\s?c\.?|dopo cristo", "dc"), (r"p\.\s?es\.?", "=per esempio"), (r"ad es\.", "=ad esempio")],
    "nl": [(r"v\.?\s?chr\.?|voor christus", "vchr"), (r"n\.?\s?chr\.?|na christus|na chr\.?", "nchr"), (r"bijv\.?|bv\.", "=bijvoorbeeld"), (r"o\.\s?a\.?", "=onder andere"),
           (r"d\.\s?w\.\s?z\.?", "=dat wil zeggen"), (r"enz\.?|enzovoorts", "=enzovoort"), (r"et cetera|etcetera", "=etc")],
    "pl": [(r"p\.?\s?n\.?\s?e\.?|przed naszą erą", "pne"), (r"n\.?\s?e\.?|naszej ery", "ne"), (r"np\.?", "=na przykład"), (r"tzn\.?", "=to znaczy"),
           (r"tzw\.?|tak zwan(?:y|a|e|ego|ej|ym|ych|ą|ymi)", "tzw"), (r"m\.\s?in\.?", "=między innymi"), (r"itd\.?", "=i tak dalej"), (r"itp\.?", "=i tym podobne"), (r"ds\.?", "=do spraw")],
    "pt-BR": [(r"a\.?\s?c\.?|antes de cristo", "ac"), (r"d\.?\s?c\.?|depois de cristo", "dc"), (r"p\.\s?ex\.?", "=por exemplo")],
    "ru": [(r"до\s(?:н\.?\s?э\.?|нашей эры)", "донэ"), (r"н\.?\s?э\.?|нашей эры", "нэ"), (r"т\.?\s?д\.?", "=так далее"), (r"т\.?\s?п\.?", "=тому подобное"),
           (r"т\.\s?е\.?|т е", "=то есть"), (r"т\.\s?к\.?", "=так как"), (r"т\.\s?н\.?|так называем(?:ый|ая|ое|ые|ого|ой|ых|ом|ым|ую)", "тн")],
    "uk": [(r"до\s(?:н\.\s?е\.?|н е|нашої ери)", "доне"), (r"н\.\s?е\.?|н е|нашої ери", "не"), (r"т\.?\s?д\.?", "=так далі"), (r"т\.?\s?п\.?", "=тому подібне"),
           (r"т\.\s?зв\.?|так зван(?:ий|а|е|і|ого|ої|их|ому|им|у)", "тзв")],
}
ABREV = {l: [(re.compile(r"(?<![\w'§])(?:%s)(?![\w'])" % p, re.I), " %s " % (n[1:] if n[0] == "=" else "§" + n)) for p, n in v] for l, v in ABREV.items()}
ERE_EN = [(re.compile(r"(?<!\w)BCE?(?!\w)"), " §bc "), (re.compile(r"(?<!\w)AD(?!\w)"), " §ad ")]
MIDI_COLLE = re.compile(r"(?<=\d)\s?([ap])\.?\s?m\.?(?!\w)", re.I)

_KMH = {"fr": r"kilomètres?(?:[ -]heure| à l'heure| par heure)", "en": r"kilomet(?:er|re)s? (?:per|an) hour|kph|kmph",
        "de": r"kilometern? (?:pro|in der) stunde|stundenkilometern?", "es": r"kilómetros? (?:por|la) hora", "it": r"chilometr[oi] (?:all'ora|orari|l'ora)",
        "nl": r"kilometer per uur|km/u(?:ur)?", "pl": r"kilometr(?:ów|y|a)? na godzinę|km/godz\.?", "pt-BR": r"quil[ôó]metros? por hora",
        "ru": r"километр(?:ов|а)? в час|км ?/ ?ч(?:ас)?", "uk": r"кілометр(?:ів|а|и)? (?:на|за) годину|км ?/ ?год(?:ину)?"}
KMH = {l: re.compile(r"(?<![^\W\d])(?:km ?/ ?h|kmh|%s)(?!\w)" % p, re.I) for l, p in _KMH.items()}
MPH = re.compile(r"(?<![^\W\d])(?:mph|miles (?:per|an) hour)(?!\w)", re.I)

# ---------------------------------------------------------------- étape 1 : texte
CARACTERES = {ord("œ"): "oe", ord("Œ"): "Oe", ord("æ"): "ae", ord("Æ"): "Ae"}
CARACTERES.update({c: "-" for c in (0x2010, 0x2011)})
CARACTERES.update({c: " - " for c in (0x2012, 0x2013, 0x2014, 0x2015, 0x2212, 0x2E3A)})
CARACTERES.update({c: " " for c in (0x00A0, *range(0x2000, 0x200B), 0x202F, 0x205F, 0x3000, 9, 10, 13)})
CARACTERES.update({c: "'" for c in (0x2018, 0x2019, 0x201B, 0x02BC, 0x02B9, 0x2032, 0x60, 0xB4, 0xFF07)})
CARACTERES.update({c: None for c in (0x200B, 0x200C, 0x200D, 0x2060, 0xFEFF, 0xAD)})
ACCENT_TONIQUE = chr(0x301)
VULGAIRES = {"¼": (1, 4), "½": (1, 2), "¾": (3, 4), "⅓": (1, 3), "⅔": (2, 3), "⅛": (1, 8), "⅜": (3, 8), "⅝": (5, 8), "⅞": (7, 8), "⅕": (1, 5)}

ROMAIN = re.compile(r"(?<![\w.])([IVXLCDMІХСМ]{2,})(-?(?:ième|ème|eme|er|re|e|è|th|st|nd|rd|de|ste|º|ª|°|го|й|м|е|х))?(?![\w'])")
CYR_LAT = str.maketrans("ІХСМ", "IXCM")
_SIECLE = (r"si[eè]cles?|w\.|wiek\w*|stuleci\w*|secol[oi]|век\w*|вв?\.|ст\.|столітт\w*|jahrhundert\w*|eeuw\w*|centur(?:y|ies)|s[eé]culos?|siglos?")
ROMAIN1 = re.compile(r"(?<![\w.])([IVXІХ])(?:er|e|º|°|th|st)?(?=\.?\s(?i:%s)(?!\w))" % _SIECLE)
ROMAIN1_APRES = re.compile(r"((?<!\w)(?i:siglos?|séculos?|secolo)\s)([IVX])(?![\w'])")


def valeur_romaine(s):
    """Valeur d'un chiffre romain bien formé, sinon None."""
    v = dict(I=1, V=5, X=10, L=50, C=100, D=500, M=1000)
    n = sum(-v[a] if i + 1 < len(s) and v[a] < v[s[i + 1]] else v[a] for i, a in enumerate(s))
    r, m = "", n
    for k, x in zip((1000, 900, 500, 400, 100, 90, 50, 40, 10, 9, 5, 4, 1), L("M CM D CD C XC L XL X IX V IV I")):
        while m >= k:
            r, m = r + x, m - k
    return n if r == s else None


def _romain(m):
    s = m.group(1).translate(CYR_LAT)
    n = None if len(s) < 4 and set(s) & set("LCDM") else valeur_romaine(s)
    return m.group(0) if n is None else str(n)


def nombre_texte(f):
    """Écriture unique d'un nombre : 5, 6.5, 1/3."""
    f = Fraction(f)
    if f.denominator == 1:
        return str(f.numerator)
    d = f.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d != 1:
        return "%d/%d" % (f.numerator, f.denominator)
    k = 0
    while (f * 10**k).denominator != 1:
        k += 1
    s = str((f * 10**k).numerator).rjust(k + 1, "0")
    return s[:-k] + "." + s[-k:]


FRAC_VULG = re.compile(r"(?<![\w.,:/])(\d+)?\s?([%s])" % "".join(VULGAIRES))
FRAC_BARRE = re.compile(r"(?<![\w.,:/])(?:(\d{1,3})\s)?([1-9])/([2-9]|10)(?![\d/]|[.,]\d)")
HEURE_H = re.compile(r"(?<![\d.,:])([01]?\d|2[0-4])\s?h\s?([0-5]\d)(?!\d)(?:\s?min(?!\w))?")
HEURE_2P = re.compile(r"(?<![\w.,:])([01]?\d|2[0-4]):([0-5]\d)(?![\d:])")
HEURE_PT = re.compile(r"(?<![\d.,:])([01]?\d|2[0-4])\.([0-5]\d)(?!\d)(?=\s?(?:uhr|uur|u)(?!\w)"
                      r"|\s?(?:-|en|und|tot|bis|a|e|i|do)\s?\d{1,2}[.:][0-5]\d\s?(?:uhr|uur|u)(?!\w))")
HEURE_PT2 = re.compile(r"((?<!\w)(?:ore|alle|dalle|godz\w*\.?|om|um)\s)([01]?\d|2[0-4])\.([0-5]\d)(?!\d|[.,]\d)")
HEURE_MIL = re.compile(r"(?<![\d.,:])([01]\d|2[0-3])([0-5]\d)(?=\s(?:hours\s|heures\s|uhr\s)?(?:gmt|utc)(?!\w))")


def _groupe(sep, dec):
    """Nombre par tranches de trois chiffres : 40,000 ; 40.000 ; 40 000."""
    return re.compile(r"(?<![\w.,':/])([1-9]\d{0,2}(?:%s\d{3})+)(?:%s(\d+))?(?!\d|[.,']\d)" % (re.escape(sep), re.escape(dec))), sep


GROUPES_EN = [_groupe(",", ".")]
GROUPES = [_groupe(".", ","), _groupe(",", "."), _groupe(" ", ","), _groupe("'", ".")]
DECIMALE = re.compile(r"(?<![\w.,:/])(\d+)[.,](\d+)(?!\d|[.,]\d)")
DECIMALE_EN = re.compile(r"(?<![\w.,:/])(\d+)\.(\d+)(?!\d|[.,]\d)")
DATE = re.compile(r"(?<![\w.])(\d{1,2})\.(\d{1,2})\.(\d{4})(?!\d)")
COLLE_UNITE = re.compile(r"(?<=\d)(?=(?:kms?|mm|cm|kg|[gmk]hz|mi|ft|lbs?|m|h|км|мм|см|кг|[гмк]?гц|м)(?!\w))")
ANNEES_EN = re.compile(r"(?<!\w)'?(\d{2,4})'?s(?!\w)")
SUFFIXES = {
    "fr": "ers?|res?|ères?|ere|e|è|ème|èmes|eme|ième|nde?|ndes", "en": "st|nd|rd|th", "de": "te|ten|ter|tes|sten|ste", "nl": "e|de|ste",
    "es": "º|ª|°|er|ero|era|ro|ra|do|da|to|ta|mo|ma|vo|va|no|na|o|a", "it": "º|ª|°|o|a|esimo|esima|mo|ma", "pt-BR": "º|ª|°|o|a|os|as",
    "pl": "-?(?:go|ego|mu|emu|szy|sza|sze|szego|gi|ga|gie|giego|giej|ci|cia|cie|ciego|ciej|ty|ta|te|tego|tej|tym|ych|ym|ej|my|ma|me|mego|mej|tu|stu|ciu|miu|u)",
    "ru": "-?(?:й|я|е|ю|х|ти|ми|го|му|ый|ий|ая|ое|ые|ых|ым|ой|ую|ого|ому|ья|ье|ех|ух|и)|-м",
    "uk": "-?(?:й|я|а|е|є|ю|у|х|ти|ми|го|му|ий|ій|их|им|ої|ою|ого|ому|ьох|ох|і|и|ма)|-м",
}
SUFFIXES = {l: re.compile(r"(?<![\w.,])(\d+)(?:%s)(?!\w|-\d)" % p) for l, p in SUFFIXES.items()}
PAGE = re.compile(r"(?<![\w§])(?:pp?\.?|[sс]\.|стор\.?|стр\.?|str\.?|pág\.?|pag\.?)\s?(?=\d)")
NUMERO = {"fr": r"n[°º]|no\.", "en": r"no\.|#", "de": r"nr\.?", "es": r"n\.?[°º]|núm\.", "it": r"n\.?[°º]|n\.", "nl": r"nr\.?", "pl": r"nr\.?",
          "pt-BR": r"n\.?[°º]", "ru": r"№", "uk": r"№"}
NUMERO = {l: re.compile(r"(?<!\w)(?:№|%s)\s?(?=\d)" % p) for l, p in NUMERO.items()}
SIGLE = re.compile(r"(?<![\w'])(?:[^\W\d_]\.){2,}(?:[^\W\d_](?![\w']))?")


def _heure(m):
    return " §t%d:%s " % (int(m.group(1)), m.group(2))


def prepare(texte, lang):
    """Texte brut vers texte en minuscules où heures, sigles et nombres en chiffres ont une seule écriture."""
    t = unicodedata.normalize("NFC", texte).translate(CARACTERES)
    if lang in ("ru", "uk"):
        t = t.replace(ACCENT_TONIQUE, "")
    t = re.sub(r"\[(\w)\](?=\w)", r"\1", t).replace("§", " ")
    t = ROMAIN.sub(_romain, t)
    t = ROMAIN1.sub(lambda m: str(valeur_romaine(m.group(1).translate(CYR_LAT))), t)
    t = ROMAIN1_APRES.sub(lambda m: m.group(1) + str(valeur_romaine(m.group(2))), t)
    if lang == "fr":
        t = re.sub(r"(?<!\w)I(?:er|re|ère)(?!\w)", "1", t)
    if lang == "en":
        for p, r in ERE_EN:
            t = p.sub(r, t)
    if lang in ("en", "es"):
        t = MIDI_COLLE.sub(lambda m: " §%sm " % m.group(1).lower(), t)
    for p, r in ABREV[lang]:
        t = p.sub(r, t)
    t = SIGLE.sub(lambda m: m.group(0).replace(".", ""), t).lower()
    t = MPH.sub(" §mph ", KMH[lang].sub(" §km/h ", t))
    t = NUMERO[lang].sub(" № ", PAGE.sub(" §p ", t))
    t = HEURE_2P.sub(_heure, HEURE_H.sub(_heure, t))
    if lang != "en":
        t = HEURE_PT.sub(_heure, t)
        t = HEURE_PT2.sub(lambda m: "%s §t%d:%s " % (m.group(1), int(m.group(2)), m.group(3)), t)
    t = HEURE_MIL.sub(_heure, t)
    t = DATE.sub(r"\1 \2 \3", t)
    t = COLLE_UNITE.sub(" ", t)

    def barre(m):
        a, b = int(m.group(2)), int(m.group(3))
        return m.group(0) if a >= b else " §f%s " % (int(m.group(1) or 0) + Fraction(a, b))
    t = FRAC_BARRE.sub(barre, t)
    t = FRAC_VULG.sub(lambda m: " §f%s " % (int(m.group(1) or 0) + Fraction(*VULGAIRES[m.group(2)])), t)
    for p, sep in GROUPES_EN if lang == "en" else GROUPES:
        t = p.sub(lambda m: m.group(1).replace(sep, "") + ("." + m.group(2) if m.group(2) else ""), t)
    t = (DECIMALE_EN if lang == "en" else DECIMALE).sub(r"\1.\2", t)
    if lang == "en":
        t = ANNEES_EN.sub(r"\1s", t)
    t = SUFFIXES[lang].sub(r"\1", re.sub(r"(?<=\d)\.(?=[ºª])", "", t))
    t = re.sub(r"(?<!\w)(?:us|ca|c|a|au|nz)\$", "$", t)
    t = re.sub(r"(?<!\w)(usd|eur|gbp|cdf)(?=\d)", r"\1 ", t)
    t = re.sub(r"(?<!\w)r\$", " §r$ ", t)
    return t if lang in ("en", "de") else t.replace("&", " ")


# ---------------------------------------------------------------- étape 2 : mots
class Mot:
    """cle : écriture unique ; brut : écriture d'origine ; alias : autres clés égales ;
    nb : valeur ; source : "c" chiffres, "l" lettres, "un" le mot un, "heure", "monnaie"."""
    __slots__ = ("cle", "brut", "alias", "nb", "source", "ordinal", "echelle")

    def __init__(self, cle, brut=None, alias=frozenset(), nb=None, source="", ordinal=False, echelle=1):
        self.cle, self.brut, self.alias = cle, cle if brut is None else brut, alias
        self.nb, self.source, self.ordinal, self.echelle = nb, source, ordinal, echelle

    def __repr__(self):
        return self.cle


MOTIF = re.compile(r"§\S+|[%$€£¥°№&]|\d+(?:\.\d+)+[^\W\d_]*|[^\W_]+(?:['-][^\W_]+)*")
CHIFFRES = re.compile(r"\d+(?:\.\d+)?")


def est_nombre(lang, p):
    return bool(CHIFFRES.fullmatch(p) or re.fullmatch(r"\d+(?:er|s)", p) or (lit_nombre(lang, p) and p not in UN[lang]))


def decoupe(t, lang):
    """Mots écrits, où les nombres sont séparés de leur voisin (« five-match »)."""
    mots = []
    for m in MOTIF.findall(t):
        if m[0] == "§":
            mots.append(m)
            continue
        e = ELISION[lang].fullmatch(m) if lang in ELISION else None
        if e and est_nombre(lang, e.group(2).split("-")[0]):
            mots.append(e.group(1) + "'")
            m = e.group(2)
        if "-" in m and any(est_nombre(lang, p) or i and p in UN[lang] for i, p in enumerate(m.split("-"))):
            mots += m.split("-")
        elif "-" not in m and coupe_compose(lang, m):
            mots += coupe_compose(lang, m)
        else:
            mots.append(m)
    return mots


def lie(lang, v, cur, un):
    """« et » est-il permis entre le nombre en cours et v ? cur : partie sous mille."""
    if lang == "fr":
        return cur % 100 in (20, 30, 40, 50, 60, 70, 80) and v in (1, 11)
    if lang == "es":
        return cur % 100 >= 30 and cur % 10 == 0 and v < 10
    if lang == "pt-BR":
        return True
    if lang in ("en", "nl", "de", "it"):
        return v < 100 and cur % 100 == 0 and (lang == "en" or not un)
    return False


def tient(lang, cur, v, ordinal):
    """v peut-il s'ajouter à cur (partie sous mille) ?"""
    if cur == 0:
        return True
    r = cur % 100
    if v < 10:
        if lang == "fr" and r == 10:
            return v >= 7
        return cur % 10 == 0 and (r != 10 or ordinal)
    return v < 100 and (r == 0 or lang == "fr" and r in (60, 80) and v < 20)


def decimales(mots, j, lang):
    """Chiffres dits après « virgule ». Rend (chiffres, position suivante)."""
    dec, k = "", j
    while k < len(mots):
        r = lit_nombre(lang, mots[k])
        if r is None or r[2] or r[0] != "n":
            break
        if r[1] < 10:
            dec, k = dec + str(r[1]), k + 1
        elif dec.strip("0") == "":
            m, k = compose(mots, k, lang, False)
            return dec + str(m.nb.numerator), k
        else:
            break
    return dec, k


def compose(mots, i, lang, virgule=True):
    """Lit un nombre en lettres à partir de i. Rend (Mot, position suivante) ou None."""
    n = len(mots)
    if lit_nombre(lang, mots[i]) is None:
        return None
    total = cur = 0
    derniere = None
    vu = ordinal = ord_dizaine = un_seul = False
    j, lus = i, []
    while j < n:
        liaison = vu and mots[j] in ET[lang] and j + 1 < n
        k = j + 1 if liaison else j
        r = lit_nombre(lang, mots[k])
        if r is None:
            break
        g, v, o = r
        un = mots[k] in UN[lang]
        apres = mots[k + 1] if k + 1 < n else ""
        if ordinal and not (ord_dizaine and o and v < 10 and not liaison and lang in ("pl", "es", "it", "pt-BR")):
            break
        if o and vu and not ordinal and lang in ("es", "it", "pt-BR", "de", "nl"):
            break
        if liaison and (g != "n" or not lie(lang, v, cur, un)):
            break
        if g == "n":
            if vu and (v == 0 or cur == 0 and total == 0 or un and lang in ("de", "nl")):
                break
            if lang == "fr" and vu and cur % 100 == 4 and mots[k] in ("vingt", "vingts", "vingtième"):
                cur += 76
            elif lang in ("en", "nl") and vu and not liaison and not total and not o and 13 <= cur <= 20 and k == i + 1 \
                    and (20 <= v < 100 or 10 <= v <= cur):
                cur = cur * 100 + v
            else:
                if vu:
                    if not tient(lang, cur, v, ordinal):
                        break
                    if v < 10 and cur % 100 >= 20 and not liaison and not o and \
                            (lang in ("es", "pt-BR") or lang == "fr" and un and cur % 100 != 80):
                        break
                    if v < 10 and not o and apres in DENOMINATEURS[lang]:
                        break
                    s = lit_nombre(lang, apres)
                    if derniere and s and s[0] in "mu" and s[1] >= derniere:
                        break
                    if cur >= 100 and v < 100 and s and s[0][0] == "c":
                        break
                cur += v
            ord_dizaine = o and v >= 10 and v % 10 == 0
        elif g == "g":
            if cur or total % MILLION:
                break
            total, cur, derniere = total + v // 1000 * 1000, v % 1000, MILLE
        elif g[0] == "c":
            if cur == 0:
                if g == "cu":
                    break
                cur = 100
            elif (cur < 10 or not total and 11 <= cur < 100) and not (un_seul and lang == "fr"):
                cur *= 100
            else:
                break
        else:
            seul = mots[k] in MILLE_GENITIF and not vu and (lit_nombre(lang, apres) or ("", 0))[1] >= 100
            if derniere is not None and v >= derniere or cur == 0 and g == "u" and not seul or un_seul and lang in ("fr", "it") and v == MILLE:
                break
            total, cur, derniere = total + (cur or 1) * v, 0, v
        ordinal = ordinal or o
        un_seul = un and not vu
        vu = True
        lus += mots[j:k + 1]
        j = k + 1
        if lang == "en" and not total and 13 <= cur <= 20 and j == i + 1 and j + 1 < n and mots[j] in ("oh", "o"):
            r = lit_nombre("en", mots[j + 1])
            if r and r[0] == "n" and 0 < r[1] < 10 and not r[2]:
                lus += mots[j:j + 2]
                cur, j = cur * 100 + r[1], j + 2
                break
    if not vu:
        return None
    val = Fraction(total + cur)
    if virgule and not ordinal and j < n and mots[j] in VIRGULE[lang]:
        dec, k = decimales(mots, j + 1, lang)
        if dec:
            val += Fraction(int(dec), 10**len(dec))
            r = lit_nombre(lang, mots[k]) if k < n else None
            if r and r[0] in "mu" and not r[2]:
                val, k = val * r[1], k + 1
            return fait_nombre(val, lang, "l", "".join(lus + mots[j:k])), k
    brut = "".join(lus)
    if un_seul and j == i + 1:
        return Mot(brut, brut, nb=Fraction(1), source="un"), j
    return fait_nombre(val, lang, "l", brut, ordinal, derniere if derniere and cur == 0 else 1), j


def fait_nombre(val, lang, source, brut=None, ordinal=False, echelle=1):
    val = Fraction(val)
    alias = {1: UN[lang], 1000: ALIAS_MILLE[lang], Fraction(1, 2): frozenset(DEMI_SEUL[lang])}.get(val, frozenset())
    return Mot(nombre_texte(val), brut, alias, val, source, ordinal, echelle)


def fait_heure(h, m):
    alias = {"00": [str(h)], "30": ["%d.5" % h]}.get(m, [])
    return Mot("%d:%s" % (h, m), None, frozenset(alias), None, "heure")


def cas_anglais(mots, i):
    """« nineteen sixties », « eighteen hundreds », « a hundred », « four oh three »."""
    m, reste = mots[i], mots[i + 1:i + 3]
    if m in DIZAINES_EN:
        return Mot("%ds" % DIZAINES_EN[m], m), i + 1
    r = lit_nombre("en", m)
    if r and r[0] == "n" and not r[2] and reste:
        if 11 <= r[1] <= 20 and (reste[0] in DIZAINES_EN or reste[0] == "hundreds"):
            return Mot("%ds" % (r[1] * 100 + DIZAINES_EN.get(reste[0], 0)), m + reste[0]), i + 2
        if 0 < r[1] < 10 and reste[0] in ("oh", "zero") and len(reste) > 1:
            s = lit_nombre("en", reste[1])
            if s and s[0] == "n" and 0 < s[1] < 10 and not s[2]:
                faux = ["one", "hundred"] if r[1] == 1 else [m, "hundred"]
                x, k = compose(faux + mots[i + 2:], 0, "en")
                x.brut = m + "".join(reste[:1]) + x.brut[len("".join(faux)):]
                return x, i + k
    if m == "a" and reste and reste[0] in ("100", "1000", "1000000"):
        return fait_nombre(int(reste[0]), "en", "c", m + reste[0]), i + 2
    if m in ("a", "an") and reste and reste[0] in ("hundred", "thousand", "million", "billion", "trillion"):
        x, k = compose(["one"] + mots[i + 1:], 0, "en")
        x.brut = m + x.brut[3:]
        return x, i + k
    return None


def cas_germanique(m, lang):
    """« zwanziger », « zweieinhalb », « tweeënhalf », « dreiviertel »."""
    if m in ("dreiviertel", "driekwart"):
        return fait_nombre(Fraction(3, 4), lang, "l", m)
    if lang == "de":
        d = re.fullmatch(r"(.+)ern?", m)
        r = lit_nombre("de", d.group(1)) if d else None
        if r and not r[2] and r[1] >= 20 and r[1] % 10 == 0:
            return Mot("%der" % r[1], m)
    d = re.fullmatch(r"(.+)einhalb" if lang == "de" else r"(.+?)[eë]n(?:half|halve)", m)
    r = lit_nombre(lang, d.group(1)) if d else None
    return fait_nombre(r[1] + Fraction(1, 2), lang, "l", m) if r else None


def assemble(mots, lang):
    """Mots écrits vers liste de Mot, nombres en lettres compris."""
    out, i, n = [], 0, len(mots)
    while i < n:
        m = mots[i]
        nombre_avant = bool(out) and out[-1].nb is not None
        i += 1
        if m[0] == "§":
            c = m[1:]
            if re.match(r"t\d", c):
                h, mn = c[1:].split(":")
                out.append(fait_heure(int(h), mn))
            elif re.match(r"f\d", c):
                out.append(fait_nombre(Fraction(c[1:]), lang, "c"))
            elif c in MONNAIES:
                out.append(Mot(m, c, MONNAIES[c], source="monnaie"))
            else:
                out.append(Mot(m, c, UNITES[lang].get(m, frozenset())))
        elif lang == "en" and m == "am" and nombre_avant:
            out.append(Mot("§am", m))
        elif lang in POURCENT2 and m == POURCENT2[lang][0] and i < n and mots[i] in POURCENT2[lang][1] and (nombre_avant or lang == "en"):
            out.append(Mot("%", m + mots[i]))
            i += 1
        elif m in POURCENT[lang] and (nombre_avant or lang in ("en", "fr")):
            out.append(Mot("%", m))
        elif m in MONNAIES:
            out.append(Mot(m, m, MONNAIES[m], source="monnaie"))
        elif CHIFFRES.fullmatch(m):
            val, brut = Fraction(m), m.lstrip("0") or "0"
            r = lit_nombre(lang, mots[i]) if i < n and val < 1000 else None
            if r and not r[2] and (r[0] in "mu" or r[0] == "c" and lang == "en"):
                val, brut, i = val * r[1], brut + mots[i], i + 1
            out.append(fait_nombre(val, lang, "c", brut))
        elif m in UN_ET_DEMI.get(lang, ()):
            out.append(fait_nombre(Fraction(3, 2), lang, "l", m))
        else:
            x = cas_anglais(mots, i - 1) if lang == "en" else None
            if x is None and lang in ("de", "nl"):
                y = cas_germanique(m, lang)
                x = (y, i) if y else None
            x = x or compose(mots, i - 1, lang)
            if x:
                out.append(x[0])
                i = x[1]
            elif m == "°":
                out.append(Mot(m, m, DEGRES))
            else:
                a = UNITES_APRES[lang].get(m) if nombre_avant else None
                out.append(Mot(m, m, a or UNITES[lang].get(m, frozenset())))
    return out


def entier(m, haut, un=False):
    return m.nb is not None and (un or m.source != "un") and m.nb.denominator == 1 and 0 <= m.nb <= haut


def heure_dite(ms, i, lang):
    """Heure écrite avec des mots à partir de i. Rend (Mot, position suivante) ou None."""
    H, E = HEURE[lang], ET[lang]
    m, s = ms[i], ms[i + 1:i + 5]
    b = [x.brut for x in s] + [""] * 4
    if m.source == "heure":
        return m, i + (2 if b[0] in H else 1)
    # « twelve hundred GMT »
    if entier(m, 2359) and m.nb >= 100 and m.nb % 100 < 60 and b[0] in ("gmt", "utc"):
        return fait_heure(int(m.nb) // 100, "%02d" % (m.nb % 100)), i + 1
    # « sept heures trente », « elf uur vijfendertig », « двенадцать часов »
    if entier(m, 24, lang == "de") and b[0] in H and not (m.ordinal and lang != "uk"):
        mn, k = 0, 2
        if b[1] in E and b[2] in DEMI_SEUL[lang]:
            mn, k = 30, 4
        elif b[1] in E and b[2] in ("quart", "cuarto"):
            mn, k = 15, 4
        elif b[1] in E and lang in ("pt-BR", "es") and len(s) > 2 and entier(s[2], 59) and s[2].nb >= 5 and b[3] not in H:
            mn, k = int(s[2].nb), 4
        elif len(s) > 1 and entier(s[1], 59) and s[1].nb >= 5 and b[2] not in H and (s[1].source == m.source or b[0] == "h" or b[2] in MINUTE.get(lang, ())):
            mn, k = int(s[1].nb), 3
        if k > 2 and i + k < len(ms) and ms[i + k].brut in MINUTE.get(lang, ()):
            k += 1
        return fait_heure(int(m.nb), "%02d" % mn), i + k
    if entier(m, 24) and m.source == "l" and (not m.ordinal or lang == "pl") and s:
        # « eleven thirty five pm », « шесть тридцать »
        x = s[0]
        if entier(x, 59) and x.source == "l" and x.nb >= 10 and not x.ordinal:
            y = s[1] if len(s) > 1 else Mot("")
            if y.cle in ("§am", "§pm") or (y.nb is None and x.nb >= 15 and x.nb % 5 == 0 and y.cle != "%" and y.brut not in MESURES[lang]):
                return fait_heure(int(m.nb), "%02d" % x.nb), i + 2
        # « las once y treinta y cinco », « le sei e un quarto »
        if i and ms[i - 1].brut in DEVANT_HEURE.get(lang, ()) and b[0] in E:
            if entier(s[1] if len(s) > 1 else Mot(""), 59) and s[1].source == "l" and s[1].nb >= 15 and (s[1].nb % 5 == 0 or s[1].nb > 24):
                return fait_heure(int(m.nb), "%02d" % s[1].nb), i + 3
            if b[1] == "cuarto":
                return fait_heure(int(m.nb), "15"), i + 3
            if b[1] == "un" and b[2] == "quarto":
                return fait_heure(int(m.nb), "15"), i + 4
    # « half past six », « halb sieben », « kwart over zeven », « wpół do siódmej »
    t = k = None
    s1 = s[1] if len(s) > 1 else Mot("")
    if lang == "en" and m.brut in ("half", "quarter") and b[0] in ("past", "to") and entier(s1, 12, True):
        t, k = int(s1.nb) * 60 + (30 if m.brut == "half" else 15) * (1 if b[0] == "past" else -1), 3
    elif m.brut == {"de": "halb", "nl": "half"}.get(lang) and s and entier(s[0], 12, True) and s[0].source in ("l", "un"):
        t, k = int(s[0].nb) * 60 - 30, 2
    elif m.brut == {"de": "viertel", "nl": "kwart"}.get(lang) and b[0] in ("nach", "vor", "over", "voor") and entier(s1, 12, True):
        t, k = int(s1.nb) * 60 + (15 if b[0] in ("nach", "over") else -15), 3
    elif lang == "pl" and m.brut == "wpół" and b[0] == "do" and entier(s1, 12):
        t, k = int(s1.nb) * 60 - 30, 3
    if t is None:
        return None
    t = t if t >= 60 else t + 720
    k += i
    return fait_heure(t // 60, "%02d" % (t % 60)), k + (1 if k < len(ms) and ms[k].brut in H else 0)


def heures(ms, lang):
    out, i = [], 0
    while i < len(ms):
        x, i = heure_dite(ms, i, lang) or (ms[i], i + 1)
        out.append(x)
    return out


def fractions(ms, lang):
    """« trois quarts », « 29 pouces et demi », « two and a half million »."""
    out, i, n = [], 0, len(ms)
    D, E, M = DENOMINATEURS[lang], ET[lang], MESURES[lang]
    while i < n:
        m = ms[i]
        d = D.get(ms[i + 1].brut) if i + 1 < n and ms[i + 1].source != "c" else None
        if d and entier(m, 99, True) and 1 <= m.nb < d and not m.ordinal and (m.source != "un" or d < 5):
            f = m.nb / d
            p = out[-3:]
            et = bool(p) and (p[-1].brut in E or p[-1].brut in ENTIERS)
            if et:
                p.pop()
            mesure = p.pop() if len(p) > 1 and p[-1].brut in M else None
            if p and entier(p[-1], 999) and not p[-1].ordinal and (et or mesure):
                del out[len(out) - 1 - et - (mesure is not None):]
                out.append(fait_nombre(p[-1].nb + f, lang, "l"))
                if mesure:
                    out.append(mesure)
            else:
                out.append(fait_nombre(f, lang, "l", m.brut + ms[i + 1].brut))
            i += 2
            continue
        i += 1
        if m.nb is None or m.ordinal:
            out.append(m)
            continue
        mesure = 1 if i < n and ms[i].brut in M and m.source != "un" else 0
        k = i + mesure
        lon = next((len(x) for x in DEMI[lang] if tuple(y.brut for y in ms[k:k + len(x)]) == x), 0)
        demi = lon and m.nb.denominator == 1
        if demi:
            val = m.nb + Fraction(m.echelle if m.echelle >= MILLION else 1, 2)
            out.append(fait_nombre(val, lang, "l"))
            if mesure:
                out.append(ms[i])
            i = k + lon
        else:
            out.append(m)
        if i < n and not mesure and out[-1].nb.denominator != 1 and out[-1].source == "l":
            r = lit_nombre(lang, ms[i].brut)
            if r and r[0] in "mu" and not r[2]:
                out[-1] = fait_nombre(out[-1].nb * r[1], lang, "l")
                i += 1
    return out


def deplace(ms):
    """« $5 » vaut « 5 $ », « AD 1000 » vaut « 1000 AD »."""
    i = 0
    while i + 1 < len(ms):
        if (ms[i].source == "monnaie" or ms[i].cle == "§ad") and ms[i + 1].nb is not None and not (i and ms[i - 1].nb is not None):
            ms[i], ms[i + 1] = ms[i + 1], ms[i]
            i += 1
        i += 1
    return ms


def normalise(texte, lang):
    """Texte vers liste de Mot. Même transformation pour la référence et le modèle."""
    if not texte:
        return []
    return deplace(fractions(heures(assemble(decoupe(prepare(str(texte), lang), lang), lang), lang), lang))


# ---------------------------------------------------------------- étape 3 : alignement
def egaux(a, b):
    return a.cle == b.cle or a.brut == b.brut or a.cle in b.alias or b.cle in a.alias


def colles(ms):
    """Mots sans trait d'union, et pour chaque fin i les suites de 2 à 4 mots collés."""
    seuls = [m.brut.replace("-", "") for m in ms]
    cles = [m.cle if m.nb is not None else s for m, s in zip(ms, seuls)]
    r = [()]
    for i in range(1, len(ms) + 1):
        r.append([(k, {"".join(seuls[i - k:i]), "".join(cles[i - k:i])}) for k in (2, 3, 4)
                  if k <= i and not all(c.isdigit() for c in cles[i - k:i])])
    return seuls, r


def compte(ref, hyp):
    """Nombre minimal de remplacements, oublis et ajouts."""
    if not ref or not hyp:
        return len(ref) + len(hyp)
    sr, cr = colles(ref)
    sh, ch = colles(hyp)
    lignes = [list(range(len(hyp) + 1))]
    for i, a in enumerate(ref, 1):
        prec, cour = lignes[i - 1], [i]
        for j, b in enumerate(hyp, 1):
            d = min(prec[j - 1] + (sr[i - 1] != sh[j - 1] and not egaux(a, b)), prec[j] + 1, cour[j - 1] + 1)
            for k, s in ch[j]:
                if prec[j - k] < d and sr[i - 1] in s:
                    d = prec[j - k]
            for k, s in cr[i]:
                if lignes[i - k][j - 1] < d and sh[j - 1] in s:
                    d = lignes[i - k][j - 1]
            cour.append(d)
        lignes.append(cour)
    return lignes[-1][-1]


# ---------------------------------------------------------------- programme
def code_langue(code):
    c = str(code or "").replace("_", "-").lower().split("-")[0]
    return "pt-BR" if c == "pt" else c if c in LANGUES else None


def normalise_sur(texte, lang, rates):
    """Un texte imprévu ne doit pas arrêter le calcul : il est alors coupé aux espaces et signalé."""
    try:
        return normalise(texte, lang)
    except Exception as e:
        rates.append("%s : %r (%s)" % (lang, texte[:80], e))
        return [Mot(x) for x in re.findall(r"\w+", texte.lower())]


def traite(lot):
    lang, ref, hyps = lot
    rates = []
    r = normalise_sur(ref, lang, rates)
    return len(r), [compte(r, normalise_sur(h, lang, rates)) for h in hyps], rates


def lis(chemin):
    with open(chemin, encoding="utf-8") as f:
        for no, ligne in enumerate(f, 1):
            if ligne.strip():
                try:
                    yield json.loads(ligne)
                except ValueError as e:
                    sys.exit("%s, ligne %d : JSON illisible (%s)" % (chemin, no, e))


def main(args):
    if len(args) != 3:
        sys.exit(__doc__)
    refs = {}
    for d in lis(args[0]):
        lang = code_langue(d["langue"])
        if lang is None:
            sys.exit("Langue inconnue dans les références : %r" % d["langue"])
        refs[d["id"]] = (lang, d["reference"])
    sorties, inconnus, doubles, vus = [], 0, 0, set()
    for d in lis(args[1]):
        if d["id"] not in refs:
            inconnus += 1
            continue
        langue = d.get("langue") or refs[d["id"]][0]
        if (d["id"], langue, d["modele"]) in vus:
            doubles += 1
            continue
        vus.add((d["id"], langue, d["modele"]))
        sorties.append((d["id"], langue, d["modele"], str(d.get("texte") or "")))

    groupes = defaultdict(dict)
    for i, _, _, texte in sorties:
        groupes[refs[i]][texte] = None
    lots = [(l, r, list(h)) for (l, r), h in groupes.items()]
    taches = min(os.cpu_count() or 1, 8)
    if taches > 1 and len(sorties) > 2000:
        with multiprocessing.Pool(taches) as p:
            res = p.map(traite, lots, chunksize=16)
    else:
        res = [traite(x) for x in lots]
    comptes = {(l, r): (n, dict(zip(h, f))) for (l, r, h), (n, f, _) in zip(lots, res)}

    total, sons = {}, defaultdict(int)
    with open(args[2] + ".par_son.jsonl", "w", encoding="utf-8") as f:
        for i, langue, modele, texte in sorties:
            n, fautes = comptes[refs[i]]
            c = total.setdefault(langue, {}).setdefault(modele, {"fautes": 0, "mots": 0})
            c["fautes"] += fautes[texte]
            c["mots"] += n
            sons[(langue, modele)] += 1
            f.write(json.dumps({"id": i, "modele": modele, "fautes": fautes[texte], "mots": n}, ensure_ascii=False) + "\n")
    with open(args[2], "w", encoding="utf-8") as f:
        json.dump(total, f, ensure_ascii=False, indent=2)
        f.write("\n")

    for x in (x for _, _, rates in res for x in rates):
        print("Attention : texte non transformé, " + x, file=sys.stderr)
    if inconnus:
        print("Attention : %d lignes ignorées, id absent des références" % inconnus, file=sys.stderr)
    if doubles:
        print("Attention : %d lignes ignorées, même son et même modèle déjà lus" % doubles, file=sys.stderr)
    attendus = defaultdict(int)
    for l, _ in refs.values():
        attendus[l] += 1
    for (langue, modele), n in sorted(sons.items()):
        l = code_langue(langue)
        if l and n != attendus[l]:
            print("Attention : %s, %s : %d sons sur %d" % (langue, modele, n, attendus[l]), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1:])
