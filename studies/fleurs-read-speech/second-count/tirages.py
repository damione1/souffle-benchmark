
import os, json,random,sys
from collections import defaultdict
d=os.environ["SECOND_COUNT"]
start={'ru':'gigaam','uk':'parakeet-ultra'}
R=json.load(open(os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/resultats.json'))['langues']
ph={};lg={}
for l in open(d+'/entree/references.jsonl'):
    x=json.loads(l);ph[x['id']]=x['phrase'];lg[x['id']]=x['langue']
def load(p,only=None):
    e=defaultdict(lambda:defaultdict(lambda:[0,0]))
    for l in open(p):
        x=json.loads(l);L=lg[x['id']]
        a=e[(L,x['modele'])][ph[x['id']]];a[0]+=x['fautes'];a[1]+=x['mots']
    return e
def run(e,langs,tag):
    out=[]
    for L in langs:
        s=start.get(L,'nano');ps=sorted(e[(L,s)]);n=len(ps);rng=random.Random(4242)
        ms=[m for (a,m) in e if a==L and m!=s]
        W=[e[(L,s)][p][1] for p in ps]
        D={m:[e[(L,m)][p][0]-e[(L,s)][p][0] for p in ps] for m in ms}
        B={m:[] for m in ms}
        for _ in range(4000):
            ix=rng.choices(range(n),k=n);w=sum(W[i] for i in ix)
            for m in ms:
                q=D[m];B[m].append(100*sum(q[i] for i in ix)/w)
        for m in ms:
            b=sorted(B[m]);g=100*sum(D[m])/sum(W);lo,hi=b[100],b[3899]
            o=R[L]['lecture']['rivaux_moins_conseille'][m]
            out.append(dict(tag=tag,L=L,m=m,g=g,lo=lo,hi=hi,og=o['ecart'],olo=o['bas'],ohi=o['haut']))
    return out
langs=['en','fr','de','es','it','pt-BR','nl','pl','uk','ru']
r=run(load(d+'/sortie/resultat.json.par_son.jsonl'),langs,'brut')+run(load(d+'/russe/resultat.json.par_son.jsonl'),['ru'],'ru-e')
json.dump(r,open(d+'/tirages.json','w'))
