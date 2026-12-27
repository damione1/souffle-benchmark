# Mémoire avec la réécriture par IA allumée

Complément de PROTOCOLE-MEMOIRE.md et PROTOCOLE-DICTEE.md, écrit avant le téléchargement du modèle et avant toute mesure de ce type. Départ seulement après la fin des séries en cours.

**Question.** Combien de mémoire en plus quand la réécriture est allumée, dans l'app et dans Ollama ?

**Modèle.** qwen2.5:7b, celui que l'app recommande (constante RECOMMENDED_MODEL, app/src/summary/ollama.rs, ligne 68). Source : registre officiel d'Ollama. Taille et empreinte réelles notées dans empreinte-modele-ollama.json. Aucun autre modèle.

**Isolement.** Lu dans le code : si aucun modèle Ollama n'est choisi, l'app prend le premier trouvé (choose_summary_model). La Soufflé de Damien pourrait donc prendre ce modèle s'il était dans son serveur habituel. Ici : un serveur d'essai, port 11435, avec son propre dossier de modèles. Le serveur habituel (port 11434) n'est ni touché ni arrêté. Seul le profil d'essai connaît le port 11435.

**Conditions.** Seule la réécriture change : éteinte ou allumée. Le serveur d'essai tourne dans les deux cas. Fournisseur réglé sur Ollama, style par défaut de l'app. Modèles de dictée : Nano et Whisper Turbo. Mêmes sons et même méthode de dictée que PROTOCOLE-DICTEE.md.

**Essais.**
- 35 s : 5 blocs de 4 mesures (2 modèles, éteinte et allumée), ordre au hasard, graine 20261228.
- 609 s : 3 blocs, réécriture allumée seulement, graine 20261229. À comparer aux dictées de 609 s sans réécriture de l'autre série, faites à un autre moment. 3 et non 5 : durée.
- Libération d'Ollama : 3 essais, après la mesure Nano allumée de 35 s des blocs 1, 3 et 5. L'app demande à Ollama de garder le modèle 15 minutes (keep_alive).

App neuve et serveur neuf à chaque mesure.

**Mesures, l'app et Ollama toujours à part.**
- App : chargée au repos, pic pendant la dictée, pic jusqu'à la fin de la réécriture.
- Ollama (serveur et processus du modèle, 10 lectures par seconde) : au repos sans modèle, pic pendant dictée et réécriture, au repos modèle chargé, après libération. Empreinte et RSS. Les poids lus depuis un fichier projeté peuvent manquer dans l'empreinte et apparaître dans le RSS : les deux sont publiés. En plus : taille totale et part GPU données par Ollama (/api/ps), et détail de footprint.
- La mémoire GPU est la même que celle du Mac (mémoire partagée) : la part GPU d'Ollama n'est pas à ajouter à l'empreinte.

**Preuve que la réécriture a eu lieu.** L'état enregistré par l'app : polish_outcome, polish_reason, polish_provider, polish_duration_ms. « changed », « unchanged » et « rejected » veulent dire que le modèle a répondu. « error », « timed_out » et « skipped » sont comptés et publiés à part, hors de la médiane.

**Autres exclusions.** Comme PROTOCOLE-DICTEE.md.

**Calcul.** Toutes les valeurs, médiane, plus petite, plus grande. Effet sur l'app : médiane allumée moins médiane éteinte, à 35 s. Égalité : moins de 100 Mo ou étendues qui se touchent.

**Prévision.** L'app elle-même ne change pas de plus de 100 Mo. Presque tout le coût est dans Ollama, à peu près la taille du modèle (environ 5 Go).

**Pilote.** Une mesure d'essai par condition à 35 s vérifie les scripts. Elle reste dans brut/pilote/. Les empreintes des scripts sont ajoutées à GEL-REECRITURE.txt après ce pilote et avant la série. Si la méthode doit changer, c'est écrit dans ECARTS.md.

**À la fin.** Le serveur d'essai est arrêté. Le modèle reste sur le disque, Damien décide.
