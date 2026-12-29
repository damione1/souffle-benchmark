# Choix et limites de compter.py

Source unique : REGLES.md, « Règle principale ». Les références fournies ont servi à repérer les écritures à traiter. Aucun texte de modèle n'a été vu.

## Choix là où la description est ambiguë

- **Découpage en mots.** L'apostrophe et le trait d'union restent dans le mot (« l'ordre », « week-end » : un mot chacun). Exception : un nombre est séparé de son voisin (« five-match », « 100-Dollarnoten », « l'XI », « hundertprozentig »). Les tirets longs valent une espace.
- **« mots »** : nombre de mots de la référence après transformation. Un nombre, une heure ou une ère (« av. J.-C. ») compte pour un mot, un pourcentage pour deux (« 20 » et « % »).
- **Le mot « un ».** « 1 » vaut toute forme de « un » (« une », « einen », « одного »). « un » et « une » restent différents entre eux.
- **Autres nombres.** Cardinal, ordinal et forme déclinée donnent le même chiffre : « troisième », « 3e » et « trois » sont égaux, « двух » et « два » aussi. « first » vaut 1, « second » vaut 2 même quand il a un autre sens (« secondo », « segundo ») : l'effet est le même des deux côtés.
- **Pluriels anglais et allemands.** « 1960s » vaut « nineteen sixties », et reste différent de « 1960 ». « 1920er » de même.
- **Heures.** « 7 h 30 », « 7:30 », « 07:30 » et « sept heures trente » sont égaux. « 12:00 » vaut aussi « 12 ». « 11:35 pm » ne vaut pas « 23:35 ». Le mot d'heure est absorbé, donc une durée comme « 24 heures » compte pour un mot.
- **Unités et abréviations.** « km » vaut chacune de ses formes longues. Deux formes longues différentes (« kilometer », « kilometers ») restent une faute. Même principe pour « $ », « r. », « г. », « Dr ». « km/h » et « kilomètres à l'heure » comptent pour un mot.
- **Chiffres romains.** Seulement en majuscules et bien formés. « XL », « CD », « DC » sont laissés. Une lettre seule n'est convertie qu'à côté du mot siècle.
- **Espaces.** Un mot d'un côté vaut deux à quatre mots de l'autre si les lettres sont les mêmes. Jamais entre suites faites seulement de chiffres (« 20 05 » et « 2005 » sont différents).
- **Accents.** Ils comptent. En russe, « ё » et « е » sont donc différents, sauf dans les nombres. Seule exception : l'accent tonique ajouté sur une voyelle russe ou ukrainienne est retiré. « œ » vaut « oe » et « æ » vaut « ae » dans toutes les langues.
- **Entrées.** Texte vide ou absent : tous les mots sont oubliés. Id inconnu ou doublon (même id, langue et modèle) : ligne ignorée, avec un avertissement. Un modèle à qui il manque des sons est aussi signalé ; les sons absents ne sont pas comptés. Un texte qui ferait échouer la transformation est coupé aux espaces et signalé, au lieu d'arrêter le calcul.
- **Langues.** Les règles suivent la langue de la référence. Le résultat est rangé sous la valeur « langue » de sorties.jsonl, telle quelle : « es_419 » donne sa propre entrée.

## Limites connues

- Chiffres romains en minuscules (« xix ») non convertis.
- Sans contexte, deux nombres dits à la suite peuvent être réunis : « twenty twenty » donne 2020, « six thirty » donne 6:30, et « 13 mil » donne 13000 même si « mil » commence une autre date.
- « 6.30 » n'est lu comme une heure que près de « uur », « Uhr », « ore », « godz. » ou d'un mot proche. Sinon c'est 6,3.
- « 6,500 » est lu 6500 dans toutes les langues ; « 6.500 » aussi, sauf en anglais.
- Les mots « dizaine », « vingtaine », « moitié », « двойка » restent des mots. « fivefold » ou « biennial » aussi.
- « 100% » et « hundertprozentig » restent différents (« % » et « prozentig »).
- Les listes d'unités et d'abréviations sont courtes. Une abréviation absente compte comme une faute si le modèle l'écrit en entier.

## Contrôle sans modèle

`reference` contre `reference_sans_ponctuation`, sur toutes les lignes :

| Langue | Écarts | Mots | Taux |
|---|---|---|---|
| fr | 5 | 16902 | 0,030 % |
| en | 8 | 14368 | 0,056 % |
| de | 9 | 18542 | 0,049 % |
| es | 15 | 23237 | 0,065 % |
| it | 8 | 20633 | 0,039 % |
| nl | 0 | 8287 | 0,000 % |
| pl | 16 | 14349 | 0,112 % |
| pt-BR | 17 | 21297 | 0,080 % |
| ru | 8 | 14945 | 0,054 % |
| uk | 2 | 14134 | 0,014 % |

Le reste vient des chiffres romains en minuscules, de « AD » et « BCE » en minuscules, et d'erreurs du jeu (« das » et « dass », « 802.11ª »). Rien n'a été ajouté pour les effacer.
