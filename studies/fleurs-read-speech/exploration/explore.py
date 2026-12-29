
import os, sys,json,collections;sys.path.insert(0,os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/scripts')
import fleurs as F, regles3 as r, calcul3 as k
R=k.lire_brut(os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/brut/principal.jsonl');out={}
for l in F.LANGUES:
  Sx=list(F.lignes(l));print('\n##',l);ed={}
  for m in k.modeles(l):
    e=n=fin=0;bout=collections.Counter();c=collections.Counter();gros=[];ns=nf=0
    for s in Sx:
      a=r.mots(s['brut'],l);t=r.mots(R[s['id'],m],l);x,ops=r.aligner(a,t,l);e+=x;n+=len(a)
      q=k.mots_en_trop_a_la_fin(ops);fin+=q
      if q: bout[' '.join(t[-q:])]+=1
      for o,i,j,u,v in ops:
        if o!='=': c[' '.join(a[i:j])+'>'+' '.join(t[u:v])]+=1
      if x>=.7*len(a): gros.append((s['id'],x,len(a),R[s['id'],m][:90]))
    ed[m]=c;out[l+' '+m]=[e,n,fin]
    print(m,'taux %.2f sans la fin %.2f'%(100*e/n,100*(e-fin)/n),'mots finaux',fin,bout.most_common(5),'| sons faux a 70%%: %d'%len(gros),gros[:2])
  tot=collections.Counter()
  for c in ed.values(): tot.update(c)
  print('  fautes frequentes:',' ; '.join(w+' '+'/'.join(str(ed[m][w]) for m in ed) for w,_ in tot.most_common(28)))
json.dump(out,open('fin.json','w'))
