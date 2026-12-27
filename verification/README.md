# Second computation

**Made by an automatic tool (AI), started by the author. Not by a person, and not by an outside team.** In the French report, "vérificateur" and "je" mean this tool, and "contrôle à la main" means that the tool read the sentences one by one. "Independent" ("indépendant") only means that this tool wrote its own program before it read the code or the results of the study.

| File | Content |
|---|---|
| [REPORT.en.md](REPORT.en.md), [RAPPORT-VERIFICATION.md](RAPPORT-VERIFICATION.md) | Report, English translation and French original |
| `verif.py` | Program written from the protocol, before its tool read the code or the results of the study |
| `GEL-V1.txt` | Fingerprints of this program and of its outputs, noted before the results were read |
| `simulation.py`, `simulation.txt` | Simulation of the decision rule on invented errors, and its output |
| `memoire.py` | Memory figures. Needs the heavy records, so it cannot run here |

`python3 -B verify.py --second`, from the main folder, runs `verif.py` on the published outputs. With the numpy version of `requirements.txt`, it gives the frozen outputs again, byte for byte.

**Scope.** Decisions, error counts, secondary analyses, memory tables and the response times of study 1. Section 6 of the report lists what was not checked. Among the published tables: the column "With 8 forgotten spellings", and the added words at low volume and with noise.

The other files named in the report, and the `RESULTATS-*.md` files of the study, are working documents that are not published. The error rates of study 1 quoted in the report were not checked and should not be quoted.
