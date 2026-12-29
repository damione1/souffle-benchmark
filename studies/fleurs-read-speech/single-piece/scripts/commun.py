"""Chemins et outils communs du test sans découpage. L'étude FLEURS est lue, jamais modifiée."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__))
D = os.path.dirname(ICI)
E3 = os.path.join(os.path.dirname(D), "2026-12-27-fleurs-etude3")
sys.path.insert(0, os.path.join(E3, "scripts"))
import json
import commun_etude2 as c2

ESSAI = "souffle-wt/sans-decoupage/app/target/essai/Soufflé sans découpage.app/Contents/MacOS/souffle"
MODELES = ("nano", "parakeet-ultra", "whisper-turbo")
COUPE, JOURNAL = "SOUFFLE_ESSAI_SANS_DECOUPAGE", "SOUFFLE_ESSAI_JOURNAL"
# condition : variables posées
CONDITIONS = {"controle": {}, "temoin": {JOURNAL: "1"}, "sans": {COUPE: "1", JOURNAL: "1"}}


def env(modele, condition):
    e = {k: v for k, v in c2.env(modele).items() if not k.startswith("SOUFFLE_ESSAI")}
    return dict(e, **CONDITIONS[condition])


def lire(chemin):
    """Dernière coupure tolérée : une ligne illisible est ignorée, la mesure est refaite."""
    return c2.lignes(chemin)


def francais():
    """Les mesures prévues de l'étude FLEURS, en français, pour les trois modèles."""
    with open(os.path.join(E3, "plan-principal.jsonl"), encoding="utf-8") as f:
        return [x for x in map(json.loads, f) if x["langue"] == "fr" and x["modele"] in MODELES]
