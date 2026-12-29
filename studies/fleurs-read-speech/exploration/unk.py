
import os, sys,re;sys.path.insert(0,os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/scripts')
import fleurs as F, regles3 as r, calcul3 as k
R=k.lire_brut(os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/brut/principal.jsonl')
for l in ('ru','uk'):
  for m in ('parakeet-ultra','parakeet-v3-nouveau'):
    e=g=n=0
    for s in F.lignes(l):
      a=r.mots(s['brut'],l);t=R[s['id'],m];n+=len(a);e+=r.aligner(a,r.mots(t,l),l)[0];g+=r.aligner(a,r.mots(re.sub('<unk>',' ',t),l),l)[0]
    print(l,m,'%.2f -> %.2f'%(100*e/n,100*g/n))
