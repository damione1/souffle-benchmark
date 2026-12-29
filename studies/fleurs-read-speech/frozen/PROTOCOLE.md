# Étude 3 : les modèles de dictée sur de vraies voix (FLEURS)

Version du 27 décembre 2026, écrite avant qu'un modèle ait transcrit un son de FLEURS. `GEL.txt` dit si elle est gelée, et depuis quelle heure.

**En bref.** Huit modèles de dictée transcrivent 7 524 phrases lues par de vraies personnes, en 10 langues, dans Soufflé. **Le résultat principal porte sur des sons remontés** : chaque son est amené au niveau de l'étude 2, car beaucoup sont très faibles au départ. Ce que Soufflé fait des sons laissés tels quels est mesuré à part, en anglais et en français. L'étude complète l'étude 2, elle ne la remplace pas.

Ces deux phrases sur le niveau du son doivent figurer dans tout résumé des résultats.

Geler veut dire : noter dans `GEL.txt` l'empreinte sha256 de ce fichier, des programmes, des sons préparés et du plan, puis ne plus rien changer. Après, tout changement va dans une liste d'écarts, avec la date et la raison.

## 1. À quoi sert cette étude

FLEURS est un **complément de l'étude 2, pas un arbitre**. Chaque étude a une force et une faiblesse opposées.

| | Étude 2 | Étude 3 (FLEURS) |
|---|---|---|
| Phrases | Inventées pour l'étude, donc jamais vues par un modèle | Publiques depuis 2022 |
| Voix | Synthétiques | Vraies personnes |
| Son | Propre et régulier | Micros, pièces et niveaux variés |
| Risque principal | Trop facile, trop propre | Exposition possible des modèles |

**Les résultats de l'étude 2 sont déjà connus** au moment d'écrire ce protocole. Le modèle conseillé a été gardé dans les 10 langues. Les règles ci-dessous sont écrites en le sachant. Des résultats FLEURS publiés par des laboratoires sont connus aussi (section 2). L'étude 3 n'est donc pas faite à l'aveugle : seules nos propres mesures sont inconnues.

### Ce que l'étude peut dire
- Si le conseil de l'étude 2 tient aussi sur de vraies voix, pour des phrases lues.
- Comment ces modèles se classent **dans Soufflé**, avec nos conversions, sur un Mac.

### Ce qu'elle ne peut pas dire
- Rien sur la dictée libre : ce sont des phrases de type Wikipédia, lues à voix haute. Il n'y a ni hésitations ni corrections.
- L'espagnol est celui d'Amérique latine (`es_419`), le portugais celui du Brésil.
- On ne compare jamais deux langues entre elles.
- Un seul Mac. Le délai n'est pas mesuré ici : celui de l'étude 1 reste la référence.
- Nos taux ne se comparent pas à ceux publiés ailleurs. Le comptage change beaucoup le chiffre : pour le même modèle Parakeet Ultra en néerlandais, sa fiche donne 5,46 % et celle de Cohere 6,57 %.
- FLEURS ne dit pas qui parle. On ne peut pas vérifier l'effet d'une voix. Si peu de personnes ont lu beaucoup de phrases, nos intervalles sont trop étroits.

## 2. Exposition possible des modèles à FLEURS

FLEURS est public et sert souvent de test. Un modèle a pu le voir à l'entraînement, ou ses réglages ont pu être choisis en regardant ce test. **Ce n'est pas vérifiable de l'extérieur. Nous n'affirmons pas qu'un modèle a été entraîné dessus.** Voici ce que déclarent les fiches officielles, lues le 27 décembre 2026.

| Modèle | Données d'entraînement déclarées | FLEURS dans la fiche |
|---|---|---|
| Whisper Turbo et Q5 ([fiche](https://huggingface.co/openai/whisper-large-v3-turbo), [article](https://arxiv.org/abs/2212.04356)) | Plus de 5 millions d'heures, sans liste des sources | L'article publie des résultats FLEURS. Il dit avoir retiré les doublons avec les jeux de test jugés les plus à risque, et cite seulement TED-LIUM 3 |
| Parakeet v3 ([fiche](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3), version `541d1f99`) | Granary (660 000 h) et NeMo ASR Set 3.0 (10 000 h), avec une liste de sources où FLEURS n'est pas cité | Cité comme jeu d'évaluation, avec des taux par langue |
| Parakeet Ultra ([fiche](https://huggingface.co/moondream/parakeet-ultra), version `73175eb7`) | Dit seulement que c'est Parakeet v3 entraîné davantage. Les données ajoutées ne sont pas décrites | Résultats sur le test FLEURS, langue par langue. Le gain sur FLEURS est mis en avant |
| Nano ([fiche](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano), version `d99838e2`) | Entraîné depuis zéro sur 14 langues. Sources non décrites dans la fiche | Résultats sur FLEURS, langue par langue |
| GigaAM v4 ([fiche](https://huggingface.co/ai-sage/GigaAM-v4), version `180301a1`) | 7 millions d'heures sans texte, 58 000 h avec texte. Sources non nommées | Pas cité |
| Kyutai 1B et 2.6B ([fiche](https://huggingface.co/kyutai/stt-1b-en_fr), version `1c34c6b4`) | 2,5 millions d'heures de sons publics pour les deux. Puis, pour le 2.6B : 24 000 h de jeux publics non nommés, LibriSpeech et des dialogues synthétiques. Pour le 1B : Fisher et des données privées | Pas cité |

« Pas cité » ne veut pas dire « pas utilisé ». « Cité comme évaluation » ne veut pas dire « entraîné dessus ».

Conséquence : si un modèle gagne ici, l'exposition est une explication possible qu'on ne pourra ni prouver ni écarter. Si un modèle rend des textes vides sur de vraies voix, l'exposition ne l'explique pas.

## 3. Le jeu

Source : [google/fleurs](https://huggingface.co/datasets/google/fleurs), licence CC BY 4.0, version `70bb2e84b976b7e960aa89f1c648e09c59f894dd`. Partie test seulement, 10 langues. [Article](https://arxiv.org/abs/2205.12446). Tailles et empreintes : `fleurs/archives/telechargement.json`. Description complète : `description-jeu.json`. Les sons ne sont pas republiés.

| Langue | Sons | Phrases | Lues par 1 / 2 / 3 personnes | Heures | Phrases à nombres |
|---|---|---|---|---|---|
| fr | 676 | 332 | 92 / 136 / 104 | 1,95 | 102 |
| en | 647 | 350 | 53 / 297 / 0 | 1,77 | 105 |
| de | 862 | 347 | 37 / 105 / 205 | 3,15 | 104 |
| es | 908 | 348 | 26 / 84 / 238 | 3,09 | 99 |
| it | 865 | 346 | 35 / 103 / 208 | 3,52 | 106 |
| nl | 364 | 251 | 151 / 87 / 13 | 0,97 | 75 |
| pl | 758 | 330 | 57 / 118 / 155 | 2,05 | 97 |
| pt-BR | 919 | 349 | 19 / 90 / 240 | 3,24 | 108 |
| ru | 775 | 344 | 45 / 167 / 132 | 2,50 | 102 |
| uk | 750 | 329 | 64 / 109 / 156 | 2,26 | 99 |

7 524 sons, 24,5 heures. Aucun fichier absent, vide, en double ou illisible. **Tous les sons sont gardés**, même les mauvais. Rien ne sera exclu après coup.

## 4. Mesure

- Même app « Soufflé banc » et mêmes modèles que l'étude 2. Les empreintes sont vérifiées à chaque lancement. Une différence arrête tout.
- Même passage que l'étude 2 : un processus neuf par son, `--transcribe-file`, **langue automatique**.
- Huit modèles, chacun dans les langues qu'il connaît, comme dans l'étude 2. Total : 39 487 mesures.
- **Fréquence.** Les sons de FLEURS sont en 16 kHz. L'app les donne tels quels aux modèles de 16 kHz. Pour Kyutai (24 kHz), elle les convertit avec le même programme que pour le micro. L'étude 2 partait de sons en 24 kHz.
- **Ordre.** Toutes les mesures sont mélangées avec une graine fixe (20271227). Une coupure ne touche donc pas une langue ou un modèle en particulier.
- **Lots.** [note d'organisation retirée] Reprise : relancer la même commande.
- **Contrôle.** Le calcul refuse de partir s'il manque une mesure ou s'il y a un doublon. Personne ne calcule de taux avant la fin.
- **Échecs.** Un plantage ou un délai dépassé (120 s plus 6 fois la durée du son) compte comme un texte vide, donc comme des mots tous faux. Il n'est pas refait.
- **Panne générale.** Dix échecs de suite arrêtent tout : comme l'ordre est mélangé, ils ne viennent pas d'un modèle ou d'un son. Ces dix échecs vont dans un fichier à part, qui est gardé et signalé, et les mesures sont refaites après réparation.

### Niveau du son
Les niveaux de FLEURS sont très inégaux. En anglais, la parole est à 0,0013 RMS au milieu du classement, soit 32 dB sous l'étude 2. Soufflé ignore les sons trop faibles avant même d'appeler certains modèles. Sans correction, on mesurerait ce filtre plus que les modèles.

Règle : **un seul gain par son, qui amène la parole à 0,05 RMS**, comme dans l'étude 2, sans dépasser 0,98 de crête. Rien n'est filtré, coupé ni ajouté. Le bruit monte autant que la voix. Seulement 4 sons sur 7 524 n'atteignent pas 0,05 à cause de leur crête.

Niveau de la parole dans les fichiers d'origine, en dB (0,05 RMS vaut −26 dB). Les pauses ne comptent pas.

| Langue | Plus faible | 5 % | 25 % | Milieu | 75 % | 95 % | Plus fort | Sons sous −45 dB |
|---|---|---|---|---|---|---|---|---|
| fr | -61 | -44 | -40 | -27 | -21 | -20 | -19 | 28 sur 676 |
| en | -69 | -65 | -61 | -58 | -29 | -20 | -17 | 471 sur 647 |
| de | -43 | -40 | -33 | -28 | -23 | -20 | -18 | 0 sur 862 |
| es | -31 | -28 | -25 | -22 | -18 | -16 | -15 | 0 sur 908 |
| it | -35 | -29 | -27 | -24 | -22 | -19 | -17 | 0 sur 865 |
| nl | -56 | -53 | -50 | -48 | -46 | -27 | -20 | 297 sur 364 |
| pl | -53 | -51 | -46 | -33 | -29 | -25 | -22 | 252 sur 758 |
| pt-BR | -33 | -29 | -27 | -21 | -16 | -14 | -13 | 0 sur 919 |
| ru | -56 | -52 | -38 | -36 | -29 | -23 | -21 | 88 sur 775 |
| uk | -67 | -64 | -56 | -27 | -20 | -16 | -14 | 194 sur 750 |

Les langues les plus touchées sont l'anglais, le néerlandais, le polonais et l'ukrainien. Le français a peu de sons sous −45 dB, mais certains descendent à −61 dB.

**Mesure secondaire : ce que Soufflé fait d'une voix très faible.** En anglais et en français, les sons d'origine passent aussi sans gain, avec Nano, Whisper Turbo et Parakeet Ultra (3 969 mesures). On compare le même son avec et sans gain, pour tous les sons, puis pour ceux sous −45 dB et les autres. **Ce n'est pas une mesure des modèles** : elle mélange le modèle et le filtre de Soufflé. Elle ne sert ni aux hypothèses ni à la lecture de la section 7.

**Essai à blanc** (sons de l'étude 2 seulement, 605 mesures, aucune erreur) :

| Sons de l'étude 2 | Mesures | Taux maintenant | Taux des mêmes sons dans l'étude 2 |
|---|---|---|---|
| Refaits tels quels (24 kHz) | 92 | 1,0 % | 1,0 %, textes tous identiques |
| Convertis en 16 kHz, Whisper | 108 | 1,3 % | 1,8 % |
| Convertis en 16 kHz, autres modèles | 168 | 1,0 % | 1,1 % |
| Baissés au niveau de l'anglais de FLEURS, Whisper | 48 | **12,4 %** | 1,6 % |
| Baissés au même niveau, autres modèles | 79 | **3,9 %** | 0,7 % |
| Baissés, puis remontés par notre règle, Whisper | 33 | 1,6 % | 1,4 % |
| Baissés, puis remontés, autres modèles | 77 | 1,0 % | 1,1 % |

Les taux sont ceux de la règle principale de cette étude. L'app redonne le même texte pour le même son. Le 16 kHz change parfois un mot, sans perte visible. Le niveau très faible fait beaucoup de fautes, surtout avec Whisper, et notre gain les enlève presque toutes. L'essai avait 1 180 mesures prévues dans un ordre mélangé ; il a été arrêté à 605 [note d'organisation retirée].

## 5. Comptage

Le texte de référence est la colonne `raw_transcription`. FLEURS y écrit souvent les nombres en chiffres, alors que certains modèles les écrivent en lettres. Compter cela comme une faute favoriserait un style d'écriture.

**Règle principale.** La même transformation est faite sur la référence et sur le texte du modèle :
- majuscules et ponctuation retirées, apostrophes et tirets unifiés ;
- nombres, ordinaux et chiffres romains mis en chiffres dans les 10 langues ;
- heures, fractions, pourcentages, monnaies et unités courantes sous une seule écriture ;
- une liste courte d'abréviations par langue (« av. J.-C. », « n. Chr. », « т. д. ») ;
- une différence d'espace ou de trait d'union seule n'est pas une faute, si un seul mot d'un côté en vaut deux à quatre de l'autre (« week-end », « weekend »). « ferry to Nantucket » écrit « Ferryton Antucket » reste une faute ;
- **les accents comptent**.

Ce qui change selon la langue :

| Langue | Points propres |
|---|---|
| Toutes | « 1 » vaut « un » (ou « one », « ein »), qui reste un mot ; « 2 » vaut « second » |
| en | « 11:35 pm », « A.D. », années « nineteen ninety ». Les contractions et l'orthographe américaine ou britannique ne sont pas unifiées |
| fr | « 7 h 30 », « XIXe », « av. J.-C. », œ vaut oe |
| de, nl | Nombres en un seul mot (« dreiundzwanzig », « tweeëntwintig »), « 15. August », « 12e » |
| es, pt-BR | « d. C. », « 11º », « 800 mil », « R$ ». Le texte `es_419` suit les règles de l'espagnol |
| it | Nombres en un seul mot, « XII secolo », « d.C. » |
| pl | Cas et ordinaux déclinés, « n.e. », « r. », « np. » |
| ru, uk | Cas et ordinaux déclinés, « н. э. », « г. », « р. », « 20-ти » |

**Contrôle sans modèle sur FLEURS.** Le jeu donne chaque phrase avec et sans ponctuation. Comparées par la règle principale, les deux doivent donner zéro faute. Il en reste de 0 à 0,22 % selon la langue. Elles viennent des chiffres romains en minuscules (« xix »), des abréviations sans point et de quelques erreurs du jeu. Liste : `scripts/controle_references.py`.

**Règle stricte.** La normalisation de l'étude 2, sans rien d'autre. « 25 » et « vingt-cinq » sont différents.

**Sans les phrases à nombres.** La règle principale sur les phrases sans aucun nombre. Le tri se fait sur la référence seule.

Le taux est la somme des fautes divisée par la somme des mots attendus. Les programmes : `scripts/regles3.py`, `scripts/nombres.py`, 109 exemples inventés dans `scripts/test_regles3.py`.

**Contrôle fait sur l'étude 2.** La nouvelle règle a été essayée sur les textes de l'étude 2, sans la liste d'écritures acceptées faite à la main. Les taux sont proches de la règle principale de l'étude 2 : en moyenne −0,08 point pour Nano (de −0,5 à +0,2 selon la langue), −0,02 pour Whisper Turbo (−0,6 à +0,3), −0,05 pour Parakeet Ultra (−0,8 à +0,4), −0,3 pour GigaAM (−1,0 en anglais, +0,5 en russe). Une différence de quelques dixièmes entre deux modèles peut donc venir du comptage. La règle stricte est bien plus loin. Une première version ajoutait jusqu'à 1 point aux modèles qui écrivent « 2,5 kg » ou « 4719 », et presque rien à Nano. Elle a été corrigée avant toute mesure sur FLEURS.

**Ce que font les autres.**
- [Whisper](https://arxiv.org/abs/2212.04356), annexe C : ponctuation et majuscules retirées ; nombres convertis en chiffres en anglais seulement. Son [programme](https://github.com/openai/whisper/blob/main/whisper/normalizers/basic.py) retire aussi le texte entre parenthèses. Nous ne le faisons pas : dans FLEURS, ce texte est lu.
- [Open ASR Leaderboard](https://github.com/huggingface/open_asr_leaderboard) : nombres convertis en lettres, accents gardés, mots composés réunis si seule l'espace change. Notre règle a le même but, dans l'autre sens.
- [Parakeet v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) : ponctuation et majuscules retirées, rien sur les nombres.

**Références douteuses.** Une personne a pu lire autre chose que le texte. Un son est signalé si Whisper Turbo, Parakeet Ultra et le modèle conseillé font **la même faute au même endroit**. En ukrainien, il n'y a que deux familles de modèles, donc le signal est plus faible. Les sons signalés restent dans le résultat principal. On publie aussi le taux sans eux. Limite : le modèle conseillé sert à créer le signal, donc le taux « sans références douteuses » peut l'avantager face aux modèles qui n'y servent pas (Q5, Parakeet v3, Kyutai).

## 6. Calcul

- Intervalle à 95 % : 10 000 tirages (graine 20270115). On tire des **phrases**, avec toutes leurs lectures, et non des sons. Plusieurs lectures de la même phrase ne sont pas indépendantes.
- Même tirage pour tous les modèles : on compare toujours sur les mêmes sons.
- Marge : **2 points**, comme l'étude 2. Correction de Holm.

| | Hypothèse | Langues |
|---|---|---|
| H1 | Nano n'est pas moins bon que Whisper Turbo ni que Parakeet Ultra, à 2 points près | de en es fr it nl pl pt-BR |
| H2 | GigaAM n'est pas moins bon que Whisper Turbo ni que Parakeet Ultra, à 2 points près | ru |
| H3 | Parakeet Ultra n'est pas moins bon que Whisper Turbo, à 2 points près | ru uk |

Seuil 0,025 après Holm, par famille d'hypothèses.

**Écart net.** Un modèle est nettement meilleur que le modèle conseillé si les trois conditions sont vraies :
1. l'écart est d'au moins 1 point ;
2. la valeur p corrigée est sous 0,05 ;
3. l'écart est solide : il tient sans les phrases à nombres (encore 1 point ou plus, intervalle sans zéro), et il va dans le même sens pour les hommes et pour les femmes.

L'étude 2 demandait que l'écart tienne sans chaque voix. FLEURS ne donne pas les voix : la condition 3 la remplace. Le contrôle par genre n'est possible qu'en fr, en, es, pl et ru. En de, nl, pt-BR et uk, toutes les voix sont notées « homme ». En italien, il y a trop peu d'hommes (38 sons).

**Secondaire, annoncé comme tel.** Tous les écarts entre deux modèles d'une même langue, avec Holm dans la langue. Cela couvre les paires des pages du site, dont Parakeet Ultra contre Whisper Turbo. Aussi : taux par genre, textes vides, mots ajoutés à la fin (« merci », « thank you »).

## 7. Comment lire le résultat, décidé d'avance

Pour chaque langue, le modèle conseillé par l'étude 2 est comparé aux autres. Un seul des trois cas s'applique. Le programme le choisit.

Cette lecture remplace la règle de choix de l'étude 2, y compris le repli prévu pour le russe : ici, aucun programme ne désigne un nouveau modèle.

**Accord.** Aucun modèle n'est nettement meilleur, et le modèle conseillé n'est pas pire de 2 points ou plus que Whisper Turbo ni que Parakeet Ultra (borne haute de l'intervalle).
La borne haute d'un intervalle à 95 % laisse 2,5 % des tirages au-dessus. C'est donc le même niveau que le seuil 0,025 de H1, H2 et H3, pour chaque comparaison. Une différence : « Accord » se lit langue par langue, sans correction de Holm, alors que H1 et H3 sont corrigées pour le nombre de langues. Une langue peut donc être en « accord » sans que son hypothèse passe. Dans ce cas, on publie les deux et on ne dit pas que l'hypothèse est prouvée. Pour le russe avec GigaAM (H2), les deux sont identiques, sauf si un écart est fragile ou net.
On écrit : « Le conseil tient aussi sur de vraies voix lues. » On ne dit pas que c'est une preuve indépendante : l'app et les règles sont les mêmes, et l'exposition reste possible.

**Désaccord.** Un modèle est nettement meilleur que le modèle conseillé, ou l'intervalle entier montre que le modèle conseillé est pire de 2 points ou plus, ou il rend plus de 2 % de textes vides ou d'échecs.
On **publie les deux études côte à côte**, au même endroit et avec la même taille. On ne choisit pas après coup celle qui arrange. On ne fait pas de moyenne des deux. On cite les deux explications possibles : des voix synthétiques trop faciles, ou une exposition à FLEURS. On dit qu'on ne sait pas les départager.

**Écart non départagé.** Ni l'un ni l'autre : l'intervalle est trop large, ou un écart remplit les conditions 1 et 2 mais pas la 3 (« écart fragile »).
On écrit : « Cette mesure ne tranche pas. » Ce n'est ni un accord, ni une égalité. Le conseil reste celui de l'étude 2.

### Quel résultat ferait revoir le modèle conseillé
Une révision s'ouvre pour une langue dans l'un de ces cas :
- plus de 2 % de textes vides ou d'échecs pour le modèle conseillé. L'exposition n'explique pas cela, donc c'est le signal le plus fort ;
- le modèle conseillé est pire de 2 points ou plus, intervalle entier ;
- un autre modèle est nettement meilleur, **et** l'avantage de ce même modèle se voit aussi avec la règle stricte (intervalle sans zéro). Si ce modèle est Whisper Turbo ou Parakeet Ultra, son avantage doit aussi se voir sans les références douteuses.

Pourquoi cette différence : le signal « référence douteuse » est fait avec Whisper Turbo, Parakeet Ultra et le modèle conseillé. Il enlève leurs fautes communes. Il peut donc effacer l'avantage réel d'un modèle qui n'y sert pas (Q5, Parakeet v3, Kyutai, GigaAM en anglais). Pour eux, le taux sans références douteuses est publié à titre d'information et ne bloque rien.

Une révision ne change pas le conseil toute seule. Le désaccord est publié, et la décision pour l'app revient à l'auteur. L'étude recommande d'attendre une troisième mesure, avec de vraies voix, des phrases **jamais publiées** et des règles écrites avant. En attendant sa décision, le site garde le conseil et affiche le désaccord à côté. Exception : pour des textes vides, on cherche d'abord une panne de Soufflé.

Un accord ou un cas non départagé ne change rien au conseil. Un résultat favorable au modèle conseillé ne permet pas de baisser la marge ni d'écrire « meilleur » si l'écart n'est pas net.

## 8. Précision attendue

Simulation avec la vraie structure du jeu (phrases, lectures, mots) et des fautes inventées, 300 mondes par case (`scripts/simulation.py`). Taux de départ : ceux publiés pour Parakeet Ultra. « Prudent » suppose des fautes très groupées, « favorable » des fautes mieux réparties. La réalité est sans doute entre les deux.

| Langue | Demi-largeur de l'intervalle, en points | Chance de prouver la marge si les modèles sont égaux | Chance de voir un vrai écart de 2 points |
|---|---|---|---|
| it | 0,4 à 0,7 | 100 % | 93 à 100 % |
| es | 0,5 à 0,8 | 99 à 100 % | 90 à 100 % |
| de | 0,6 à 1,0 | 95 à 100 % | 77 à 99 % |
| pt-BR | 0,7 à 1,0 | 95 à 100 % | 74 à 99 % |
| en | 0,7 à 1,1 | 91 à 100 % | 67 à 99 % |
| fr | 0,8 à 1,2 | 83 à 99 % | 60 à 98 % |
| uk | 0,9 à 1,3 | 87 à 98 % | 61 à 97 % |
| ru | 0,9 à 1,3 | 85 à 99 % | 53 à 95 % |
| pl | 1,0 à 1,4 | 80 à 96 % | 47 à 93 % |
| nl | 1,3 à 1,8 | 52 à 86 % | 30 à 78 % |

Un écart sous 1 point ne sera pas vu dans la plupart des langues. **Le néerlandais risque de finir « non départagé »**, même si les modèles sont égaux. Ces chances sont un peu optimistes : elles ne comptent ni Holm ni la condition 3.

## 9. Choix faits avant le gel

Réponses reçues de la session principale le 27 décembre 2026, après relecture du protocole.

1. **Niveau du son** : gain fixe à 0,05 RMS pour tous les sons du résultat principal.
2. **Mesure au niveau d'origine** : anglais et français, secondaire (section 4).
3. **Contrôle des voix** : remplacé par la condition 3 de l'écart net (section 6). C'est plus faible que l'étude 2.
4. **Nombres et mots collés** : la règle de la section 5.
5. **Langue imposée** : pas refaite. L'étude 2 l'avait en mesure secondaire.
6. **Whisper Q5** : gardé, comme dans l'étude 2.
7. **Désaccord** : il ouvre une révision et se publie. La décision pour l'app revient à l'auteur.

Durée estimée des mesures principales : **environ 33 heures sans interruption**, estimées avec les temps de l'essai à blanc. [note d'organisation retirée] Whisper Turbo et Whisper Q5 prennent 11 heures chacun, tous les autres modèles ensemble 9 heures. La mesure au niveau d'origine ajoute environ 2,3 heures. Elle passe après les mesures principales.
