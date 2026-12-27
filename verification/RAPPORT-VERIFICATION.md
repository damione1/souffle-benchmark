# Rapport de vérification, étude 2 de Soufflé

26 décembre 2026. Recalcul indépendant, par un vérificateur qui n'a pas pris part à l'étude. Rien n'a été corrigé dans l'étude.

## Conclusion

**Concordant.** Les 10 décisions, les fautes, les mots et les chiffres de mémoire contrôlés sont retrouvés. Aucune faute de comptage trouvée ne change une décision.

Quatre points à savoir avant de publier :

1. **Allemand, Nano contre Whisper : ne pas trancher sur la p corrigée.** Elle est publiée à 0,0516. Je trouve 0,0456. Sur 20 suites de hasard, 17 passent sous 0,05. La décision ne bouge pas : l'écart est en faveur de Nano, le modèle de départ, et il fait moins de 1 point.
2. **Russe : le choix de GigaAM dépend de la règle de comptage.** Avec la règle stricte, qui compte faux un nombre écrit en chiffres, la règle de décision le remplacerait par Parakeet Ultra. Parakeet v3 bat aussi GigaAM, mais la règle russe n'admet que Turbo ou Ultra comme remplaçants. La règle stricte ne décide pas. RESULTATS-PRECISION.md dit que le classement change, il faudrait dire aussi que le choix changerait.
3. **Simulation de la revue (53, 16 et 37 %) : ordre de grandeur retrouvé, valeur exacte non vérifiable.** Sa description est incomplète, et le résultat dépend beaucoup de ce qui manque. Voir plus bas.
4. **Article, délais de l'étude 1 :** les chiffres sont justes, mais les 156 mesures portent sur 39 sons, pas 40.

## Comment le calcul est resté indépendant

- Mon programme a été écrit avec le protocole, les phrases, le plan et les données brutes.
- Mes sorties ont été figées à 22 h 20 min 57 s, avec leurs empreintes (GEL-V1.txt). J'ai ouvert les résultats et le code de l'étude ensuite, vers 22 h 21.
- Pour la mémoire, mes sorties ont été figées à 22 h 22 min 41 s, avant de lire les chiffres publiés.
- Les délais, la simulation et les analyses secondaires ont été faits après l'ouverture. Ils sont recalculés depuis le brut, mais pas à l'aveugle.

## 1. Précision

| Contrôle | Résultat |
|---|---|
| Lignes brutes | 8 692 en son propre, 0 doublon, 0 texte vide |
| Mots attendus, 10 langues | identiques |
| Décisions, 10 langues | identiques : « à égalité », modèle de départ gardé |
| H1, H2, H3 | passent des deux côtés |
| Veto, choix fragile, gagnant net | aucun des deux côtés |
| Fautes, mon programme d'origine | 29 lignes différentes sur 8 692 |
| Fautes, avec les règles figées de l'étude | 0 total différent |
| Bornes des écarts | 0,074 point de différence au plus |

Le modèle gardé est Nano dans 8 langues, GigaAM en russe et Parakeet Ultra en ukrainien.

La différence sur les bornes vient des tirages au hasard. Entre 20 suites de hasard, une borne bouge de 0,06 à 0,095 point.

### Les 29 lignes différentes

Toutes sont expliquées. Ni le protocole ni ECARTS.md ne parlent de ces cas. C'est donc le code figé qui tranche, et ses comptes sont ceux publiés.

| Cas | Code de l'étude | Mon programme | Phrases touchées |
|---|---|---|---|
| Heure avec un point, « 14.30 » | juste | faux | it N01 et N17, es N17, ru et uk N01 et N17 |
| Heure avec une espace, « 14 :30 » | faux | juste | en N01, pl N01 et N17, pt-BR N17 |
| « 845 » pour 8:45, en anglais | 1 faute | 2 fautes | en N17 |
| Signe « & » | ignoré | compté | en P18 |
| Tiret devant un nombre | ignoré | signe moins | uk N20 |
| Heure en lettres suivie d'un point, « acht. » | 1 faute | 2 fautes | de N17 |

L'heure avec une espace ne touche que Parakeet : 7 fautes pour Ultra et 2 pour v3. En polonais, Ultra a 25 fautes au lieu de 21 à cause d'elle.

### Autres lectures du protocole

Trois points du protocole se lisaient de deux façons : le calcul « sans chaque voix », le nombre de sons du veto, et un texte vide. J'avais choisi autrement que le code. ECARTS.md, point A3, le documente déjà. Aucun effet ici : aucun texte vide en son propre et aucun gagnant net.

### Analyses secondaires et descriptions

- **B1 à B8 :** mêmes comptes et mêmes conclusions. Bornes à 0,13 point près au plus.
- **Son bas et bruit :** 106 totaux comparés, 106 identiques.
- **Langue imposée ou automatique :** 56 totaux comparés, 56 identiques.
- **Mots jamais dits en fin de phrase :** tableau en son propre identique, dont 25 phrases pour Nano, et 200 cas sur 201 sur des sons de 4,5 s ou plus.

Ces contrôles utilisent la copie des règles figées pour compter les fautes. Le reste du calcul est le mien.

## 2. Contrôle à la main

J'ai lu 60 phrases comptées fausses (6 par langue) et 50 comptées justes, sans voir le nom du modèle. J'ai ensuite parcouru toutes les phrases fausses des 10 langues.

- Aucune phrase juste n'aurait dû être fausse.
- Chaque faute comptée est une vraie différence selon la règle.
- Certaines fautes sont de pure écriture. La personne aurait lu un texte correct.

| Faute d'écriture | Contre qui |
|---|---|
| Heure avec une espace, « 14 :30 » | Parakeet |
| Signes « <unk> » dans le texte | Parakeet Ultra |
| Lettres latines qui ressemblent aux lettres ukrainiennes | Parakeet |
| « й » pour « і » en ukrainien | surtout Whisper |
| « 3 quartos », « 3 четверти » pour trois quarts | Whisper |
| « минус 5° » en russe | GigaAM |
| « A quelle heure » sans accent | Whisper |

**Ce tri défavorise surtout Parakeet et Whisper, presque jamais Nano.** J'ai donc refait les décisions en retirant ces fautes à tous les modèles : les 10 choix restent les mêmes. Ce test est à moi, il n'est pas prévu au protocole.

## 3. Mémoire

- 352 valeurs des tableaux comparées : aucun écart de plus de 1 Mo, ce qui est l'arrondi.
- Les chiffres du texte de RESULTATS-MEMOIRE.md sont confirmés, sauf ceux listés à la fin.
- Tous les chiffres vérifiés de RESULTATS-REECRITURE.md sont confirmés.
- RESULTATS-MEMOIRE.md dit encore que la réécriture par IA n'est « pas encore faite ». C'est dépassé.

## 4. Délais de l'étude 1

Médiane et cas lents (95 %), recalculés depuis le brut. Tous concordent avec l'article à l'arrondi près.

| Modèle | Médiane | 95 % |
|---|---|---|
| Nano | 81 ms | 117 ms |
| Parakeet Ultra | 85 ms | 114 ms (114,5) |
| Parakeet v3, nouveau fichier | 99 ms | 132 ms |
| Kyutai 1B | 436 ms | 445 ms |
| Whisper Turbo | 1 337 ms | 2 040 ms |
| Whisper Q5 | 1 514 ms | 2 194 ms |

- Le délai est le temps réel écoulé après la fin du son. Il compte le retard pris pendant la parole. J'avais d'abord pris le seul temps de calcul après la fin, qui donne moins (Whisper Turbo : 1 012 ms). L'article devrait donner cette définition.
- Le premier son de chaque tour est retiré. C'est toujours le même. Il reste 156 mesures sur 39 sons.
- « Environ 16 fois plus rapide » est juste : 16,5 pour Nano et 15,7 pour Ultra, face à Whisper Turbo.

## 5. Simulation de la revue

La revue ne dit pas comment les fautes sont groupées par phrase, si les modèles se trompent sur les mêmes phrases, ni la graine. J'ai donc fixé 8 variantes avant de lancer : 2 ou 5 rivaux, et 4 niveaux de groupement. J'ai réécrit la règle de décision sous une forme courte, avec mes fonctions de calcul. 200 jeux par cas, 1 000 tirages, comme la revue.

| Départ contre rivaux | Mesure | Revue | Ma variante la plus proche | Mes 8 variantes |
|---|---|---|---|---|
| 1,3 % contre 1,3 % | « à égalité » | 99 % | 98 % | 75 à 100 % |
| 1,6 % contre 1,15 % | « à égalité » | 90 % | 86 % | 44 à 92 % |
| 2,6 % contre 1,3 % | départ gardé | 53 % | 61 % | 28 à 84 % |
| | dont « à égalité » | 16 % | 16 % | 12 à 22 % |
| | dont « non prouvé » | 37 % | 45 % | 13 à 70 % |
| 3,3 % contre 1,3 % | « à égalité » | 2 à 4 % | 2 % | 0 à 6 % |

La variante la plus proche a 2 rivaux et des fautes un peu groupées. Je l'ai repérée après coup. Avec 200 jeux, un chiffre proche de 50 % bouge d'environ 7 points par simple hasard.

- **Le 16 % est solide :** il change peu d'une variante à l'autre.
- **Le 53 % et le 37 % sont fragiles :** ils dépendent d'hypothèses que la revue n'écrit pas.
- **Pour l'article :** donner les hypothèses de la simulation, ou dire « environ une fois sur deux, selon les hypothèses ».

## 6. Ce qui n'a pas été vérifié

- Les sons : aucun n'a été écouté. Les 8 langues autres que le français et l'anglais ne sont relues par personne. Mon contrôle à la main compare des textes, il ne remplace pas une relecture par un natif.
- La colonne « Après relecture » et les types de fautes de RESULTATS-PRECISION.md.
- Les mots en trop avec bruit et à volume bas (deux dernières colonnes du tableau).
- Les taux d'erreur de l'étude 1 cités dans l'article (dont 6,79 % et 8,38 %). RESULTATS-PRECISION.md signale déjà un désaccord : 6,53 % contre 6,79 %, sur un autre groupe de sons.
- Dans B1 et B8 : la part des tirages à 1 point ou plus, et les taux par modèle de B8.
- Pour la mémoire : les « 31 à 34 Mo utilisés dans une réserve de 132 à 375 Mo », la pression et les échanges, et le délai de 896 s.
- La justesse des mesures elles-mêmes : je pars des fichiers bruts, je n'ai rien remesuré.

## 7. Empreintes à la fin

- Les 20 fichiers figés de GEL.txt : identiques au début et à la fin.
- Les 290 fichiers bruts : identiques au début et à la fin.
- Les 8 fichiers bruts de la phase B : identiques aux empreintes prises à 17 h 52, avant tout calcul de taux.

## Fichiers

- Programme d'origine et sorties figées : v1/
- Comparaison avec l'étude : v2/comparaison.txt, v2/controle_final.txt, v2/derniers.txt, v2/descriptions.txt, v2/b1b3.txt, v2/secondaires_verif.txt
- Contrôle à la main : controle/
- Mémoire, délais, simulation : memoire/, etude1/, simulation/

Dans v2/controle_final.txt, la ligne « descriptions égales 162, différentes 112 » est un défaut de mon premier appariement, pas un écart de l'étude. La bonne comparaison est dans v2/descriptions.txt et v2/derniers.txt.
