# Single-piece test, in French

Exploratory. The same recordings, decoded by pieces and in a single piece, in a trial version of the app. 1 recording longer than 30 seconds is left out, as fixed in advance.

The common rule erases text in parentheses and the `<unk>` mark: a flaw found after the results. The adapted rule does not erase them. **It was added after the results and decides nothing.**

## Main rule

| Model | By pieces | Single piece | Difference in points | Better | Worse |
|---|---|---|---|---|---|
| Cohere Transcribe 2.0 Nano | 6.06 (5.43 to 6.71) | 4.07 (3.55 to 4.60) | -1.99 (-2.35 to -1.64) | 226 | 41 |
| Parakeet Ultra | 6.29 (5.69 to 6.91) | 4.42 (3.80 to 5.11) | -1.87 (-2.38 to -1.27) | 255 | 65 |
| Whisper Large V3 Turbo | 8.12 (7.34 to 8.91) | 5.25 (4.58 to 5.98) | -2.86 (-3.43 to -2.24) | 267 | 52 |

| Pair | By pieces | Single piece |
|---|---|---|
| Cohere Transcribe 2.0 Nano minus Parakeet Ultra | -0.22 (-0.61 to +0.17) | -0.35 (-0.90 to +0.13) |
| Cohere Transcribe 2.0 Nano minus Whisper Large V3 Turbo | -2.05 (-2.59 to -1.52) | -1.18 (-1.72 to -0.69) |
| Parakeet Ultra minus Whisper Large V3 Turbo | -1.83 (-2.38 to -1.29) | -0.83 (-1.49 to -0.15) |

## Common rule, as planned

| Model | By pieces | Single piece | Difference in points | Better | Worse |
|---|---|---|---|---|---|
| Cohere Transcribe 2.0 Nano | 6.95 (6.25 to 7.67) | 5.27 (4.59 to 6.02) | -1.68 (-2.15 to -1.17) | 224 | 60 |
| Parakeet Ultra | 7.43 (6.71 to 8.17) | 4.60 (4.06 to 5.16) | -2.83 (-3.30 to -2.38) | 284 | 51 |
| Whisper Large V3 Turbo | 8.89 (8.05 to 9.74) | 6.07 (5.32 to 6.88) | -2.82 (-3.40 to -2.19) | 268 | 51 |

| Pair | By pieces | Single piece |
|---|---|---|
| Cohere Transcribe 2.0 Nano minus Parakeet Ultra | -0.48 (-0.92 to -0.03) | +0.68 (+0.15 to +1.24) |
| Cohere Transcribe 2.0 Nano minus Whisper Large V3 Turbo | -1.94 (-2.49 to -1.39) | -0.80 (-1.45 to -0.16) |
| Parakeet Ultra minus Whisper Large V3 Turbo | -1.46 (-2.03 to -0.90) | -1.47 (-2.08 to -0.90) |

## Common rule, adapted after the results

| Model | By pieces | Single piece | Difference in points | Better | Worse |
|---|---|---|---|---|---|
| Cohere Transcribe 2.0 Nano | 6.93 (6.23 to 7.65) | 4.91 (4.29 to 5.56) | -2.02 (-2.42 to -1.64) | 231 | 50 |
| Parakeet Ultra | 7.44 (6.71 to 8.17) | 4.99 (4.34 to 5.69) | -2.45 (-3.04 to -1.80) | 278 | 67 |
| Whisper Large V3 Turbo | 8.89 (8.05 to 9.74) | 6.06 (5.32 to 6.88) | -2.83 (-3.41 to -2.19) | 269 | 51 |

| Pair | By pieces | Single piece |
|---|---|---|
| Cohere Transcribe 2.0 Nano minus Parakeet Ultra | -0.50 (-0.94 to -0.05) | -0.08 (-0.69 to +0.48) |
| Cohere Transcribe 2.0 Nano minus Whisper Large V3 Turbo | -1.96 (-2.51 to -1.40) | -1.15 (-1.74 to -0.62) |
| Parakeet Ultra minus Whisper Large V3 Turbo | -1.46 (-2.03 to -0.89) | -1.08 (-1.80 to -0.34) |
