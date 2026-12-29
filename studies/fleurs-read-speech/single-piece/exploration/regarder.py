"""Regards faits après avoir vu les résultats. Hors protocole. python3 -I -B regarder.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import commun as c
import calcul as k
import numpy as np
import fleurs as F
import regles3 as r

sons, A = list(F.lignes("fr")), k.avant()
ids = [s["id"] for s in sons]
S = {(x["id"], x["modele"]): x for x in c.lire(os.path.join(c.D, "brut/principal.jsonl")) if x["condition"] == "sans"}
T = {(x["id"], x["modele"]): x for x in c.lire(os.path.join(c.D, "brut/principal.jsonl")) if x["condition"] == "temoin"}
UNK = "<" + "unk>"
def textes(f): return {(i, f"{m}|{n}"): f(D[i, m]["texte"]) for n, D in (("avec", A), ("sans", S)) for i in ids for m in c.MODELES}
def ligne(L, m): e = L.ecart(m + "|sans", m + "|avec"); return f"avec {L.taux(m + '|avec')['taux']:.2f} sans {L.taux(m + '|sans')['taux']:.2f} écart {e['ecart']:+.2f} [{e['bas']:+.2f} ; {e['haut']:+.2f}]"
cour = k.regle_courante()
J, _ = k.noter_tout(sons, textes(lambda t: t), cour)
Z, _ = k.noter_tout(sons, textes(lambda t: t.replace(UNK, " ")), cour)
garde = np.array([i != "fr_2274557611628732428" for i in ids])  # le son trop long
print("1. marque unk :", {f"{m}|{n}": (sum(UNK in D[i, m]["texte"] for i in ids), sum(D[i, m]["texte"].count(UNK) for i in ids)) for n, D in (("avec", A), ("sans", S)) for m in c.MODELES}, "(sons, marques)")
print("   guillemets dans la référence :", sum("«" in s["brut"] or '"' in s["brut"] or "“" in s["brut"] for s in sons), "; sons Ultra avec unk sans guillemets de référence :", sum(UNK in S[s["id"], "parakeet-ultra"]["texte"] and not any(q in s["brut"] for q in '«"“') for s in sons))
L = Z["fleurs"].sous(garde)
print("2. règle principale, marque unk retirée :", {m: ligne(L, m) for m in c.MODELES})
for a, b in (("nano", "parakeet-ultra"), ("nano", "whisper-turbo"), ("parakeet-ultra", "whisper-turbo")): print("  ", a, "moins", b, "sans :", {q: round(float(v), 2) for q, v in L.ecart(a + "|sans", b + "|sans").items() if q in ("ecart", "bas", "haut")})
nb = np.array([r.a_nombre(s["brut"], "fr") for s in sons])
print("3. phrases sans nombres :", {(g, m): ligne(J[g].sous(garde & ~nb), m) for g in J for m in c.MODELES})
def une(x): return sum(l["sorte"] == "audio" and next(z["sorte"] for z in x["journal"][n + 1:] if z["sorte"] not in ("langue", "rejet")) == "final" for n, l in enumerate(x["journal"])) == 1
for m in c.MODELES:
    for nom, v in (("une seule fenêtre décodée", True), ("deux ou plus", False)):
        g = np.array([(i, m) in T and une(T[i, m]) == v for i in ids]); print("4. témoins", m, nom, int(g.sum()), "textes identiques", sum(A[i, m]["texte"] == S[i, m]["texte"] for i, z in zip(ids, g) if z), ligne(J["fleurs"].sous(g), m))
    p = np.array([any(l.get("pause", 0) > 0 for l in S[i, m]["journal"]) for i in ids])
    if p.any(): print("5. pause ajoutée", m, int(p.sum()), ligne(J["fleurs"].sous(p), m), "| pas de pause", int((~p).sum()), ligne(J["fleurs"].sous(~p), m))
for m in c.MODELES:
    for n, D in (("avec", A), ("sans", S)):
        w = [(i, len(r.mots(D[i, m]["texte"], "fr")), len(r.mots(s["brut"], "fr"))) for i, s in zip(ids, sons)]
        print("6.", m, n, "textes de plus de 130 % des mots attendus :", [i for i, a, b in w if a > 1.3 * b], "| sans point final :", sum(D[i, m]["texte"].rstrip()[-1:] not in ".!?…" for i in ids), "| commence par une minuscule :", sum(D[i, m]["texte"][:1].islower() for i in ids))
# 7. écriture des nombres, langue, pires sons, marque unk en fin de texte
for g in J:
    print("7. phrases à nombres", g, {m: ligne(J[g].sous(garde & nb), m) for m in c.MODELES})
print("   textes avec au moins un chiffre :", {f"{m}|{n}": sum(any(x.isdigit() for x in D[i, m]["texte"]) for i in ids) for n, D in (("avec", A), ("sans", S)) for m in c.MODELES}, "référence", sum(any(x.isdigit() for x in s["brut"]) for s in sons))
EN = set("the and of to in is was that for with are by from this were which they have has it be on as at".split())
FR = set("le la les de des du et en est un une que qui dans pour sur par au aux ce il elle sont ont avec pas".split())
anglais = lambda t: sum(w in EN for w in cour[0](t)) > sum(w in FR for w in cour[0](t))
print("8. textes en anglais (détection simple) :", {f"{m}|{n}": [i for i in ids if anglais(D[i, m]["texte"])] for n, D in (("avec", A), ("sans", S)) for m in c.MODELES})
for m in c.MODELES:
    d = J["fleurs"].e[m + "|sans"] - J["fleurs"].e[m + "|avec"]
    print("9. pires sons", m, [(ids[n], int(d[n])) for n in np.argsort(d)[::-1][:4]])
fin = [s["id"] for s in sons if k.k3.mots_en_trop_a_la_fin(r.aligner(r.mots(s["brut"], "fr"), r.mots(S[s["id"], "parakeet-ultra"]["texte"], "fr"), "fr")[1]) > 0]
print("10. ajouts à la fin, Ultra sans :", len(fin), "dont finissant par la marque unk :", sum(S[i, "parakeet-ultra"]["texte"].rstrip(" .").endswith(UNK) for i in fin))
