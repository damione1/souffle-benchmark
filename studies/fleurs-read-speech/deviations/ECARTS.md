# Écarts et ajouts

Écrit le 29 décembre 2026, après les résultats. L'étude principale n'avait pas de liste : le protocole n'en demandait une qu'en cas de changement. La liste écrite pendant le test d'un seul tenant est dans [single-piece/ECARTS.md](../single-piece/ECARTS.md).

## Étude principale

- Aucune règle, aucun seuil et aucun programme n'a changé après le gel du 27 décembre 2026. Aucune mesure ne manque et aucune n'a été refaite.
- **Règle absente du protocole.** Le programme gelé compte « ё » et « е » comme la même lettre, et « ß » comme « ss ». Le protocole ne le disait pas. Trouvé le 28 décembre 2026 avec le deuxième comptage.
- **Essai à blanc.** Le protocole décrit 605 mesures. Le fichier gelé en contient 611 : son tableau porte sur les 605 premières lignes. Ce sont des phrases de l'étude sur voix synthétiques, pas de FLEURS.

## Ajouts faits après avoir vu les scores, le 28 décembre 2026

- La lecture des écarts en faveur du modèle proposé, les écarts sans les mots ajoutés à la fin et le compte de la marque `<unk>`. Le compte des mots ajoutés à la fin était dans le protocole. Sa lecture ne l'était pas.
- La vérification des taux français, le test d'un seul tenant et la comparaison avec les taux des labos.
- Un programme (`exploration/indep.py`) qui donne les mêmes taux stricts, à trois fautes près, pour huit couples langue et modèle, dans quatre langues. Il ne vérifie pas la règle principale.
- Le deuxième comptage de la règle principale : voir [second-count/README.md](../second-count/README.md).

## Test d'un seul tenant

- Aucune règle n'a changé après son gel et aucune mesure n'a été refaite.
- Son protocole avait oublié la règle sur les bruits de souffle. Il disait aussi que la pause ajoutée était rare dans le décodage par morceaux, ce qui était faux.
- Les taux sans la marque `<unk>` n'étaient pas prévus.
- La règle courante avait un défaut, trouvé après les résultats par une relecture avec des outils d'IA : elle efface les mots entre parenthèses et la marque `<unk>`. Les chiffres prévus sont gardés. La règle adaptée, à côté, a été ajoutée le 28 décembre 2026.
