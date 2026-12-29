
import csv,json,re,unicodedata,sys,collections
B=sys.argv[1];A=B+'/fleurs/archives/'
D={'fr':'fr_fr','en':'en_us'}
APO="['"+chr(0x2019)+chr(0x2018)+"]"
def tok(t,l):
  t=unicodedata.normalize('NFKC',t).lower();t=re.sub(APO,' ' if l=='fr' else '',t);return re.findall('[^\\W_]+',t)
def al(a,b):
  n,m=len(a),len(b);G=[[0]*(m+1) for _ in range(n+1)]
  for i in range(n+1):G[i][0]=i
  for j in range(m+1):G[0][j]=j
  for i in range(1,n+1):
    for j in range(1,m+1):G[i][j]=min(G[i-1][j]+1,G[i][j-1]+1,G[i-1][j-1]+(a[i-1]!=b[j-1]))
  i,j=n,m;ops=[]
  while i or j:
    if i and j and G[i][j]==G[i-1][j-1]+(a[i-1]!=b[j-1]):
      ops.append('=' if a[i-1]==b[j-1] else 'S');i-=1;j-=1
    elif i and G[i][j]==G[i-1][j]+1:ops.append('D');i-=1
    else:ops.append('I');j-=1
  return ops[::-1]
def run(o):
  k=0
  for x in o:
    if x!='D':break
    k+=1
  return k
T=collections.defaultdict(dict)
for x in map(json.loads,open(B+'/brut/principal.jsonl')):
  if x['langue'] in D:T[x['langue'],x['modele']][x['id']]=x['texte'] or ''
for l in D:
  R={l+'_'+x[1][:-4]:x[2] for x in csv.reader(open(A+D[l]+'/test.tsv'),delimiter=chr(9),quoting=csv.QUOTE_NONE)}
  for (ll,m),h in T.items():
    if ll!=l:continue
    c=collections.Counter();N=0;per=[];fin=deb=big=0
    for i,t in h.items():
      a=tok(R[i],l);o=al(a,tok(t,l));c.update(o);N+=len(a);per.append(sum(x!='=' for x in o))
      k=run(o[::-1]);fin+=k;big+=k>=3;deb+=run(o)
    per.sort(reverse=True);q=max(1,len(per)//20)
    p=lambda v:round(100*v/N,2)
    print(l,m,'total',p(sum(per)),'S',p(c['S']),'D',p(c['D']),'I',p(c['I']),'| D fin',p(fin),'D debut',p(deb),'| coupes>=3',big,'/',len(h),'| 5% pires',round(100*sum(per[:q])/sum(per)),'% | parfaits',round(100*sum(x==0 for x in per)/len(per)),'%')
