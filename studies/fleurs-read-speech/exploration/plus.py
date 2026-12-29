
import os, sys,json;sys.path.insert(0,os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/scripts')
import numpy as np, fleurs as F, regles3 as r, calcul3 as k, preparer_sons as s
z=json.load(open(os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/resultats.json'))['langues']
print('AVANTAGE du modele conseille : ecart 1 ou plus, Holm<.05, sans nombres, genre')
for l,x in z.items():
  c=x['lecture']['modele_conseille']
  for m,e in x['lecture']['rivaux_moins_conseille'].items():
    P=x['toutes_les_paires_secondaire'];ke=m+' moins '+c;sg=1
    if ke not in P: ke=c+' moins '+m;sg=-1
    q=P[ke]['sans nombres'];b,h=sorted((sg*q['bas'],sg*q['haut']));G=x['par_genre']
    gen=all(v[m]['taux']>v[c]['taux'] for v in G.values()) if len(G)==2 and min(v[c]['sons'] for v in G.values())>=100 else None
    ok=e['ecart']>=1 and e['p_corrigee']<.05 and sg*q['ecart']>=1 and b>0 and gen is not False
    st=P[ke]['stricte'];d=P[ke]['sans références douteuses']
    print(l,m,'%.2f'%e['ecart'],'p %.4f'%e['p_corrigee'],'sans nb %.2f [%.2f;%.2f]'%(sg*q['ecart'],b,h),'genre',gen,'NET' if ok else '-', 'strict %.2f [%.2f;%.2f]'%(sg*st['ecart'],*sorted((sg*st['bas'],sg*st['haut']))))
R=k.lire_brut(os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/brut/principal.jsonl')
print('SILENCE FINAL et mots ajoutes par Whisper Turbo')
for l in F.LANGUES:
  Q=[]
  for x in F.lignes(l):
    y=s.lire(F.chemin_son(l,x['fichier']));f=np.sqrt((y[:len(y)//320*320].reshape(-1,320)**2).mean(1));i=np.flatnonzero(f>.06*f.max())
    t=r.mots(R[x['id'],'whisper-turbo'],l);_,o=r.aligner(r.mots(x['brut'],l),t,l);Q.append(((len(f)-1-i[-1])*.02,k.mots_en_trop_a_la_fin(o)>0))
  a=np.array(Q,float);c=[]
  for u,v in ((0,.5),(.5,1),(1,1.5),(1.5,2),(2,99)):
    g=(a[:,0]>=u)&(a[:,0]<v);c.append('%s-%s s: %d/%d'%(u,v,a[g,1].sum(),g.sum()))
  print(l,'silence median %.2f'%np.median(a[:,0]),' | '.join(c))
