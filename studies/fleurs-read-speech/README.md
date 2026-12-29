# Soufflé speech benchmark on FLEURS

Eight on-device speech recognition models, tested inside [Soufflé](https://github.com/damione1/souffle), a dictation app for macOS, on 7,524 recordings of real people reading sentences in ten languages. The recordings are the test part of [FLEURS](https://huggingface.co/datasets/google/fleurs).

Author: Damien Goehrig ([damione1](https://github.com/damione1)), who makes Soufflé.

The study is explained on the Soufflé site: [in English](https://usesouffle.app/research/fleurs-read-speech-benchmark/) and [in French](https://usesouffle.app/fr/research/fleurs-read-speech-benchmark/). This folder holds its protocol, programs, model outputs and results.

## Read this first

- **Models inside Soufflé, not models on their own.** For Whisper, Parakeet and Cohere, the app cuts the sound into pieces of 7 seconds at most. This can add errors.
- **The main result is for recordings brought to a level of 0.05 RMS.** What Soufflé does with recordings at their original level is measured separately, in English and French only.
- **This study adds to the [synthetic voice study](../../README.md) and does not settle it.** Its rules were frozen before its measurements, but after the results of that study were known.
- **Models may have seen FLEURS during training.** This cannot be proven or ruled out from outside.
- **Conflict of interest.** I make Soufflé and I choose the models that it suggests. I also converted three of the tested models.
- **AI tools** prepared the protocol, the scoring rules, the programs and the analysis, and ran the measurements. I chose to measure the whole test set, in the ten languages. AI tools proposed the other choices. I looked at them and approved them before the measurements. In section 9 of the protocol, "session principale" (main session) is the AI tool that coordinated the work.
- Nobody outside has reviewed this work, and nobody listened to the recordings. The protocol was frozen on my own computer: no third party dated it.

## Check it yourself

Python 3.12 and numpy, with the same versions as the other study. No sound, no model.

```sh
python3 -m pip install -r ../../requirements.txt
python3 -B verify.py
```

It takes about two minutes. It checks every fingerprint, rebuilds both measurement plans, runs the frozen programs again on the published texts, and compares the results and the tables. `--second` also runs the second count. With another version of numpy, error counts do not change, but the intervals and p values can.

## Results

| Table | Content |
|---|---|
| [results/main.md](results/main.md) | Error rates of all models in each language, gaps, hypotheses |
| [results/original-level.md](results/original-level.md) | Recordings at their original level, English and French |
| [results/single-piece.md](results/single-piece.md) | Exploratory test in French: sound decoded in a single piece |
| [results/second-count.md](results/second-count.md) | The main rule counted again by a second program |

## What is here

| Folder | Content |
|---|---|
| `frozen/` | Protocol, programs, plans, list of prepared recordings and their fingerprints (French) |
| `fleurs-texts/` | Expected texts from FLEURS and model outputs, **with their own attribution**: see its [README](fleurs-texts/README.md) |
| `single-piece/` | Protocol, programs and code change of the single-piece test (French) |
| `exploration/` | Programs written after the scores were known. `fleurs-published.json` holds the rates published by the labs |
| `second-count/` | Second count of the main rule: see its [README](second-count/README.md) |
| `results/` | Tables, and the original result files in `results/json/` |
| `deviations/` | Changes and additions after the freeze, in English and French |
| `checksums/` | Fingerprints of the published files and of the originals |
| `tools/` | The cleaning program, the table generator and the list of fingerprints |

## How the files were cleaned

`checksums/originals.tsv` gives, for each file made from an original, the sha256 of the original and of the published copy. `verify.py` counts how many frozen files are unchanged.

- `verbatim`: identical to the original.
- `text`: private folders, my first name and the clock times of the two freeze lists are removed or replaced. In the main protocol, three notes on the organisation of the work are also removed. Each one is marked "[note d'organisation retirée]" where it was.
- `fields`: only the useful fields are kept. The time of each measurement, the duration of the process and private folders are removed. The texts are exact.

**For a cleaned file, you cannot check the fingerprint of the original yourself.** You have to trust it, or ask the author.

Programs that measure cannot run here: they need the sounds, the compiled app and the models. In `exploration/`, `plus.py` also needs the sounds. `verify.py` runs the analysis programs, except the other small programs of `exploration/`.

## Names used in the files

| French | English |
|---|---|
| `phrase`, `brut`, `simple` | sentence number, expected text, simplified expected text |
| `taux`, `bas`, `haut` | rate, lower end, upper end of the 95% interval |
| `ecart`, `moins` | difference in points, minus |
| `modele_conseille`, `repere` | suggested model, reference model |
| `principale`, `stricte`, `sans nombres` | main rule, strict rule, without sentences with numbers |
| `sans références douteuses` | without flagged recordings |
| `accord`, `désaccord`, `non départagé` | agreement, disagreement, not decided |
| `avec`, `sans` (single-piece test) | by pieces, in a single piece |
| `condition`: `sans`, `temoin`, `controle` | single piece, same day check by pieces, check before the test |
| `journal` | what the trial app wrote for each decoding, in samples at 16 kHz |
| `ms_total` | processing time. **Do not use it to compare models** |

"Étude 2" (study 2) is the synthetic voice study of this repository. "Étude 3" is this one.

## What is not here

- **The recordings.** They can be downloaded from FLEURS with `frozen/scripts/telecharger.py`. Their fingerprints are in `frozen/fleurs/archives/telechargement.json`, and those of the prepared recordings in `frozen/sons-prepares.sha256.gz`.
- **The models and the compiled app.** Their fingerprints are in `frozen/empreintes-modeles.txt`, `frozen/empreintes-programmes.txt` and `single-piece/GEL-APP.txt`. Links to the model files are in the [main README](../../README.md#tested-versions). The trial app is commit `cbeee7b6` plus `single-piece/essai.diff`.
- **Measurement logs and working reports**, which are internal documents.

## Licence

See [LICENSING.md](LICENSING.md).
