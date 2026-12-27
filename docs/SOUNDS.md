# How the clips were made

No sound is published. This page gives the recipe, and [data/sounds.tsv](../data/sounds.tsv) gives the fingerprint of each of the 1,640 clean clips. The list of all fingerprints, frozen before the measurements, is [frozen/petit-jeu/sons.sha256](../frozen/petit-jeu/sons.sha256).

The same recipe will not give the same files: the generator is not deterministic, and a voice can be changed or removed by its provider.

## Creation

- Generator: ElevenLabs, model `eleven_v4`, default settings, language code set, one take per sentence, 25 December 2026.
- Short, long and number sentences (C, L, N) and the long texts (D) were created one by one, as well as part of the names (P).
- The other names, and the sentences with English words (A) or varied punctuation (V), were created in groups of 7 to 15 by the same voice. Between two sentences: ` [long pause]` and a blank line. They were then cut on the Mac (`programs/sounds/decouper.py`).
- Read text: the first spelling in each `{...|...}` of the sentence files.

## Processing (`programs/sounds/preparer.py`)

- WAV, mono, 24 kHz, 16 bits. Level of the speech: RMS 0.05. Silence: 0.3 s before, 0.7 s after.
- Two variants of each of the 160 sentences: volume lowered by 30 dB, and pink noise 10 dB below the voice.

## Checks

A program checked format, duration, silence, clipping and level. A transcription service that is not in the study listened to every clip. These checks flag, they never remove: 25 clips are flagged in [signales.json](../frozen/petit-jeu/signales.json), all were kept and measured, and results without them are published too.

## Voices

Two women (F1, F2) and two men (H1, H2) per language, chosen before hearing or measuring any clip. Professional library voices marked as native speakers. The native origin comes from the voice page and was not checked. Names are in [voix.json](../frozen/petit-jeu/voix.json).

| Language | Label | Voice identifier | Gender | Accent |
|---|---|---|---|---|
| French | F1 | `YxrwjAKoUKULGd0g8K9Y` | woman | fr-standard |
| French | H1 | `AfbuxQ9DVtS4azaxN1W7` | man | fr-parisian |
| French | F2 | `d3AXX0BlgJHYFCuH9X88` | woman | fr-standard |
| French | H2 | `EIe4oLyymVX7lKVYli9m` | man | fr-parisian |
| English | F1 | `jqcCZkN6Knx8BJ5TBdYR` | woman | en-american |
| English | H1 | `s3TPKV1kjDlVtZbl4Ksh` | man | en-american |
| English | F2 | `EST9Ui6982FZPSi7gCHi` | woman | en-american |
| English | H2 | `7EzWGsX10sAS4c9m9cPf` | man | en-american |
| German | F1 | `zKHQdbB8oaQ7roNTiDTK` | woman | de-standard |
| German | H1 | `TUKJhQmz3RPYBNAgC5A1` | man | de-standard |
| German | F2 | `8wPhfH9uUzEMHTmRkoAR` | woman | de-standard |
| German | H2 | `rDmv3mOhK6TnhYWckFaD` | man | de-standard |
| Spanish | F1 | `1eHrpOW5l98cxiSRjbzJ` | woman | es-peninsular |
| Spanish | H1 | `t9LRTh3y1ioN00e9wsNh` | man | es-peninsular |
| Spanish | F2 | `ERYLdjEaddaiN9sDjaMX` | woman | es-peninsular |
| Spanish | H2 | `851ejYcv2BoNPjrkw93G` | man | es-peninsular |
| Italian | F1 | `MuTiG4dbrEGYEy3XP4iP` | woman | it-standard |
| Italian | H1 | `CITWdMEsnRduEUkNWXQv` | man | it-standard |
| Italian | F2 | `QITiGyM4owEZrBEf0QV8` | woman | it-standard |
| Italian | H2 | `covxL85MSd0uUrktE45z` | man | it-standard |
| Dutch | F1 | `OlBRrVAItyi00MuGMbna` | woman | nl-standard |
| Dutch | H1 | `60CwgZt94Yf7yYIXMDDe` | man | nl-standard |
| Dutch | F2 | `8B6lPskx1bcErhNkFdqo` | woman | nl-standard |
| Dutch | H2 | `vjeU1L5RIGPyrwuboFwz` | man | nl-standard |
| Polish | F1 | `8EWWaNTDrqObI22Gvo1q` | woman | pl-standard |
| Polish | H1 | `4vbMkg7ssABMdO4dMh9i` | man | pl-standard |
| Polish | F2 | `F9eb9uZYeJuHuO7Uvs1R` | woman | pl-standard |
| Polish | H2 | `Tq9w09mAjuFKRAZRcBR5` | man | pl-standard |
| Brazilian Portuguese | F1 | `KHmfNHtEjHhLK9eER20w` | woman | pt-brazilian |
| Brazilian Portuguese | H1 | `IKpiSijWzlhOL6uX83EH` | man | pt-brazilian |
| Brazilian Portuguese | F2 | `ORgG8rwdAiMYRug8RJwR` | woman | pt-brazilian |
| Brazilian Portuguese | H2 | `lvkgCBi6spByiTZMPJEK` | man | pt-brazilian |
| Russian | F1 | `7G0NvIkWRnU0Dqjgz13p` | woman | ru-standard |
| Russian | H1 | `HcaxAsrhw4ByUo4CBCBN` | man | ru-moscow |
| Russian | F2 | `t6lBrEl93uCiLR1Lgm8v` | woman | ru-standard |
| Russian | H2 | `zWSsRd3J6WyZFl12aGMB` | man | ru-saint-petersburg |
| Ukrainian | F1 | `X1WtgMmQUBwtiAPn4j1P` | woman | uk-kiev |
| Ukrainian | H1 | `zCW9T5OJ4bUQxldhLWUA` | man | uk-standard |
| Ukrainian | F2 | `5erHrdsmUNM63rFLhYiV` | woman | uk-standard |
| Ukrainian | H2 | `0CH1jv2shWMGGZ3uM0rX` | man | uk-standard |
