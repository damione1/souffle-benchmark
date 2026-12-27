# Programs

The analysis can be run again from this folder. The measurements cannot: they need the sounds, the compiled programs and the models, which are not here. These programs are published so that the method can be read.

| Folder | Content |
|---|---|
| `frozen/scripts/` | `calcul.py`, the frozen analysis. `secondaires.py`, the eight secondary analyses, fixed before the results were opened |
| `programs/analysis/` | descriptions and study of errors, written after the results were opened, and the integrity check |
| `programs/precision/` | transcription of all clips with all models |
| `programs/memory/` | memory measurements and their analysis. `creuser_memoire.py` needs the heavy records and cannot run here |
| `programs/bench-tool/` | small Rust program that loads a model of the app once and reads a list of clips. See its [README](../programs/bench-tool/README.md) |
| `programs/sounds/` | preparation, cutting and checks of the clips |
| `verification/` | `verif.py`, the second computation, which runs here with `verify.py --second`. `memoire.py` needs the heavy records. `simulation.py` tests the decision rule on invented errors and needs the two environment variables below |

`frozen/scripts/calcul.py` and `secondaires.py` are unchanged. In the other programs, private folders are replaced by two environment variables, `SOUFFLE_BENCHMARK` and `SOUFFLE_QA_AUDIO`, and a few words are changed. The cleaned measurement programs have not been run again. `verify.py` runs the cleaned analysis programs.

Used for the measurements: Python 3.12.8, numpy 2.5.0, ffmpeg 7.1.1, macOS 27.0. Comments are in French.
