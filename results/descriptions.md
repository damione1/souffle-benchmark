# Descriptions: low volume, noise, language setting, added words

Written by tools/make_tables.py from results/json. Status of these results: see [RESULTS_STATUS.md](../RESULTS_STATUS.md).

All speech is synthetic. Do not compare languages with each other.

Descriptions only. No effect on any decision. The scripts were written after the results were opened.

## Low volume (-30 dB) and pink noise (10 dB below the voice)

| Language | Model | Clean | Low volume (minus clean) | Noise (minus clean) | Empty outputs, low volume | Empty outputs, noise |
|---|---|---|---|---|---|---|
| French | Whisper Large V3 Turbo | 0.89% | 10.34% (+9.44 [+7.22, +11.80]) | 1.02% (+0.13 [-0.51, +0.76]) | 1 | 0 |
| French | Whisper Large V3 Turbo Q5 | 0.96% | 10.40% (+9.44 [+7.16, +11.84]) | 0.89% (-0.06 [-0.71, +0.51]) | 1 | 0 |
| French | Parakeet Ultra | 0.89% | 2.43% (+1.53 [+0.83, +2.29]) | 0.89% (+0.00 [-0.39, +0.45]) | 0 | 0 |
| French | Parakeet TDT 0.6B v3 | 1.72% | 2.87% (+1.15 [+0.32, +1.98]) | 1.47% (-0.26 [-0.91, +0.45]) | 0 | 0 |
| French | Cohere Transcribe 2.0 Nano | 0.89% | 1.47% (+0.57 [-0.19, +1.38]) | 0.45% (-0.45 [-0.97, +0.00]) | 0 | 0 |
| French | Kyutai STT 1B | 1.34% | 2.11% (+0.77 [+0.13, +1.49]) | 1.72% (+0.38 [-0.19, +1.02]) | 0 | 0 |
| English | Whisper Large V3 Turbo | 0.67% | 11.79% (+11.12 [+8.04, +14.43]) | 0.20% (-0.47 [-0.94, -0.13]) | 3 | 0 |
| English | Whisper Large V3 Turbo Q5 | 0.54% | 11.66% (+11.12 [+8.07, +14.46]) | 0.20% (-0.34 [-0.68, -0.07]) | 4 | 0 |
| English | Parakeet Ultra | 0.74% | 0.94% (+0.20 [-0.41, +0.86]) | 0.47% (-0.27 [-0.67, +0.07]) | 0 | 0 |
| English | Parakeet TDT 0.6B v3 | 1.35% | 3.17% (+1.82 [+0.40, +3.44]) | 0.47% (-0.88 [-1.43, -0.27]) | 0 | 0 |
| English | Cohere Transcribe 2.0 Nano | 0.61% | 0.47% (-0.13 [-0.82, +0.54]) | 0.27% (-0.34 [-0.95, +0.26]) | 0 | 0 |
| English | GigaAM v4 | 1.55% | 1.55% (+0.00 [-0.40, +0.40]) | 0.94% (-0.61 [-1.36, +0.07]) | 0 | 0 |
| English | Kyutai STT 1B | 0.81% | 1.08% (+0.27 [+0.00, +0.61]) | 1.28% (+0.47 [-0.07, +1.13]) | 0 | 0 |
| English | Kyutai STT 2.6B | 0.81% | 3.23% (+2.43 [+1.56, +3.39]) | 1.48% (+0.67 [+0.20, +1.29]) | 0 | 0 |
| German | Whisper Large V3 Turbo | 1.59% | 7.19% (+5.60 [+3.41, +8.08]) | 1.59% (+0.00 [-1.17, +1.04]) | 1 | 0 |
| German | Whisper Large V3 Turbo Q5 | 1.66% | 7.26% (+5.60 [+3.39, +8.05]) | 2.00% (+0.35 [-0.90, +1.50]) | 1 | 0 |
| German | Parakeet Ultra | 1.31% | 1.66% (+0.35 [-0.27, +1.03]) | 2.07% (+0.76 [+0.07, +1.52]) | 0 | 0 |
| German | Parakeet TDT 0.6B v3 | 2.07% | 1.87% (-0.21 [-1.02, +0.54]) | 2.21% (+0.14 [-0.69, +0.95]) | 0 | 0 |
| German | Cohere Transcribe 2.0 Nano | 0.76% | 0.83% (+0.07 [-0.21, +0.35]) | 0.97% (+0.21 [-0.21, +0.64]) | 0 | 0 |
| Spanish | Whisper Large V3 Turbo | 1.31% | 12.73% (+11.42 [+8.31, +14.68]) | 0.76% (-0.55 [-1.83, +0.69]) | 5 | 0 |
| Spanish | Whisper Large V3 Turbo Q5 | 1.10% | 12.59% (+11.49 [+8.49, +14.69]) | 0.83% (-0.28 [-1.38, +0.85]) | 5 | 0 |
| Spanish | Parakeet Ultra | 0.62% | 1.24% (+0.62 [+0.00, +1.28]) | 0.55% (-0.07 [-0.69, +0.56]) | 0 | 0 |
| Spanish | Parakeet TDT 0.6B v3 | 1.51% | 2.82% (+1.31 [-0.62, +3.92]) | 0.41% (-1.10 [-1.86, -0.41]) | 0 | 0 |
| Spanish | Cohere Transcribe 2.0 Nano | 0.48% | 0.62% (+0.14 [-0.34, +0.61]) | 0.14% (-0.34 [-0.83, +0.07]) | 0 | 0 |
| Italian | Whisper Large V3 Turbo | 1.29% | 6.19% (+4.89 [+2.96, +6.90]) | 1.37% (+0.07 [-0.91, +1.03]) | 1 | 0 |
| Italian | Whisper Large V3 Turbo Q5 | 1.29% | 6.33% (+5.04 [+3.10, +7.03]) | 1.37% (+0.07 [-0.93, +1.06]) | 1 | 0 |
| Italian | Parakeet Ultra | 0.65% | 2.59% (+1.94 [+1.14, +2.84]) | 1.01% (+0.36 [-0.21, +1.00]) | 0 | 0 |
| Italian | Parakeet TDT 0.6B v3 | 1.44% | 2.59% (+1.15 [+0.28, +2.03]) | 1.08% (-0.36 [-1.16, +0.43]) | 0 | 0 |
| Italian | Cohere Transcribe 2.0 Nano | 0.65% | 1.58% (+0.94 [+0.22, +1.77]) | 0.79% (+0.14 [-0.57, +0.86]) | 0 | 0 |
| Dutch | Whisper Large V3 Turbo | 2.03% | 14.60% (+12.58 [+9.41, +15.98]) | 3.58% (+1.56 [-0.47, +4.23]) | 1 | 0 |
| Dutch | Whisper Large V3 Turbo Q5 | 1.76% | 14.94% (+13.18 [+10.01, +16.60]) | 3.18% (+1.42 [-0.20, +3.83]) | 2 | 0 |
| Dutch | Parakeet Ultra | 2.50% | 3.52% (+1.01 [+0.21, +1.80]) | 2.50% (+0.00 [-0.74, +0.73]) | 0 | 0 |
| Dutch | Parakeet TDT 0.6B v3 | 3.38% | 4.67% (+1.28 [+0.27, +2.34]) | 2.37% (-1.01 [-1.82, -0.20]) | 0 | 0 |
| Dutch | Cohere Transcribe 2.0 Nano | 1.42% | 1.69% (+0.27 [-0.61, +1.15]) | 1.42% (+0.00 [-0.75, +0.73]) | 0 | 0 |
| Polish | Whisper Large V3 Turbo | 1.38% | 13.01% (+11.63 [+8.47, +15.10]) | 2.15% (+0.78 [-0.09, +1.73]) | 3 | 0 |
| Polish | Whisper Large V3 Turbo Q5 | 1.29% | 13.35% (+12.06 [+8.65, +16.00]) | 2.58% (+1.29 [+0.26, +2.44]) | 3 | 0 |
| Polish | Parakeet Ultra | 2.15% | 3.88% (+1.72 [+0.69, +2.79]) | 2.76% (+0.60 [-0.08, +1.29]) | 0 | 0 |
| Polish | Parakeet TDT 0.6B v3 | 3.19% | 5.08% (+1.89 [+0.43, +3.36]) | 3.10% (-0.09 [-1.49, +1.14]) | 0 | 0 |
| Polish | Cohere Transcribe 2.0 Nano | 1.46% | 2.67% (+1.21 [+0.26, +2.17]) | 1.89% (+0.43 [-0.35, +1.25]) | 0 | 0 |
| Brazilian Portuguese | Whisper Large V3 Turbo | 2.18% | 11.78% (+9.60 [+6.45, +13.06]) | 1.84% (-0.34 [-1.31, +0.61]) | 1 | 0 |
| Brazilian Portuguese | Whisper Large V3 Turbo Q5 | 2.11% | 12.33% (+10.22 [+6.82, +13.86]) | 1.70% (-0.41 [-1.19, +0.34]) | 1 | 0 |
| Brazilian Portuguese | Parakeet Ultra | 1.09% | 1.50% (+0.41 [+0.00, +0.88]) | 1.91% (+0.82 [+0.20, +1.59]) | 0 | 0 |
| Brazilian Portuguese | Parakeet TDT 0.6B v3 | 2.11% | 2.11% (+0.00 [-0.82, +0.75]) | 1.57% (-0.54 [-1.30, +0.20]) | 0 | 0 |
| Brazilian Portuguese | Cohere Transcribe 2.0 Nano | 1.02% | 1.02% (+0.00 [-0.41, +0.34]) | 0.95% (-0.07 [-0.55, +0.35]) | 0 | 0 |
| Russian | Whisper Large V3 Turbo | 1.85% | 13.44% (+11.60 [+8.53, +14.85]) | 1.49% (-0.35 [-1.51, +0.80]) | 1 | 0 |
| Russian | Whisper Large V3 Turbo Q5 | 1.85% | 13.09% (+11.25 [+8.14, +14.53]) | 1.67% (-0.18 [-1.39, +1.05]) | 1 | 0 |
| Russian | Parakeet Ultra | 0.88% | 3.34% (+2.46 [+1.33, +3.80]) | 2.90% (+2.02 [+0.97, +3.16]) | 0 | 0 |
| Russian | Parakeet TDT 0.6B v3 | 1.58% | 2.81% (+1.23 [+0.00, +2.65]) | 2.11% (+0.53 [-0.61, +1.69]) | 0 | 0 |
| Russian | GigaAM v4 | 0.44% | 0.26% (-0.18 [-0.54, +0.00]) | 0.53% (+0.09 [-0.44, +0.60]) | 0 | 0 |
| Ukrainian | Whisper Large V3 Turbo | 5.08% | 19.52% (+14.44 [+10.60, +18.51]) | 9.89% (+4.81 [+2.71, +7.06]) | 3 | 0 |
| Ukrainian | Whisper Large V3 Turbo Q5 | 4.99% | 19.96% (+14.97 [+10.84, +19.44]) | 9.98% (+4.99 [+2.70, +7.44]) | 2 | 0 |
| Ukrainian | Parakeet Ultra | 2.58% | 5.08% (+2.50 [+0.89, +4.27]) | 4.55% (+1.96 [+0.36, +3.81]) | 0 | 0 |
| Ukrainian | Parakeet TDT 0.6B v3 | 3.74% | 4.81% (+1.07 [-1.05, +3.04]) | 5.53% (+1.78 [-0.36, +4.08]) | 0 | 0 |

The app raises quiet speech for some engines and not for Whisper, so a weak result at low volume may come from the app and not from the model.

## Automatic language detection against a set language

| Model | Language | Automatic | Set | Automatic minus set | Same, 32 short sentences |
|---|---|---|---|---|---|
| Cohere Transcribe 2.0 Nano | French | 0.89% | 0.89% | +0.00 [-0.38, +0.32] | +0.00 [+0.00, +0.00] |
| Cohere Transcribe 2.0 Nano | English | 0.61% | 0.67% | -0.07 [-0.21, +0.00] | +0.00 [+0.00, +0.00] |
| Cohere Transcribe 2.0 Nano | German | 0.76% | 0.76% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Cohere Transcribe 2.0 Nano | Spanish | 0.48% | 0.34% | +0.14 [-0.14, +0.42] | +0.00 [+0.00, +0.00] |
| Cohere Transcribe 2.0 Nano | Italian | 0.65% | 0.50% | +0.14 [-0.14, +0.43] | +0.00 [+0.00, +0.00] |
| Cohere Transcribe 2.0 Nano | Dutch | 1.42% | 1.42% | +0.00 [-0.61, +0.62] | +0.00 [+0.00, +0.00] |
| Cohere Transcribe 2.0 Nano | Polish | 1.46% | 1.46% | +0.00 [-0.35, +0.44] | +0.00 [+0.00, +0.00] |
| Cohere Transcribe 2.0 Nano | Brazilian Portuguese | 1.02% | 0.89% | +0.14 [+0.00, +0.42] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo | French | 0.89% | 0.89% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo | English | 0.61% | 0.61% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo | German | 1.59% | 1.59% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo | Spanish | 1.31% | 1.31% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo | Italian | 1.29% | 1.29% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo | Dutch | 2.03% | 1.22% | +0.81 [+0.00, +1.81] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo | Polish | 1.38% | 1.38% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo | Brazilian Portuguese | 2.04% | 2.04% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo | Russian | 1.85% | 1.85% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo | Ukrainian | 4.90% | 4.28% | +0.62 [+0.00, +1.53] | +0.83 [+0.00, +2.73] |
| Whisper Large V3 Turbo Q5 | French | 0.96% | 0.96% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo Q5 | English | 0.47% | 0.47% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo Q5 | German | 1.66% | 1.66% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo Q5 | Spanish | 1.10% | 1.10% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo Q5 | Italian | 1.29% | 1.29% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo Q5 | Dutch | 1.76% | 1.28% | +0.47 [+0.00, +1.20] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo Q5 | Polish | 1.29% | 1.29% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo Q5 | Brazilian Portuguese | 2.11% | 2.11% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo Q5 | Russian | 1.85% | 1.85% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| Whisper Large V3 Turbo Q5 | Ukrainian | 4.81% | 4.10% | +0.71 [+0.09, +1.52] | +2.50 [+0.00, +6.67] |

## English without P15 and P19

The author heard a noise at the start of these two clips. They stay in the main result. Without them (158 sentences): Whisper Large V3 Turbo 0.68%, Whisper Large V3 Turbo Q5 0.54%, Parakeet Ultra 0.75%, Parakeet TDT 0.6B v3 1.36%, Cohere Transcribe 2.0 Nano 0.61%, GigaAM v4 1.57%, Kyutai STT 1B 0.68%, Kyutai STT 2.6B 0.82%. Decision: Cohere Transcribe 2.0 Nano, not worse by 2 points or more.

## Correct sentences followed by words that were never said

| Model | Clean | Low volume | Noise |
|---|---|---|---|
| Whisper Large V3 Turbo | 45 | 0 | 14 |
| Whisper Large V3 Turbo Q5 | 44 | 0 | 13 |
| Parakeet Ultra | 17 | 0 | 7 |
| Parakeet TDT 0.6B v3 | 70 | 0 | 9 |
| Cohere Transcribe 2.0 Nano | 25 | 0 | 7 |
| GigaAM v4 | 0 | 0 | 0 |
| Kyutai STT 1B | 0 | 0 | 0 |
| Kyutai STT 2.6B | 0 | 0 | 0 |

Counts of sentences, not rates. The number of sentences differs between models because they support different languages.
