# Soufflé speech benchmark

Which speech recognition model should a macOS dictation app use by default, in each of ten languages? This repository holds two studies made for [Soufflé](https://github.com/damione1/souffle), with their rules, raw model outputs, programs and results.

| Study | Where |
|---|---|
| Synthetic voices | this page and the folders next to it, except `studies/` |
| Real people reading sentences (FLEURS) | [studies/fleurs-read-speech/](studies/fleurs-read-speech/README.md) |

The second study adds to the first one and does not replace it. Its rules were written after the results of the first one were known. **Everything below is about the study on synthetic voices.**

Author: Damien Goehrig ([damione1](https://github.com/damione1)), who makes Soufflé.

**Status of the results: see [RESULTS_STATUS.md](RESULTS_STATUS.md).** Read them on the Soufflé site: [results](https://usesouffle.app/benchmark/) and [how the study was made](https://usesouffle.app/research/synthetic-speech-benchmark/), also [in French](https://usesouffle.app/fr/benchmark/).

## Read this first

- **All voices are synthetic.** No human recording was used. Real speech is harder, so expect more errors, and the order of close models may differ.
- **Conflict of interest.** I am an independent developer and I make Soufflé, the app tested here. I also made some of the converted model files. I decided this study and its rules. AI tools helped to prepare it and ran the measurements.
- **AI tools** helped to prepare the sentences, the scoring rules, the programs, the analysis and these documents. They also ran the measurements and the analysis, under my instructions.
- **Review by a person: French and English only**, by me, before the results were opened. Nobody has reviewed the eight other languages. See [docs/REVIEW-STATUS.md](docs/REVIEW-STATUS.md).
- This work has not been peer reviewed. The protocol was frozen on my own computer: no third party dated it.

## Check it yourself

Python 3.12 and numpy. Tested with Python 3.12.8 and numpy 2.5.0 on macOS. No download other than numpy, no model, no sound.

```sh
python3 -m pip install -r requirements.txt
python3 -B verify.py
```

It takes about half a minute. It checks every fingerprint, runs the frozen analysis on the raw outputs, and compares the numbers with the published ones: error rates, decisions, secondary analyses, descriptions, memory (from the values of each run), and all tables. `--quick` stops after the main result. `--second` also runs the separate program described below.

Error counts do not depend on the version of numpy. The intervals and p-values come from random draws, and numpy does not promise the same draws in every version, so use the version above to get exactly the same digits.

**Second computation.** A separate automatic tool wrote its own program from the protocol. It found the same decisions, and the same error counts once the frozen scoring rules were applied. It also checked the secondary analyses and the memory tables, but not everything. This was done by an AI tool, not by a person nor by an outside team. What it checked, and what it did not: [verification/README.md](verification/README.md).

## Results

| Table | Content |
|---|---|
| [results/precision.md](results/precision.md) | Main result: word error rate and decision for each language |
| [results/secondary.md](results/secondary.md) | Eight secondary analyses, declared before the results were opened |
| [results/descriptions.md](results/descriptions.md) | Low volume, noise, language setting, added words |
| [results/memory.md](results/memory.md) | Memory of the models, of the app, and with AI rewriting |

Pages on the site, made from these tables:

- [Cohere Transcribe Nano](https://usesouffle.app/benchmark/cohere-transcribe-nano/) ([French](https://usesouffle.app/fr/benchmark/cohere-transcribe-nano/))
- [Parakeet vs Whisper](https://usesouffle.app/benchmark/parakeet-vs-whisper/) ([French](https://usesouffle.app/fr/benchmark/parakeet-vs-whisper/))
- [Dictation in French](https://usesouffle.app/benchmark/french/) ([French](https://usesouffle.app/fr/benchmark/french/))

How to read them:

- "Not worse by 2 points or more" does not mean equal. It can cover a real difference below 2 points.
- Outside Russian, the fast starting model keeps its place unless there is clear evidence against it. This is a product choice, not a neutral contest. In simulations, a starting model that makes twice as many errors as its rivals still keeps its place about one time in two, depending on the assumptions.
- **Russian depends on the scoring rule.** With the strict rule, which counts numbers written in digits as wrong and does not decide, Parakeet Ultra would replace GigaAM.
- **German, Nano against Whisper: the corrected p-value is at the limit of 0.05**, on one side or the other depending on the random draws. Whisper Q5 is published at the same value. No conclusion should be drawn from it. The decision does not depend on it.

## What was done

- 160 invented sentences and 4 longer texts in each language: German, English, Spanish, French, Italian, Dutch, Polish, Brazilian Portuguese, Russian, Ukrainian. Four synthetic voices per language, 1,640 clips.
- Eight models, each tested only in languages it supports: 8,692 transcriptions of clean clips, 16,960 of the same sentences at low volume or with noise, and 8,960 to compare automatic and set language.
- Sentences, scoring rules, hypotheses, decision rule and analysis program were frozen before any measurement on these sentences ([frozen/GEL.txt](frozen/GEL.txt)).
- Every later change is in the [deviations](deviations/DEVIATIONS.en.md).

## What is here

| Folder | Content |
|---|---|
| `frozen/` | Protocol, sentences, rules and analysis program, in their original version (French) |
| `translations/` | English translations, for reading only |
| `deviations/` | Every change after the freeze, with date and reason. French and English |
| `data/` | Raw model outputs, list of clips, light memory records. See [docs/DATA.md](docs/DATA.md) |
| `results/` | Tables, and the original result files in `results/json/` |
| `verification/` | Second computation by a separate automatic tool: report and programs |
| `programs/` | Programs that made the clips, ran the models and measured memory. See [docs/PROGRAMS.md](docs/PROGRAMS.md) |
| `memory-protocols/` | The three memory protocols and their fingerprints, in their original version (French) |
| `checksums/` | Fingerprints of the published files, of the originals and of the tested models |
| `tools/` | The cleaning program, the table generator and the list of fingerprints |

## Limits

- Results hold for these files, inside Soufflé, on these sentences, read by these four voices per language. The intervals say nothing about other voices.
- **Do not compare languages with each other.** Word length, grammar and voice quality change.
- One voice generator only. Models may have learned from synthetic speech.
- The main result comes from files with single sentences, not from long or live dictation.
- Clean sentences may be too easy to separate good models. The study cannot see small differences.
- Sentence types were not all created in the same way, so do not compare types with each other.
- Eight forgotten spellings were judged by an automatic tool after the results were opened. They count only in one side column.
- Times in the raw outputs (`ms_total`) must not be used to compare speed: some include starting the app, others do not.
- Memory was measured on one Mac with 48 GB.

## What is not here, and why

- **The sounds.** The terms of the voice provider do not clearly allow an open publication. Their fingerprints and the full recipe are in [docs/SOUNDS.md](docs/SOUNDS.md).
- **Study 1**, the exploratory study in French and English. Part of its clips use macOS system voices, whose licence limits use and sharing. Some of its sentences come from a session that I read aloud myself, and its long texts have not been confirmed one by one as invented. It served to choose the design. The frozen protocol and the deviations quote some of its error rates: they are not results of this repository, they were not all found again, and they should not be quoted.
- **Response times.** They come from study 1 only: real time elapsed after the end of the sound, 156 measurements on 39 clips, in French and English, for most models. GigaAM v4 and Kyutai STT 2.6B were timed in English only, with 76 measurements on 19 clips each: there is no response time for GigaAM in Russian. The frozen program holds their medians to separate two winners if needed. That was not needed.
- **The compiled programs.** The source of the tested app is public: see below. The compiled app and the compiled bench program are not here, only their fingerprints. The source of the bench program is in [programs/bench-tool/](programs/bench-tool/README.md).
- **Heavy memory traces**, about 37 MB of system reports that also describe other programs of my computer. The light records keep the values of each run, such as its medians, but not the readings behind them. They are enough to compute the tables again from these values, not to compute the medians of each run again.
- Working notes, the raw review form and the review of the method made before the results were opened, which are internal documents.

## Tested versions

- **App:** commit [`cbeee7b6`](https://github.com/damione1/souffle/commit/cbeee7b663c0b27ad7e25a5e85a7be2441452ba0), merged into `develop` by [pull request #528](https://github.com/damione1/souffle/pull/528) (merge commit `248a72f7`), history unchanged.
- **Models:** the files are not in this repository. Each link opens the version whose model files have the same sha256 as the measured ones, checked on 27 December 2026.

| Model | Files | Version | Files published by |
|---|---|---|---|
| Cohere Transcribe 2.0 Nano | [damgoe/cohere-transcribe-2.0-nano-onnx-int8](https://huggingface.co/damgoe/cohere-transcribe-2.0-nano-onnx-int8/tree/c34bf692ae11a1c134899d7ebecf25485557eff1) | `c34bf692` | me |
| Parakeet Ultra | [damgoe/parakeet-ultra-onnx-int8](https://huggingface.co/damgoe/parakeet-ultra-onnx-int8/tree/3e80cb29da4443dcbbf81fb7c747ac288d9a69ef) | `3e80cb29` | me |
| GigaAM v4 | [damgoe/gigaam-v4-streaming-onnx-int8](https://huggingface.co/damgoe/gigaam-v4-streaming-onnx-int8/tree/c7db75832de7ca690a6e643b9cd1757db56040ce) | `c7db7583` | me |
| Parakeet TDT 0.6B v3 | [istupakov/parakeet-tdt-0.6b-v3-onnx](https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx/tree/14bad591109f9512ad41f964d38c55b3c5d4a67e) | `14bad591` | istupakov |
| Whisper Large V3 Turbo and Q5 | [ggerganov/whisper.cpp](https://huggingface.co/ggerganov/whisper.cpp/tree/5359861c739e955e79d9a303bcbc70fb988958b1) | `5359861c` | whisper.cpp |
| Kyutai STT 1B | [kyutai/stt-1b-en_fr-candle](https://huggingface.co/kyutai/stt-1b-en_fr-candle/tree/095e38f6242006a93c2541149b181988397f5c7c) | `095e38f6` | Kyutai |
| Kyutai STT 2.6B | [kyutai/stt-2.6b-en-candle](https://huggingface.co/kyutai/stt-2.6b-en-candle/tree/8d380a4d647cd8f67b22e58f50424c8bf04c182b) | `8d380a4d` | Kyutai |

The first three are my own conversions of models made by Cohere Labs, Moondream (from an NVIDIA model) and the GigaAM team. The frozen protocol calls the GigaAM conversion "still private": that was true on its date, and the frozen file is not changed.

All fingerprints: [checksums/tested-files/empreintes-modeles.txt](checksums/tested-files/empreintes-modeles.txt). For Parakeet v3, the main study uses the files under `v3nouveau`; the other v3 files are an older version.

## Licence

Programs: GPL-3.0-or-later. Everything else: CC BY 4.0. Details and exceptions: [LICENSING.md](LICENSING.md). The study on FLEURS has its own [licence page](studies/fleurs-read-speech/LICENSING.md).
