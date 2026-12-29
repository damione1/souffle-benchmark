
# Recalcul écrit à part : lit les tsv et les bruts directement, n'importe ni regles3, ni nombres, ni calcul3.
import os, csv,json,re,unicodedata,math,collections
A=os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/fleurs/archives/'
res=json.load(open(os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/resultats.json'))['langues']
def ref(l):
  return {l+'_'+x[1][:-4]:(x[0],x[2]) for x in csv.reader(open(A+{'de':'de_de','ru':'ru_ru','uk':'uk_ua','nl':'nl_nl'}[l]+'/test.tsv',encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE)}
APO="['"+''.join(map(chr,(0x2019,0x2018,0x2bc,0xb4,0x60,0x2032)))+"]"
SYM=chr(0x25)+chr(0xb0)+'$'+''.join(map(chr,(0x20ac,0xa3,0x20bd,0x20b4)))
MOT='(?:[^\\W_]|'+chr(0xa7)+'|['+chr(0x300)+'-'+chr(0x36f)+'])+|['+SYM+']'
def strict(t,l):
  t=unicodedata.normalize('NFKC',t).lower()
  for a,b in (('ё','е'),('ß','ss')): t=t.replace(a,b)
  if l in('ru','uk'): t=t.replace(chr(0x301),'')
  t=re.sub(APO,' ' if l in('fr','it') else '',t)
  t=re.sub(r'(\d)[ .,](?=\d{3}(?!\d))',r'\1',t)
  t=re.sub(r'(\d)[.,:](?=\d)','\\1'+chr(0xa7),t)
  t=re.sub(r'(\d)([^\W\d_])',r'\1 \2',t);t=re.sub(r'([^\W\d_])(\d)',r'\1 \2',t)
  return re.findall(MOT,t)
def lev(a,b,colle=False):
  G={(0,0):0}
  for i in range(len(a)+1):
    for j in range(len(b)+1):
      if i==j==0: continue
      c=[]
      if i: c.append(G[i-1,j]+1)
      if j: c.append(G[i,j-1]+1)
      if i and j: c.append(G[i-1,j-1]+(a[i-1]!=b[j-1]))
      if colle:
        for k in (2,3,4):
          if i>=k and j and ''.join(a[i-k:i])==b[j-1]: c.append(G[i-k,j-1])
          if j>=k and i and ''.join(b[j-k:j])==a[i-1]: c.append(G[i-1,j-k])
      G[i,j]=min(c)
  return G[len(a),len(b)]
T={}
for l in open(os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-27-fleurs-etude3/brut/principal.jsonl',encoding='utf-8'):
  x=json.loads(l);T[x['id'],x['modele']]=x.get('texte') or ''
for l,m,n in (('de','whisper-turbo','nano'),('ru','gigaam','parakeet-ultra'),('uk','parakeet-ultra','whisper-turbo'),('nl','nano','parakeet-ultra')):
  E=collections.defaultdict(lambda:[0,0]);S={m:[0,0],n:[0,0]};P={m:[0,0],n:[0,0]}
  for i,(p,t) in ref(l).items():
    a=strict(t,l);chiffre=re.search(r'\d|\b[IVX]{2,}\b',t);d={}
    for q in (m,n):
      h=strict(T[i,q],l);S[q][0]+=lev(a,h);S[q][1]+=len(a)
      if not chiffre: d[q]=lev(a,h,True);P[q][0]+=d[q];P[q][1]+=len(a)
    if not chiffre: z=E[p];z[0]+=d[m]-d[n];z[1]+=len(a)
  X=res[l]['taux']
  for q in (m,n): print(l,q,'STRICTE a part %d/%d = %.3f'%(*S[q],100*S[q][0]/S[q][1]),'gele %d/%d = %.3f'%(X['stricte'][q]['erreurs'],X['stricte'][q]['mots'],X['stricte'][q]['taux']),'|| SANS CHIFFRE a part %.2f gele sans nombres %.2f'%(100*P[q][0]/P[q][1],X['sans nombres'][q]['taux']))
  W=sum(z[1] for z in E.values());g=sum(z[0] for z in E.values())/W;k=len(E);se=math.sqrt(k/(k-1)*sum((z[0]-g*z[1])**2 for z in E.values()))/W
  pr=res[l]['toutes_les_paires_secondaire'];ke=m+' moins '+n;sg=1
  if ke not in pr: ke=n+' moins '+m;sg=-1
  v=pr[ke]['sans nombres'];print('   ecart',m,'-',n,'formule directe: %.2f [%.2f ; %.2f]'%(100*g,100*(g-1.96*se),100*(g+1.96*se)),'gele: %.2f'%(sg*v['ecart']),['%.2f'%q for q in sorted([sg*v['bas'],sg*v['haut']])])
