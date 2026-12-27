# Word error rate on clean clips

Written by tools/make_tables.py from results/json. Status of these results: see [RESULTS_STATUS.md](../RESULTS_STATUS.md).

All speech is synthetic. Do not compare languages with each other.

## Decision by language

Difference in percentage points, starting model minus reference model, with a 95% interval. Negative: fewer errors for the starting model.

| Language | Starting model | Model kept by the rule | Starting model compared with both references | vs Whisper Turbo | vs Parakeet Ultra | Fragile | Veto | Review |
|---|---|---|---|---|---|---|---|---|
| French | Cohere Transcribe 2.0 Nano | Cohere Transcribe 2.0 Nano | not worse by 2 points or more | +0.00 [-0.72, +0.71] | +0.00 [-0.58, +0.63] | no | none | sentences read and clips heard by the author |
| English | Cohere Transcribe 2.0 Nano | Cohere Transcribe 2.0 Nano | not worse by 2 points or more | -0.07 [-0.68, +0.54] | -0.13 [-0.87, +0.55] | no | none | sentences read and clips heard by the author |
| German | Cohere Transcribe 2.0 Nano | Cohere Transcribe 2.0 Nano | not worse by 2 points or more | -0.83 [-1.60, -0.14] | -0.55 [-1.25, +0.07] | no | none | not reviewed by a person |
| Spanish | Cohere Transcribe 2.0 Nano | Cohere Transcribe 2.0 Nano | not worse by 2 points or more | -0.83 [-1.59, -0.27] | -0.14 [-0.55, +0.28] | no | none | not reviewed by a person |
| Italian | Cohere Transcribe 2.0 Nano | Cohere Transcribe 2.0 Nano | not worse by 2 points or more | -0.65 [-1.66, +0.22] | +0.00 [-0.50, +0.51] | no | none | not reviewed by a person |
| Dutch | Cohere Transcribe 2.0 Nano | Cohere Transcribe 2.0 Nano | not worse by 2 points or more | -0.61 [-1.89, +0.55] | -1.08 [-2.12, -0.13] | no | none | not reviewed by a person |
| Polish | Cohere Transcribe 2.0 Nano | Cohere Transcribe 2.0 Nano | not worse by 2 points or more | +0.09 [-0.59, +0.79] | -0.69 [-1.78, +0.35] | no | none | not reviewed by a person |
| Brazilian Portuguese | Cohere Transcribe 2.0 Nano | Cohere Transcribe 2.0 Nano | not worse by 2 points or more | -1.16 [-2.34, -0.20] | -0.07 [-0.48, +0.41] | no | none | not reviewed by a person |
| Russian | GigaAM v4 | GigaAM v4 | not worse by 2 points or more | -1.41 [-2.80, -0.18] | -0.44 [-1.17, +0.26] | no | none | not reviewed by a person |
| Ukrainian | Parakeet Ultra | Parakeet Ultra | not worse by 2 points or more | -2.50 [-4.18, -0.91] | (starting model) | no | none | not reviewed by a person |

## Hypotheses

| Hypothesis | Language | p | p, Holm | Passes (below 0.025) |
|---|---|---|---|---|
| H1 | French | 0.0001 | 0.0008 | yes |
| H1 | English | 0.0001 | 0.0008 | yes |
| H1 | German | 0.0001 | 0.0008 | yes |
| H1 | Spanish | 0.0001 | 0.0008 | yes |
| H1 | Italian | 0.0001 | 0.0008 | yes |
| H1 | Dutch | 0.0001 | 0.0008 | yes |
| H1 | Polish | 0.0001 | 0.0008 | yes |
| H1 | Brazilian Portuguese | 0.0001 | 0.0008 | yes |
| H2 | Russian | 0.0001 | (one language) | yes |
| H3 | Russian | 0.0001 | 0.0002 | yes |
| H3 | Ukrainian | 0.0001 | 0.0002 | yes |

The smallest possible p is 1 in 10,000, so equal values do not mean equal certainty.

## French

Review: sentences read and clips heard by the author.

| Model | Main rule | Word errors | Strict rule | Without number sentences | Without flagged clips | With 8 forgotten spellings | Difference with the start, Holm p |
|---|---|---|---|---|---|---|---|
| Whisper Large V3 Turbo | 0.89% [0.44, 1.46] | 14 of 1567 | 7.21% | 1.08% | 0.84% | 0.83% | +0.00 [-0.71, +0.72], p 1.000 |
| Parakeet Ultra | 0.89% [0.45, 1.36] | 14 of 1567 | 5.36% | 0.92% | 0.78% | 0.89% | +0.00 [-0.63, +0.58], p 1.000 |
| Cohere Transcribe 2.0 Nano (start) | 0.89% [0.38, 1.49] | 14 of 1567 | 3.19% | 1.08% | 0.84% | 0.89% |  |
| Whisper Large V3 Turbo Q5 | 0.96% [0.45, 1.57] | 15 of 1567 | 7.15% | 1.15% | 0.91% | 0.89% | +0.06 [-0.65, +0.82], p 1.000 |
| Kyutai STT 1B | 1.34% [0.82, 1.91] | 21 of 1567 | 7.21% | 1.54% | 1.30% | 1.34% | +0.45 [-0.26, +1.17], p 1.000 |
| Parakeet TDT 0.6B v3 | 1.72% [1.10, 2.37] | 27 of 1567 | 4.21% | 1.69% | 1.62% | 1.66% | +0.83 [+0.19, +1.52], p 0.079 |

## English

Review: sentences read and clips heard by the author.

| Model | Main rule | Word errors | Strict rule | Without number sentences | Without flagged clips | With 8 forgotten spellings | Difference with the start, Holm p |
|---|---|---|---|---|---|---|---|
| Whisper Large V3 Turbo Q5 | 0.54% [0.14, 1.01] | 8 of 1484 | 6.13% | 0.65% | 0.55% | 0.54% | -0.07 [-0.61, +0.47], p 1.000 |
| Cohere Transcribe 2.0 Nano (start) | 0.61% [0.14, 1.15] | 9 of 1484 | 3.10% | 0.73% | 0.48% | 0.61% |  |
| Whisper Large V3 Turbo | 0.67% [0.20, 1.23] | 10 of 1484 | 6.27% | 0.81% | 0.68% | 0.67% | +0.07 [-0.54, +0.68], p 1.000 |
| Parakeet Ultra | 0.74% [0.27, 1.30] | 11 of 1484 | 5.26% | 0.65% | 0.75% | 0.74% | +0.13 [-0.55, +0.87], p 1.000 |
| Kyutai STT 1B | 0.81% [0.27, 1.47] | 12 of 1484 | 5.32% | 0.81% | 0.68% | 0.81% | +0.20 [-0.49, +0.94], p 1.000 |
| Kyutai STT 2.6B | 0.81% [0.14, 1.62] | 12 of 1484 | 3.98% | 0.97% | 0.82% | 0.67% | +0.20 [-0.67, +1.15], p 1.000 |
| Parakeet TDT 0.6B v3 | 1.35% [0.82, 1.91] | 20 of 1484 | 3.10% | 1.46% | 1.36% | 1.35% | +0.74 [+0.07, +1.42], p 0.246 |
| GigaAM v4 | 1.55% [0.73, 2.51] | 23 of 1484 | 7.41% | 1.78% | 1.57% | 1.55% | +0.94 [-0.07, +2.03], p 0.452 |

## German

Review: not reviewed by a person.

| Model | Main rule | Word errors | Strict rule | Without number sentences | Without flagged clips | With 8 forgotten spellings | Difference with the start, Holm p |
|---|---|---|---|---|---|---|---|
| Cohere Transcribe 2.0 Nano (start) | 0.76% [0.34, 1.25] | 11 of 1447 | 3.04% | 0.90% | 0.63% | 0.76% |  |
| Parakeet Ultra | 1.31% [0.69, 2.04] | 19 of 1447 | 4.42% | 1.22% | 1.13% | 1.31% | +0.55 [-0.07, +1.25], p 0.098 |
| Whisper Large V3 Turbo | 1.59% [0.82, 2.48] | 23 of 1447 | 5.04% | 1.87% | 1.48% | 1.59% | +0.83 [+0.14, +1.60], p 0.052 |
| Whisper Large V3 Turbo Q5 | 1.66% [0.84, 2.58] | 24 of 1447 | 5.04% | 1.95% | 1.55% | 1.52% | +0.90 [+0.14, +1.71], p 0.052 |
| Parakeet TDT 0.6B v3 | 2.07% [1.21, 3.03] | 30 of 1447 | 4.77% | 1.79% | 1.90% | 1.94% | +1.31 [+0.61, +2.14], p 0.0004 |

The corrected p-values of Whisper Large V3 Turbo and Q5 are at the limit of 0.05. The first was computed again: it falls on one side or the other depending on the random draws. Draw no conclusion from it. The decision does not depend on it.

## Spanish

Review: not reviewed by a person.

| Model | Main rule | Word errors | Strict rule | Without number sentences | Without flagged clips | With 8 forgotten spellings | Difference with the start, Holm p |
|---|---|---|---|---|---|---|---|
| Cohere Transcribe 2.0 Nano (start) | 0.48% [0.14, 0.95] | 7 of 1453 | 3.17% | 0.58% | 0.48% | 0.48% |  |
| Parakeet Ultra | 0.62% [0.21, 1.08] | 9 of 1453 | 4.40% | 0.58% | 0.62% | 0.62% | +0.14 [-0.28, +0.55], p 0.590 |
| Whisper Large V3 Turbo Q5 | 1.10% [0.48, 1.95] | 16 of 1453 | 6.40% | 1.33% | 1.10% | 1.10% | +0.62 [+0.20, +1.17], p 0.0018 |
| Whisper Large V3 Turbo | 1.31% [0.48, 2.36] | 19 of 1453 | 6.81% | 1.58% | 1.31% | 1.31% | +0.83 [+0.27, +1.59], p 0.0016 |
| Parakeet TDT 0.6B v3 | 1.51% [0.88, 2.25] | 22 of 1453 | 3.37% | 1.33% | 1.51% | 1.51% | +1.03 [+0.41, +1.77], p 0.0018 |

## Italian

Review: not reviewed by a person.

| Model | Main rule | Word errors | Strict rule | Without number sentences | Without flagged clips | With 8 forgotten spellings | Difference with the start, Holm p |
|---|---|---|---|---|---|---|---|
| Parakeet Ultra | 0.65% [0.22, 1.17] | 9 of 1390 | 4.53% | 0.51% | 0.58% | 0.65% | +0.00 [-0.51, +0.50], p 1.000 |
| Cohere Transcribe 2.0 Nano (start) | 0.65% [0.21, 1.23] | 9 of 1390 | 3.02% | 0.77% | 0.58% | 0.65% |  |
| Whisper Large V3 Turbo | 1.29% [0.43, 2.31] | 18 of 1390 | 5.40% | 1.28% | 1.31% | 1.29% | +0.65 [-0.22, +1.66], p 0.587 |
| Whisper Large V3 Turbo Q5 | 1.29% [0.43, 2.31] | 18 of 1390 | 5.40% | 1.28% | 1.31% | 1.29% | +0.65 [-0.22, +1.66], p 0.587 |
| Parakeet TDT 0.6B v3 | 1.44% [0.78, 2.20] | 20 of 1390 | 4.24% | 1.19% | 1.31% | 1.44% | +0.79 [+0.07, +1.57], p 0.140 |

## Dutch

Review: not reviewed by a person.

| Model | Main rule | Word errors | Strict rule | Without number sentences | Without flagged clips | With 8 forgotten spellings | Difference with the start, Holm p |
|---|---|---|---|---|---|---|---|
| Cohere Transcribe 2.0 Nano (start) | 1.42% [0.68, 2.25] | 21 of 1479 | 3.85% | 1.60% | 1.44% | 1.42% |  |
| Whisper Large V3 Turbo Q5 | 1.76% [0.87, 2.78] | 26 of 1479 | 5.48% | 2.08% | 1.71% | 1.76% | +0.34 [-0.68, +1.37], p 0.729 |
| Whisper Large V3 Turbo | 2.03% [0.96, 3.29] | 30 of 1479 | 5.88% | 2.00% | 1.99% | 2.03% | +0.61 [-0.55, +1.89], p 0.729 |
| Parakeet Ultra | 2.50% [1.57, 3.53] | 37 of 1479 | 5.00% | 2.64% | 2.54% | 2.50% | +1.08 [+0.13, +2.12], p 0.109 |
| Parakeet TDT 0.6B v3 | 3.38% [2.39, 4.47] | 50 of 1479 | 5.61% | 3.35% | 3.36% | 3.38% | +1.96 [+1.02, +2.98], p 0.0004 |

## Polish

Review: not reviewed by a person.

| Model | Main rule | Word errors | Strict rule | Without number sentences | Without flagged clips | With 8 forgotten spellings | Difference with the start, Holm p |
|---|---|---|---|---|---|---|---|
| Whisper Large V3 Turbo Q5 | 1.29% [0.69, 1.95] | 15 of 1161 | 8.10% | 1.46% | 1.15% | 1.29% | -0.17 [-0.86, +0.44], p 1.000 |
| Whisper Large V3 Turbo | 1.38% [0.77, 2.05] | 16 of 1161 | 8.10% | 1.56% | 1.24% | 1.38% | -0.09 [-0.79, +0.59], p 1.000 |
| Cohere Transcribe 2.0 Nano (start) | 1.46% [0.70, 2.30] | 17 of 1161 | 4.22% | 1.67% | 1.24% | 1.46% |  |
| Parakeet Ultra | 2.15% [1.28, 3.14] | 25 of 1161 | 7.41% | 2.09% | 1.86% | 2.15% | +0.69 [-0.35, +1.78], p 0.722 |
| Parakeet TDT 0.6B v3 | 3.19% [2.04, 4.52] | 37 of 1161 | 6.89% | 3.02% | 2.93% | 3.19% | +1.72 [+0.52, +3.04], p 0.015 |

## Brazilian Portuguese

Review: not reviewed by a person.

| Model | Main rule | Word errors | Strict rule | Without number sentences | Without flagged clips | With 8 forgotten spellings | Difference with the start, Holm p |
|---|---|---|---|---|---|---|---|
| Cohere Transcribe 2.0 Nano (start) | 1.02% [0.53, 1.63] | 15 of 1468 | 4.84% | 1.25% | 0.78% | 1.02% |  |
| Parakeet Ultra | 1.09% [0.56, 1.68] | 16 of 1468 | 7.22% | 1.25% | 0.78% | 1.09% | +0.07 [-0.41, +0.48], p 0.874 |
| Whisper Large V3 Turbo Q5 | 2.11% [1.18, 3.20] | 31 of 1468 | 8.72% | 2.33% | 1.91% | 2.04% | +1.09 [+0.33, +1.98], p 0.012 |
| Parakeet TDT 0.6B v3 | 2.11% [1.34, 2.99] | 31 of 1468 | 8.45% | 2.33% | 1.84% | 2.04% | +1.09 [+0.34, +1.88], p 0.012 |
| Whisper Large V3 Turbo | 2.18% [1.13, 3.49] | 32 of 1468 | 8.79% | 2.24% | 1.98% | 2.11% | +1.16 [+0.20, +2.34], p 0.036 |

## Russian

Review: not reviewed by a person.

| Model | Main rule | Word errors | Strict rule | Without number sentences | Without flagged clips | With 8 forgotten spellings | Difference with the start, Holm p |
|---|---|---|---|---|---|---|---|
| GigaAM v4 (start) | 0.44% [0.09, 0.95] | 5 of 1138 | 7.91% | 0.21% | 0.44% | 0.35% |  |
| Parakeet Ultra | 0.88% [0.35, 1.50] | 10 of 1138 | 3.78% | 0.96% | 0.88% | 0.88% | +0.44 [-0.26, +1.17], p 0.280 |
| Parakeet TDT 0.6B v3 | 1.58% [0.85, 2.43] | 18 of 1138 | 3.43% | 1.60% | 1.58% | 1.58% | +1.14 [+0.26, +2.10], p 0.066 |
| Whisper Large V3 Turbo | 1.85% [0.70, 3.20] | 21 of 1138 | 8.52% | 2.13% | 1.85% | 1.76% | +1.41 [+0.18, +2.80], p 0.070 |
| Whisper Large V3 Turbo Q5 | 1.85% [0.70, 3.21] | 21 of 1138 | 8.35% | 2.13% | 1.85% | 1.76% | +1.41 [+0.18, +2.80], p 0.070 |

The choice depends on the scoring rule. With the strict rule, which counts numbers written in digits as wrong and does not decide, Parakeet Ultra would replace GigaAM ([second computation](../verification/REPORT.en.md)).

## Ukrainian

Review: not reviewed by a person.

| Model | Main rule | Word errors | Strict rule | Without number sentences | Without flagged clips | With 8 forgotten spellings | Difference with the start, Holm p |
|---|---|---|---|---|---|---|---|
| Parakeet Ultra (start) | 2.58% [1.51, 3.85] | 29 of 1122 | 6.86% | 2.81% | 2.44% | 2.58% |  |
| Parakeet TDT 0.6B v3 | 3.74% [2.24, 5.57] | 42 of 1122 | 4.72% | 3.90% | 3.61% | 3.74% | +1.16 [+0.00, +2.49], p 0.061 |
| Whisper Large V3 Turbo Q5 | 4.99% [3.52, 6.59] | 56 of 1122 | 11.59% | 5.84% | 4.87% | 4.99% | +2.41 [+0.88, +4.06], p 0.0060 |
| Whisper Large V3 Turbo | 5.08% [3.55, 6.78] | 57 of 1122 | 11.59% | 5.95% | 4.96% | 5.08% | +2.50 [+0.91, +4.18], p 0.0060 |

Only the main rule decides. The strict rule accepts one spelling and counts a number written in digits as wrong. The forgotten spellings were judged by an automated tool that did not see model names, after the results were opened, not by a person.
