
"""Simulation de la règle hors russe, d'après la seule description de la revue. Ce qu'elle ne dit pas est essayé en plusieurs variantes, déclarées avant le lancement."""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,'.')
import verif as v, numpy as np, collections
ids=sorted(p for (l,p) in v.REF if l=='fr' and p[0]!='D'); m=np.array([len(v.REF['fr',p][1]) for p in ids]); voix={r['phrase']:r['voix'] for r in v.noter_fichier('propre.jsonl') if r['langue']=='fr'}
vx=np.array([voix[p] for p in ids]); N,TIR=200,1000
W=v.tirages(ids,1,TIR); WS={k:v.tirages([p for p,z in zip(ids,vx) if z!=k],1,TIR) for k in v.VOIX}
def fautes(g,taux,groupe):
    # groupe = 0 : fautes indépendantes ; sinon taux propre à chaque phrase, loi gamma de forme 'groupe' (petit = très groupé)
    lam=m*taux/100
    if groupe: lam=lam*g.gamma(groupe,1/groupe,len(m))
    return np.minimum(g.poisson(lam),m)
def ec(a,b,W,mm):
    d=a-b; t=100*(W@d)/(W@mm); return 100*d.sum()/mm.sum(),*np.quantile(t,[.025,.975]),min(1,max(1/TIR,2*min((t<=0).mean(),(t>=0).mean())))
def jeu(g,td,tr,nr,groupe):
    D=fautes(g,td,groupe); R=[fautes(g,tr,groupe) for _ in range(nr)]
    E=[ec(r,D,W,m) for r in R]; h=v.holm({i:e[3] for i,e in enumerate(E)})
    for i,e in enumerate(E):
        if e[0]<=-1 and h[i]<.05 and all((lambda z:z[0]<=-1 and z[2]<0)(ec(R[i][vx!=k],D[vx!=k],WS[k],m[vx!=k])) for k in v.VOIX): return 'remplacé'
    return 'à égalité' if all(-e[1]<2 for e in E[:2]) else 'non prouvé'
print('départ/rivaux | rivaux | groupement | égalité, non prouvé, remplacé (%)')
for td,tr in ((1.3,1.3),(1.6,1.15),(2.6,1.3),(3.3,1.3)):
    for nr in (2,5):
        for groupe in (0,1,.3,.1):
            g=np.random.default_rng(20261226); c=collections.Counter(jeu(g,td,tr,nr,groupe) for _ in range(N))
            print(td,tr,'|',nr,'|',groupe or 'aucun','|',*(round(100*c[k]/N) for k in ('à égalité','non prouvé','remplacé')),flush=True)
# groupement réel des fautes françaises, pour situer les variantes
R=[r for r in v.noter_fichier('propre.jsonl') if r['langue']=='fr' and r['phrase'][0]!='D']
for M in sorted({r['modele'] for r in R}):
    e=np.array([r['erreurs'] for r in R if r['modele']==M]); print('réel fr',M,'fautes',e.sum(),'phrases fausses',(e>0).sum())
for groupe in (0,1,.3,.1):
    g=np.random.default_rng(3); z=[fautes(g,1.3,groupe) for _ in range(300)]; print('simulé 1,3 %, groupement',groupe or 'aucun','fautes par phrase fausse %.2f'%(sum(x.sum() for x in z)/sum((x>0).sum() for x in z)))
