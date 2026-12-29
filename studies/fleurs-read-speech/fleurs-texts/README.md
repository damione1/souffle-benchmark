# Texts from FLEURS

This folder contains reference texts from FLEURS, by Alexis Conneau, Min Ma, Simran Khanuja, Yu Zhang, Vera Axelrod, Siddharth Dalmia, Jason Riesa, Clara Rivera and Ankur Bapna (2022), https://arxiv.org/abs/2205.12446.

- Source: https://huggingface.co/datasets/google/fleurs, revision `70bb2e84b976b7e960aa89f1c648e09c59f894dd`.
- Licence: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/.
- Changes: only the test part of ten languages is included, and files were reorganised and compressed. The reference texts are unchanged. The audio is not included.
- The sentences come from FLoRes-101, https://arxiv.org/abs/2106.03193.

The model outputs in this folder are transcriptions of FLEURS recordings. The author of this study claims no right on them. The FLEURS authors did not review or endorse this study.

| File | Content | Lines |
|---|---|---|
| `references/*/test.tsv.gz` | the original `test.tsv` file of each language | 7,524 in all |
| `outputs/principal.jsonl.gz` | main result | 39,487 |
| `outputs/niveau-brut.jsonl.gz` | recordings at their original level | 3,969 |
| `outputs/un-seul-morceau-principal.jsonl.gz` | single-piece test: 2,028 in a single piece and 300 by pieces | 2,328 |
| `outputs/un-seul-morceau-controle.jsonl.gz` | check of the trial app before the test | 180 |

One JSON object per line, one line per transcription. The text is exact. In some lines, a long dash written by a model is stored as a JSON escape sequence, which gives the same text when read.
