# Second count of the main rule

On 28 December 2026, an AI tool wrote `compter.py` from `REGLES.md` only, the scoring section of the protocol. It did not see the frozen program or the results. Its program was fixed before it was run on the outputs of the study: sha256 `60557f8018e572cbaa7b88ff52ed17d1728e7c84975e247f229665d44316bc2b`. This was done by an AI tool, not by a person nor by an outside team.

- Outside Russian, its rates differ from the study by 0.39 points at most.
- In Russian, they were 0.80 to 1.11 points higher. It counted "ё" and "е" as two letters. The frozen program counts them as the same, which the protocol did not say. With this rule, the difference is 0.15 points at most.
- The conclusion changes in no language. In French, it puts Cohere Transcribe 2.0 Nano just ahead of Parakeet Ultra (+0.40 points, 0.01 to 0.81), while the study does not separate them. In English, three gaps go just above 1 point.

All rates: [results/second-count.md](../results/second-count.md).

| File | Content |
|---|---|
| `REGLES.md` | what the tool was given |
| `CHOIX.md` | how it read the rules where they were not precise |
| `compter.py`, `test_compter.py` | its program and tests |
| `resultat.json`, `resultat-russe-e.json` | errors and words, then Russian again with "ё" written "е" |
| `tirages.py`, `tirages.json` | intervals of the gaps, 4,000 draws of sentences |
