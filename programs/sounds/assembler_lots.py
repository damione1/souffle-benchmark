"""Assemble les sons propres en lots par langue et par voix, pour une relecture à l'aveugle par un outil de transcription.

python3 -B assembler_lots.py DOSSIER [LISTE.txt, un identifiant par ligne]
Nom neutre (lot-001.wav). lots.json garde la place de chaque son : l'outil ne reçoit jamais le texte attendu.
"""
import json, os, sys, wave
JEU = os.environ.get("JEU", os.environ["SOUFFLE_QA_AUDIO"] + "/petit-jeu")
dossier, ids = sys.argv[1], set(open(sys.argv[2]).read().split()) if len(sys.argv) > 2 else None
os.makedirs(dossier, exist_ok=True)
groupes = {}
for l in open(os.path.join(JEU, "plan-propre.jsonl"), encoding="utf-8"):
    x = json.loads(l)
    if ids is None or x["id"] in ids:
        groupes.setdefault((x["langue"], x["voix"] if ids is None else ""), []).append(x)
lots = {}
for n, ((langue, voix), xs) in enumerate(groupes.items(), 1):
    nom, t = f"lot-{n:03d}.wav", 0
    with wave.open(os.path.join(dossier, nom), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
        places = []
        for x in xs:
            with wave.open(x["fichier"]) as f:
                d = f.readframes(f.getnframes())
            d = d[9600:-24000] + bytes(14400)  # retire une part du silence ajouté, puis sépare de 0,3 s
            w.writeframes(d)
            fin = t + len(d) / 48000
            places.append([x["id"], round(t, 3), round(fin, 3)]); t = fin
    lots[nom] = {"langue": langue, "voix": voix, "duree_s": round(t, 1), "places": places}
json.dump(lots, open(os.path.join(dossier, "lots.json"), "w"), indent=1)
print(len(lots), "lots,", round(sum(x["duree_s"] for x in lots.values()) / 60, 1), "minutes")
