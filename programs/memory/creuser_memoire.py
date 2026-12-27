"""Analyse ajoutée après coup, descriptive : mémoire récupérable de Nano, saut au début d'une dictée. python3 -B creuser_memoire.py DOSSIER_ETUDE"""
import json,glob,re,statistics as st,sys
D=sys.argv[1]
rec=lambda t:sum(int(x) for l in t.splitlines() if "TOTAL" not in l for x in re.findall(r"\d+ B\s+\d+ B\s+(\d+) B", l))/1e6
print("NANO charge / reclaimable / apres")
for f in sorted(glob.glob(D+"/brut/memoire/*app-nano*.json")+glob.glob(D+"/brut/dictee/*nano*.json")):
    x=json.load(open(f)); e=x["etats"].get("charge")
    if e: print(f.split("/")[-1][:34], round(e["empreinte_mediane"]/1e6), round(rec(e["footprint_texte"])))
print("SAUT AU DEBUT DE LA DICTEE, avant le son utile: max sur 0-1,5 s, puis pic")
for m in ["whisper-turbo","whisper-q5","parakeet-ultra","parakeet-v3-nouveau","gigaam","kyutai-1b","kyutai-2.6b-en","nano"]:
    a=[];b=[];c=[]
    for f in glob.glob(D+f"/brut/dictee/35s-b*-{m}.json"):
        x=json.load(open(f)); p=[q for q in x["points"] if q[1].startswith("dictee")]; ch=x["etats"]["charge"]["empreinte_mediane"]
        t=p[0][0]; a.append((max(q[2] for q in p if q[0]-t<1.5)-ch)/1e6); b.append((x["etats"]["dictee_35s"]["pic_phase"]-ch)/1e6)
        i=max(p,key=lambda q:q[2]); c.append(i[0]-t)
    print(m, "saut", round(st.median(a)), "pic-charge", round(st.median(b)), "moment du pic s", [round(i,1) for i in c])
print("temoin sans modele", [(f.split("/")[-1][:2], round(json.load(open(f))["etats"]["sans_modele"]["empreinte_mediane"]/1e6)) for f in sorted(glob.glob(D+"/brut/memoire/*sans-modele*.json")) if "interrompu" not in f])
for m in ["whisper-turbo","parakeet-v3-nouveau"]:
  for f in sorted(glob.glob(D+f"/brut/memoire/*app-{m}-liberation.json")): 
    x=json.load(open(f)); t=x["etats"]["libere"]; z=re.search(r"DefaultMallocZone.*",t["vmmap_texte"]); print(m, round(t["empreinte_mediane"]/1e6), z and z[0][28:])
d=[json.load(open(f)) for f in glob.glob(D+"/brut/dictee/*.json")]; print("dictee: autres inchangees", all(x["autres_avant"]==x["autres_apres"] for x in d), "swapouts", max(x["mac_apres"]["swapouts"]-x["mac_avant"]["swapouts"] for x in d), "pression", max(x["mac_apres"]["pression"] for x in d), "presse", all(x["presse_papiers_remis"]==[True] for x in d), len(d))
