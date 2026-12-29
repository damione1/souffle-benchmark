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

**Contrôle sans modèle sur FLEURS.** Le jeu donne chaque phrase avec et sans ponctuation. Comparées par la règle principale, les deux doivent donner zéro faute. Il en reste de 0 à 0,22 % selon la langue. Elles viennent des chiffres romains en minuscules (« xix »), des abréviations sans point et de quelques erreurs du jeu.

**Règle stricte.** La normalisation de l'étude 2, sans rien d'autre. « 25 » et « vingt-cinq » sont différents.

**Sans les phrases à nombres.** La règle principale sur les phrases sans aucun nombre. Le tri se fait sur la référence seule.

Le taux est la somme des fautes divisée par la somme des mots attendus.

