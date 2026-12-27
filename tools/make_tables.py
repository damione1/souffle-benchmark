"""Writes the English result tables from results/json. No number is typed by hand.

python3 -B tools/make_tables.py [JSON_DIR] [OUT_DIR]
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = sys.argv[1] if len(sys.argv) > 1 else ROOT + "/results/json"
OUT = sys.argv[2] if len(sys.argv) > 2 else ROOT + "/results"
load = lambda n: json.load(open("%s/%s.json" % (J, n), encoding="utf-8"))
LANG = {"fr": "French", "en": "English", "de": "German", "es": "Spanish", "it": "Italian", "nl": "Dutch", "pl": "Polish", "pt-BR": "Brazilian Portuguese", "ru": "Russian", "uk": "Ukrainian"}
MODEL = {"whisper-turbo": "Whisper Large V3 Turbo", "whisper-q5": "Whisper Large V3 Turbo Q5", "parakeet-ultra": "Parakeet Ultra", "parakeet-v3-nouveau": "Parakeet TDT 0.6B v3",
         "nano": "Cohere Transcribe 2.0 Nano", "gigaam": "GigaAM v4", "kyutai-1b": "Kyutai STT 1B", "kyutai-2.6b-en": "Kyutai STT 2.6B"}
WORD = {"à égalité": "not worse by 2 points or more", "écart net": "clear difference", "non prouvé": "not proven", "GigaAM non prouvé, repli": "GigaAM not proven, fallback"}
REVIEWED = {"fr", "en"}
HEAD = ("Written by tools/make_tables.py from results/json. Status of these results: see [RESULTS_STATUS.md](../RESULTS_STATUS.md).\n\n"
        "All speech is synthetic. Do not compare languages with each other.\n")


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) + "\n"


pct = lambda x: "%.2f%%" % x
rate = lambda t: "%.2f%% [%.2f, %.2f]" % (t["taux"], t["bas"], t["haut"])
gap = lambda e: "%+.2f [%+.2f, %+.2f]" % (e["ecart"], e["bas"], e["haut"])
pval = lambda p: "%.4f" % p if p < .01 else "%.3f" % p
yes = lambda b: "yes" if b else "no"
review = lambda l: "sentences read and clips heard by the author" if l in REVIEWED else "not reviewed by a person"


def precision():
    P, E = load("resultats-precision"), load("resultats-precision-erreurs")["apres_relecture"]
    o = ["# Word error rate on clean clips\n", HEAD]
    o.append("## Decision by language\n")
    o.append("Difference in percentage points, starting model minus reference model, with a 95% interval. Negative: fewer errors for the starting model.\n")
    rows = []
    for l, x in P["langues"].items():
        d = x["decision"]; n = d["ecarts_depart_moins_reperes"]
        rows.append([LANG[l], MODEL[d["depart"]], MODEL[d["choix"]], WORD[d["conclusion"]], gap(n["whisper-turbo"]), gap(n["parakeet-ultra"]) if "parakeet-ultra" in n else "(starting model)",
                     yes(d["fragile"]), ", ".join(d["veto"]) or "none", review(l)])
    o.append(table(["Language", "Starting model", "Model kept by the rule", "Starting model compared with both references", "vs Whisper Turbo", "vs Parakeet Ultra", "Fragile", "Veto", "Review"], rows))
    o.append("## Hypotheses\n")
    H = P["hypotheses"]
    rows = [[h, LANG[l], pval(v["p"]), pval(v["p_corrigee"]), yes(v["passe"])] for h in ("H1", "H3") for l, v in H[h].items()]
    rows.insert(len(H["H1"]), ["H2", LANG["ru"], pval(H["H2"]["p_max"]), "(one language)", yes(H["H2"]["passe"])])
    o.append(table(["Hypothesis", "Language", "p", "p, Holm", "Passes (below 0.025)"], rows))
    o.append("The smallest possible p is 1 in 10,000, so equal values do not mean equal certainty.\n")
    for l, x in P["langues"].items():
        d, T = x["decision"], x["taux"]
        o.append("## %s\n\nReview: %s.\n" % (LANG[l], review(l)))
        rows = []
        for m in sorted(T["principale"], key=lambda m: T["principale"][m]["erreurs"]):
            t, e = T["principale"][m], d["ecarts_rivaux_moins_depart"].get(m)
            rows.append([MODEL[m] + (" (start)" if m == d["depart"] else ""), rate(t), "%d of %d" % (t["erreurs"], t["mots"]), pct(T["stricte"][m]["taux"]), pct(T["sans nombres"][m]["taux"]),
                         pct(T["sans sons signalés"][m]["taux"]), pct(E[l]["sures"]["taux"][m]), gap(e) + ", p " + pval(e["p_corrigee"]) if e else ""])
        o.append(table(["Model", "Main rule", "Word errors", "Strict rule", "Without number sentences", "Without flagged clips", "With 8 forgotten spellings", "Difference with the start, Holm p"], rows))
        if l == "de":
            o.append("The corrected p-values of Whisper Large V3 Turbo and Q5 are at the limit of 0.05. The first was computed again: it falls on one side or the other depending on the random draws. Draw no conclusion from it. The decision does not depend on it.\n")
        if l == "ru":
            o.append("The choice depends on the scoring rule. With the strict rule, which counts numbers written in digits as wrong and does not decide, Parakeet Ultra would replace GigaAM ([second computation](../verification/REPORT.en.md)).\n")
    o.append("Only the main rule decides. The strict rule accepts one spelling and counts a number written in digits as wrong. "
             "The forgotten spellings were judged by an automated tool that did not see model names, after the results were opened, not by a person.\n")
    return "\n".join(o)


def secondary():
    S, P = load("resultats-secondaires"), load("resultats-precision")
    o = ["# Secondary analyses B1 to B8\n", HEAD, "Declared before the results were opened. None changes a decision. Definitions: [deviations](../deviations/DEVIATIONS.en.md).\n"]
    rows, b4 = [], []
    ratio = lambda y: "%d / %d" % (y["fautes_depart"], y["fautes_repere"]) + ("" if y["rapport"] is None else ": %.2f [%.2f, %s]" % (y["rapport"], y["bas"], "no limit" if y["haut"] is None else "%.2f" % y["haut"]))
    sign = lambda y: "%d vs %d, p %.3f" % (y["n1_depart_plus_de_fautes"], y["n2_repere_plus_de_fautes"], y["p"])
    for l, x in S["langues"].items():
        for b in x["B1"]["reperes"]:
            rows.append([LANG[l], MODEL[b], gap(x["B1"]["reperes"][b]), yes(x["B1"]["tient_a_1_point"]), ratio(x["B2"][b]), ", ".join("%s %s" % (h, "passes" if v["passe"] else "not proven") for h, v in x["B3"].items()),
                         "%s, %s" % (MODEL[x["B5"]["choix"]], "same" if x["B5"]["pareil"] else "DIFFERENT"), "%s, %s" % (MODEL[x["B6"]["choix"]], "same" if x["B6"]["pareil"] else "DIFFERENT"), sign(x["B7"][b]), gap(x["B8"]["ecarts"][b])])
            b4.append([LANG[l], MODEL[b]] + ["%+.2f" % x["B4"][v]["ecart_points"][b] for v in ("F1", "H1", "F2", "H2")])
    o.append(table(["Language", "Reference", "Difference", "B1: holds at 1 point (both references)", "B2: errors start / reference, ratio", "B3: after Holm", "B5: decision on 96 sentences", "B6: decision without flagged clips", "B7: sign test, uncorrected", "B8: difference without names"], rows))
    o.append("## B4: difference by voice, no test\n")
    o.append(table(["Language", "Reference", "F1", "H1", "F2", "H2"], b4))
    return "\n".join(o)


def descriptions():
    D, E = load("resultats-precision-descriptions"), load("resultats-precision-erreurs")["exploratoire"]
    o = ["# Descriptions: low volume, noise, language setting, added words\n", HEAD, "Descriptions only. No effect on any decision. The scripts were written after the results were opened.\n"]
    o.append("## Low volume (-30 dB) and pink noise (10 dB below the voice)\n")
    rows = []
    for l, x in D["variantes"].items():
        for m, v in x.items():
            rows.append([LANG[l], MODEL[m], pct(v["propre"]["taux"])] + ["%s (%s)" % (pct(v[c]["taux"]), gap(v[c]["moins_propre"])) for c in ("bas", "bruit")] + [D["vides"][l]["bas_160"][m], D["vides"][l]["bruit_160"][m]])
    o.append(table(["Language", "Model", "Clean", "Low volume (minus clean)", "Noise (minus clean)", "Empty outputs, low volume", "Empty outputs, noise"], rows))
    o.append("The app raises quiet speech for some engines and not for Whisper, so a weak result at low volume may come from the app and not from the model.\n")
    o.append("## Automatic language detection against a set language\n")
    rows = [[MODEL[m], LANG[l], pct(v["toutes"]["auto"]["taux"]), pct(v["toutes"]["imposee"]["taux"]), gap(v["toutes"]["auto_moins_imposee"]), gap(v["phrases_courtes_C"]["auto_moins_imposee"])] for m, x in D["langue"].items() for l, v in x.items()]
    o.append(table(["Model", "Language", "Automatic", "Set", "Automatic minus set", "Same, 32 short sentences"], rows))
    z = D["anglais_sans_P15_P19"]
    o.append("## English without P15 and P19\n\nThe author heard a noise at the start of these two clips. They stay in the main result. Without them (%d sentences): %s. Decision: %s, %s.\n" % (
        z["phrases"], ", ".join("%s %s" % (MODEL[m], pct(t["taux"])) for m, t in z["taux"].items()), MODEL[z["choix"]], WORD[z["conclusion"]]))
    o.append("## Correct sentences followed by words that were never said\n")
    q = E["phrases_avec_mots_ajoutes_a_la_fin"]
    o.append(table(["Model", "Clean", "Low volume", "Noise"], [[MODEL[m], q.get(m, {}).get("propre", 0), q.get(m, {}).get("bas", 0), q.get(m, {}).get("bruit", 0)] for m in MODEL]))
    o.append("Counts of sentences, not rates. The number of sentences differs between models because they support different languages.\n")
    return "\n".join(o)


def memory():
    M, D, R = load("resultats-memoire"), load("resultats-dictee"), load("resultats-reecriture")
    c = lambda x: "%.0f [%.0f, %.0f] n=%d" % (x["mediane"], x["min"], x["max"], x["n"]) if x else "not measured"
    s = lambda k, m: c(M["series"].get(k, {}).get(m))
    o = ["# Memory\n", HEAD, "MB (1,000,000 bytes): median [smallest, largest], number of runs. Physical footprint, the value shown by Activity Monitor. One Mac: MacBook Pro M4 Pro, 48 GB, macOS 27.0.\n",
         "Two models are called different only if their medians differ by at least 100 MB and their ranges do not overlap. With three runs against three, separate ranges happen by chance in 10% of cases.\n",
         "## Bench program and app\n\nApp at rest, no model: %s.\n" % s("app_sans_modele", "sans-modele")]
    o.append(table(["Model", "Program, loaded", "Program, peak 35 s", "Program, peak 609 s", "App, peak while loading", "App, model loaded", "App, after release"],
                   [[MODEL[m]] + [s(k, m) for k in ("outil_charge_35s-fichier", "outil_pic_35s-fichier", "outil_pic_609s-fichier", "app_pic_chargement", "app_charge", "app_libere")] for m in MODEL]))
    o.append("Nano has two states when loaded in the app. Its median depends on chance, so read the range.\n")
    o.append("## Real dictation in the app, synthetic voice through a virtual microphone\n")
    rows = [[MODEL[m]] + [c(D["conditions"][k]["modeles"].get(m, {}).get(q)) for k in ("35s", "609s") for q in ("charge", "pic", "apres")] for m in MODEL]
    o.append(table(["Model", "35 s, loaded", "35 s, peak", "35 s, 3 s after", "609 s, loaded", "609 s, peak", "609 s, 3 s after"], rows))
    o.append("The 35 s clip is English and the 609 s clip is French, so the effect of length alone is not isolated.\n")
    o.append("## With AI rewriting (qwen2.5:7b in Ollama 0.40.17), 35 s\n")
    A = R["app"]
    o.append(table(["App", "Rewriting off, peak", "Rewriting on, peak"], [[MODEL[m], c(A["35s %s éteinte" % m]["app pic avec réécriture"]), c(A["35s %s allumée" % m]["app pic avec réécriture"])] for m in ("nano", "whisper-turbo")]))
    names = {"repos sans modèle, empreinte": "at rest, no model, footprint", "pic, empreinte": "peak, footprint", "pic, RSS": "peak, RSS", "modèle chargé au repos, empreinte": "model loaded, footprint",
             "modèle chargé au repos, RSS": "model loaded, RSS", "taille dite par Ollama": "size reported by Ollama", "part GPU dite par Ollama": "GPU share reported by Ollama"}
    o.append(table(["Ollama, separate processes", "Rewriting off", "Rewriting on"], [[names[k], c(R["ollama"]["éteinte"][k]), c(R["ollama"]["allumée"][k])] for k in names]))
    o.append("Never add footprint and RSS, and do not add the GPU share: this Mac shares one memory. At 609 s the rewriting never finished: the app stopped it after 8 seconds in 6 runs out of 6, so that case is not measured.\n")
    return "\n".join(o)


for name, f in (("precision", precision), ("secondary", secondary), ("descriptions", descriptions), ("memory", memory)):
    with open("%s/%s.md" % (OUT, name), "w", encoding="utf-8") as h:
        h.write(f())
