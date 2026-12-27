# Notes on the sentence files

> **English translation, for reading only.** The French original is the reference: [`frozen/petit-jeu/reference.md`](../frozen/petit-jeu/reference.md), sha256 `cd21e2663f3a8da6036364c59c6af4259bdc677e161db2d3e5c6f8af1ccebba1`. Translated with an AI tool, not checked by a professional translator. Known mistakes of the original are kept here; see the [deviations](../deviations/DEVIATIONS.en.md).

Translation of the introduction of `reference.md` and of the notes at the top of the ten language files. The sentences themselves are not translated here. The "idée" (idea) column of `reference.md` gives a French version of each one, and `en.md` gives the English version with the same identifier.

Same list of 160 sentences and 4 long texts in the 10 languages of the interface. The same identifier means the same idea everywhere. The translation is natural, not word for word. Names, cities, currency, distances and time format change with the language. Examples: 125 euros becomes 125 zlotys in Poland, snow becomes rain in Brazil, the rent (N18) has a credible amount in each country. A16 speaks of a "newsletter", except in Russian and Ukrainian where the usual word is "дайджест".

**State at the freeze: reviewed by an automatic tool, not by a person.** Later state: [REVIEW-STATUS](../docs/REVIEW-STATUS.md).

| Letter | Type | Number |
|---|---|---|
| C | Short | 32 |
| L | Long | 32 |
| N | Numbers, times, dates, amounts | 32 |
| P | Names of people, cities, companies | 24 |
| A | Mixed-in English words (in English: a plain control sentence) | 20 |
| V | Varied punctuation | 20 |
| D | Long text of about half a minute, outside the main result | 4 |

The sentences are invented. The names are invented or very common and target nobody. Reading rule: `{read form|other accepted spelling}`. The voice always reads the first form.

## Numbers and spellings by language

| Language | Note |
|---|---|
| French | Times: "14 h 30" or "14:30". Decimal comma. "Mme", "M.", "Dr" accepted. "clé" and "clef" accepted. The apostrophe separates two words. |
| English (United States) | 12-hour times. Amounts in dollars, "$125". Weights in pounds. "backup" and "back-up" accepted. The apostrophe is removed without cutting the word. |
| German | "14:30 Uhr" and "14.30 Uhr" accepted. Ordinals with a period: "8. März". "ß" equals "ss". Compound words with or without a hyphen only where the list says so. |
| Spanish | "14:30" accepted. Decimal comma. "Sr.", "Sra.", "Dr." accepted. "pódcast" and "podcast" accepted. |
| Italian | "14:30" and "14 e 30" accepted. "sig.", "sig.ra", "dott." accepted. The apostrophe separates two words. |
| Dutch | "14.30 uur" accepted. "twaalfhonderd" and "duizend tweehonderd" accepted. "een" and "één" accepted for the digit. |
| Polish | The number is declined: the read form is in the right case, digits are accepted. "zł" accepted. Time: "14:30" or "14.30". |
| Brazilian Portuguese | "quatorze" and "catorze" accepted. "R$ 125" and "R$ 125,00" accepted. Decimal comma. |
| Russian | The number is declined: the read form is in the right case, digits are accepted, with or without an ending ("8", "8-го"). "ё" equals "е". English words: Cyrillic or Latin letters accepted. |
| Ukrainian | The number is declined: the read form is in the right case, digits are accepted, with or without an ending. The apostrophe is removed without cutting the word. English words: Cyrillic or Latin letters accepted. |

## Doubts noted in the first version, on the first 80 sentences

| Language | Doubts |
|---|---|
| French | No language doubt. To be reread for naturalness: A09 ("un call"), A10 ("du software"). |
| English | N01 (time and "in the afternoon"), N16 ("June twenty-first"). Spelling follows the United States, but P02 and P07 name English cities. |
| German | L04 ("feststeht"), L12 ("heruntergedreht"), A07 ("Template" neuter), A09 ("einen Call"), N05 ("zweieinhalb Kilo"). |
| Spanish | L07 ("piso", a word from Spain), N01 ("las catorce treinta", timetable style), A05 and A09 (gender of "deadline" and "call"), P12. |
| Italian | L02 ("bisogna accorciare"), N08 (agreement "è positivo"), A03 ("della dashboard"), A08 ("sulle startup"), C03. |
| Dutch | L03 ("begin deze week"), L16 (word order), N08 ("is" or "zijn"), A07 ("een nieuwe template"), N05. |
| Polish | L12 ("ogrzewanie jest zmniejszone"), C07 (neutral wording), P09 ("Doktor Wrona jest nieobecna"), A03 and A10 (declined English words), N16. First-person sentences are neutral. |
| Brazilian Portuguese | L15 ("outono" instead of spring), L16 (rain instead of snow), C13 ("consulta"), P05 ("processo da dona Regina"), A01 and A09 ("meeting", "manager" not common), N07, C01 and C16 ("valeu", informal but neutral). |
| Russian | L12 ("отопление убавлено"), N01 ("четырнадцать тридцать", timetable style), N14 (without "и"), A01 ("митинг" also means a demonstration), A07 ("темплейт"), A09 ("колл"). C07, L13 and P02 (wording chosen to stay neutral). First-person sentences are neutral. |
| Ukrainian | L03 ("протікання"), L04 ("щойно дату буде підтверджено"), L12 ("чи зменшене опалення"), N05 ("кілограми" or "кілограма"), N14, A07 ("темплейт"), A09 ("кол"). C07, L13 and P02 (wording chosen to stay neutral). First-person sentences are neutral. Several sentences are close to Russian: check that they sound Ukrainian. |

The doubts on the later sentences are in the [text review](TEXT-REVIEW.en.md).
