
"""Chiffres de mémoire recalculés depuis E2/brut, sans lire les résultats de l'étude. Mo = 1 000 000 octets."""
import json,os,collections,statistics as st,re
B=os.environ["SOUFFLE_QA_AUDIO"] + '/resultats/2026-12-25-cbeee7b6-etude2/brut/'
D=collections.defaultdict(list); exclus=[]
def aj(cle,v,f): D[cle].append((v/1e6,f))
for d in('memoire','dictee','reecriture'):
    for f in sorted(os.listdir(B+d)):
        x=json.load(open(B+d+'/'+f))
        if 'interrompu' in f or x.get('erreur'): exclus.append((d,f,x.get('erreur'))); continue
        g=x.get('genre'); m=x.get('modele','')
        if d=='memoire' and g=='outil':
            c=x['condition']; e=x['charge']['empreintes']
            assert abs(st.median(e)-x['charge']['empreinte_mediane'])<20000,(f,)
            aj(('outil',c,'chargé',m),st.median(e),f); aj(('outil',c,'pic transcription',m),x['pic_transcription'],f); aj(('outil',c,'pic total',m),x['pic_total'],f)
        elif d=='memoire' and g=='app':
            for k,e in x['etats'].items(): aj(('app',k,'médiane',m),e['empreinte_mediane'],f)
            aj(('app','pic au chargement','',m),x['pic_chargement'],f)
        elif d=='memoire': aj(('temoin','500Mo','ajout',''),x['apres']['empreinte']-x['avant']['empreinte'],f)
        else:
            s=x['condition']; e=x['etats']['dictee_'+s] if 'dictee_'+s in x['etats'] else None
            r=x.get('reecriture_demandee')
            if e is None or not e.get('fini') or not (e.get('texte_brut') or '').strip(): exclus.append((d,f,'dictée non finie ou vide')); continue
            if d=='dictee':
                aj(('dictée',s,'pic',m),e['pic_phase'],f); aj(('dictée',s,'chargé',m),x['etats']['charge']['empreinte_mediane'],f); aj(('dictée',s,'après',m),e['empreinte_apres'],f)
            else:
                etat=e['reecriture'].get('etat'); r='oui' if r else 'non'
                if r=='oui' and etat not in('changed','unchanged','rejected'): exclus.append((d,f,etat,e['reecriture'].get('duree_ms'))); r='oui HORS CALCUL'
                aj(('réécriture',s,r,'app chargée',m),x['etats']['charge']['empreinte_mediane'],f)
                aj(('réécriture',s,r,'app pic dictée',m),e['pic_phase'],f); aj(('réécriture',s,r,'app pic avec réécriture',m),e['pic_avec_reecriture'],f)
                o=x['ollama']
                for k,y in o.items():
                    if isinstance(y,dict) and 'empreinte_mediane' in y:
                        aj(('réécriture',s,r,'ollama '+k+' empreinte',m),y['empreinte_mediane'],f); aj(('réécriture',s,r,'ollama '+k+' rss',m),y['rss_mediane'],f)
                        for z in (y.get('api_ps') or {}).get('models',[]): aj(('réécriture',s,r,'ollama '+k+' api size',m),z.get('size',0),f); aj(('réécriture',s,r,'ollama '+k+' api vram',m),z.get('size_vram',0),f)
                aj(('réécriture',s,r,'ollama pic',m),o['pic_app'],f); aj(('réécriture',s,r,'ollama rss pic',m),o['rss_pic_app'],f)
                if r=='oui': aj(('réécriture',s,r,'durée ms',m),e['reecriture']['duree_ms']*1e6,f)
R={}
for k,v in sorted(D.items(),key=str):
    a=[z for z,_ in v]; R[' | '.join(k)]=dict(n=len(a),mediane=st.median(a),min=min(a),max=max(a),valeurs=a)
    print(' | '.join(k),f"n={len(a)} médiane {st.median(a):.0f} [{min(a):.0f} ; {max(a):.0f}]")
print('hors calcul',len(exclus)); [print(' ',e) for e in exclus]
json.dump(R,open('souffle-benchmark-verification/memoire/memoire.json','w'),ensure_ascii=False,indent=1)
