# Vérification exploratoire : pourquoi nos taux français sont plus hauts

Faite après avoir vu les scores. Aucune nouvelle mesure. Programmes : verif_fr.py, fautes_fr.py, coupes_fr.py.

1. Le comptage n'explique pas l'écart. Avec la règle courante (minuscules, ponctuation retirée, référence normalisée de FLEURS), les 676 sons donnent : Nano 6,94, Parakeet Ultra 7,41, Whisper Turbo 8,87, Parakeet v3 9,96. transcribe.cpp publie 4,86, 4,66, 5,51 et 5,30 sur le jeu complet. Son choix exact entre les deux textes de référence de FLEURS n'est pas vérifié.
2. La langue automatique n'est pas la cause visible : aucun texte de Nano, Ultra ou Whisper Turbo n'est écrit en anglais (détection simple par mots outils).
3. Piste principale : Soufflé découpe le son en morceaux de 4 à 7 secondes, décodés séparément (app/src/engine/batch_windows.rs). Les textes montrent des phrases coupées et des accords perdus à cet endroit.
4. Même phrase lue par plusieurs personnes, avec et sans coupe visible dans le texte de Nano (78 phrases) : les lectures coupées font +2,42 points de fautes pour Nano, +2,41 pour Whisper Turbo, +1,08 pour Ultra, +0,43 pour v3. Kyutai, qui n'est pas découpé ainsi, ne montre pas de hausse (-0,97).

Ce n'est pas une preuve : une pause dans la voix peut aussi rendre le son plus difficile, et la coupe est devinée par la ponctuation. Il faut décoder les mêmes sons sans découpage pour conclure.
