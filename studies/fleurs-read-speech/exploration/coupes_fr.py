
import csv,json,re,unicodedata,sys,collections
B=sys.argv[1];A=B+'/fleurs/archives/fr_fr/test.tsv'
rows=list(csv.reader(open(A),delimiter=chr(9),quoting=csv.QUOTE_NONE))
RAW={'fr_'+x[1][:-4]:x[2] for x in rows};NOR={'fr_'+x[1][:-4]:x[3] for x in rows};PH={'fr_'+x[1][:-4]:x[0] for x in rows}
def basic(t,dia=False):
  t=t.lower();t=re.sub('[<\\[][^>\\]]*[>\\]]','',t);t=re.sub('\\(([^)]+?)\\)','',t)
  t=unicodedata.normalize('NFKD' if dia else 'NFKC',t)
  if dia:t=''.join(c for c in t if unicodedata.category(c)!='Mn').replace(chr(0x153),'oe')
  return ''.join(' ' if unicodedata.category(c)[0] in 'MSP' else c for c in t).split()
def colle(t):
  t=unicodedata.normalize('NFKC',t.lower());return ''.join('' if unicodedata.category(c)[0] in 'MSP' else c for c in t).split()
def lev(a,b):
  p=list(range(len(b)+1))
  for i,x in enumerate(a,1):
    q=[i]
    for j,y in enumerate(b,1):q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
    p=q
  return p[-1]

H=collections.defaultdict(dict);AU={}
for x in map(json.loads,open(B+'/brut/principal.jsonl')):
  if x['langue']=='fr':H[x['modele']][x['id']]=x['texte'] or '';AU[x['id']]=x['audio_s']
def fins(t):return len(re.findall('[.!?]+(?=[ ]|$)',t.strip()))
def coupes(i,t):
  # points au milieu d'une phrase, absents de la reference
  return max(0,fins(t)-max(1,fins(RAW[i])))
nb={i:coupes(i,H['nano'][i]) for i in H['nano']}
print('sons selon coupes en trop dans Nano',sorted(collections.Counter(min(4,v) for v in nb.values()).items()))
for m,h in H.items():
  r=[]
  for lo,hi in ((0,0),(1,1),(2,99)):
    e=n=0
    for i,t in h.items():
      if lo<=nb[i]<=hi:
        a=basic(NOR[i]);e+=lev(a,basic(t));n+=len(a)
    r.append((round(100*e/n,2),n))
  print(m,'0 coupe',r[0],'1',r[1],'2+',r[2])
# meme phrase, sons differents : compare lecture coupee et non coupee
G=collections.defaultdict(list)
for i in nb:G[PH[i]].append(i)
for m,h in H.items():
  s=0;k=0;mieux=pire=0
  for p,v in G.items():
    a=[i for i in v if nb[i]==0];b=[i for i in v if nb[i]>0]
    if a and b:
      w=lambda L:sum(lev(basic(NOR[i]),basic(h[i]))/len(basic(NOR[i])) for i in L)/len(L)
      d=w(b)-w(a);s+=d;k+=1;mieux+=d<0;pire+=d>0
  print(m,'meme phrase: coupee moins non coupee',round(100*s/k,2),'points sur',k,'phrases, pire',pire,'mieux',mieux)
