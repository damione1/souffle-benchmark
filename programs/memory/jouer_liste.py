import os, sys
sys.path.insert(0, os.environ["SOUFFLE_QA_AUDIO"] + "/scripts"); sys.dont_write_bytecode = True
import jouer
def present():
    """Le micro virtuel existe en entrée et en sortie, et Teams est fermé."""
    import subprocess
    ferme = subprocess.run(["pgrep", "-x", "MSTeams"], capture_output=True).returncode != 0
    return ferme and any("Microsoft Teams Audio" in n for n in jouer.entrees()) and any("Microsoft Teams Audio" in n for n in jouer.sorties())
