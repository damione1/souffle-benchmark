# Memory

Written by tools/make_tables.py from results/json. Status of these results: see [RESULTS_STATUS.md](../RESULTS_STATUS.md).

All speech is synthetic. Do not compare languages with each other.

MB (1,000,000 bytes): median [smallest, largest], number of runs. Physical footprint, the value shown by Activity Monitor. One Mac: MacBook Pro M4 Pro, 48 GB, macOS 27.0.

Two models are called different only if their medians differ by at least 100 MB and their ranges do not overlap. With three runs against three, separate ranges happen by chance in 10% of cases.

## Bench program and app

App at rest, no model: 141 [120, 141] n=5.

| Model | Program, loaded | Program, peak 35 s | Program, peak 609 s | App, peak while loading | App, model loaded | App, after release |
|---|---|---|---|---|---|---|
| Whisper Large V3 Turbo | 1816 [1816, 1816] n=5 | 2015 [2014, 2015] n=5 | 2255 [2255, 2257] n=3 | 2193 [2138, 2196] n=5 | 1962 [1911, 1963] n=5 | 337 [286, 338] n=3 |
| Whisper Large V3 Turbo Q5 | 684 [684, 684] n=5 | 882 [882, 884] n=5 | 1087 [1087, 1087] n=3 | 1061 [1061, 1064] n=5 | 831 [830, 833] n=5 | 257 [256, 259] n=3 |
| Parakeet Ultra | 1266 [1266, 1269] n=5 | 1350 [1349, 1362] n=5 | 1652 [1542, 1658] n=3 | 1641 [1628, 1679] n=5 | 1415 [1404, 1450] n=5 | 536 [533, 577] n=3 |
| Parakeet TDT 0.6B v3 | 1366 [1366, 1367] n=5 | 1480 [1460, 1496] n=5 | 1837 [1638, 1838] n=3 | 1700 [1688, 1702] n=5 | 1470 [1461, 1472] n=5 | 655 [411, 666] n=3 |
| Cohere Transcribe 2.0 Nano | 750 [744, 777] n=5 | 831 [826, 861] n=5 | 1117 [1102, 1129] n=3 | 1542 [1491, 1760] n=5 | 986 [828, 1526] n=5 | 574 [543, 701] n=3 |
| GigaAM v4 | 632 [632, 696] n=5 | 651 [642, 712] n=5 | 858 [858, 914] n=3 | 1018 [963, 1066] n=5 | 786 [730, 838] n=5 | 198 [150, 199] n=3 |
| Kyutai STT 1B | 2511 [2456, 2524] n=5 | 2716 [2715, 2716] n=5 | 2770 [2770, 2770] n=3 | 2825 [2601, 2843] n=5 | 2607 [2606, 2609] n=5 | 169 [169, 170] n=3 |
| Kyutai STT 2.6B | 5713 [5713, 5797] n=5 | 6050 [6050, 6050] n=5 | 6105 [6105, 6105] n=3 | 6075 [5858, 6087] n=5 | 5863 [5813, 5865] n=5 | 168 [118, 168] n=3 |

Nano has two states when loaded in the app. Its median depends on chance, so read the range.

## Real dictation in the app, synthetic voice through a virtual microphone

| Model | 35 s, loaded | 35 s, peak | 35 s, 3 s after | 609 s, loaded | 609 s, peak | 609 s, 3 s after |
|---|---|---|---|---|---|---|
| Whisper Large V3 Turbo | 1952 [1917, 1962] n=5 | 2315 [2305, 2334] n=5 | 2041 [2026, 2062] n=5 | 1968 [1964, 1968] n=3 | 2353 [2353, 2368] n=3 | 1886 [1885, 1886] n=3 |
| Whisper Large V3 Turbo Q5 | 820 [788, 832] n=5 | 1195 [1180, 1224] n=5 | 924 [899, 938] n=5 | 831 [830, 834] n=3 | 1240 [1222, 1241] n=3 | 833 [808, 834] n=3 |
| Parakeet Ultra | 1406 [1363, 1464] n=5 | 1727 [1705, 1785] n=5 | 1182 [1149, 1206] n=5 | 1416 [1413, 1418] n=3 | 1710 [1700, 1776] n=3 | 1537 [1482, 1558] n=3 |
| Parakeet TDT 0.6B v3 | 1467 [1465, 1471] n=5 | 1842 [1649, 1848] n=5 | 1228 [1213, 1432] n=5 | 1473 [1469, 1478] n=3 | 1822 [1796, 1850] n=3 | 1602 [1575, 1630] n=3 |
| Cohere Transcribe 2.0 Nano | 1474 [916, 1507] n=5 | 1803 [1250, 1838] n=5 | 1037 [1034, 1085] n=5 | 954 [948, 1532] n=3 | 1468 [1449, 1808] n=3 | 1316 [1248, 1349] n=3 |
| GigaAM v4 | 796 [737, 837] n=5 | 1066 [1028, 1102] n=5 | 698 [660, 713] n=5 | 790 [784, 798] n=3 | 1057 [1056, 1066] n=3 | 752 [682, 758] n=3 |
| Kyutai STT 1B | 2597 [2562, 2608] n=5 | 3029 [3008, 3044] n=5 | 2798 [2784, 2820] n=5 | 2609 [2608, 2612] n=3 | 3074 [3067, 3084] n=3 | 2832 [2832, 2834] n=3 |
| Kyutai STT 2.6B | 5850 [5825, 5865] n=5 | 6358 [6345, 6368] n=5 | 6132 [6117, 6289] n=5 | 5868 [5868, 5868] n=3 | 6388 [6387, 6388] n=3 | 6163 [6162, 6292] n=3 |

The 35 s clip is English and the 609 s clip is French, so the effect of length alone is not isolated.

## With AI rewriting (qwen2.5:7b in Ollama 0.40.17), 35 s

| App | Rewriting off, peak | Rewriting on, peak |
|---|---|---|
| Cohere Transcribe 2.0 Nano | 1673 [1263, 1908] n=5 | 1839 [1244, 1901] n=5 |
| Whisper Large V3 Turbo | 2332 [2327, 2332] n=5 | 2328 [2325, 2334] n=5 |

| Ollama, separate processes | Rewriting off | Rewriting on |
|---|---|---|
| at rest, no model, footprint | 13 [12, 13] n=10 | 13 [13, 13] n=10 |
| peak, footprint | 13 [13, 13] n=10 | 1130 [1128, 1133] n=10 |
| peak, RSS | 36 [36, 37] n=10 | 5808 [5798, 5821] n=10 |
| model loaded, footprint | 13 [12, 13] n=10 | 1043 [1040, 1046] n=10 |
| model loaded, RSS | 36 [36, 37] n=10 | 5808 [5798, 5821] n=10 |
| size reported by Ollama | 0 [0, 0] n=10 | 5635 [5635, 5635] n=10 |
| GPU share reported by Ollama | 0 [0, 0] n=10 | 5635 [5635, 5635] n=10 |

Never add footprint and RSS, and do not add the GPU share: this Mac shares one memory. At 609 s the rewriting never finished: the app stopped it after 8 seconds in 6 runs out of 6, so that case is not measured.
