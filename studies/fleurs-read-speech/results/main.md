# Main result

Wrong words per 100 expected words, with 95% intervals. Recordings brought to 0.05 RMS. **These are models inside Soufflé, not models on their own**, and languages must not be compared with each other.

The gap is in points, other model minus suggested model. A positive gap means that the other model makes more errors. The suggested model is in bold.

## French

676 recordings, 332 sentences. Reading fixed in advance: **agreement**.

| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |
|---|---|---|---|---|---|---|---|
| **Cohere Transcribe 2.0 Nano** | 6.05 (5.43 to 6.70) |  |  | 6.79 | 5.61 | 3.58 | 1.0 |
| Parakeet Ultra | 6.27 (5.67 to 6.88) | +0.22 (-0.18 to +0.60) | 0.2842 | 7.35 | 5.83 | 3.88 | 3.3 |
| Whisper Large V3 Turbo Q5 | 7.94 (7.21 to 8.70) | +1.89 (+1.40 to +2.41) | 0.0005 | 8.59 | 7.39 | 5.49 | 1.0 |
| Whisper Large V3 Turbo | 8.09 (7.32 to 8.89) | +2.04 (+1.51 to +2.59) | 0.0005 | 8.70 | 7.52 | 5.48 | 1.2 |
| Parakeet TDT 0.6B v3 | 8.10 (7.23 to 9.01) | +2.05 (+1.38 to +2.76) | 0.0005 | 9.94 | 7.23 | 5.55 | 5.8 |
| Kyutai STT 1B FR/EN | 12.42 (11.13 to 13.80) | +6.37 (+5.28 to +7.59) | 0.0005 | 13.06 | 12.18 | 10.29 | 0.0 |

## English

647 recordings, 350 sentences. Reading fixed in advance: **agreement**.

| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |
|---|---|---|---|---|---|---|---|
| Kyutai STT 2.6B EN | 5.05 (4.43 to 5.68) | -0.44 (-1.04 to +0.13) | 0.1352 | 6.88 | 4.66 | 3.27 | 0.3 |
| **Cohere Transcribe 2.0 Nano** | 5.49 (4.84 to 6.19) |  |  | 7.31 | 4.85 | 2.81 | 0.6 |
| GigaAM v4 | 6.27 (5.65 to 6.90) | +0.78 (+0.19 to +1.35) | 0.0232 | 7.86 | 5.95 | 4.49 | 0.0 |
| Parakeet Ultra | 6.32 (5.60 to 7.05) | +0.82 (+0.36 to +1.34) | 0.0024 | 7.83 | 5.63 | 3.77 | 1.7 |
| Whisper Large V3 Turbo | 6.37 (5.75 to 7.02) | +0.88 (+0.43 to +1.29) | 0.0010 | 7.50 | 5.90 | 3.76 | 9.3 |
| Whisper Large V3 Turbo Q5 | 6.46 (5.80 to 7.14) | +0.97 (+0.51 to +1.39) | 0.0010 | 7.63 | 5.96 | 3.76 | 8.8 |
| Kyutai STT 1B FR/EN | 8.56 (7.56 to 9.64) | +3.06 (+2.15 to +4.07) | 0.0007 | 9.70 | 8.12 | 6.37 | 0.0 |
| Parakeet TDT 0.6B v3 | 8.92 (8.00 to 9.90) | +3.43 (+2.70 to +4.23) | 0.0007 | 11.51 | 8.10 | 6.58 | 5.3 |

## German

862 recordings, 347 sentences. Reading fixed in advance: **agreement**.

| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |
|---|---|---|---|---|---|---|---|
| **Cohere Transcribe 2.0 Nano** | 4.52 (4.06 to 5.00) |  |  | 6.04 | 4.31 | 3.02 | 1.2 |
| Parakeet Ultra | 5.39 (4.90 to 5.92) | +0.88 (+0.55 to +1.23) | 0.0004 | 6.93 | 4.85 | 3.88 | 1.2 |
| Parakeet TDT 0.6B v3 | 7.41 (6.71 to 8.15) | +2.90 (+2.38 to +3.44) | 0.0004 | 9.55 | 6.78 | 5.78 | 3.2 |
| Whisper Large V3 Turbo | 8.90 (8.24 to 9.59) | +4.39 (+3.88 to +4.91) | 0.0004 | 10.34 | 8.56 | 7.28 | 28.7 |
| Whisper Large V3 Turbo Q5 | 8.95 (8.29 to 9.65) | +4.43 (+3.90 to +4.98) | 0.0004 | 10.40 | 8.73 | 7.39 | 28.2 |

## Spanish (Latin America)

908 recordings, 348 sentences. Reading fixed in advance: **agreement**.

| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |
|---|---|---|---|---|---|---|---|
| **Cohere Transcribe 2.0 Nano** | 3.68 (3.25 to 4.13) |  |  | 4.48 | 3.23 | 2.21 | 2.1 |
| Parakeet Ultra | 4.33 (3.89 to 4.80) | +0.65 (+0.32 to +0.97) | 0.0004 | 5.04 | 3.76 | 2.77 | 8.5 |
| Whisper Large V3 Turbo | 5.55 (5.07 to 6.07) | +1.87 (+1.48 to +2.26) | 0.0004 | 6.11 | 4.98 | 4.00 | 36.3 |
| Whisper Large V3 Turbo Q5 | 5.74 (5.24 to 6.26) | +2.06 (+1.66 to +2.45) | 0.0004 | 6.28 | 5.24 | 4.26 | 36.5 |
| Parakeet TDT 0.6B v3 | 5.80 (5.17 to 6.47) | +2.12 (+1.56 to +2.72) | 0.0004 | 7.35 | 5.07 | 4.30 | 16.1 |

## Italian

865 recordings, 346 sentences. Reading fixed in advance: **agreement**.

| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |
|---|---|---|---|---|---|---|---|
| **Cohere Transcribe 2.0 Nano** | 2.97 (2.61 to 3.34) |  |  | 3.81 | 2.75 | 1.96 | 2.0 |
| Parakeet Ultra | 3.82 (3.38 to 4.30) | +0.85 (+0.56 to +1.17) | 0.0004 | 4.67 | 3.37 | 2.69 | 3.7 |
| Parakeet TDT 0.6B v3 | 4.58 (4.11 to 5.08) | +1.61 (+1.30 to +1.93) | 0.0004 | 5.60 | 4.16 | 3.52 | 7.1 |
| Whisper Large V3 Turbo | 5.68 (5.16 to 6.21) | +2.70 (+2.35 to +3.07) | 0.0004 | 6.39 | 5.36 | 4.59 | 34.5 |
| Whisper Large V3 Turbo Q5 | 5.71 (5.19 to 6.26) | +2.74 (+2.37 to +3.13) | 0.0004 | 6.43 | 5.47 | 4.67 | 34.3 |

## Dutch

364 recordings, 251 sentences. Reading fixed in advance: **agreement**.

| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |
|---|---|---|---|---|---|---|---|
| **Cohere Transcribe 2.0 Nano** | 5.45 (4.77 to 6.14) |  |  | 6.76 | 5.13 | 3.52 | 1.1 |
| Whisper Large V3 Turbo | 6.84 (6.03 to 7.67) | +1.40 (+0.78 to +2.02) | 0.0004 | 8.28 | 6.60 | 4.96 | 0.5 |
| Whisper Large V3 Turbo Q5 | 6.90 (6.09 to 7.74) | +1.46 (+0.85 to +2.05) | 0.0004 | 8.18 | 6.82 | 4.83 | 0.5 |
| Parakeet Ultra | 7.00 (6.21 to 7.84) | +1.55 (+0.97 to +2.15) | 0.0004 | 8.59 | 6.95 | 5.40 | 1.4 |
| Parakeet TDT 0.6B v3 | 7.72 (6.85 to 8.61) | +2.27 (+1.65 to +2.93) | 0.0004 | 9.23 | 7.54 | 5.84 | 3.3 |

## Polish

758 recordings, 330 sentences. Reading fixed in advance: **agreement**.

| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |
|---|---|---|---|---|---|---|---|
| **Cohere Transcribe 2.0 Nano** | 7.49 (6.83 to 8.18) |  |  | 9.12 | 7.00 | 5.96 | 0.7 |
| Parakeet Ultra | 8.15 (7.43 to 8.88) | +0.65 (+0.10 to +1.23) | 0.0216 | 9.30 | 7.69 | 6.74 | 1.3 |
| Parakeet TDT 0.6B v3 | 9.34 (8.55 to 10.14) | +1.84 (+1.27 to +2.44) | 0.0004 | 11.06 | 8.77 | 7.91 | 2.8 |
| Whisper Large V3 Turbo | 9.68 (8.95 to 10.46) | +2.19 (+1.53 to +2.88) | 0.0004 | 10.94 | 9.14 | 8.54 | 35.0 |
| Whisper Large V3 Turbo Q5 | 9.88 (9.12 to 10.67) | +2.38 (+1.74 to +3.06) | 0.0004 | 11.17 | 9.30 | 8.71 | 34.8 |

## Portuguese (Brazil)

919 recordings, 349 sentences. Reading fixed in advance: **agreement**.

| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |
|---|---|---|---|---|---|---|---|
| **Cohere Transcribe 2.0 Nano** | 4.68 (4.11 to 5.28) |  |  | 5.87 | 4.29 | 2.28 | 1.1 |
| Parakeet Ultra | 5.46 (4.87 to 6.09) | +0.78 (+0.48 to +1.10) | 0.0004 | 6.15 | 4.96 | 3.16 | 6.9 |
| Parakeet TDT 0.6B v3 | 6.51 (5.85 to 7.22) | +1.83 (+1.47 to +2.19) | 0.0004 | 7.73 | 5.89 | 4.13 | 14.4 |
| Whisper Large V3 Turbo | 6.78 (6.18 to 7.42) | +2.10 (+1.73 to +2.48) | 0.0004 | 7.52 | 6.51 | 4.53 | 33.6 |
| Whisper Large V3 Turbo Q5 | 7.70 (7.05 to 8.37) | +3.02 (+2.59 to +3.45) | 0.0004 | 8.44 | 7.44 | 5.49 | 33.9 |

## Russian

775 recordings, 344 sentences. Reading fixed in advance: **agreement**.

| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |
|---|---|---|---|---|---|---|---|
| **GigaAM v4** | 3.61 (3.12 to 4.13) |  |  | 4.85 | 3.29 | 2.63 | 0.1 |
| Parakeet Ultra | 6.91 (6.28 to 7.56) | +3.30 (+2.76 to +3.82) | 0.0004 | 8.48 | 6.43 | 5.94 | 2.5 |
| Parakeet TDT 0.6B v3 | 7.34 (6.65 to 8.04) | +3.72 (+3.17 to +4.27) | 0.0004 | 9.77 | 6.90 | 6.39 | 3.9 |
| Whisper Large V3 Turbo Q5 | 9.18 (8.51 to 9.89) | +5.57 (+4.95 to +6.21) | 0.0004 | 10.42 | 8.60 | 8.31 | 26.8 |
| Whisper Large V3 Turbo | 9.29 (8.63 to 10.00) | +5.68 (+5.06 to +6.32) | 0.0004 | 10.50 | 8.72 | 8.47 | 27.4 |

## Ukrainian

750 recordings, 329 sentences. Reading fixed in advance: **agreement**.

| Model | Main rule | Gap | Corrected p | Strict rule | Without numbers | Without flagged recordings | Added words at the end, % of recordings |
|---|---|---|---|---|---|---|---|
| **Parakeet Ultra** | 6.57 (5.94 to 7.24) |  |  | 8.18 | 6.21 | 4.23 | 3.3 |
| Parakeet TDT 0.6B v3 | 7.55 (6.86 to 8.29) | +0.98 (+0.57 to +1.41) | 0.0003 | 9.84 | 6.95 | 5.32 | 4.5 |
| Whisper Large V3 Turbo | 9.93 (9.07 to 10.87) | +3.37 (+2.59 to +4.21) | 0.0003 | 11.55 | 9.52 | 7.97 | 23.3 |
| Whisper Large V3 Turbo Q5 | 10.09 (9.19 to 11.07) | +3.52 (+2.71 to +4.41) | 0.0003 | 11.74 | 9.57 | 8.05 | 22.9 |

## Hypotheses

Not worse by 2 points or more. Each must pass at 0.025 after the Holm correction, inside its own family.

| Hypothesis | Language | Corrected p | Passes |
|---|---|---|---|
| H1 | French | 0.0008 | yes |
| H1 | English | 0.0008 | yes |
| H1 | German | 0.0008 | yes |
| H1 | Spanish (Latin America) | 0.0008 | yes |
| H1 | Italian | 0.0008 | yes |
| H1 | Dutch | 0.0008 | yes |
| H1 | Polish | 0.0008 | yes |
| H1 | Portuguese (Brazil) | 0.0008 | yes |
| H3 | Russian | 0.0002 | yes |
| H3 | Ukrainian | 0.0002 | yes |
| H2 | Russian | 0.0001 (larger of the two p values) | yes |
