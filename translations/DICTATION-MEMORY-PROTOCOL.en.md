# Memory peak during a real dictation

> **English translation, for reading only.** The French original is the reference: [`memory-protocols/PROTOCOLE-DICTEE.md`](../memory-protocols/PROTOCOLE-DICTEE.md), sha256 `0ae9c9276490e273962513259a45658b7e506c23504bf031e2005a8c7bfe56c6`. Translated with an AI tool, not checked by a professional translator. Known mistakes of the original are kept here; see the [deviations](../deviations/DEVIATIONS.en.md).

Addition to PROTOCOLE-MEMOIRE.md, written before the series. Added because the author allowed the microphone for the bench copy of the app on 25 December at about 18:38, by clicking himself.

**Question.** How much memory does the real app take at the highest point of a dictation, for each model?

**Already seen before writing.** One pilot dictation with Nano (35 s): 1,520 MB loaded, 1,859 MB at the peak. Pilots of the same model without dictation gave 830 to 900 MB loaded: the memory marked reclaimable (about 630 MB) had probably not been given back yet (assumed). This pilot is not part of the results.

**Measurement.** New app each time. Model loaded, 30 s pause, 30 s of readings. Then the interval peak is reset, simulated keyboard shortcut, synthetic voice played into the virtual microphone, shortcut, text returned, 3 s. Value: footprint peak (phys_footprint) given by the kernel over the interval. AI rewriting off. No wait for the release: it is measured in the other series.

**Clips.** 35 s: J03-antoine (English). 609 s: U-10min (French). The language changes with the duration, so the effect of duration alone is not isolated. Kyutai 2.6B only knows English: its 609 s measurement is valid for memory, not for text.

**Runs.** 35 s: 5 blocks of 8 models (seed 20261226). 609 s: 3 blocks (seed 20261227), because one block lasts about 1 h 45. Random order in each block. Order of the series: 35 s dictations, rest of the main series, 609 s dictations.

**Guards.** Stop if the app opens a microphone other than the virtual one. Start after 5 minutes without keyboard or mouse, stop if a person comes back. Clipboard fully restored.

**Exclusion.** A measurement is left out of the analysis if it has an error, if it is interrupted, if the dictation is not finished or if the text is empty. It stays in brut/dictee/ and is counted in the results.

**Analysis.** All values, median, smallest, largest. Tie: same rule as PROTOCOLE-MEMOIRE.md (100 MB and separate ranges).

**Prediction.** The peak of the app is above that of the small program for the same clip, by about the empty app (120 to 140 MB). If the difference is more than 100 MB away from this prediction, the prediction is wrong.
