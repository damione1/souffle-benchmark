# Measurement protocol

> **English translation, for reading only.** The French original is the reference: [`frozen/PROTOCOLE.md`](../frozen/PROTOCOLE.md), sha256 `084d667ea27fb2af797e915091d666c1fec19608728f35ecb1401e761547a7cf`. Translated with an AI tool, not checked by a professional translator. Known mistakes of the original are kept here; see the [deviations](../deviations/DEVIATIONS.en.md).

Version 2, 25 December 2026. To freeze means: write in `GEL.txt` the sha256 fingerprint of this file, of the sentences, the rules, the list of voices and the analysis program, then change nothing more. The author approved the choices on 25 December 2026, without having reviewed the sentences. `GEL.txt` gives the state and the time of the freeze. After that, any change goes into a list of deviations, with the date and the reason.

**Done before the freeze, without any measurement of the tested models**: automatic review of the sentences, move from 80 to 160 sentences per language (requested by the author), choice of the voices, creation of the 1,640 clips, technical check and automatic listening of all clips. This listening also led to adding a few correct spellings that had been forgotten (list in `petit-jeu/RELECTURE.md`). The number of sentences was therefore not chosen by looking at a result of this study.

## 1. Two studies that must not be mixed

| | Study 1, already done | Study 2, to do |
|---|---|---|
| Status | **Exploratory**: results were looked at, then rules were adjusted | **Confirmatory**: everything is set beforehand |
| Date | 24 and 25 December 2026 | After approval |
| Languages | French and English. Other languages: 2 clips each | The 10 languages of the interface |
| Clips | 577 scored clips, 229 sentences, 54.5 minutes | 1,640 clips: 160 sentences and 4 long texts per language |
| Purpose | Find ideas, measure speed and memory | Check the ideas, choose the default |

Study 1 does not prove by itself that a model wins. Its figures are published with the word "exploratory".

## 2. What the result means

- All voices are **synthetic**. This is said in the title or the abstract, and on the simple page.
- A figure holds for "this model, our conversion, inside Soufflé, on these sentences, with these voices".
- **Two languages are never compared.** Word length, inflection and voice quality change. Models are compared within one language.
- A model is tested only in the languages it knows.
- The main result comes from single sentences. **It says nothing about long dictations**, where study 1 saw large differences. The 4 long texts per language, about half a minute each, are only described: that is too little to conclude.

## 3. Questions and hypotheses

**Main question, asked for each language: which model should be recommended by default, and is the difference clear or is it a tie?**

| No. | Hypothesis | Languages | Test |
|---|---|---|---|
| H1 | Nano is not worse than Whisper Turbo nor than Parakeet Ultra, within 2 points | de en es fr it nl pl pt-BR | Non-inferiority, both comparisons must pass |
| H2 | GigaAM is not worse than Whisper Turbo nor than Parakeet Ultra, within 2 points | ru | Non-inferiority, both comparisons must pass |
| H3 | Parakeet Ultra is not worse than Whisper Turbo, within 2 points | ru uk | Non-inferiority |

Everything else is secondary and presented as a description: other models, sentence types, volume, noise, punctuation.

**Why 2 points?** On a 50-word dictation, 2 points make one more wrong word. This is a product choice, not a law. The author can change it before the freeze, not after.

## 4. Models and versions

| Model | Tested files | Languages in the small set |
|---|---|---|
| Whisper Large V3 Turbo | `ggerganov/whisper.cpp`, revision `5359861c` | all 10 |
| Whisper Turbo Q5 | same revision, file q5_0 | all 10 |
| Parakeet Ultra int8 | `damgoe/parakeet-ultra-onnx-int8`, revision `3e80cb29` | all 10 |
| Parakeet v3 int8, new file | `istupakov/parakeet-tdt-0.6b-v3-onnx`. **Revision not pinned** in the script: the file fingerprint is authoritative | all 10 |
| Cohere Transcribe 2.0 Nano int8 | `damgoe/cohere-transcribe-2.0-nano-onnx-int8`, revision `c34bf692` | 8, without ru and uk |
| GigaAM v4 e2e RNNT, streaming 640 ms, int8 | conversion **still private**, source `ai-sage/GigaAM-v4` revision `180301a1` | ru en |
| Kyutai STT 1B | `stt-1b-en_fr-candle` v1.0 | fr en |
| Kyutai STT 2.6B | `stt-2.6b-en` | en |

The full sha256 fingerprints are in `empreintes.txt` and `empreintes-programmes.txt` of study 1. Study 2 must find the same models, otherwise it stops. The old Parakeet v3 file is not used again.

Program: the one of study 1, commit `cbeee7b6`, already built. This commit will become public as it is if the GigaAM branch is merged with a merge commit, without rewriting history. The model files must have the same fingerprints. If the public commit is different, it is written in the deviations. Engines: ONNX Runtime 1.24.4, parakeet-rs 0.5.0, whisper-rs 0.16 (whisper.cpp 1.8.3), candle 0.9.2.

Machine: MacBook Pro M4 Pro, 14 cores, 48 GB, macOS 27.0, on AC power.

Language: automatic detection, like the app today. **This pass decides.** A second pass sets the language for Nano, Whisper Turbo and Q5. It is secondary: the publisher of Nano announces a loss in automatic mode on clips shorter than 3 seconds, and 32 sentences out of 160 are short. If the app sets the chosen language one day, a new study will be needed to change the default.

Dictionary, rewriting and text snippets are turned off.

## 5. Data of study 2

- 160 invented sentences and 4 long texts, same identifiers in the 10 languages. See `petit-jeu/reference.md`.
- Four voices per language: two women, two men. Same split everywhere, within each type: 40 sentences and 1 long text per voice. List in `petit-jeu/voix.json`, written before the clips. The native language comes from the page of each voice; nobody checked it.
- Each sentence is read only once. The first version planned 16 sentences read by all four voices: they were removed, because new sentences bring more precision than repeated readings. The effect of a voice is therefore visible only by removing it from the analysis.
- Creation: ElevenLabs, model `eleven_v4`, default settings, language code set, a single take per sentence.
- Two ways of creating. All C, L and N sentences, and part of the P ones, are created one by one. The rest of the P, and the A and V sentences, are created in groups of 7 to 15 sentences by the same voice, separated by a long pause, then cut on the Mac. Reason: ElevenLabs limits the number of creations per day. Each D text has its own creation. The manifest notes the group, the position and the cut points. The full file is kept.
- **Limitation: the way of creating is mixed with the sentence type.** All models hear the same clips, so their comparison within a language stays fair. But sentence types are not compared with each other: a difference could come from the creation.
- The 30 Russian sentences already tested with the Milena voice are not used again: the two lists were compared. They stay exploratory.
- First-person sentences are neutral. A woman or a man can read them without an agreement mistake.
- Voices chosen before any result, with the identifier and the date. Never a clone, never a known person. In Russian, Fedor was already used: he is not used again.
- Format: WAV mono, 24 kHz, 16 bits, speech at RMS level 0.05, 0.3 s of silence before and 0.7 s after.

**Review of the sentences.** All sentences were reviewed by an automatic tool, not by a person: see `petit-jeu/RELECTURE.md`. Review by a person remains to be done in the 10 languages. **This is a limitation of the study**, written next to each result. The current state is in `SUIVI-RELECTURE.md`.

- As long as a language is not reviewed by a person, its measurement **does not replace** the model planned in the internal ticket. It is published with the mention "not reviewed".
- If the review corrects a sentence, only its clips are made again, before or after the measurements. The sentence is measured again for all models of the language. This is noted in the deviations.
- The person who reviews does not see the results.

**Check of the clips.** A program checks the format, duration, silence, clipping and level. A transcription tool that is not in the study (Scribe, by ElevenLabs) listens to all clips without knowing the expected text, including each cut piece. These tools **flag, they never decide**: otherwise the easy clips would be kept. The tested models are not used for this check. Scribe and the voices come from the same company: it may miss a shared defect.

- All clips are kept and measured, even flagged ones. Their number is published, and the result with and without them.
- A clip is set aside only if a person who speaks the language hears that the sentence was not said. It is made again once. If it is still bad, the sentence is removed **for all models** of that language. The number is published.
- A language without listening by a person carries the mention "clips not listened to".

## 6. Scoring rule

The error rate is: wrong, missing or added words, divided by the expected words.

- The program is `petit-jeu/regles.py`. The accepted spellings are in each language file. Everything is frozen before the measurements.
- Capital letters and punctuation are ignored. Accents count. "ё" equals "е", "ß" equals "ss".
- A number in words or digits is right if the spelling is in the list.
- "-5" and "5" are different. "2,5" and "25" too.
- The number of expected words always comes from the read form. It is therefore the same for all models.
- An empty text, a crash or a timeout counts as an entirely wrong sentence.

**Three published figures, always together:**

1. **Main rule**, frozen. It alone decides.
2. **Strict rule**: a single accepted spelling, the read form.
3. **Main rule without the N sentences** (numbers), to see whether number format changes the ranking.

If a correct spelling was forgotten in the list, the main rule is not touched. A fourth figure is published, "after review". The person who reviews does not see the name of the model.

For study 1, three rules are also published: the final rule, the old rule of the clip bank and a simple rule. The level changes a lot: Nano goes from 1.23% to 6.79% depending on the rule. The order does not change.

## 7. Statistics

- The unit of resampling is the **sentence**, not the word. The 160 main sentences are drawn with replacement, within each type (C, L, N, P, A, V). 10,000 draws, seed 20270115.
- The two compared models always have the same drawn sentences (paired comparison).
- The difference in points and its 95% interval are published.
- p-value of a difference (clear difference): twice the smaller share of draws on one side of zero, at least 1 in 10,000.
- p-value of a non-inferiority (H1, H2, H3): share of draws where the model is worse by 2 points or more.
- A non-inferiority passes if its corrected p-value is below 0.025.
- Holm correction: H1 over the 8 languages, H3 over the 2 languages. In H1 and H2, the p-value of a language is the larger of the two comparisons. H2 has only one language: no other correction. When looking for a "clear difference" (section 8), Holm covers all rivals of the starting model in the language.
- H1, H2 and H3 support a general sentence in the article. The word "tie" for a language (section 8) comes from the 95% interval of that language.
- **Four voices is few.** The analysis is therefore repeated removing one voice at a time. If the conclusion changes, it is called "fragile".
- No repetition of the texts: three passes in study 1 gave zero different texts.

**Expected precision.** Simulation of sets of 160 sentences from the short clips of study 1. The interval between two good models would be about **plus or minus 0.9 to 1.0 point**, instead of 1.2 to 1.4 with 80 sentences. A smaller difference will not be seen. For two close models, the chance of proving the 2-point margin goes from about 53 to 70% to about 76 to 94%, depending on the models. Adding voices on the same sentences helps little; adding sentences helps more. This is assumed for the other languages, because the simulation comes from French and English.

## 8. Decision rule, set now

For each language, there is a starting model: **Nano** where it exists, **GigaAM** in Russian, **Parakeet Ultra** in Ukrainian. The analysis is written in `scripts/calcul.py`, frozen too.

1. **Clear difference.** Another model takes the place if the observed difference is at least 1 point, if the corrected p-value is below 0.05, and if the conclusion holds when one voice is removed.
2. **Tie.** No clear difference, and the starting model is not worse than Whisper Turbo nor than Parakeet Ultra by 2 points or more (upper end of the interval). The starting model stays. We write "tie" (in the original: "à égalité").
3. **Undecided.** Neither one nor the other. The starting model stays, but we write "not proven".
4. **Veto.** A model that crashes, or that returns an empty text on more than 2% of the clean clips, cannot be a default.

If two models clearly beat the starting one, the one with the fewest errors is taken. If they are themselves tied, the shortest response time of study 1 is taken.

5. **Russian.** GigaAM stays if it is not worse than Whisper Turbo nor than Parakeet Ultra within 2 points, and if neither beats it by a clear difference. Otherwise the choice is Ultra, or Turbo if Turbo beats Ultra by a clear difference. The other Russian models are only described. Here, "not proven" therefore does not keep the starting model.
6. **Language not reviewed by a person.** The result is published, but does not change the model planned in the internal ticket (section 5).

Why these starting models: Nano and Ultra are tied with Turbo in study 1, and answer about 15 times faster. For Russian, GigaAM is made for this language and it is the author's wish. It only has to be not worse, like Nano elsewhere. The author approved it on 25 December 2026, before any measurement.

A tie on synthetic voices does not contradict the figures published by a publisher on real voices. Clean sentences may be too easy to separate models: Whisper made 0 errors on 227 Russian words in study 1.

## 9. Speed and memory

**Response time.** Time between the end of the sound and the final text. Sound sent at speaking pace, model already loaded. The median and the 95th percentile are published. The first clip of each block is removed. It is measured in a small program that uses the engine of the app, **not in the app**: pasting, rewriting and the keyboard shortcut are not counted. This is written next to the figure.

**Compute.** Seconds of compute per minute of sound, on long clips.

**Memory.** Peak memory footprint of the process. **Same clip for all compared models.** Study 1 used 609 s for most, but 35 s for GigaAM and Kyutai 2.6B. Until the new measurement, only the comparison on 35 s is published.

**Conditions.** AC power, one heavy task at a time, order of the models rotated, machine load noted. A block is done again in full if the machine slowed down because of heat. A block is never done again because its figure is surprising.

## 10. Risks of synthetic voices

- Models may have learned from synthetic speech. Kyutai declares 22,000 hours of synthesized dialogues for long-duration fine-tuning. The Parakeet v3 card shows a "Synthetic, Human" labeling: this is about labeling, not necessarily voices. Whisper publishes no list. We do not know whether this favors a model here.
- A synthetic voice is clean and regular. A November 2026 study on Turkish estimates that a set made with commercial voices is worth about ten to a few dozen real recordings. It also says that these sets roughly keep the ranking, without separating close models.
- A single generator (ElevenLabs) gives a single style of defects. A second generator would be useful, but none is free of questions: see `PUBLICATION.md`. Without a second generator, this limitation is written in the article.

## 11. Exclusions

Only: badly read clip (section 5), broken file, model that does not know the language. No sentence is removed because a model misses it. Every removal is published with its reason.

## 12. Order of the steps

1. Automatic review of the sentences and rules. Done.
2. Creation of the clips and automatic check. State in `MESURES.md`.
3. Fingerprints of the texts, the rules and the analysis in `GEL.txt`. Fingerprints of the clips in `sons.sha256`, next to the clips.
4. Approval by the author on 25 December 2026: 2-point margin, Russian starting model, start of the measurements as soon as the clips are ready. He did not review the sentences. The freeze becomes final when `GEL.txt` says so.
5. Measurements, in two nights, by whole languages: all models of a language run one after another, the same night. A language can run alone as soon as its clips are complete and checked.
6. Analysis, only once, with `scripts/calcul.py`, already tested on invented data.
7. Review by a person in each language, before or after the measurements.
8. Publication of all results, even disappointing ones, with the review state of each language.
