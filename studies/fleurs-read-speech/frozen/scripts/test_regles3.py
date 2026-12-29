"""Exemples inventés pour les règles de l'étude 3. python3 -I -B test_regles3.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import regles3 as r

CAS = [  # langue, référence, entendu, fautes attendues (règle principale)
    ("fr", "Le train part à 7 h 30.", "Le train part à sept heures trente", 0), ("fr", "Le train part à 7 h 30.", "Le train part à 7h30.", 0), ("fr", "Entre 22 h 00 et 23 h 00", "entre 22h et 23h", 0),
    ("fr", "Il a 97 ans.", "Il a quatre-vingt-dix-sept ans", 0), ("fr", "Il a 71 ans.", "il a soixante et onze ans", 0), ("fr", "En 1984, il pleut", "En mille neuf cent quatre-vingt-quatre il pleut", 0),
    ("fr", "Elle a 25 chats", "Elle a 26 chats", 1), ("fr", "le XIXe siècle", "le dix-neuvième siècle", 0), ("fr", "le 11e jour", "le onzième jour", 0), ("fr", "un groupe", "une groupe", 1), ("fr", "Formule 1", "formule un", 0),
    ("fr", "à 80 km (50 miles)", "à quatre-vingts kilomètres, cinquante miles", 0), ("fr", "70km/h", "soixante-dix kilomètres heure", 0), ("fr", "20 % de", "vingt pour cent de", 0), ("fr", "330 000 lits", "trois cent trente mille lits", 0),
    ("fr", "un week-end", "un weekend", 0), ("fr", "entre 150 et 200 lots", "entre cent cinquante et deux cents lots", 0), ("fr", "2,4 GHz", "deux virgule quatre gigahertz", 0), ("fr", "M. Blanc", "Monsieur Blanc", 0), ("fr", "", "rien", 1), ("fr", "Trois mots ici", "", 3),
    ("fr", "de 25 à 30 ans", "de vingt-cinq à trente ans", 0), ("en", "In 1990 it rained", "in nineteen ninety it rained", 0), ("en", "In 2017 it rained", "in twenty seventeen it rained", 0), ("en", "In 2017 it rained", "in two thousand and seventeen it rained", 0), ("en", "between 150 and 200 cups", "between one hundred and fifty and two hundred cups", 0),
    ("en", "between 100 and 200 cups", "between one hundred and two hundred cups", 0), ("en", "one-hundred percent", "100%", 0), ("en", "the 12th day", "the twelfth day", 0), ("en", "at 11:35 pm.", "at eleven thirty-five p.m.", 0),
    ("en", "$5 and $100 bills", "five dollar and one hundred dollar bills", 0), ("en", "800,000 trees", "eight hundred thousand trees", 0), ("en", "29¾ inches", "29.75 inches", 0), ("en", "29¾ inches", "twenty-nine and three quarters inches", 0),
    ("en", "80 km (50 mi)", "eighty kilometers fifty miles", 0), ("en", "about 400 A.D. and", "about 400 AD and", 0), ("en", "the third man", "the 3rd man", 0), ("en", "3:2", "three to two", 0), ("en", "I am here", "I'm here", 2),
    ("de", "um 22:00 Uhr", "um zweiundzwanzig Uhr", 0), ("de", "im Jahr 1963", "im Jahr neunzehnhundertdreiundsechzig", 0), ("de", "330.000 Leute", "dreihundertdreißigtausend Leute", 0), ("de", "das 11. Jahrhundert", "das elfte Jahrhundert", 0),
    ("de", "400 n. Chr.", "vierhundert nach Christus", 0), ("de", "eine Frau", "ein Frau", 1), ("de", "Zagros-Gebirge", "Zagrosgebirge", 0), ("de", "am 15. August", "am fünfzehnten August", 0), ("de", "2,4 GHz", "zwei Komma vier Gigahertz", 0), ("de", "6:6", "6 zu 6", 0),
    ("es", "de 330 000 personas", "de trescientas treinta mil personas", 0), ("es", "siglo XX", "siglo veinte", 0), ("es", "el año 1966", "el año mil novecientos sesenta y seis", 0), ("es", "100 d. C.", "cien después de Cristo", 0), ("es", "20 por ciento", "20%", 0),
    ("it", "nel 1963", "nel millenovecentosessantatré", 0), ("it", "800.000 soldati", "ottocentomila soldati", 0), ("it", "il XII secolo", "il dodicesimo secolo", 0), ("it", "28 anni", "ventotto anni", 0), ("it", "di 6,5", "di sei virgola cinque", 0), ("it", "un uomo e una donna", "un uomo e una donna", 0),
    ("nl", "in 2017", "in tweeduizend zeventien", 0), ("nl", "25 jaar", "vijfentwintig jaar", 0), ("nl", "22 jaar", "tweeëntwintig jaar", 0), ("nl", "de 12e eeuw", "de twaalfde eeuw", 0), ("nl", "in 1963", "in negentienhonderddrieënzestig", 0), ("nl", "20% van", "twintig procent van", 0), ("nl", "om 12.00 uur", "om twaalf uur", 0),
    ("pl", "w 1967 roku", "w tysiąc dziewięćset sześćdziesiątym siódmym roku", 0), ("pl", "40 tysięcy", "czterdzieści tysięcy", 0), ("pl", "40 tysięcy", "40 000", 0), ("pl", "XIX wieku", "dziewiętnastego wieku", 0), ("pl", "np. owady", "na przykład owady", 0), ("pl", "15 sierpnia", "piętnastego sierpnia", 0), ("pl", "20% wód", "dwadzieścia procent wód", 0),
    ("pt-BR", "800 mil pessoas", "800.000 pessoas", 0), ("pt-BR", "em 1976", "em mil novecentos e setenta e seis", 0), ("pt-BR", "século XX", "século vinte", 0), ("pt-BR", "às 12h", "às doze horas", 0), ("pt-BR", "em 11º lugar", "em 11 lugar", 0), ("pt-BR", "150 a 200 cópias", "cento e cinquenta a duzentas cópias", 0),
    ("ru", "в 1940 году", "в тысяча девятьсот сороковом году", 0), ("ru", "XII век", "двенадцатый век", 0), ("ru", "30% города", "тридцать процентов города", 0), ("ru", "40 000 жителей", "сорок тысяч жителей", 0), ("ru", "6,5 балла", "шесть целых пять десятых балла", 0), ("ru", "от 20-ти до 30-ти лет", "от двадцати до тридцати лет", 0), ("ru", "15 августа", "пятнадцатого августа", 0),
    ("uk", "у 1940 році", "у тисяча девятсот сороковому році", 0), ("uk", "20-ти років", "двадцяти років", 0), ("uk", "50 кілометрів", "п'ятдесят кілометрів", 0), ("uk", "о 12 годині", "о дванадцятій годині", 0), ("uk", "330 000 людей", "триста тридцять тисяч людей", 0), ("uk", "15 серпня", "п’ятнадцятого серпня", 0),
    ("en", "to morrow", "tomorrow", 0), ("en", "the ferry to Nantucket", "the ferryton Antucket", 3), ("nl", "Sanne Verhoeven komt", "Sannever Hoeven komt", 2), ("nl", "doordeweeks", "door de weeks", 0),
    ("fr", "deux kilos et demi", "2,5 kg", 0), ("fr", "le code est quatre, sept, un, neuf", "le code est 4719", 0), ("fr", "le code est 4719", "le code est 4718", 1), ("fr", "250 millilitres et 500 grammes", "250 ml et 500 g", 0), ("de", "zweieinhalb Kilo", "2,5 kg", 0),
    ("nl", "tweeënhalve kilo", "2,5 kilo", 0), ("it", "due chili e mezzo", "2,5 kg", 0), ("pl", "125 złotych", "125 zł", 0), ("pt-BR", "cento e vinte e cinco reais", "R$ 125,00", 0), ("ru", "500 граммов муки", "500 г муки", 0), ("ru", "в 1940 г. было", "в 1940 году было", 0), ("uk", "125 гривень", "125 грн", 0),
]

if __name__ == "__main__":
    mal = 0
    for l, a, b, n in CAS:
        z = r.noter(a, l, b)
        if z[0] != n:
            mal += 1; print("RATÉ", l, repr(a), repr(b), "attendu", n, "obtenu", z[0], r.mots(a, l), r.mots(b, l))
    assert r.a_nombre("le XIXe siècle", "fr") and r.a_nombre("deux chats", "fr") and not r.a_nombre("un chat", "fr") and not r.a_nombre("Il a dit CD et DVD", "fr")
    print(len(CAS) - mal, "justes sur", len(CAS))
    raise SystemExit(bool(mal))
