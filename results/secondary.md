# Secondary analyses B1 to B8

Written by tools/make_tables.py from results/json. Status of these results: see [RESULTS_STATUS.md](../RESULTS_STATUS.md).

All speech is synthetic. Do not compare languages with each other.

Declared before the results were opened. None changes a decision. Definitions: [deviations](../deviations/DEVIATIONS.en.md).

| Language | Reference | Difference | B1: holds at 1 point (both references) | B2: errors start / reference, ratio | B3: after Holm | B5: decision on 96 sentences | B6: decision without flagged clips | B7: sign test, uncorrected | B8: difference without names |
|---|---|---|---|---|---|---|---|---|---|
| French | Whisper Large V3 Turbo | +0.00 [-0.72, +0.71] | yes | 14 / 14: 1.00 [0.40, 2.33] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 7 vs 9, p 0.804 | +0.07 [-0.71, +0.86] |
| French | Parakeet Ultra | +0.00 [-0.58, +0.63] | yes | 14 / 14: 1.00 [0.45, 2.00] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 6 vs 8, p 0.791 | +0.36 [-0.21, +0.99] |
| English | Whisper Large V3 Turbo | -0.07 [-0.68, +0.54] | yes | 9 / 10: 0.90 [0.25, 2.67] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 4 vs 5, p 1.000 | +0.08 [-0.53, +0.69] |
| English | Parakeet Ultra | -0.13 [-0.87, +0.55] | yes | 9 / 11: 0.82 [0.19, 2.50] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 5 vs 7, p 0.774 | +0.08 [-0.67, +0.83] |
| German | Whisper Large V3 Turbo | -0.83 [-1.60, -0.14] | yes | 11 / 23: 0.48 [0.25, 0.85] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 2 vs 7, p 0.180 | -1.01 [-1.86, -0.31] |
| German | Parakeet Ultra | -0.55 [-1.25, +0.07] | yes | 11 / 19: 0.58 [0.28, 1.07] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 4 vs 9, p 0.267 | -0.55 [-1.27, +0.08] |
| Spanish | Whisper Large V3 Turbo | -0.83 [-1.59, -0.27] | yes | 7 / 19: 0.37 [0.16, 0.64] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 0 vs 7, p 0.016 | -0.93 [-1.80, -0.30] |
| Spanish | Parakeet Ultra | -0.14 [-0.55, +0.28] | yes | 7 / 9: 0.78 [0.25, 1.80] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 2 vs 5, p 0.453 | -0.16 [-0.62, +0.32] |
| Italian | Whisper Large V3 Turbo | -0.65 [-1.66, +0.22] | yes | 9 / 18: 0.50 [0.15, 1.40] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 4 vs 6, p 0.754 | -0.57 [-1.70, +0.41] |
| Italian | Parakeet Ultra | +0.00 [-0.50, +0.51] | yes | 9 / 9: 1.00 [0.36, 2.50] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 4 vs 4, p 1.000 | +0.08 [-0.48, +0.65] |
| Dutch | Whisper Large V3 Turbo | -0.61 [-1.89, +0.55] | yes | 21 / 30: 0.70 [0.33, 1.47] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 8 vs 10, p 0.815 | -0.68 [-2.07, +0.53] |
| Dutch | Parakeet Ultra | -1.08 [-2.12, -0.13] | yes | 21 / 37: 0.57 [0.29, 0.94] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 6 vs 18, p 0.023 | -0.68 [-1.76, +0.31] |
| Polish | Whisper Large V3 Turbo | +0.09 [-0.59, +0.79] | yes | 17 / 16: 1.06 [0.62, 1.75] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 8 vs 8, p 1.000 | +0.00 [-0.69, +0.77] |
| Polish | Parakeet Ultra | -0.69 [-1.78, +0.35] | yes | 17 / 25: 0.68 [0.33, 1.25] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 8 vs 13, p 0.383 | -0.59 [-1.75, +0.58] |
| Brazilian Portuguese | Whisper Large V3 Turbo | -1.16 [-2.34, -0.20] | yes | 15 / 32: 0.47 [0.25, 0.86] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 4 vs 11, p 0.118 | -1.24 [-2.56, -0.16] |
| Brazilian Portuguese | Parakeet Ultra | -0.07 [-0.48, +0.41] | yes | 15 / 16: 0.94 [0.60, 1.50] | H1 passes | Cohere Transcribe 2.0 Nano, same | Cohere Transcribe 2.0 Nano, same | 3 vs 5, p 0.727 | +0.08 [-0.37, +0.55] |
| Russian | Whisper Large V3 Turbo | -1.41 [-2.80, -0.18] | yes | 5 / 21: 0.24 [0.04, 0.77] | H2 passes, H3 passes | GigaAM v4, same | GigaAM v4, same | 4 vs 10, p 0.180 | -1.50 [-3.10, -0.10] |
| Russian | Parakeet Ultra | -0.44 [-1.17, +0.26] | yes | 5 / 10: 0.50 [0.08, 1.50] | H2 passes, H3 passes | GigaAM v4, same | GigaAM v4, same | 4 vs 9, p 0.267 | -0.30 [-1.10, +0.49] |
| Ukrainian | Whisper Large V3 Turbo | -2.50 [-4.18, -0.91] | yes | 29 / 57: 0.51 [0.30, 0.78] | H3 passes | Parakeet Ultra, same | Parakeet Ultra, same | 10 vs 23, p 0.035 | -2.03 [-3.73, -0.41] |

## B4: difference by voice, no test

| Language | Reference | F1 | H1 | F2 | H2 |
|---|---|---|---|---|---|
| French | Whisper Large V3 Turbo | -1.56 | +0.25 | +1.28 | +0.00 |
| French | Parakeet Ultra | -0.26 | +0.00 | +0.77 | -0.51 |
| English | Whisper Large V3 Turbo | +0.27 | +0.00 | +0.00 | -0.54 |
| English | Parakeet Ultra | +0.00 | +0.00 | +0.00 | -0.54 |
| German | Whisper Large V3 Turbo | -0.27 | +0.00 | -2.47 | -0.56 |
| German | Parakeet Ultra | +0.00 | -0.28 | -0.55 | -1.40 |
| Spanish | Whisper Large V3 Turbo | -1.11 | +0.00 | -0.58 | -1.61 |
| Spanish | Parakeet Ultra | +0.83 | -1.07 | +0.00 | -0.27 |
| Italian | Whisper Large V3 Turbo | +0.00 | -0.85 | -1.15 | -0.58 |
| Italian | Parakeet Ultra | -0.29 | +0.00 | -0.57 | +0.87 |
| Dutch | Whisper Large V3 Turbo | -0.27 | +0.80 | -2.43 | -0.54 |
| Dutch | Parakeet Ultra | +0.27 | -0.27 | -1.62 | -2.70 |
| Polish | Whisper Large V3 Turbo | +2.06 | -1.37 | +0.00 | -0.34 |
| Polish | Parakeet Ultra | +0.00 | -0.69 | -1.05 | -1.02 |
| Brazilian Portuguese | Whisper Large V3 Turbo | -0.55 | -3.77 | +0.00 | -0.26 |
| Brazilian Portuguese | Parakeet Ultra | +0.27 | -0.27 | -0.58 | +0.26 |
| Russian | Whisper Large V3 Turbo | -4.30 | -0.35 | -1.74 | +0.71 |
| Russian | Parakeet Ultra | -1.43 | -0.69 | +0.00 | +0.35 |
| Ukrainian | Whisper Large V3 Turbo | -2.18 | -4.23 | -2.13 | -1.42 |
