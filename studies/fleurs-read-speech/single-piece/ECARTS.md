# Écarts au protocole

- 28 décembre 2026 : aucun changement de règle, de programme gelé ou de sons depuis le gel. Aucun échec, aucune mesure refaite, aucune panne.
- 28 décembre 2026, après les résultats : le protocole annonçait un son trop long que Whisper couperait à 30 s. En réalité le silence autour est retiré avant. Les modèles ont reçu 29,7 s (Whisper), 30,2 s (Nano) et 30,7 s (Ultra). Aucun moteur ne l'a donc recoupé. La règle écrite s'applique quand même : il est retiré du résultat principal.
- 28 décembre 2026, après les résultats : `exploration/regarder.py` ajoute des regards non prévus (marque `<unk>`, pause ajoutée, sons à une seule fenêtre, ponctuation). Ils sont signalés comme tels dans `RESULTATS.md`.
- 28 décembre 2026, après les résultats : la section 3 du protocole oubliait la règle du souffle de Nano, qui ne sert jamais avec une seule fenêtre. Elle disait aussi que la pause ajoutée est rare avec découpage : c'est 38 témoins sur 100 pour Nano et 36 pour Ultra. Rien n'a été changé dans les mesures ni le calcul.
