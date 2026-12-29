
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

import difflib
H=collections.defaultdict(dict)
for x in map(json.loads,open(B+'/brut/principal.jsonl')):
  if x['langue']=='fr':H[x['id']][x['modele']]=x['texte'] or ''
M=['nano','parakeet-ultra','whisper-turbo','parakeet-v3-nouveau']
C={m:collections.Counter() for m in M};com=0;tot=0;ech=[];P=collections.defaultdict(list)
for i,h in H.items():
  r=basic(NOR[i]);errs={}
  for m in M:
    o=basic(h[m]);s=set()
    for op,a,b,c,d in difflib.SequenceMatcher(None,r,o,autojunk=False).get_opcodes():
      if op!='equal':C[m][(' '.join(r[a:b]),' '.join(o[c:d]))]+=1;s.add((a,b,' '.join(o[c:d])))
    errs[m]=s;
    if m=='nano':P[PH[i]].append((lev(r,o),len(r),i))
  tot+=len(errs['nano']);z=errs['nano']&errs['parakeet-ultra']&errs['whisper-turbo'];com+=len(z)
  if len(z)>=2:ech.append((len(z),i))
print('fautes de nano',tot,'identiques chez les 3 modeles',com)
for m in M:print(m,C[m].most_common(28))
ech.sort(reverse=True)
for n,i in ech[:14]:print(n,i,PH[i],'\nREF',NOR[i],'\nNANO',H[i]['nano'],'\nTURBO',H[i]['whisper-turbo'])
pp=sorted(P.items(),key=lambda x:-sum(e for e,_,_ in x[1]))
E=sum(e for v in P.values() for e,_,_ in v)
print('phrases',len(P),'part des 20 pires phrases',round(100*sum(sum(e for e,_,_ in v) for _,v in pp[:20])/E),'%')
