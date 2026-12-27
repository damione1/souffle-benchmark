# Data

The frozen files and result files keep their French names and keys. This page explains them.

## `data/outputs/*.jsonl.gz`

One JSON object per line, one line per transcription.

| File | Content | Lines |
|---|---|---|
| `propre` | clean clips, main result | 8,692 |
| `variantes` | low volume (`__bas`) and noise (`__bruit`) | 16,960 |
| `langue-auto-*`, `langue-imposee-*` | automatic and set language | 8,960 in six files |

| Key | Meaning |
|---|---|
| `id` | language, sentence, voice, and variant if any: `fr_C01_F1` |
| `modele` | model |
| `passe` | pass number |
| `voie` | `app`: file command of the app. `outil`: small bench program |
| `texte` | text written by the model, unchanged |
| `erreur`, `code` | program error, if any |
| `langue_imposee`, `langues` | language set, languages detected |
| `audio_s` | duration of the clip |
| `ms_total` | processing time. **Not comparable between models** |

The text is exact. In a few lines, a long dash written by a model is stored as a JSON escape sequence, which gives the same text when read. Removed fields: logs, process times, memory readings, internal folders.

## `data/sounds.tsv`

One line per clean clip: duration, way of creating (`seule`: alone, `groupe`: in a group), place in the group, cut points in seconds, fingerprints of the final clip and of the file received from the generator.

## `data/memory/*.jsonl`

One line per run: name and fingerprint of the original record, then the light record. Values are in bytes. `empreinte` is the physical footprint, `pic` a peak, `rss` the resident set size. `recuperable_octets` is the memory marked "Reclaimable" by Apple's `footprint` tool.

Removed: the hundreds of readings behind each median, full system reports, process numbers and dictated texts. The medians can therefore not be computed again from this folder. Everything after them can. Interrupted and failed runs are kept.

## Other files

- `data/ecritures-oubliees.json`: correct spellings missing from the frozen list, used only in the column "With 8 forgotten spellings".
- `data/integrite-phase-b.txt`: counts made before the results were opened.
- `frozen/petit-jeu/plan-*.jsonl`: list of clips to transcribe. `cle`: identifier, `voix`: voice, `principal`: counts in the main result.

## Words used in the result files

| French | English |
|---|---|
| `taux`, `bas`, `haut` | rate, lower end, upper end of the 95% interval |
| `ecart` | difference in points |
| `depart`, `choix`, `repere` | starting model, model kept, reference model |
| `principale`, `stricte`, `sans nombres` | main rule, strict rule, without number sentences |
| `sans sons signalés` | without flagged clips |
| `à égalité` | not worse by 2 points or more |
| `écart net`, `non prouvé` | clear difference, not proven |
| `p_corrigee` | p-value after the Holm correction |
| `manque` | missing lines |

## Fingerprints

- `checksums/SHA256SUMS`: every file of this folder, except the status file and the list itself.
- `checksums/originals.tsv`: for each copied file, the sha256 of the original and of the published copy, before compression. `verbatim`: identical. `text`: private paths, first name and internal ticket numbers replaced, and "agent" written "outil automatique" (automatic tool). `fields`: only some fields kept. The rules are in `tools/clean.py`. In `deviations/ECARTS.md`, notes on organisation were also removed by hand, as said at the top of that file.
- `checksums/tested-files/`: tested models and programs.

18 of the 20 frozen files are identical to the originals. The two plans had a private folder in each line: this was removed, and `verify.py` rebuilds both plans from the frozen sentences. **For a cleaned file, you cannot check the fingerprint of the original yourself.** You have to trust it, or ask the author.
