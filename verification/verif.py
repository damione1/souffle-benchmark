"""Recalcul indépendant, version 1. Écrit d'après PROTOCOLE.md, reference.md, RELECTURE.md et les fichiers de langue.
regles.py, calcul.py, secondaires.py et ECARTS.md n'ont pas été lus avant l'écriture de ce programme."""
import collections, csv, itertools, json, os, re, sys, unicodedata
import numpy as np

SB = os.environ["SOUFFLE_BENCHMARK"] + '/petit-jeu/'
QA = os.environ["SOUFFLE_QA_AUDIO"] + '/petit-jeu/'
BRUT = os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-25-cbeee7b6-etude2/phase-b/brut/'
ICI = os.path.dirname(os.path.abspath(__file__)) + '/'
LANGUES = ['fr', 'en', 'de', 'es', 'it', 'nl', 'pl', 'pt-BR', 'ru', 'uk']
TYPES = 'CLNPAV'
VOIX = ['F1', 'F2', 'H1', 'H2']
DEPART = {l: 'nano' for l in LANGUES} | {'ru': 'gigaam', 'uk': 'parakeet-ultra'}
T, U = 'whisper-turbo', 'parakeet-ultra'
N_TIRAGES, GRAINE = 10000, 20270115

def car(*codes): return ''.join(map(chr, codes))
APOS = "'" + car(0x2019, 0x2018, 0x2bc, 0x60, 0xb4, 0x2032, 0x2b9, 0x201b, 0xff07)
TIRETS = '-' + car(0x2212, 0x2013, 0x2010, 0x2011)
VIRG, MOINS = chr(0xe000), chr(0xe001)
SYMB = '%€$£₽₴°&/'

def normalise(t, langue):
    t = re.sub('[' + car(0xad, 0x200b, 0xfeff) + ']', '', unicodedata.normalize('NFC', t))
    t = re.sub('[' + car(0xa0, 0x202f, 0x2009, 0x2007) + ']', ' ', t).lower()
    if langue in ('ru', 'uk'):
        t = unicodedata.normalize('NFC', re.sub('[' + car(0x300, 0x301) + ']', '', unicodedata.normalize('NFD', t)))
    t = t.replace('ё', 'е').replace('ß', 'ss').replace('º', '°')
    if langue == 'it':
        t = re.sub(r"(?<!\w)e[" + APOS + r"](?=\s|$)", 'è', t)
    t = re.sub('[' + APOS + ']', ' ' if langue in ('fr', 'it') else '', t)
    t = t.replace('½', ' 1/2').replace('¼', ' 1/4').replace('¾', ' 3/4').replace(chr(0x2044), '/')
    t = re.sub(r'(?<=\d)\.(?=[ª°])', '', t)
    # milliers
    sep = ',' if langue == 'en' else '.'
    t = re.sub(r'(?<![\d.,])\d{1,3}(?:[' + sep + r' ]\d{3})+(?!\d)', lambda m: re.sub(r'\D', '', m.group()), t)
    # heures avec un point
    if langue in ('en', 'de', 'nl', 'pl'):
        t = re.sub(r'(?<![\d.,])(\d{1,2})\.(\d{2})(?![\d])', r'\1 \2', t)
    t = re.sub(r'(?<=\d)[.,](?=\d)', VIRG, t)
    # signe moins collé à un nombre, sauf entre deux nombres ou après une lettre
    t = re.sub(r'(?<![\w°%])[' + TIRETS + r'] ?(?=\d)', MOINS, t)
    out = []
    for c in t:
        if c in VIRG + MOINS or c.isalnum() or c == 'ª': out.append(c)
        elif c in SYMB: out.append(c if c == '/' else ' ' + c + ' ')
        else: out.append(' ')
    t = ''.join(out)
    t = re.sub(r'(?<!\d)/|/(?!\d)', ' ', t)
    t = re.sub(r'(?<=\d)(?=[^\W\d_])|(?<=[^\W\d_])(?=\d)', ' ', t)
    return [m.replace(VIRG, ',').replace(MOINS, '-') for m in t.split()]

def lire_phrases(langue):
    s = open(SB + langue + '.md', encoding='utf-8').read()
    bloc = re.search(r'```text\n(.*?)```', s, re.S).group(1)
    return dict(l.split(' ', 1) for l in bloc.strip().split('\n'))

def formes(brut):
    morceaux = re.split(r'(\{[^}]*\})', brut)
    choix = [m[1:-1].split('|') if m.startswith('{') else [m] for m in morceaux]
    return ''.join(c[0] for c in choix), [''.join(p) for p in itertools.product(*choix)]

def distance(a, b):
    p = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1):
            q.append(min(p[j] + 1, q[j - 1] + 1, p[j - 1] + (x != y)))
        p = q
    return p[-1]

def aligne(a, b):
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + (a[i-1] != b[j-1]))
    i, j, r = n, m, []
    while i or j:
        if i and j and D[i][j] == D[i-1][j-1] + (a[i-1] != b[j-1]):
            if a[i-1] != b[j-1]: r.append((a[i-1], b[j-1]))
            i, j = i - 1, j - 1
        elif i and D[i][j] == D[i-1][j] + 1: r.append((a[i-1], '')); i -= 1
        else: r.append(('', b[j-1])); j -= 1
    return r[::-1]

REF = {}
for l in LANGUES:
    for p, b in lire_phrases(l).items():
        lue, toutes = formes(b)
        uniques = {tuple(normalise(x, l)) for x in toutes}
        REF[l, p] = (lue, normalise(lue, l), sorted(map(list, uniques)), b)

def note(texte, l, p):
    lue, nl, var, _ = REF[l, p]
    h = normalise(texte or '', l)
    if not (texte or '').strip() or not h: return len(nl), len(nl), len(nl), nl, h
    d, v = min(((distance(v, h), v) for v in var), key=lambda x: x[0])
    return len(nl), d, distance(nl, h), v, h

def noter_fichier(nom):
    lignes = []
    for r in map(json.loads, open(BRUT + nom, encoding='utf-8')):
        base, _, variante = r['id'].partition('__')
        l, p, v = base.rsplit('_', 2)
        n, e, s, ref, h = note(r.get('texte'), l, p)
        lignes.append(dict(fichier=nom, langue=l, modele=r['modele'], id=r['id'], phrase=p, voix=v, variante=variante or r.get('langue_imposee') or '',
            mots=n, erreurs=e, strictes=s, vide=int(not (r.get('texte') or '').strip()), attendu=' '.join(ref), obtenu=' '.join(h), texte=r.get('texte')))
    return lignes

def tirages(ids, graine, n=N_TIRAGES):
    """Poids de chaque phrase dans chaque tirage, stratifié par type."""
    g = np.random.default_rng(graine)
    W = np.zeros((n, len(ids)), np.int64)
    types = np.array([i[0] for i in ids])
    for t in TYPES:
        k = np.flatnonzero(types == t)
        if len(k): W[:, k] = g.multinomial(len(k), np.full(len(k), 1 / len(k)), size=n)
    return W

def holm(ps):
    ordre = sorted(ps, key=ps.get); r, m = {}, 0
    for i, k in enumerate(ordre):
        m = max(m, min(1, ps[k] * (len(ps) - i))); r[k] = m
    return r

class Jeu:
    def __init__(s, lignes, langue, garde=lambda r: True, champ='erreurs', graine=GRAINE):
        R = [r for r in lignes if r['langue'] == langue and r['phrase'][0] != 'D' and garde(r)]
        s.modeles = sorted({r['modele'] for r in R}); s.ids = sorted({r['phrase'] for r in R})
        d = {(r['modele'], r['phrase']): r for r in R}
        assert len(d) == len(R) == len(s.modeles) * len(s.ids), (langue, len(R))
        s.mots = np.array([d[s.modeles[0], i]['mots'] for i in s.ids])
        s.err = {m: np.array([d[m, i][champ] for i in s.ids]) for m in s.modeles}
        s.W = tirages(s.ids, graine); s.den = s.W @ s.mots
        s.boot = {m: 100 * (s.W @ s.err[m]) / s.den for m in s.modeles}
    def taux(s, m): return 100 * s.err[m].sum() / s.mots.sum()
    def ecart(s, a, b):
        """a moins b, en points : positif = a pire."""
        d = s.boot[a] - s.boot[b]; o = s.taux(a) - s.taux(b)
        lo, hi = np.percentile(d, [2.5, 97.5])
        p = min(1, max(1e-4, 2 * min((d <= 0).mean(), (d >= 0).mean())))
        return dict(ecart=o, bas=lo, haut=hi, p=p, p_ni=float((d >= 2 - 1e-12).mean()))

def decision(lignes, l, champ='erreurs', garde=lambda r: True, graine=GRAINE, rivaux=None):
    d = DEPART[l]
    def nets(g):
        j = Jeu(lignes, l, lambda r: garde(r) and g(r), champ, graine)
        riv = [m for m in (rivaux or j.modeles) if m != d and m in j.modeles]
        E = {m: j.ecart(d, m) for m in riv}; h = holm({m: E[m]['p'] for m in riv})
        for m in riv: E[m]['p_holm'] = h[m]; E[m]['net'] = bool(E[m]['ecart'] >= 1 and h[m] < .05); E[m]['net_inverse'] = bool(E[m]['ecart'] <= -1 and h[m] < .05)
        return j, E
    j, E = nets(lambda r: True)
    sans = {v: nets(lambda r, v=v: r['voix'] != v)[1] for v in VOIX}
    for m in E:
        E[m]['sans_voix'] = {v: {k: sans[v][m][k] for k in ('ecart', 'bas', 'haut', 'p', 'p_holm', 'p_ni', 'net', 'net_inverse')} for v in VOIX}
        E[m]['net_robuste'] = E[m]['net'] and all(sans[v][m]['net'] for v in VOIX)
    refs = [m for m in (T, U) if m != d]
    egal = all(E[m]['haut'] < 2 for m in refs)
    egal_sans = {v: all(sans[v][m]['haut'] < 2 for m in refs) for v in VOIX}
    vides = {m: sum(r['vide'] for r in lignes if r['langue'] == l and r['modele'] == m and r['phrase'][0] != 'D') for m in j.modeles}
    gagnants = [m for m in E if E[m]['net_robuste'] and vides[m] <= .02 * len(j.ids)]
    if l == 'ru':
        g = [m for m in gagnants if m in (T, U)]
        if egal and not g: mot, choix = 'à égalité', d
        else:
            e = j.ecart(U, T); choix = T if e['ecart'] >= 1 and e['p'] < .05 else U; mot = 'remplacé'
    elif gagnants: mot, choix = 'écart net', min(gagnants, key=j.taux)
    elif egal: mot, choix = 'à égalité', d
    else: mot, choix = 'non prouvé', d
    return dict(depart=d, mot=mot, choix=choix, gagnants=gagnants, egal=egal, egal_sans_voix=egal_sans, vides=vides,
        taux={m: dict(erreurs=int(j.err[m].sum()), mots=int(j.mots.sum()), taux=j.taux(m), ic=list(np.percentile(j.boot[m], [2.5, 97.5]))) for m in j.modeles}, ecarts=E)

def hypotheses(D):
    h = {'H1': {}, 'H2': {}, 'H3': {}}
    for l, x in D.items():
        n = 'H1' if x['depart'] == 'nano' else 'H2' if l == 'ru' else 'H3'
        h[n][l] = max(x['ecarts'][m]['p_ni'] for m in (T, U) if m != x['depart'])
    return h

def main():
    sys.stdout.reconfigure(line_buffering=True)
    L = {f: noter_fichier(f) for f in sorted(os.listdir(BRUT))}
    P = L['propre.jsonl']
    plan = [json.loads(x) for x in open(QA + 'plan-propre.jsonl')]
    assert {r['id'] for r in P} == {x['id'] for x in plan}
    diff = [x['id'] for x in plan if x['texte'] != REF[x['langue'], x['phrase']][0]]
    print('textes du plan différents de la forme lue :', diff)
    with open(ICI + 'phrases-v1.tsv', 'w', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(P[0]), delimiter='\t'); w.writeheader()
        for x in L.values(): w.writerows(x)
    signales = set(json.load(open(QA + 'signales.json')))
    S = {}
    S['principale'] = {l: decision(P, l) for l in LANGUES}
    S['stricte'] = {l: decision(P, l, 'strictes') for l in LANGUES}
    S['sans_N'] = {l: decision(P, l, garde=lambda r: r['phrase'][0] != 'N') for l in LANGUES}
    S['sans_signales'] = {l: decision(P, l, garde=lambda r: r['id'] not in signales) for l in LANGUES}
    S['ru_holm_deux_rivaux'] = decision(P, 'ru', rivaux=[T, U])
    # H3 en russe : Ultra contre Turbo ; en ukrainien : même comparaison que la décision
    h = hypotheses(S['principale']); j = Jeu(P, 'ru'); e = j.ecart(U, T)
    h['H3']['ru'] = e['p_ni']; S['ru_ultra_contre_turbo'] = e
    S['ru_ultra_contre_turbo']['sans_voix'] = {v: Jeu(P, 'ru', lambda r, v=v: r['voix'] != v).ecart(U, T) for v in VOIX}
    S['hypotheses'] = {k: {'p': v, 'holm': holm(v), 'passe': {l: x < .025 for l, x in holm(v).items()}} for k, v in h.items()}
    # Mêmes règles sur d'autres graines : mesure du bruit de tirage
    bruit = collections.defaultdict(list)
    for g in range(1, 21):
        for l in LANGUES:
            x = Jeu(P, l, graine=g); d = DEPART[l]
            for m in x.modeles:
                if m != d:
                    y = x.ecart(d, m); bruit[l + ' ' + m].append([y['bas'], y['haut'], y['p'], y['p_ni']])
    S['bruit_de_tirage_20_graines'] = {k: dict(bas=[min(a[0] for a in v), max(a[0] for a in v)], haut=[min(a[1] for a in v), max(a[1] for a in v)],
        p=[min(a[2] for a in v), max(a[2] for a in v)], p_ni=[min(a[3] for a in v), max(a[3] for a in v)]) for k, v in bruit.items()}
    # Descriptions : sommes par type, variantes, langue imposée, textes longs
    s = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for nom, x in L.items():
        for r in x:
            for t in (r['phrase'][0], 'tout sauf D' if r['phrase'][0] != 'D' else None):
                if t:
                    c = s[' | '.join([nom.replace('.jsonl', ''), r['langue'], r['modele'], r['variante'], t])]
                    for i, v in enumerate([r['erreurs'], r['strictes'], r['mots'], r['vide'], 1]): c[i] += v
    S['sommes_erreurs_strictes_mots_vides_sons'] = s
    json.dump(S, open(ICI + 'sorties-v1.json', 'w'), ensure_ascii=False, indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    for l, x in S['principale'].items():
        print(l, x['mot'], x['choix'], x['egal_sans_voix'], {m: (t['erreurs'], t['mots'], round(t['taux'], 2)) for m, t in x['taux'].items()})
        for m, e in x['ecarts'].items(): print('   ', m, *(f"{k}={e[k]:.4g}" for k in ('ecart', 'bas', 'haut', 'p', 'p_holm', 'p_ni')), e['net'], e['net_robuste'])
    print(json.dumps(S['hypotheses'], ensure_ascii=False, default=str))
    for k in ('stricte', 'sans_N', 'sans_signales'): print(k, {l: (x['mot'], x['choix']) for l, x in S[k].items()})

if __name__ == '__main__': main()
