# Memory with AI rewriting on

> **English translation, for reading only.** The French original is the reference: [`memory-protocols/PROTOCOLE-REECRITURE.md`](../memory-protocols/PROTOCOLE-REECRITURE.md), sha256 `5602c08377414163d2d9ccf7375cd54b1941f5ffe00578e4a5dc2f44a0b14b30`. Translated with an AI tool, not checked by a professional translator. Known mistakes of the original are kept here; see the [deviations](../deviations/DEVIATIONS.en.md).

Addition to PROTOCOLE-MEMOIRE.md and PROTOCOLE-DICTEE.md, written before the model was downloaded and before any measurement of this kind. Starts only after the end of the running series.

**Question.** How much more memory when rewriting is on, in the app and in Ollama?

**Model.** qwen2.5:7b, the one the app recommends (constant RECOMMENDED_MODEL, app/src/summary/ollama.rs, line 68). Source: official Ollama registry. Real size and fingerprint noted in empreinte-modele-ollama.json. No other model.

**Isolation.** Read in the code: if no Ollama model is chosen, the app takes the first one found (choose_summary_model). The author's own Soufflé could therefore take this model if it were in his usual server. Here: a test server, port 11435, with its own model folder. The usual server (port 11434) is neither touched nor stopped. Only the test profile knows port 11435.

**Conditions.** Only rewriting changes: off or on. The test server runs in both cases. Provider set to Ollama, default style of the app. Dictation models: Nano and Whisper Turbo. Same clips and same dictation method as PROTOCOLE-DICTEE.md.

**Runs.**
- 35 s: 5 blocks of 4 measurements (2 models, off and on), random order, seed 20261228.
- 609 s: 3 blocks, rewriting on only, seed 20261229. To be compared with the 609 s dictations without rewriting of the other series, made at another time. 3 and not 5: duration.
- Release by Ollama: 3 runs, after the 35 s Nano measurement with rewriting on, in blocks 1, 3 and 5. The app asks Ollama to keep the model for 15 minutes (keep_alive).

New app and new server for each measurement.

**Measurements, the app and Ollama always apart.**
- App: loaded at rest, peak during dictation, peak until the end of rewriting.
- Ollama (server and model process, 10 readings per second): at rest without a model, peak during dictation and rewriting, at rest with the model loaded, after release. Footprint and RSS. Weights read from a mapped file can be missing from the footprint and appear in the RSS: both are published. In addition: total size and GPU share given by Ollama (/api/ps), and the detail of footprint.
- GPU memory is the same as the memory of the Mac (shared memory): the GPU share of Ollama must not be added to the footprint.

**Proof that rewriting took place.** The state recorded by the app: polish_outcome, polish_reason, polish_provider, polish_duration_ms. "changed", "unchanged" and "rejected" mean that the model answered. "error", "timed_out" and "skipped" are counted and published apart, outside the median.

**Other exclusions.** As in PROTOCOLE-DICTEE.md.

**Analysis.** All values, median, smallest, largest. Effect on the app: median on minus median off, at 35 s. Tie: less than 100 MB or ranges that touch.

**Prediction.** The app itself does not change by more than 100 MB. Almost all the cost is in Ollama, about the size of the model (around 5 GB).

**Pilot.** One test measurement per condition at 35 s checks the scripts. It stays in brut/pilote/. The fingerprints of the scripts are added to GEL-REECRITURE.txt after this pilot and before the series. If the method has to change, it is written in ECARTS.md.

**At the end.** The test server is stopped. The model stays on the disk, the author decides.
