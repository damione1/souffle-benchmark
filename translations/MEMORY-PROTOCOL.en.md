# Memory protocol (phase A, measurement M3 and memory of the app)

> **English translation, for reading only.** The French original is the reference: [`memory-protocols/PROTOCOLE-MEMOIRE.md`](../memory-protocols/PROTOCOLE-MEMOIRE.md), sha256 `8a8ef36cb33f2f69837acd0a1bd6e7bc69f7cd93a83d4a3148d3b0827c9c4314`. Translated with an AI tool, not checked by a professional translator. Known mistakes of the original are kept here; see the [deviations](../deviations/DEVIATIONS.en.md).

Written on 25 December 2026, after a pilot run and before any measurement that counts. The time and the fingerprint are in GEL-MEMOIRE.txt. After that, any change goes into ECARTS.md.

## 1. Questions

- Q1. How much memory does each model take, on the same clips, in the small bench program?
- Q2. How much does the Soufflé app take (commit cbeee7b6): at rest without a model, with a model loaded, after the model is released?
- Q3. Why do the app and the small program not give the same figure?

## 2. Hypotheses

They were written after the pilot run, which had already shown orders of magnitude. They are therefore not blind. Only the new measurements judge them.

- H1. The app with a model loaded takes as much as the small program with that model, plus the app at rest, within 100 MB.
- H2. After the release, the app goes back to its rest level, within 100 MB. The pilot suggests that this is false for Whisper Turbo (163 MB more).
- H3. A 609 s clip does not need 100 MB more than a 35 s clip. The pilot suggests that this is false for Nano.
- H4. Nano, the planned default model, takes less memory than Whisper Turbo in the app, model loaded.

## 3. Quantity

**Physical footprint** (phys_footprint), read with the system call proc_pid_rusage. It is the "Memory" column of Activity Monitor, and the value macOS looks at to decide that an app takes too much. Unit: MB, 1 MB = 1,000,000 bytes.

- It counts: modified memory of the process, memory compressed or written to disk, Metal memory of the process.
- It does not count: files mapped read-only (the weights, if an engine reads them that way), shared code, pages already given back but still present ("Reclaimable").
- **RSS** counts differently: mapped files and given-back pages are in, compressed memory is out. It is kept apart, never mixed.
- The **peak** is the highest level kept by the kernel, not the highest reading. So it does not miss a spike between two readings.
- One reading of footprint and vmmap (Apple tools) is kept in full at each state of the app. It shows the Metal part, the mapped files and the compressed memory.

## 4. Fixed conditions

- MacBook Pro M4 Pro, 48 GB, macOS 27.0 (26A428), on AC power. One heavy task at a time, behind the common lock.
- App and small program: those of the bench of 24 December, fingerprints checked before the series.
- Small program: same profiles as phase B. App: new profiles "com.souffle.desktop.bancmemoire", where the models are clones with the same fingerprints. The one the author uses is not touched: its process number and start time are compared before and after each measurement.
- App: started by macOS (open), window shown at 1040 x 1280, home screen, English, light theme, without keyboard shortcut, rewriting, pasting, calendar or update check. Release set to 5 minutes, the shortest possible (60 by default). The code is the same whatever the delay.
- AI rewriting: it only runs after a dictation. No Ollama model is installed and no download is allowed.
- "No model" control: the model file is a fake empty 1 GB file. Loading fails at once, the app stays open without a model and downloads nothing.

## 5. Clips

The same for the eight models: J03-antoine (35 s, English) and U-10min (609 s, French). The text is not scored. A model may receive a language it does not know (GigaAM and Kyutai 2.6B on French): this can change the number of words written and, a little, the memory. This is a limitation.

## 6. What is read, and when

**Small program**, one new process per measurement:
1. Model loaded, before any sound: 5 s pause, then 50 readings in 5 s, median.
2. Peak during transcription: peak reset to zero, then the whole clip.
3. Total peak since the start, loading included. This is the quantity of study 1.

Three conditions: 35 s and 609 s given at once (M3), and 35 s at speaking pace with dictation decoding.

**App**, started again for each measurement:
1. Peak while loading.
2. Model loaded (or the no-model control): 30 s pause, then about 300 readings in 30 s, median.
3. After the release, seen in the log of the app: 30 s pause, then 30 s of readings, median.
4. Child processes: searched every second, counted apart.

**Dictation in the app.** The bench app does not have the microphone permission (state read: never asked) and has no file import. Real dictation is therefore impossible without a click by the author. A question was put to him. Two cases:
- Without agreement: the dictation peak in the app is "not measured". An estimate is given apart, marked "deduced": app loaded, plus what transcription adds in the small program. The small program keeps the whole clip in memory (about 60 to 150 MB for 609 s, calculated from the code, not measured), so the estimate for 609 s is rather high.
- With agreement: a separate series, 5 times 35 s and 3 times 609 s per model, written in ECARTS.md before it starts.

## 7. Repetitions and order

- Pilot run: four Nano runs give 722 to 760 MB loaded and 802 to 861 MB at the 35 s peak, so a range below 40 MB when loaded. Three more runs of Ultra are within 13 MB. In the app, a 30 s window does not move. Five runs are enough to see a difference of 100 MB.
- 5 blocks. Each model is measured once per block: 5 runs for the loaded app and for the small program on 35 s.
- The release, the 609 s clip and the speaking pace are done only in blocks 1, 3 and 5: **3 runs, fewer than the 5 requested**. Reason: these steps take three quarters of the time (at least 5 minutes of waiting per release), and 5 runs would need about 7 hours instead of 5. With 3 runs, the range is poorly known: this is said next to the figures.
- The order is drawn at random in each block, seed 20261225 (plan-memoire.json).
- Two controls per block: a known 500 MB for the tool, and the app without a model to see a drift.

## 8. Validation of the tool

- 100, 500 and 1,500 MB filled with random data, 500 MB barely filled, 500 MB given back, 1,000 MB of mapped file. Expected: the footprint follows the first three within 15 MB, ignores the file, and goes down after memory is given back.
- The reading and Apple's footprint tool must agree within 1 MB on a process at rest.

## 9. Rules

- A measurement with an error is kept, and done again only once. A measurement interrupted by a person at the keyboard is kept apart and done again. Nothing else is set aside. A surprising figure is never measured again for that reason.
- If the memory pressure of the Mac leaves the normal level (1), it is written next to the result.
- Drift: if the app without a model changes by more than 30 MB from one block to another, it is written first in the results.

## 10. Analysis

- All values are published, with the median, the smallest and the largest. No 95% interval: 3 or 5 values are not enough to give an honest one.
- Two models are **different** if their medians differ by at least **100 MB** and if their ranges do not touch. Otherwise they are **tied**. 100 MB is about the empty app, and 0.6% of a 16 GB Mac: below that, nobody would choose a model for this reason. This is a choice, not a law. With 5 against 5, separate ranges happen by chance less than once in 100 (2 in 252).
- The 28 pairs of models are a description, without correction.
- H1 to H4: judged on the medians, with the same margin.
- Everything comes from scripts/analyse_memoire.py, from brut/memoire/. Nothing is copied by hand.

## 11. Limitations known beforehand

- A single Mac with 48 GB. On 8 or 16 GB, macOS compresses more: the footprint counts compressed memory, so it should change little, but this is assumed.
- The app stayed open for a few minutes, not a day. A slow leak would not be seen.
- The Mac is not empty: other programs are open, including the author's own Soufflé. The footprint belongs to each process.
