# Protocole de la mémoire (phase A, mesure M3 et mémoire de l'app)

Écrit le 25 décembre 2026, après un essai pilote et avant toute mesure qui compte. L'heure et l'empreinte sont dans GEL-MEMOIRE.txt. Après, tout changement va dans ECARTS.md.

## 1. Questions

- Q1. Combien de mémoire prend chaque modèle, sur les mêmes sons, dans le petit programme du banc ?
- Q2. Combien prend l'app Soufflé (commit cbeee7b6) : au repos sans modèle, modèle chargé, après la libération du modèle ?
- Q3. Pourquoi l'app et le petit programme ne donnent-ils pas le même chiffre ?

## 2. Hypothèses

Elles sont écrites après l'essai pilote, qui a déjà montré des ordres de grandeur. Elles ne sont donc pas aveugles. Seules les nouvelles mesures les jugent.

- H1. L'app avec un modèle chargé prend autant que le petit programme avec ce modèle, plus l'app au repos, à 100 Mo près.
- H2. Après la libération, l'app revient à son niveau de repos, à 100 Mo près. Le pilote suggère que non pour Whisper Turbo (163 Mo de plus).
- H3. Un son de 609 s ne demande pas 100 Mo de plus qu'un son de 35 s. Le pilote suggère que non pour Nano.
- H4. Nano, modèle prévu par défaut, prend moins de mémoire que Whisper Turbo dans l'app, modèle chargé.

## 3. Grandeur

**Empreinte physique** (phys_footprint), lue par l'appel système proc_pid_rusage. C'est la colonne « Mémoire » du Moniteur d'activité, et la valeur que macOS regarde pour juger qu'une app prend trop. Unité : Mo, 1 Mo = 1 000 000 octets.

- Elle compte : mémoire modifiée du processus, mémoire compressée ou écrite sur disque, mémoire Metal du processus.
- Elle ne compte pas : fichiers projetés en lecture seule (les poids, si un moteur les lit ainsi), code partagé, pages déjà rendues mais encore présentes (« Reclaimable »).
- Le **RSS** compte autrement : fichiers projetés et pages rendues dedans, mémoire compressée dehors. Il est gardé à part, jamais mélangé.
- Le **pic** est le plus haut niveau gardé par le noyau, pas la plus haute lecture. Il ne rate donc pas une pointe entre deux lectures.
- Une lecture de footprint et de vmmap (outils d'Apple) est gardée en entier à chaque état de l'app. Elle montre la part Metal, les fichiers projetés et la mémoire compressée.

## 4. Conditions fixes

- MacBook Pro M4 Pro, 48 Go, macOS 27.0 (26A428), sur secteur. Une seule tâche lourde à la fois, derrière le verrou commun.
- App et petit programme : ceux du banc du 24 décembre, empreintes vérifiées avant la série.
- Petit programme : mêmes profils que la phase B. App : profils neufs « com.souffle.desktop.bancmemoire », où les modèles sont des clones aux mêmes empreintes. Celle que Damien utilise n'est pas touchée : son numéro et son heure de départ sont comparés avant et après chaque mesure.
- App : lancée par macOS (open), fenêtre affichée 1040 x 1280, écran d'accueil, anglais, thème clair, sans raccourci clavier, sans réécriture, sans collage, sans calendrier, sans recherche de mise à jour. Libération réglée sur 5 minutes, la plus courte possible (60 par défaut). Le code est le même quel que soit le délai.
- Réécriture par IA : elle ne tourne qu'après une dictée. Aucun modèle Ollama n'est installé et aucun téléchargement n'est permis.
- Témoin « sans modèle » : le fichier du modèle est un faux d'1 Go vide. Le chargement échoue tout de suite, l'app reste ouverte sans modèle et ne télécharge rien.

## 5. Sons

Les mêmes pour les huit modèles : J03-antoine (35 s, anglais) et U-10min (609 s, français). Le texte n'est pas noté. Un modèle peut recevoir une langue qu'il ne connaît pas (GigaAM et Kyutai 2.6B sur le français) : cela peut changer le nombre de mots écrits et un peu la mémoire. C'est une limite.

## 6. Ce qui est lu, et quand

**Petit programme**, un processus neuf par mesure :
1. Modèle chargé, avant tout son : 5 s de pause, puis 50 lectures en 5 s, médiane.
2. Pic pendant la transcription : remise à zéro du pic, puis tout le son.
3. Pic total depuis le lancement, chargement compris. C'est la grandeur de l'étude 1.

Trois conditions : 35 s et 609 s donnés d'un coup (M3), et 35 s au rythme de la voix avec le décodage de dictée.

**App**, relancée à chaque mesure :
1. Pic au chargement.
2. Modèle chargé (ou témoin sans modèle) : 30 s de pause, puis environ 300 lectures en 30 s, médiane.
3. Après la libération, vue dans le journal de l'app : 30 s de pause, puis 30 s de lectures, médiane.
4. Processus enfants : cherchés chaque seconde, comptés à part.

**Dictée dans l'app.** L'app du banc n'a pas la permission micro (état lu : jamais demandée) et n'a pas d'import de fichier. La vraie dictée est donc impossible sans un clic de Damien. Une question lui est posée. Deux cas :
- Sans accord : le pic de dictée dans l'app est « non mesuré ». Une estimation est donnée à part, marquée « déduit » : app chargée, plus ce que la transcription ajoute dans le petit programme. Le petit programme garde tout le son en mémoire (environ 60 à 150 Mo pour 609 s, calculé d'après le code, pas mesuré), donc l'estimation sur 609 s est plutôt haute.
- Avec accord : une série à part, 5 fois 35 s et 3 fois 609 s par modèle, écrite dans ECARTS.md avant de la lancer.

## 7. Répétitions et ordre

- Essai pilote : quatre essais de Nano donnent 722 à 760 Mo chargé et 802 à 861 Mo de pic à 35 s, donc moins de 40 Mo d'étendue chargé. Trois essais de plus d'Ultra tiennent dans 13 Mo. Dans l'app, une fenêtre de 30 s ne bouge pas. Cinq essais suffisent pour voir un écart de 100 Mo.
- 5 blocs. Chaque modèle est mesuré une fois par bloc : 5 essais pour l'app chargée et pour le petit programme sur 35 s.
- La libération, le son de 609 s et le rythme de la voix ne sont faits que dans les blocs 1, 3 et 5 : **3 essais, moins que les 5 demandés**. Raison : ces étapes prennent les trois quarts du temps (au moins 5 minutes d'attente par libération), et 5 essais demanderaient environ 7 heures au lieu de 5. Avec 3 essais, l'étendue est mal connue : c'est dit à côté des chiffres.
- L'ordre est tiré au hasard dans chaque bloc, graine 20261225 (plan-memoire.json).
- Deux témoins par bloc : 500 Mo connus pour l'outil, l'app sans modèle pour voir une dérive.

## 8. Validation de l'outil

- 100, 500 et 1 500 Mo remplis au hasard, 500 Mo peu remplis, 500 Mo rendus, 1 000 Mo de fichier projeté. Attendu : l'empreinte suit les trois premiers à 15 Mo près, ignore le fichier, redescend après un rendu.
- La lecture et l'outil footprint d'Apple doivent s'accorder à 1 Mo près sur un processus au repos.

## 9. Règles

- Une mesure en erreur est gardée, et refaite une seule fois. Une mesure interrompue par une personne au clavier est gardée à part et refaite. Rien d'autre n'est écarté. Un chiffre surprenant n'est jamais refait pour cette raison.
- Si la pression mémoire du Mac quitte le niveau normal (1), c'est écrit à côté du résultat.
- Une dérive : si l'app sans modèle change de plus de 30 Mo d'un bloc à l'autre, c'est écrit en premier dans les résultats.

## 10. Calculs

- On publie toutes les valeurs, la médiane, la plus petite et la plus grande. Pas d'intervalle à 95 % : 3 ou 5 valeurs ne suffisent pas pour en donner un honnête.
- Deux modèles sont **différents** si leurs médianes diffèrent d'au moins **100 Mo** et si leurs étendues ne se touchent pas. Sinon ils sont **à égalité**. 100 Mo, c'est à peu près l'app vide, et 0,6 % d'un Mac de 16 Go : en dessous, personne ne choisirait un modèle pour cela. C'est un choix, pas une loi. Avec 5 contre 5, des étendues séparées arrivent par hasard moins d'une fois sur 100 (2 sur 252).
- Les 28 paires de modèles sont une description, sans correction.
- H1 à H4 : jugées sur les médianes, avec la même marge.
- Tout vient de scripts/analyse_memoire.py, à partir de brut/memoire/. Rien n'est recopié à la main.

## 11. Limites connues d'avance

- Un seul Mac de 48 Go. Sur 8 ou 16 Go, macOS compresse plus : l'empreinte compte la mémoire compressée, donc elle devrait peu changer, mais c'est supposé.
- L'app est restée ouverte quelques minutes, pas une journée. Une fuite lente ne serait pas vue.
- Le Mac n'est pas vide : d'autres programmes sont ouverts, dont la Soufflé de Damien. L'empreinte est propre à chaque processus.
