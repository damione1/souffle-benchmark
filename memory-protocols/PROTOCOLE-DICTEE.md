# Pic de mémoire pendant une vraie dictée

Complément de PROTOCOLE-MEMOIRE.md, écrit avant la série. Ajouté parce que Damien a autorisé le micro de « Soufflé banc » le 25 décembre vers 18 h 38, en cliquant lui-même.

**Question.** Combien de mémoire prend la vraie app au plus haut d'une dictée, par modèle ?

**Déjà vu avant d'écrire.** Une dictée pilote avec Nano (35 s) : 1 520 Mo chargé, 1 859 Mo au pic. Les pilotes sans dictée du même modèle donnaient 830 à 900 Mo chargé : la mémoire marquée récupérable (environ 630 Mo) n'était sans doute pas encore rendue (supposé). Ce pilote n'entre pas dans les résultats.

**Mesure.** App neuve à chaque fois. Modèle chargé, 30 s de pose, 30 s de lecture. Puis remise à zéro du pic d'intervalle, raccourci clavier simulé, voix de synthèse jouée dans le micro virtuel, raccourci, texte rendu, 3 s. Valeur : pic d'empreinte (phys_footprint) donné par le noyau sur l'intervalle. Réécriture par IA éteinte. Pas d'attente de la libération : elle est mesurée dans l'autre série.

**Sons.** 35 s : J03-antoine (anglais). 609 s : U-10min (français). La langue change avec la durée : l'effet de la durée seule n'est donc pas isolé. Kyutai 2.6B ne connaît que l'anglais : sa mesure à 609 s vaut pour la mémoire, pas pour le texte.

**Essais.** 35 s : 5 blocs de 8 modèles (graine 20261226). 609 s : 3 blocs (graine 20261227), car un bloc dure environ 1 h 45. Ordre au hasard dans chaque bloc. Ordre des séries : dictées de 35 s, reste de la série principale, dictées de 609 s.

**Gardes.** Arrêt si l'app ouvre un autre micro que le virtuel. Départ après 5 minutes sans clavier ni souris, arrêt si une personne revient. Presse-papiers entier remis.

**Exclusion.** Une mesure est hors calcul si elle a une erreur, si elle est interrompue, si la dictée n'est pas finie ou si le texte est vide. Elle reste dans brut/dictee/ et elle est comptée dans les résultats.

**Calcul.** Toutes les valeurs, médiane, plus petite, plus grande. Égalité : même règle que PROTOCOLE-MEMOIRE.md (100 Mo et étendues séparées).

**Prévision.** Le pic de l'app dépasse celui du petit programme pour le même son, d'environ l'app vide (120 à 140 Mo). Si l'écart est à plus de 100 Mo de cette prévision, elle est fausse.
