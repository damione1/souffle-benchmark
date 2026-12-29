"""Writes the tables of results/ from the result files. python3 -B tools/make_tables.py JSON_DIR SECOND_COUNT_DIR OUT_DIR"""
import json, sys

J, S, OUT = sys.argv[1:4]
load = lambda f: json.load(open(f, encoding="utf-8"))
R, N, P, X = (load(J + "/" + f) for f in ("resultats.json", "resultats-niveau-brut.json", "resultats-un-seul-morceau.json", "exploratory.json"))
LANG = {"fr": "French", "en": "English", "de": "German", "es": "Spanish (Latin America)", "it": "Italian", "nl": "Dutch", "pl": "Polish", "pt-BR": "Portuguese (Brazil)", "ru": "Russian", "uk": "Ukrainian"}
NAME = {"nano": "Cohere Transcribe 2.0 Nano", "parakeet-ultra": "Parakeet Ultra", "parakeet-v3-nouveau": "Parakeet TDT 0.6B v3", "gigaam": "GigaAM v4", "whisper-turbo": "Whisper Large V3 Turbo",
        "whisper-q5": "Whisper Large V3 Turbo Q5", "kyutai-1b": "Kyutai STT 1B FR/EN", "kyutai-2.6b-en": "Kyutai STT 2.6B EN"}
CASE = {"accord": "agreement"}
rate = lambda x: "%.2f (%.2f to %.2f)" % (x["taux"], x["bas"], x["haut"])
gap = lambda x: "%+.2f (%+.2f to %+.2f)" % (x["ecart"], x["bas"], x["haut"])


def write(name, rows):
    with open(OUT + "/" + name, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rows) + "\n")


o = ["# Main result", "", "Wrong words per 100 expected words, with 95% intervals. Recordings brought to 0.05 RMS. **These are models inside Soufflé, not models on their own**, and languages must not be compared with each other.", "",
     "The gap is in points, other model minus suggested model. A positive gap means that the other model makes more errors. The suggested model is in bold."]
for l, x in R["langues"].items():
    c, t = x["lecture"]["modele_conseille"], x["taux"]
    o += ["", "## " + LANG[l], "", "%d recordings, %d sentences. Reading fixed in advance: **%s**." % (t["principale"][c]["sons"], t["principale"][c]["phrases"], CASE[x["lecture"]["cas"]]), "",
          "| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |", "|---|---|---|---|---|---|---|---|"]
    for m in sorted(t["principale"], key=lambda m: t["principale"][m]["taux"]):
        e = x["lecture"]["rivaux_moins_conseille"].get(m)
        o.append("| %s | %s | %s | %s | %.2f | %.2f | %.2f | %.1f |" % ("**" + NAME[m] + "**" if m == c else NAME[m], rate(t["principale"][m]), gap(e) if e else "", "%.4f" % e["p_corrigee"] if e else "",
                 *(t[k][m]["taux"] for k in ("stricte", "sans nombres", "sans références douteuses")), x["mots_en_trop_a_la_fin_pct"][m]))
H = R["hypotheses"]
o += ["", "## Hypotheses", "", "Not worse by 2 points or more. Each must pass at 0.025 after the Holm correction, inside its own family.", "", "| Hypothesis | Language | Corrected p | Passes |", "|---|---|---|---|"]
for h in ("H1", "H3"):
    o += ["| %s | %s | %.4f | %s |" % (h, LANG[l], v["p_corrigee"], "yes" if v["passe"] else "no") for l, v in H[h].items()]
o.append("| H2 | Russian | %.4f (larger of the two p values) | %s |" % (H["H2"]["p_max"], "yes" if H["H2"]["passe"] else "no"))
write("main.md", o)

o = ["# Recordings at their original level", "", "Secondary, declared in the protocol. It mixes the model and the filter of Soufflé that ignores quiet sound: **this is not a measurement of the models**.", ""]
PART = {"tous": "all", "sous -45 dB": "below -45 dB", "-45 dB et plus": "-45 dB and above"}
for l, x in N.items():
    o += ["## " + LANG[l], "", "| Model | Recordings | Number | Original level | Brought to 0.05 RMS | Difference in points |", "|---|---|---|---|---|---|"]
    o += ["| %s | %s | %d | %s | %s | %s |" % (NAME[m], PART[k], v["origine"]["sons"], rate(v["origine"]), rate(v["remonte"]), gap(v["origine_moins_remonte"])) for m, y in x.items() for k, v in y.items()] + [""]
write("original-level.md", o[:-1])

o = ["# Single-piece test, in French", "", "Exploratory. The same recordings, decoded by pieces and in a single piece, in a trial version of the app. %d recording longer than 30 seconds is left out, as fixed in advance." % len(P["sons_trop_longs"]), "",
     "The common rule erases text in parentheses and the `&lt;unk&gt;` mark: a flaw found after the results. The adapted rule does not erase them. **It was added after the results and decides nothing.**".replace("&lt;", "<").replace("&gt;", ">")]
rules = (("Main rule", P["regles"]["fleurs"]["principal"], None), ("Common rule, as planned", P["regles"]["courante"]["principal"], None), ("Common rule, adapted after the results", X["rules"]["adapted"], X["rules"]["adapted"]["pairs"]))
for title, r, pairs in rules:
    o += ["", "## " + title, "", "| Model | By pieces | Single piece | Difference in points | Better | Worse |", "|---|---|---|---|---|---|"]
    o += ["| %s | %s | %s | %s | %d | %d |" % (NAME[m], rate(r[m]["avec"]), rate(r[m]["sans"]), gap(r[m]["sans_moins_avec"]), r[m]["ameliores"], r[m]["degrades"]) for m in ("nano", "parakeet-ultra", "whisper-turbo")]
    o += ["", "| Pair | By pieces | Single piece |", "|---|---|---|"]
    o += ["| %s | %s | %s |" % (" minus ".join(NAME[m] for m in k.split(" moins ")), gap(v["avec"]), gap(v["sans"])) for k, v in (pairs or r["entre_modeles"]).items()]
write("single-piece.md", o)

A, B = load(S + "/resultat.json"), load(S + "/resultat-russe-e.json")
o = ["# Second count of the main rule", "", "A second program, written by another AI tool from the description of the rules only. See [second-count/README.md](../second-count/README.md).", "",
     "For Russian, the first program counts \"ё\" and \"е\" as the same letter and the second one did not. The last column gives the second count with this rule.", "",
     "| Language | Model | Study | Second count | Difference in points | Second count, same letter |", "|---|---|---|---|---|---|"]
for l, x in R["langues"].items():
    for m, v in x["taux"]["principale"].items():
        w = 100 * A[l][m]["fautes"] / A[l][m]["mots"]
        o.append("| %s | %s | %.2f | %.2f | %+.2f | %s |" % (LANG[l], NAME[m], v["taux"], w, w - v["taux"], "%.2f" % (100 * B[l][m]["fautes"] / B[l][m]["mots"]) if l in B else ""))
write("second-count.md", o)
