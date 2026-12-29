# Changes and additions

Written on 29 December 2026, after the results. The main study had no list of its own: the protocol asked for one only in case of a change. The list written during the single-piece test is in [single-piece/ECARTS.md](../single-piece/ECARTS.md) (French).

## Main study

- No rule, threshold or program changed after the freeze of 27 December 2026. No measurement is missing and none was done again.
- **Rule not written in the protocol.** The frozen program counts "ё" and "е" as the same letter, and "ß" as "ss". The protocol did not say so. Found on 28 December 2026 with the second count.
- **Dry run.** The protocol describes 605 measurements. The frozen file holds 611: its table covers the first 605 lines. These are sentences of the synthetic voice study, not FLEURS.

## Added after the scores were known, on 28 December 2026

- The reading of gaps in favor of the suggested model, the gaps without the words added at the end and the count of the `<unk>` mark. The count of words added at the end was in the protocol. Its reading was not.
- The check of the French rates, the single-piece test and the comparison with the rates of the labs.
- A program (`exploration/indep.py`) that gives the same strict rates, within three errors, for eight pairs of language and model, in four languages. It does not check the main rule.
- The second count of the main rule: see [second-count/README.md](../second-count/README.md).

## Single-piece test

- No rule changed after its freeze and no measurement was done again.
- Its protocol had forgotten the rule on breath sounds. It also said that the added pause was rare when decoding by pieces, which was wrong.
- The rates without the `<unk>` mark were not planned.
- The common rule had a flaw, found after the results by a review with AI tools: it erases words in parentheses and the `<unk>` mark. The planned numbers are kept. The adapted rule next to them was added on 28 December 2026.
