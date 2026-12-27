# Second computation of study 2: report

> **English translation, for reading only.** The French original is the reference: [`verification/RAPPORT-VERIFICATION.md`](RAPPORT-VERIFICATION.md), sha256 `2fcc24500e65dc998d84564aba4171e6e4791d2250f86005af934aee9e99b697`. Translated with an AI tool, not checked by a professional translator.

26 December 2026. Independent recomputation by a checker that took no part in the study. Nothing was corrected in the study.

## Conclusion

**In agreement.** The 10 decisions, the errors, the words and the checked memory figures are found again. No counting mistake that changes a decision was found.

Four points to know before publishing:

1. **German, Nano against Whisper: do not conclude from the corrected p-value.** It is published as 0.0516. I find 0.0456. Over 20 random sequences, 17 fall below 0.05. The decision does not move: the difference favours Nano, the starting model, and it is below 1 point.
2. **Russian: the choice of GigaAM depends on the scoring rule.** With the strict rule, which counts a number written in digits as wrong, the decision rule would replace it with Parakeet Ultra. Parakeet v3 also beats GigaAM, but the Russian rule only allows Turbo or Ultra as replacements. The strict rule does not decide. RESULTATS-PRECISION.md says that the ranking changes; it should also say that the choice would change.
3. **Simulation of the review (53, 16 and 37%): order of magnitude found again, exact value cannot be checked.** Its description is incomplete, and the result depends a lot on what is missing. See below.
4. **Article, response times of study 1:** the figures are right, but the 156 measurements are on 39 clips, not 40.

## How the computation stayed independent

- My program was written from the protocol, the sentences, the plan and the raw data.
- My outputs were frozen at 22:20:57, with their fingerprints (GEL-V1.txt). I opened the results and the code of the study afterwards, at about 22:21.
- For memory, my outputs were frozen at 22:22:41, before reading the published figures.
- Response times, simulation and secondary analyses were done after the opening. They are computed from the raw data, but not blind.

## 1. Accuracy

| Check | Result |
|---|---|
| Raw lines | 8,692 for clean clips, 0 duplicate, 0 empty text |
| Expected words, 10 languages | identical |
| Decisions, 10 languages | identical: not worse by 2 points or more, starting model kept |
| H1, H2, H3 | pass on both sides |
| Veto, fragile choice, clear winner | none on either side |
| Errors, my original program | 29 different lines out of 8,692 |
| Errors, with the frozen rules of the study | 0 different total |
| Ends of the intervals of differences | at most 0.074 point apart |

The model kept is Nano in 8 languages, GigaAM in Russian and Parakeet Ultra in Ukrainian.

The gap on the ends of intervals comes from the random draws. Between 20 random sequences, one end moves by 0.06 to 0.095 point.

### The 29 different lines

All are explained. Neither the protocol nor ECARTS.md mentions these cases. The frozen code therefore decides, and its counts are the published ones.

| Case | Code of the study | My program | Sentences |
|---|---|---|---|
| Time with a period, "14.30" | right | wrong | it N01 and N17, es N17, ru and uk N01 and N17 |
| Time with a space, "14 :30" | wrong | right | en N01, pl N01 and N17, pt-BR N17 |
| "845" for 8:45, in English | 1 error | 2 errors | en N17 |
| "&" sign | ignored | counted | en P18 |
| Dash before a number | ignored | minus sign | uk N20 |
| Time in words followed by a period, "acht." | 1 error | 2 errors | de N17 |

The time with a space only affects Parakeet: 7 errors for Ultra and 2 for v3. In Polish, Ultra has 25 errors instead of 21 because of it.

### Other readings of the protocol

Three points of the protocol could be read in two ways: the computation "without each voice", the number of clips for the veto, and an empty text. I had chosen differently from the code. ECARTS.md, point A3, already documents this. No effect here: no empty text on clean clips and no clear winner.

### Secondary analyses and descriptions

- **B1 to B8:** same counts and same conclusions. Ends of intervals within 0.13 point.
- **Low volume and noise:** 106 totals compared, 106 identical.
- **Set or automatic language:** 56 totals compared, 56 identical.
- **Words never said at the end of a sentence:** identical table for clean clips, including 25 sentences for Nano, and 200 cases out of 201 on clips of 4.5 s or more.

These checks use the copy of the frozen rules to count errors. The rest of the computation is mine.

## 2. Check by hand

I read 60 sentences counted wrong (6 per language) and 50 counted right, without seeing the name of the model. I then went through all wrong sentences of the 10 languages.

- No sentence counted right should have been wrong.
- Every counted error is a real difference under the rule.
- Some errors are only about spelling. The person would have read a correct text.

| Spelling error | Against |
|---|---|
| Time with a space, "14 :30" | Parakeet |
| "<unk>" signs in the text | Parakeet Ultra |
| Latin letters that look like Ukrainian letters | Parakeet |
| "й" for "і" in Ukrainian | mostly Whisper |
| "3 quartos", "3 четверти" for three quarters | Whisper |
| "минус 5°" in Russian | GigaAM |
| "A quelle heure" without accent | Whisper |

**This works mostly against Parakeet and Whisper, almost never against Nano.** So I made the decisions again after removing these errors for all models: the 10 choices stay the same. This test is mine, it is not in the protocol.

## 3. Memory

- 352 table values compared: no gap above 1 MB, which is the rounding.
- The figures in the text of the memory report are confirmed, except those listed at the end.
- All checked figures of the rewriting report are confirmed.
- The memory report still says that AI rewriting is "not done yet". This is out of date.

## 4. Response times of study 1

Median and slow cases (95%), computed again from the raw data. All agree with the article, within rounding.

| Model | Median | 95% |
|---|---|---|
| Nano | 81 ms | 117 ms |
| Parakeet Ultra | 85 ms | 114 ms (114.5) |
| Parakeet v3, new file | 99 ms | 132 ms |
| Kyutai 1B | 436 ms | 445 ms |
| Whisper Turbo | 1,337 ms | 2,040 ms |
| Whisper Q5 | 1,514 ms | 2,194 ms |

- The response time is the real time elapsed after the end of the sound. It includes the delay built up during speech. I had first taken only the compute time after the end, which gives less (Whisper Turbo: 1,012 ms). The article should give this definition.
- The first clip of each round is removed. It is always the same one. This leaves 156 measurements on 39 clips.
- "About 16 times faster" is right: 16.5 for Nano and 15.7 for Ultra, against Whisper Turbo.

## 5. Simulation of the review

The review does not say how errors are grouped by sentence, whether models make mistakes on the same sentences, nor the seed. So I set 8 variants before starting: 2 or 5 rivals, and 4 levels of grouping. I rewrote the decision rule in a short form, with my own functions. 200 data sets per case, 1,000 draws, like the review.

| Start against rivals | Measure | Review | My closest variant | My 8 variants |
|---|---|---|---|---|
| 1.3% against 1.3% | "à égalité" | 99% | 98% | 75 to 100% |
| 1.6% against 1.15% | "à égalité" | 90% | 86% | 44 to 92% |
| 2.6% against 1.3% | start kept | 53% | 61% | 28 to 84% |
| | of which "à égalité" | 16% | 16% | 12 to 22% |
| | of which "not proven" | 37% | 45% | 13 to 70% |
| 3.3% against 1.3% | "à égalité" | 2 to 4% | 2% | 0 to 6% |

The closest variant has 2 rivals and slightly grouped errors. I picked it out afterwards. With 200 data sets, a figure close to 50% moves by about 7 points by pure chance.

- **The 16% is solid:** it changes little from one variant to another.
- **The 53% and the 37% are fragile:** they depend on assumptions that the review does not write.
- **For the article:** give the assumptions of the simulation, or say "about one time in two, depending on the assumptions".

## 6. What was not checked

- The sounds: none was listened to. The 8 languages other than French and English are reviewed by nobody. My check by hand compares texts, it does not replace a review by a native speaker.
- The "after review" column and the types of errors in the results page.
- Added words with noise and at low volume (last two columns of the table).
- The error rates of study 1 cited in the article (including 6.79% and 8.38%). The results page already notes a disagreement: 6.53% against 6.79%, on another group of clips.
- In B1 and B8: the share of draws at 1 point or more, and the rates by model of B8.
- For memory: the "31 to 34 MB used in a reserve of 132 to 375 MB", pressure and swap, and the 896 s delay.
- Whether the measurements themselves are right: I start from the raw files, I measured nothing again.

## 7. Fingerprints at the end

- The 20 frozen files of GEL.txt: identical at the start and at the end.
- The 290 raw files: identical at the start and at the end.
- The 8 raw files of phase B: identical to the fingerprints taken at 17:52, before any rate was computed.

## Files

- Original program and frozen outputs: v1/
- Comparison with the study: v2/comparaison.txt, v2/controle_final.txt, v2/derniers.txt, v2/descriptions.txt, v2/b1b3.txt, v2/secondaires_verif.txt
- Check by hand: controle/
- Memory, response times, simulation: memoire/, etude1/, simulation/

In v2/controle_final.txt, the line "descriptions égales 162, différentes 112" (identical 162, different 112) is a fault of my first matching, not a gap in the study. The right comparison is in v2/descriptions.txt and v2/derniers.txt.
