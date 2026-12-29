# Licences

Copyright 2026 Damien Goehrig.

This page covers the study on synthetic voices. The study on FLEURS contains texts by other authors and has its own page: [studies/fleurs-read-speech/LICENSING.md](studies/fleurs-read-speech/LICENSING.md).

| What | Licence | Text |
|---|---|---|
| Programs: every `.py`, `.sh` and `.rs` file, including those in `frozen/`, and the two Cargo files of `programs/bench-tool/` | GPL-3.0-or-later, like the Soufflé app | [LICENSE](LICENSE) |
| Everything else written for this study: sentences, accepted spellings, protocols, translations, documentation, tables, measurements | CC BY 4.0 | [LICENSE-DATA](LICENSE-DATA) |

These licences cover what the author can license, and nothing more:

- **Model outputs** (`data/outputs/`). The author claims no right on the models. Their licences are listed below. No clause about outputs was found on the pages read.
- **Voices.** Voice identifiers and voice names in `frozen/petit-jeu/voix.json` are references to a third-party library. They give no right on these voices.
- **Listening service.** A few short transcripts of our own sentences, produced by the transcription service of ElevenLabs, appear in `frozen/petit-jeu/signales.json`. They are shown as a record of the checks. They are not covered by CC BY 4.0, and nothing here gives more rights on them than the terms of that service.
- **Product and company names** belong to their owners. They are used only to say what was tested. Nobody named here made, reviewed or endorsed this study.

The audio is not published and is not covered by these licences. See [docs/SOUNDS.md](docs/SOUNDS.md).

## Licences of the tested models

As read on their Hugging Face pages in December 2026. No model file is included here.

| Model | Licence |
|---|---|
| Whisper Large V3 Turbo and Q5 (whisper.cpp files) | MIT |
| Parakeet Ultra ([int8 conversion](https://huggingface.co/damgoe/parakeet-ultra-onnx-int8/tree/3e80cb29da4443dcbbf81fb7c747ac288d9a69ef)), from Moondream, based on NVIDIA Parakeet | CC BY 4.0 |
| Parakeet TDT 0.6B v3 (ONNX conversion) | CC BY 4.0 |
| Cohere Transcribe 2.0 Nano ([int8 conversion](https://huggingface.co/damgoe/cohere-transcribe-2.0-nano-onnx-int8/tree/c34bf692ae11a1c134899d7ebecf25485557eff1)) | Apache-2.0 |
| GigaAM v4 ([int8 conversion](https://huggingface.co/damgoe/gigaam-v4-streaming-onnx-int8/tree/c7db75832de7ca690a6e643b9cd1757db56040ce)) | MIT |
| Kyutai STT 1B and 2.6B | CC BY 4.0 |

To cite: Damien Goehrig, "Soufflé speech benchmark, study 2, December 2026", with a link to this repository.
