# Protocole de mesure

Version 2, 25 décembre 2026. Geler veut dire : noter dans `GEL.txt` l'empreinte sha256 de ce fichier, des phrases, des règles, de la liste des voix et du programme de calcul, puis ne plus rien changer. Damien a approuvé les choix le 25 décembre 2026, sans avoir relu les phrases. `GEL.txt` donne l'état et l'heure du gel. Après, tout changement va dans une liste d'écarts, avec la date et la raison.

**Fait avant le gel, sans aucune mesure des modèles testés** : relecture automatique des phrases, passage de 80 à 160 phrases par langue (demande de Damien), choix des voix, création des 1 640 sons, contrôle technique et écoute automatique de tous les sons. Cette écoute a aussi fait ajouter quelques écritures correctes oubliées (liste dans `petit-jeu/RELECTURE.md`). Le nombre de phrases n'a donc pas été choisi en regardant un résultat de cette étude.

## 1. Deux études à ne pas mélanger

| | Étude 1, déjà faite | Étude 2, à faire |
|---|---|---|
| Statut | **Exploratoire** : on a regardé les résultats, puis ajusté des règles | **Confirmatoire** : tout est fixé avant |
| Date | 24 et 25 décembre 2026 | Après accord |
| Langues | Français et anglais. Autres langues : 2 sons chacune | Les 10 langues de l'interface |
| Sons | 577 sons notés, 229 phrases, 54,5 minutes | 1 640 sons : 160 phrases et 4 textes longs par langue |
| Sert à | Trouver des idées, mesurer vitesse et mémoire | Vérifier les idées, choisir le défaut |

L'étude 1 ne prouve pas à elle seule qu'un modèle gagne. Ses chiffres sont publiés avec le mot « exploratoire ».

## 2. Ce que le résultat veut dire

- Toutes les voix sont **synthétiques**. C'est dit dans le titre ou le résumé, et sur la page simple.
- Un chiffre vaut pour « ce modèle, notre conversion, dans Soufflé, sur ces phrases, avec ces voix ».
- **On ne compare jamais deux langues.** La longueur des mots, les déclinaisons et la qualité des voix changent. On compare des modèles dans une même langue.
- Un modèle est testé seulement dans les langues qu'il connaît.
- Le résultat principal vient de phrases seules. **Il ne dit rien des dictées longues**, là où l'étude 1 a vu de grands écarts. Les 4 textes longs par langue, d'une demi-minute environ, sont seulement décrits : c'est trop peu pour conclure.

## 3. Questions et hypothèses

**Question principale, posée pour chaque langue : quel modèle recommander par défaut, et l'écart est-il net ou à égalité ?**

| N° | Hypothèse | Langues | Test |
|---|---|---|---|
| H1 | Nano n'est pas moins bon que Whisper Turbo ni que Parakeet Ultra, à 2 points près | de en es fr it nl pl pt-BR | Non-infériorité, les deux comparaisons doivent passer |
| H2 | GigaAM n'est pas moins bon que Whisper Turbo ni que Parakeet Ultra, à 2 points près | ru | Non-infériorité, les deux comparaisons doivent passer |
| H3 | Parakeet Ultra n'est pas moins bon que Whisper Turbo, à 2 points près | ru uk | Non-infériorité |

Tout le reste est secondaire et présenté comme une description : autres modèles, types de phrases, volume, bruit, ponctuation.

**Pourquoi 2 points ?** Sur une dictée de 50 mots, 2 points font un mot faux de plus. C'est un choix de produit, pas une loi. Damien peut le changer avant le gel, pas après.

## 4. Modèles et versions

| Modèle | Fichiers testés | Langues du petit jeu |
|---|---|---|
| Whisper Large V3 Turbo | `ggerganov/whisper.cpp`, révision `5359861c` | les 10 |
| Whisper Turbo Q5 | même révision, fichier q5_0 | les 10 |
| Parakeet Ultra int8 | `damgoe/parakeet-ultra-onnx-int8`, révision `3e80cb29` | les 10 |
| Parakeet v3 int8, nouveau fichier | `istupakov/parakeet-tdt-0.6b-v3-onnx`. **Révision non fixée** dans le script : l'empreinte du fichier fait foi | les 10 |
| Cohere Transcribe 2.0 Nano int8 | `damgoe/cohere-transcribe-2.0-nano-onnx-int8`, révision `c34bf692` | 8, sans ru ni uk |
| GigaAM v4 e2e RNNT, en continu 640 ms, int8 | conversion **encore privée**, source `ai-sage/GigaAM-v4` révision `180301a1` | ru en |
| Kyutai STT 1B | `stt-1b-en_fr-candle` v1.0 | fr en |
| Kyutai STT 2.6B | `stt-2.6b-en` | en |

Les empreintes sha256 complètes sont dans `empreintes.txt` et `empreintes-programmes.txt` de l'étude 1. L'étude 2 doit retrouver les mêmes modèles, sinon elle s'arrête. L'ancien fichier Parakeet v3 n'est pas repris.

Programme : celui de l'étude 1, commit `cbeee7b6`, déjà compilé. Ce commit deviendra public tel quel si la branche GigaAM est fusionnée avec un commit de fusion, sans réécrire l'historique. Les fichiers de modèles doivent avoir les mêmes empreintes. Si le commit public est différent, c'est écrit dans les écarts. Moteurs : ONNX Runtime 1.24.4, parakeet-rs 0.5.0, whisper-rs 0.16 (whisper.cpp 1.8.3), candle 0.9.2.

Machine : MacBook Pro M4 Pro, 14 cœurs, 48 Go, macOS 27.0, sur secteur.

Langue : détection automatique, comme l'app aujourd'hui. **Ce passage décide.** Un second passage impose la langue pour Nano, Whisper Turbo et Q5. Il est secondaire : l'éditeur de Nano annonce une perte en automatique sur les sons de moins de 3 secondes, et 32 phrases sur 160 sont courtes. Si l'app impose un jour la langue choisie, il faudra une nouvelle étude pour changer le défaut.

Dictionnaire, réécriture et raccourcis de texte coupés.

## 5. Données de l'étude 2

- 160 phrases inventées et 4 textes longs, mêmes identifiants dans les 10 langues. Voir `petit-jeu/reference.md`.
- Quatre voix par langue : deux femmes, deux hommes. Même partage partout, dans chaque type : 40 phrases et 1 texte long par voix. Liste dans `petit-jeu/voix.json`, écrite avant les sons. La langue maternelle vient de la fiche de chaque voix, personne ne l'a vérifiée.
- Chaque phrase est lue une seule fois. La première version prévoyait 16 phrases lues par les quatre voix : elles sont retirées, car des phrases nouvelles apportent plus de précision que des relectures. L'effet d'une voix se voit donc seulement en l'enlevant du calcul.
- Création : ElevenLabs, modèle `eleven_v4`, réglages par défaut, code de langue imposé, une seule prise par phrase.
- Deux façons de créer. Toutes les phrases C, L et N, et une partie des P, sont créées une par une. Le reste des P, les A et les V sont créés par groupes de 7 à 15 phrases de la même voix, séparées par une longue pause, puis découpés sur le Mac. Raison : ElevenLabs limite le nombre de créations par jour. Les textes D ont chacun leur création. Le manifeste note le groupe, la position et les points de coupe. Le fichier entier est gardé.
- **Limite : la façon de créer est mêlée au type de phrase.** Tous les modèles entendent les mêmes sons, donc leur comparaison dans une langue reste juste. Mais on ne compare pas les types de phrases entre eux : un écart pourrait venir de la création.
- Les 30 phrases russes déjà testées avec la voix Milena ne sont pas reprises : les deux listes ont été comparées. Elles restent exploratoires.
- Les phrases à la première personne sont neutres. Une femme et un homme peuvent les lire sans faute d'accord.
- Voix choisies avant tout résultat, avec l'identifiant et la date. Jamais de clone, jamais une personne connue. En russe, Fedor a déjà servi : on ne le reprend pas.
- Format : WAV mono, 24 kHz, 16 bits, parole au niveau RMS 0,05, 0,3 s de silence avant et 0,7 s après.

**Relecture des phrases.** Toutes les phrases ont été relues par un outil automatique, pas par une personne : voir `petit-jeu/RELECTURE.md`. La relecture par une personne reste à faire dans les 10 langues. **C'est une limite de l'étude**, écrite à côté de chaque résultat. L'état à jour est dans `SUIVI-RELECTURE.md`.

- Tant qu'une langue n'est pas relue par une personne, sa mesure **ne remplace pas** le modèle prévu dans le billet SOU-427. Elle est publiée avec la mention « non relue ».
- Si la relecture corrige une phrase, on refait seulement ses sons, avant ou après les mesures. La phrase est remesurée pour tous les modèles de la langue. C'est noté dans les écarts.
- La personne qui relit ne voit pas les résultats.

**Contrôle des sons.** Un programme vérifie le format, la durée, le silence, la saturation et le niveau. Un outil de transcription qui n'est pas dans l'étude (Scribe, d'ElevenLabs) écoute tous les sons sans connaître le texte attendu, y compris chaque morceau découpé. Ces outils **signalent, ils ne décident jamais** : sinon on garderait les sons faciles. Les modèles testés ne servent pas au contrôle. Scribe et les voix viennent du même éditeur : il peut laisser passer un défaut commun.

- Tous les sons sont gardés et mesurés, même ceux qui sont signalés. On publie leur nombre, et le résultat avec et sans eux.
- Un son est écarté seulement si une personne qui parle la langue entend que la phrase n'est pas dite. Il est refait une fois. S'il est encore mauvais, la phrase est retirée **pour tous les modèles** de cette langue. Le nombre est publié.
- Une langue sans écoute par une personne porte la mention « sons non écoutés ».

## 6. Règle de comptage

Le taux d'erreur est : mots faux, oubliés ou ajoutés, divisés par les mots attendus.

- Le programme est `petit-jeu/regles.py`. Les écritures acceptées sont dans chaque fichier de langue. Tout est gelé avant les mesures.
- Majuscules et ponctuation ignorées. Accents comptés. « ё » vaut « е », « ß » vaut « ss ».
- Un nombre en lettres ou en chiffres est juste si l'écriture est dans la liste.
- « -5 » et « 5 » sont différents. « 2,5 » et « 25 » aussi.
- Le nombre de mots attendus vient toujours de la forme lue. Il est donc le même pour tous les modèles.
- Un texte vide, un plantage ou un délai dépassé compte comme une phrase entièrement fausse.

**Trois chiffres publiés, toujours ensemble :**

1. **Règle principale**, gelée. Elle seule sert à décider.
2. **Règle stricte** : une seule écriture acceptée, la forme lue.
3. **Règle principale sans les phrases N** (nombres), pour voir si le format des nombres change le classement.

Si une écriture juste a été oubliée dans la liste, on ne touche pas à la règle principale. On publie un quatrième chiffre, « après relecture ». La personne qui relit ne voit pas le nom du modèle.

Pour l'étude 1, on publie aussi trois règles : la règle finale, l'ancienne règle de la banque et une règle simple. Le niveau change beaucoup : Nano passe de 1,23 % à 6,79 % selon la règle. L'ordre ne change pas.

## 7. Statistiques

- L'unité de tirage est la **phrase**, pas le mot. Les 160 phrases principales sont tirées avec remise, à l'intérieur de chaque type (C, L, N, P, A, V). 10 000 tirages, graine 20270115.
- Les deux modèles comparés ont toujours les mêmes phrases tirées (comparaison par paires).
- On publie l'écart en points et son intervalle à 95 %.
- Valeur p d'une différence (écart net) : deux fois la plus petite part de tirages d'un côté de zéro, au moins 1 sur 10 000.
- Valeur p d'une non-infériorité (H1, H2, H3) : part des tirages où le modèle est pire de 2 points ou plus.
- Une non-infériorité passe si sa valeur p corrigée est sous 0,025.
- Correction de Holm : H1 sur les 8 langues, H3 sur les 2 langues. Dans H1 et H2, la valeur p d'une langue est la plus grande des deux comparaisons. H2 n'a qu'une langue : pas d'autre correction. Pour chercher un « écart net » (section 8), Holm porte sur tous les rivaux du modèle de départ dans la langue.
- H1, H2 et H3 servent à une phrase générale dans l'article. Le mot « à égalité » d'une langue (section 8) vient de l'intervalle à 95 % de cette langue.
- **Quatre voix, c'est peu.** On refait donc le calcul en enlevant une voix à la fois. Si la conclusion change, elle est dite « fragile ».
- Pas de répétition des textes : trois passages de l'étude 1 ont donné zéro texte différent.

**Précision attendue.** Simulation de jeux de 160 phrases à partir des sons courts de l'étude 1. L'intervalle entre deux bons modèles serait d'environ **plus ou moins 0,9 à 1,0 point**, au lieu de 1,2 à 1,4 avec 80 phrases. Un écart plus petit ne sera pas vu. Pour deux modèles proches, la chance de prouver la marge de 2 points passe d'environ 53 à 70 % à environ 76 à 94 %, selon les modèles. Ajouter des voix sur les mêmes phrases aide peu ; ajouter des phrases aide plus. C'est supposé pour les autres langues, car la simulation vient du français et de l'anglais.

## 8. Règle de décision, fixée maintenant

Pour chaque langue, il y a un modèle de départ : **Nano** là où il existe, **GigaAM** en russe, **Parakeet Ultra** en ukrainien. Le calcul est écrit dans `scripts/calcul.py`, gelé lui aussi.

1. **Écart net.** Un autre modèle prend la place si l'écart observé est d'au moins 1 point, si la valeur p corrigée est sous 0,05, et si la conclusion tient quand on enlève une voix.2. **À égalité.** Pas d'écart net, et le modèle de départ n'est pas pire que Whisper Turbo ni que Parakeet Ultra de 2 points ou plus (borne haute de l'intervalle). Le modèle de départ reste. On écrit « à égalité ».
3. **Indécis.** Ni l'un ni l'autre. Le modèle de départ reste, mais on écrit « non prouvé ».
4. **Veto.** Un modèle qui plante, ou qui rend un texte vide sur plus de 2 % des sons propres, ne peut pas être un défaut.

Si deux modèles battent nettement le départ, on prend celui qui a le moins d'erreurs. S'ils sont eux-mêmes à égalité, on prend le plus court délai de l'étude 1.

5. **Russe.** GigaAM reste s'il n'est pas pire que Whisper Turbo ni que Parakeet Ultra à 2 points près, et si aucun des deux ne le bat par un écart net. Sinon, le choix est Ultra, ou Turbo si Turbo bat Ultra par un écart net. Les autres modèles russes sont seulement décrits. Ici, « non prouvé » ne garde donc pas le modèle de départ.
6. **Langue non relue par une personne.** Le résultat est publié, mais ne change pas le modèle prévu dans SOU-427 (section 5).

Pourquoi ces départs : Nano et Ultra sont à égalité avec Turbo dans l'étude 1, et répondent environ 15 fois plus vite. Pour le russe, GigaAM est fait pour cette langue et c'est le souhait de Damien. Il doit seulement ne pas être moins bon, comme Nano ailleurs. Damien l'a approuvé le 25 décembre 2026, avant toute mesure.

Une égalité sur voix synthétiques ne contredit pas les chiffres publiés par un éditeur sur de vraies voix. Les phrases propres peuvent être trop faciles pour séparer les modèles : Whisper a fait 0 faute sur 227 mots russes dans l'étude 1.

## 9. Vitesse et mémoire

**Délai.** Temps entre la fin du son et le texte final. Son envoyé au rythme de la voix, modèle déjà chargé. On publie la médiane et le 95e centile. Le premier son de chaque bloc est retiré. C'est mesuré dans un petit programme qui utilise le moteur de l'app, **pas dans l'app** : le collage, la réécriture et le raccourci clavier ne sont pas comptés. C'est écrit à côté du chiffre.

**Calcul.** Secondes de calcul par minute de son, sur les sons longs.

**Mémoire.** Pic d'empreinte mémoire du processus. **Même son pour tous les modèles comparés.** L'étude 1 a pris 609 s pour la plupart, mais 35 s pour GigaAM et Kyutai 2.6B. Jusqu'à la nouvelle mesure, on publie seulement la comparaison sur 35 s.

**Conditions.** Secteur, une seule tâche lourde, ordre des modèles tourné, charge de la machine notée. Un bloc est refait en entier si la machine a ralenti pour cause de chaleur. On ne refait jamais un bloc parce que son chiffre surprend.

## 10. Risques des voix synthétiques

- Des modèles ont pu apprendre sur de la parole synthétique. Kyutai déclare 22 000 heures de dialogues synthétisés pour l'affinage sur longue durée. La fiche de Parakeet v3 indique un étiquetage « Synthetic, Human » : cela parle de l'étiquetage, pas forcément des voix. Whisper ne publie pas de liste. On ne sait pas si cela favorise un modèle ici.
- Une voix de synthèse est propre et régulière. Une étude de novembre 2026 sur le turc estime qu'un jeu fait avec des voix du commerce vaut une dizaine à quelques dizaines de vrais enregistrements. Elle dit aussi que ces jeux gardent en gros le classement, sans départager des modèles proches.
- Un seul générateur (ElevenLabs) donne un seul style de défauts. Un second générateur serait utile, mais aucun n'est libre de question : voir `PUBLICATION.md`. Sans second générateur, cette limite est écrite dans l'article.

## 11. Exclusions

Seulement : son mal lu (section 5), fichier cassé, modèle qui ne connaît pas la langue. Aucune phrase n'est retirée parce qu'un modèle la rate. Tout retrait est publié avec sa raison.

## 12. Ordre des étapes

1. Relecture automatique des phrases et des règles. Fait.
2. Création des sons et contrôle automatique. État dans `MESURES.md`.
3. Empreintes des textes, des règles et du calcul dans `GEL.txt`. Empreintes des sons dans `sons.sha256`, à côté des sons.
4. Accord de Damien le 25 décembre 2026 : marge de 2 points, départ russe, lancement des mesures dès que les sons sont prêts. Il n'a pas relu les phrases. Le gel devient définitif quand `GEL.txt` le dit.
5. Mesures, en deux nuits, par langues entières : tous les modèles d'une langue passent à la suite, la même nuit. Une langue peut passer seule dès que ses sons sont complets et contrôlés.
6. Calcul, une seule fois, avec `scripts/calcul.py`, déjà testé sur des données inventées.
7. Relecture par une personne dans chaque langue, avant ou après les mesures.
8. Publication de tous les résultats, même décevants, avec l'état de relecture de chaque langue.
