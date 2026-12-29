# Test sans découpage : le découpage du son ajoute-t-il des fautes ?

Écrit le 28 décembre 2026, avant toute mesure et avant la compilation de l'app d'essai. `GEL.txt` donne l'heure du gel et les empreintes. Après, tout changement va dans `ECARTS.md`, avec la date et la raison.

## 1. Question

Soufflé coupe le son en fenêtres de 4 à 7 secondes et décode chaque fenêtre à part. Avec les mêmes sons et les mêmes modèles, fait-il moins de fautes si le son entier est décodé en une fois ?

**C'est un test exploratoire.** L'idée vient des scores et des textes français déjà vus dans l'étude FLEURS (`exploration/VERIFICATION-FRANCAIS.md`). Les 676 sons sont les mêmes. Ce test peut donc montrer la cause sur ces sons, pas confirmer l'effet sur d'autres.

## 2. Conditions

| | Avec découpage | Sans découpage |
|---|---|---|
| Textes | Ceux de l'étude FLEURS, déjà mesurés, non refaits | Nouveaux |
| App | « Soufflé banc », commit cbeee7b6 | App d'essai, même commit |
| Décodage | Fenêtres de 4 à 7 s, plus des aperçus | Un seul décodage du son entier, à la fin, sans aperçu |

- 676 sons français, préparés à 0,05 RMS, inchangés. Trois modèles : Nano, Parakeet Ultra, Whisper Turbo. 2 028 mesures.
- Même passage : un processus neuf par son, `--transcribe-file`, langue automatique, mêmes modèles, même profil du banc en lecture seule.
- Ordre mélangé, graine 20271228. Reprise après coupure. Un échec compte comme un texte vide et n'est pas refait. Dix échecs de suite arrêtent tout : panne générale, à réparer.

**App d'essai.** `SOUFFLE_ESSAI_SANS_DECOUPAGE=1` garde tout le son jusqu'à la fin. `SOUFFLE_ESSAI_JOURNAL=1` écrit une ligne par décodage : taille de la fenêtre, son donné au modèle, pause ajoutée, durée. Le journal ne change pas le décodage. Sans ces variables, le chemin est celui du commit d'origine. Le code exact est dans `essai.diff`.

**Contrôle, avant la mesure.** Sans aucune variable, 60 sons par modèle tirés au hasard (graine 20271228) doivent redonner exactement les textes de FLEURS. Sinon, on cherche pourquoi avant de continuer.

**Témoins, pendant la mesure.** 100 sons tirés au hasard, les mêmes pour les trois modèles, passent aussi avec découpage dans la même série mélangée. Ils servent à comparer les temps de calcul le même jour, et à revoir que les textes n'ont pas bougé. Les temps de FLEURS datent d'un autre jour et ne sont pas utilisés.

## 3. Ce qui change en même temps que la coupe

Lu dans le code avant les mesures. Ces effets font partie du passage à une seule fenêtre. On ne les corrige pas, on les compte quand c'est possible.

- **Pause ajoutée.** Nano et Ultra reçoivent un court silence de chaque côté (0,25 s et 0,5 s) quand la parole ne touche aucun bord de la fenêtre. C'est rare avec le découpage et sera fréquent sans.
- **Filtre de silence.** Il juge et rogne le son entier, pas chaque fenêtre. Les pauses au milieu restent.
- **Langue de Whisper.** Détectée une fois sur le son entier, au lieu d'une détection par fenêtre avec la langue déjà entendue en réserve.
- **Rejet « pas de parole » de Whisper.** Il jette une fenêtre. Sans découpage, il jetterait tout le texte.
- **Filtre des génériques inventés.** Il agit au bout de chaque morceau de texte. Sans découpage, il n'y a plus qu'un bout.
- **Aperçus.** Aucun sans découpage. Ils ne changent pas le texte final, mais ils comptent dans le temps total avec découpage.

L'effet mesuré est donc celui du **passage à une seule fenêtre dans Soufflé**, pas de la coupe toute seule.

## 4. Limites des moteurs et sons trop longs

Lu dans le code des bibliothèques. Whisper : 30 s, puis un nouveau bloc sans tenir compte des mots. Nano (parakeet-rs 0.5.0) : la valeur du code est 35 s, malgré un commentaire qui parle de 30 s. Ultra : aucune coupe trouvée dans parakeet-rs. Les sons vont de 3,5 à 33,5 s ; un seul fichier dépasse 30 s, le suivant fait 28,7 s.

**Règle.** Un son est « trop long » si le son donné à l'un des trois modèles, d'après le journal, dépasse 30 s. Il est mesuré comme les autres, mais **retiré du résultat principal pour les trois modèles** et montré à part. Le résultat avec tous les sons est donné aussi.

## 5. Comptage

Deux règles, importées, pas recopiées.
- **Règle principale** : celle gelée de FLEURS (`regles3.py`), sur le texte de référence brut.
- **Règle courante** : celle de `verif_fr.py` (minuscules, ponctuation retirée), sur le texte de référence normalisé de FLEURS.

Vérifié sur les textes déjà connus : 6,05 / 6,27 / 8,09 avec la première, 6,94 / 7,41 / 8,87 avec la seconde (Nano, Ultra, Whisper Turbo).

## 6. Calcul et lecture

- Écart apparié par modèle : taux sans découpage moins taux avec, en points. **Négatif : le découpage ajoute des fautes.**
- Intervalle à 95 % : 10 000 tirages de phrases avec toutes leurs lectures, graine 20270115, comme FLEURS. Correction de Holm sur les trois modèles.
- **Lecture, par modèle, sur la règle principale.** Intervalle entièrement sous zéro et p corrigée sous 0,05 : le découpage ajoute des fautes. Entièrement au-dessus : il en évite. Sinon : pas d'effet montré. On dit si l'écart atteint 1 point. Si tout l'intervalle est entre -1 et +1, un effet de 1 point ou plus est peu probable.
- **Réponse générale.** « Oui » si les trois modèles montrent un ajout. Sinon la réponse est donnée modèle par modèle.
- Si la règle courante ne donne pas le même sens, on le dit : le résultat est alors fragile.
- Écarts entre modèles, avec et sans découpage, et leur changement, avec intervalle.
- Trois groupes de durée (tiers), pour regarder seulement.

**Effets de bord**, avec la règle principale :
- améliorés, dégradés : moins ou plus de fautes sur le son ;
- vide : aucun mot ;
- tronqué : au moins 3 mots oubliés à la toute fin, ou moins de 70 % du nombre de mots attendus ;
- bloc oublié : au moins 3 mots oubliés de suite, n'importe où ;
- répétition : 3 mots ou plus écrits deux fois de suite, ou 1 ou 2 mots écrits trois fois de suite, absents de la référence ;
- mots ajoutés à la fin : au moins un mot en trop après le dernier mot attendu.

**Temps.** Médiane et 95e centile. D'abord la somme des décodages finaux, sans les aperçus. Puis le temps total de l'app, aperçus compris. Le chargement du modèle n'est pas compté.

## 7. Limites

- Phrases lues de type Wikipédia, en français, courtes. Rien sur la dictée libre ni sur les longues dictées.
- Un seul Mac. Les références ne sont pas parfaites.
- Pendant une dictée, le texte arrive en direct. Décoder tout à la fin changerait l'attente. **Ce test ne dit pas que l'app doit changer.**
- Il ne dit pas quelle partie du gain ou de la perte vient de la coupe et laquelle vient de la section 3.
