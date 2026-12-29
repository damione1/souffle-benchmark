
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
EN=set('the and of to in is was that for with are by from this were which they have has it be on as at'.split())
FR=set('le la les de des du et en est un une que qui dans pour sur par au aux ce il elle sont ont avec pas'.split())
def wer(h,R,f):
  e=n=0;per={}
  for i,t in h.items():
    a=f(R[i]);x=lev(a,f(t));e+=x;n+=len(a);per[i]=(x,len(a))
  return round(100*e/n,2),per
for fic in ('principal','niveau-brut'):
  T=collections.defaultdict(dict)
  for x in map(json.loads,open(B+'/brut/'+fic+'.jsonl')):
    if x['langue']=='fr':T[x['modele']][x['id']]=x['texte'] or ''
  print('==',fic)
  for m,h in T.items():
    a,per=wer(h,RAW,basic);b,_=wer(h,NOR,basic);c,_=wer(h,RAW,lambda t:basic(t,True));d,_=wer(h,RAW,colle)
    bad=[i for i,t in h.items() if (lambda w:sum(x in EN for x in w)>sum(x in FR for x in w))(basic(t)) and len(basic(t))>3]
    e=sum(per[i][0] for i in bad);N=sum(v[1] for v in per.values())
    ok={i:t for i,t in h.items() if i not in set(bad)}
    chi={i:t for i,t in h.items() if not re.search('[0-9]',RAW[i])}
    vus=set();prem={}
    for i in sorted(h):
      if PH[i] not in vus:vus.add(PH[i]);prem[i]=h[i]
    print(m,'courante',a,'| ref normalisee',b,'| sans accents',c,'| ponct collee',d,'| textes en anglais',len(bad),'cout',round(100*e/N,2),'| sans eux',wer(ok,RAW,basic)[0],'| phrases sans chiffres',wer(chi,RAW,basic)[0],'| 1 son par phrase',len(prem),wer(prem,RAW,basic)[0])
