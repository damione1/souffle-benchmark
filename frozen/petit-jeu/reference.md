# Petit jeu : fichier de référence

Même liste de 160 phrases et 4 textes longs dans les 10 langues de l'interface. Le même identifiant veut dire la même idée partout. La colonne « idée » sert aussi de traduction française pour chaque langue, dont le russe.

La traduction est naturelle, pas mot à mot. Les noms, les villes, la monnaie, les distances et la forme des heures changent selon la langue. Exemples : 125 euros devient 125 zlotys en Pologne, la neige devient la pluie au Brésil, le loyer (N18) a un montant crédible dans chaque pays. A16 parle de « newsletter », sauf en russe et en ukrainien où le mot courant est « дайджест ».

**État : relu par un outil automatique, pas par une personne.** Le suivi des relectures humaines est dans `../SUIVI-RELECTURE.md`, hors du gel.

## Types

| Lettre | Type | Nombre |
|---|---|---|
| C | Courte | 32 |
| L | Longue | 32 |
| N | Nombres, heures, dates, montants | 32 |
| P | Noms de personnes, de villes, d'entreprises | 24 |
| A | Mots anglais mêlés (en anglais : simple phrase témoin) | 20 |
| V | Ponctuation variée | 20 |
| D | Texte long d'une demi-minute environ, hors résultat principal | 4 |

Les 80 premières phrases (C01 à C16, L01 à L16, N01 à N16, P01 à P12, A01 à A10, V01 à V10) datent de la première version. Les 80 suivantes et les textes D ont été ajoutés le 25 décembre 2026, avant toute mesure. Elles sont un peu plus difficiles : noms moins courants, nombres plus variés, phrases à plusieurs parties.

## Voix

Deux femmes (F1, F2) et deux hommes (H1, H2) par langue. Chaque texte est lu par une seule voix : 40 phrases et 1 texte long par voix, avec le même partage partout et dans chaque type. Pas de lecture répétée. Total : 164 sons par langue. Liste des voix : `voix.json`.

## Variantes faites sur le Mac, sans crédit

Sur les 160 phrases seulement :

- volume bas : le même son à -30 dB ;
- bruit : bruit rose créé par calcul, 10 dB sous la voix, graine fixe.

Ces variantes ne servent pas au résultat principal.

## Autres fichiers

- Un fichier par langue : `fr en de es it nl pl pt-BR ru uk`, avec ses règles de nombres et d'écriture.
- `regles.py` : lit ces fichiers, compte les erreurs, vérifie les identifiants, compte les caractères.
- `RELECTURE.md` : corrections de la relecture automatique et doutes restants.
- `avant-relecture/` : première version, gardée pour comparer. Hors du gel.

## Les textes

| ID | Voix | Idée en français |
|---|---|---|
| C01 | F1 | Merci, à demain. |
| C02 | H1 | Je te rappelle tout de suite. |
| C03 | F2 | C'est parfait pour moi. |
| C04 | H2 | On en parle ce soir. |
| C05 | F1 | Peux-tu fermer la porte ? |
| C06 | H1 | Le train est en retard. |
| C07 | F2 | Je n'ai rien reçu. |
| C08 | H2 | Envoie-moi la photo. |
| C09 | F1 | Il pleut encore. |
| C10 | H1 | Où sont mes clés ? |
| C11 | F2 | Ajoute du lait à la liste. |
| C12 | H2 | Nous sommes presque arrivés. |
| C13 | F1 | Annule le rendez-vous. |
| C14 | H1 | Le café est froid. |
| C15 | F2 | Elle arrive demain matin. |
| C16 | H2 | Bonne idée, merci. |
| C17 | F1 | Laisse tomber, on verra plus tard. |
| C18 | H1 | À quelle heure ferme la pharmacie ? |
| C19 | F2 | Il manque une signature en bas. |
| C20 | H2 | Range les dossiers dans l'armoire grise. |
| C21 | F1 | Personne n'a répondu au téléphone. |
| C22 | H1 | Le chargeur est dans le tiroir. |
| C23 | F2 | Ça dépend de la météo. |
| C24 | H2 | Ce n'est pas la bonne adresse. |
| C25 | F1 | Relis ta réponse avant de l'envoyer. |
| C26 | H1 | Mets ton téléphone en silencieux. |
| C27 | F2 | Combien ça coûte, au juste ? |
| C28 | H2 | Elle a changé d'avis hier soir. |
| C29 | F1 | Préviens-moi dès que tu pars. |
| C30 | H1 | Le robinet goutte depuis lundi. |
| C31 | F2 | Cette chaise grince beaucoup trop. |
| C32 | H2 | Supprime la deuxième phrase. |
| L01 | F1 | Si tu passes au magasin avant ce soir, prends du pain, des pommes et du café, parce qu'il ne reste presque plus rien à la maison. |
| L02 | H1 | J'ai relu le document ce matin et je pense qu'il faut raccourcir l'introduction avant de l'envoyer à toute l'équipe. |
| L03 | F2 | Le plombier est passé hier, mais il n'a pas trouvé la fuite, alors il reviendra avec un autre outil en début de semaine. |
| L04 | H2 | Pendant la réunion, nous avons décidé de garder l'ancien calendrier et de prévenir les clients dès que la date sera confirmée. |
| L05 | F1 | Quand tu auras fini de ranger le garage, laisse la clé chez la voisine et envoie-moi un message. |
| L06 | H1 | Le médecin m'a conseillé de marcher tous les jours, de boire plus d'eau et de dormir un peu plus longtemps le week-end. |
| L07 | F2 | Nous cherchons un petit appartement calme, près du parc, avec une cuisine claire et assez de place pour un bureau. |
| L08 | H2 | Le vent a fait tomber une branche sur le toit de la voiture, mais heureusement personne n'était dans la rue. |
| L09 | F1 | Je voudrais échanger ce manteau contre une taille plus grande, car les manches sont trop courtes. |
| L10 | H1 | La nouvelle version est plus rapide, mais le bouton pour enregistrer est difficile à trouver quand la fenêtre est petite. |
| L11 | F2 | Les enfants ont préparé un gâteau pour leur grand-mère, puis ils ont décoré la table avec des fleurs du jardin. |
| L12 | H2 | Avant de partir, vérifie que les fenêtres sont fermées, que le chauffage est baissé et que le chat a de l'eau. |
| L13 | F1 | Je n'ai pas compris la dernière question, donc je préfère attendre ta réponse avant de remplir le formulaire. |
| L14 | H1 | Le musée est fermé pour travaux, mais on peut encore visiter le jardin et boire un café sur la terrasse. |
| L15 | F2 | Elle apprend à jouer du piano depuis le printemps et elle s'exerce chaque soir après le dîner. |
| L16 | H2 | Si la route est bloquée à cause de la neige, nous prendrons le train et nous arriverons un peu plus tard que prévu. |
| L17 | F1 | Comme l'imprimante est encore en panne, je t'enverrai le contrat par courriel et tu pourras le signer directement sur ton téléphone. |
| L18 | H1 | Le voisin du dessous se plaint du bruit, alors évitons de déplacer des meubles après le dîner, surtout en semaine. |
| L19 | F2 | Elle a refusé le poste, non pas à cause du salaire, mais parce que le trajet lui prendrait presque toute la matinée. |
| L20 | H2 | Le boulanger m'a expliqué que la pâte doit reposer au frais toute la nuit, sinon la croûte reste molle. |
| L21 | F1 | Même si le film était un peu long, la dernière scène valait vraiment la peine d'attendre. |
| L22 | H1 | Vérifie d'abord que la prise fonctionne, puis débranche l'appareil et attends quelques instants avant de le rallumer. |
| L23 | F2 | Les travaux devaient finir avant l'été, mais le peintre est tombé malade et personne ne pouvait le remplacer. |
| L24 | H2 | Au lieu d'acheter un vélo neuf, mon frère a réparé celui de notre grand-père, qui dormait à la cave. |
| L25 | F1 | Le rapport contient plusieurs erreurs, surtout dans le résumé, où les chiffres de l'an dernier ont été recopiés par mégarde. |
| L26 | H1 | Nous avons marché le long de la rivière jusqu'au vieux moulin, puis l'orage nous a obligés à faire demi-tour. |
| L27 | F2 | Si personne ne s'y oppose, je propose de repousser la livraison et de profiter de ce délai pour corriger les derniers défauts. |
| L28 | H2 | Le chat se cache sous le lit chaque fois que l'aspirateur démarre, et il n'en sort qu'à l'heure du repas. |
| L29 | F1 | D'après la météo, le brouillard se dissipera en fin de matinée, mais le vent restera fort près de la côte. |
| L30 | H1 | La bibliothèque prête aussi des outils de jardin, à condition de les rendre propres et de les réserver à l'avance. |
| L31 | F2 | Ma collègue a oublié son badge, alors elle a attendu devant l'entrée jusqu'à ce que le gardien lui ouvre. |
| L32 | H2 | Quand on change de fournisseur, il faut garder une copie des anciennes factures, car elles ne seront plus accessibles en ligne. |
| N01 | F1 | Le rendez-vous est à quatorze heures trente. |
| N02 | H1 | La facture est de cent vingt-cinq euros. |
| N03 | F2 | Il me faut douze chaises et trois tables. |
| N04 | H2 | La réunion aura lieu le huit mars. |
| N05 | F1 | Le colis pèse deux kilos et demi. |
| N06 | H1 | Nous avons vendu mille deux cents billets. |
| N07 | F2 | La température est descendue à moins cinq degrés. |
| N08 | H2 | Environ trente pour cent des réponses sont positives. |
| N09 | F1 | Le code de la porte est quatre, sept, un, neuf. |
| N10 | H1 | Elle habite au quarante-deux, rue des Lilas. |
| N11 | F2 | Le bus passe toutes les quinze minutes. |
| N12 | H2 | La maison a été construite en mille neuf cent soixante-huit. |
| N13 | F1 | C'est la troisième fois cette semaine. |
| N14 | H1 | Le vol dure six heures et vingt minutes. |
| N15 | F2 | Ouvre le fichier à la page deux cent soixante-dix. |
| N16 | H2 | Ils arrivent le vingt et un juin à neuf heures. |
| N17 | F1 | Le train de huit heures quarante-cinq est complet. |
| N18 | H1 | Le loyer passe à neuf cent quatre-vingts euros par mois. |
| N19 | F2 | Il reste les trois quarts du gâteau. |
| N20 | H2 | Le trajet fait soixante-seize kilomètres. |
| N21 | F1 | Mon grand-père a quatre-vingt-treize ans. |
| N22 | H1 | Le taux est passé de trois à quatre virgule cinq pour cent. |
| N23 | F2 | La salle est au sixième étage, porte dix-huit. |
| N24 | H2 | Le concert est le quinze novembre à vingt heures. |
| N25 | F1 | La ville compte trente-quatre mille habitants. |
| N26 | H1 | Il faut cinq cents grammes de farine et six œufs. |
| N27 | F2 | Le match s'est terminé trois à un. |
| N28 | H2 | La garantie dure vingt-quatre mois. |
| N29 | F1 | Elle est née le quatorze février deux mille trois. |
| N30 | H1 | Ajoute deux cent cinquante millilitres de lait. |
| N31 | F2 | Il y avait onze personnes à table. |
| N32 | H2 | Appelle le poste sept cent douze avant midi. |
| P01 | F1 | Camille Vernier viendra avec son frère. |
| P02 | H1 | J'ai croisé Hugo Marchal à la gare de Lille. |
| P03 | F2 | Demande à Nadia si elle est libre jeudi. |
| P04 | H2 | L'entreprise Boréal a répondu ce matin. |
| P05 | F1 | Le dossier de Madame Perrin est prêt. |
| P06 | H1 | Nous partons à Bordeaux en avril. |
| P07 | F2 | Monsieur Tessier habite près de Nantes. |
| P08 | H2 | Lucie et Antoine cherchent une école. |
| P09 | F1 | Le docteur Fabre est absent lundi. |
| P10 | H1 | Envoie le contrat à Élodie Garnier. |
| P11 | F2 | Le chien s'appelle Biscuit. |
| P12 | H2 | On se retrouve devant l'hôtel Bellevue. |
| P13 | F1 | Raphaël Dormont remplace Inès Caron cette semaine. |
| P14 | H1 | Le bateau pour Ajaccio part de Marseille. |
| P15 | F2 | La pharmacie Montclair est juste en face. |
| P16 | H2 | Benoît Lacombe a vendu sa maison à Grenoble. |
| P17 | F1 | Est-ce que tu as l'adresse de Mathilde Roussel ? |
| P18 | H1 | Les archives sont chez Duval et Fils. |
| P19 | F2 | Notre guide à Strasbourg s'appelle Quentin. |
| P20 | H2 | Clémence Aubry enseigne la chimie à Rennes. |
| P21 | F1 | Le restaurant Les Glycines est fermé le mardi. |
| P22 | H1 | Transmets ce message à Monsieur Lefort. |
| P23 | F2 | Théo et Margaux ont déménagé à Toulouse. |
| P24 | H2 | La cousine de Sylvain travaille à Dijon. |
| A01 | F1 | J'ai un meeting avec l'équipe marketing. |
| A02 | H1 | Le feedback du client est très positif. |
| A03 | F2 | Tu peux partager le lien du dashboard ? |
| A04 | H2 | On a un problème de login sur le site. |
| A05 | F1 | La deadline est vendredi. |
| A06 | H1 | Il faut faire un backup avant la mise à jour. |
| A07 | F2 | Le designer prépare un nouveau template. |
| A08 | H2 | J'écoute un podcast sur les startups. |
| A09 | F1 | Le manager veut un call ce soir. |
| A10 | H1 | Installe la dernière version du software. |
| A11 | F2 | Envoie le brief au freelance avant midi. |
| A12 | H2 | Le bug vient du dernier update. |
| A13 | F1 | On fera un brainstorming après le lunch. |
| A14 | H1 | Le workflow est trop compliqué pour les débutants. |
| A15 | F2 | Mets le screenshot dans le chat de l'équipe. |
| A16 | H2 | La newsletter part chaque mardi matin. |
| A17 | F1 | Le streaming coupe dès que le wifi faiblit. |
| A18 | H1 | Le script de test affiche un warning. |
| A19 | F2 | Le coach prépare un workshop pour lundi. |
| A20 | H2 | Le support répond par e-mail en quelques heures. |
| V01 | F2 | Tu viens, ou tu restes ici ? |
| V02 | H2 | Attention, la marche est haute ! |
| V03 | F1 | Voici la liste : du fil, des clous, une lampe. |
| V04 | H1 | Non, pas aujourd'hui ; demain, peut-être. |
| V05 | F2 | Elle a dit : « Je reviens dans une minute. » |
| V06 | H2 | Quelle heure est-il ? Je dois partir. |
| V07 | F1 | Bonjour Paul, merci pour ton message. À bientôt. |
| V08 | H1 | Enfin ! Les vacances commencent demain. |
| V09 | F2 | Le pain, le beurre et la confiture sont sur la table. |
| V10 | H2 | Est-ce que tout est prêt ? Oui, presque tout. |
| V11 | F1 | Quoi ? Le magasin est déjà fermé ? |
| V12 | H1 | Arrête, tu me fais rire ! |
| V13 | F2 | Trois couleurs possibles : rouge, vert ou gris foncé. |
| V14 | H2 | Il hésite ; sa sœur, elle, a déjà choisi. |
| V15 | F1 | « Entrez, dit-elle, la porte est ouverte. » |
| V16 | H1 | Où est la gare ? À gauche, après le pont. |
| V17 | F2 | Chère Anna, ton colis est arrivé. Merci beaucoup ! |
| V18 | H2 | Oui, oui, j'arrive ! Juste deux secondes. |
| V19 | F1 | Le bureau (celui du fond) sera repeint en avril. |
| V20 | H1 | D'accord, mais qui va payer le taxi ? |
| D01 | F1 | Bonjour à tous, voici un petit résumé de la semaine. Le nouveau formulaire est en ligne, mais deux clients disent que la page reste blanche après l'envoi. Nous avons trouvé la cause, et la correction sera prête demain. En attendant, merci de répondre aux clients par téléphone et de noter leur nom dans le tableau partagé. La prochaine réunion aura lieu mercredi, dans la grande salle. |
| D02 | H1 | Pour préparer la soupe, commence par couper les oignons et les carottes en petits morceaux. Fais-les cuire doucement dans un peu d'huile, sans les laisser brunir. Ajoute ensuite les lentilles, de l'eau chaude et une feuille de laurier. Laisse mijoter à feu doux et remue de temps en temps. À la fin, goûte, sale si nécessaire et verse un peu de jus de citron juste avant de servir. |
| D03 | F2 | Le voyage s'est bien passé, même si le ferry est parti en retard. La maison est plus petite que sur les photos, mais la vue sur le port est superbe. Hier, les enfants ont ramassé des coquillages pendant que leur oncle préparait le repas. Ce matin, il y avait trop de vagues pour se baigner, alors tout le monde a visité le phare. Nous rentrerons dimanche soir, sauf si la tempête arrive plus tôt. |
| D04 | H2 | Je vous écris au sujet de la machine à laver livrée la semaine dernière. Au début, tout semblait normal, mais depuis samedi elle s'arrête au milieu du programme et de l'eau coule sous la porte. Le technicien devait passer hier matin, mais personne n'est venu. Pouvez-vous me proposer un nouveau rendez-vous ou un remplacement ? Je suis à la maison tous les après-midi. Merci d'avance pour votre aide. |
