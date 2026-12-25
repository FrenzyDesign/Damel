# Lot « Fuite, objets de classe, volumes, équilibrage des boss »
- **Fuite** : chaque boss répond quand tu tentes de fuir (Malal, Maodo Ka, Mbayang, Demba, Sokhna, Rab bu Ñuul, Loup-Garou) ; un ennemi ordinaire te lance une réplique quand ta fuite réussit (le Commandant Ibrahima remplace le Damel, mort) ; ta ligne « Tu cours sans te retourner. ».
- **Capitulation** : un humain qui capitule joue le bruitage de fuite ; une bête « s'enfuit en geignant ».
- **Objets** : potion de force (+3 dégâts, 3 tours), potion de garde (−2 dégâts reçus, 3 tours), chapelet béni (Marabout : Safara/Ñaan +4), racine de Garab (Borom Xam-Xam : Garab +5 PV ou Setlou +2 tours), bandes de forge (Tëgg : +2 dégâts et −2 reçus), corde de kora (Griot : Tagg +4 PV ou Xas +4). Utilisables en combat seulement ; en vente chez Mourtada et Mariama.
- **Équilibrage des boss** : Bokk plafonné à 15 % des PV max d'un boss ; Rey n'ajoute que +25 % sur un boss affaibli (+50 % sur les autres).
- **Sons** : Dogal remplacé par un coup lourd ; colère de Sokhna sur « Non… pas ici… » ; voix, techniques, cris et chutes jouées à 100 % ; volumes de 43 bruitages relevés.

# Lot « Combats : voix, sons de techniques, états, équilibrage »
- **Sons** : chaque réplique de boss joue la voix de son locuteur (Malal, Maodo Ka, Demba, Sokhna, rabs) ; chaque technique joue sa voix, une pause réglable (`PAUSE_TECHNIQUE` = 0,6 s dans `combat.py`), puis le son de son nom (`SONS_TECH`). Chute des ennemis renforcée. Appel de l'ombre : incantation, pause, impact.
- **Demba** : ses 4 techniques en cartes (réplique, titre espacé, narration) ; il frappe le Rab tant qu'il vit ; cri de mort quand il encaisse un coup pour toi ; ligne vide entre tes actes et les siens.
- **Défaites** : tu tombes, le vainqueur parle (Malal, Maodo Ka, Mbayang, loup, Demba en duel, Sokhna seule ou avec Demba), puis l'écroulement.
- **Affichage** : marge de 2 espaces pour toi et tes alliés ; « [INTERDIT EN DUEL] » et « [IMPOSSIBLE] » en rouge ; états en icônes (☠ poison, ⛨ bouclier, ⛓ figé, ⇣ affaibli, ◈ protégée) avec repli pour la console Windows ; « Tu serres ton arme » supprimé ; l'Appel de l'ombre a une ligne d'avertissement au lieu d'un ATTENTION.
- **Équilibrage** : Rey +50 % sur un ennemi à 40 % de PV ou moins ; Mbayang 32 PV ; seconde vague ×1,5 PV pour les ennemis ordinaires (×2 pour les boss) ; le loup appelé s'enfuit quand le Loup-Garou tombe.
- **Correction** : si Demba (ou le poison) achevait le combat, la victoire ou la défaite n'était pas déclarée.

# Lot « Combats : mise en scène, noms, menu Objets »
- **En-tête sur une ligne** (`⚔  MALAL  —  Exécuteur de la Guilde  —  Humain · 40 PV`) pour tous les combats ; seule **Sokhna Diaw** garde la bannière encadrée (titre « Sorcière du Cayor »). Titres : Loup-Garou « Le Maudit de la pleine lune », Demba « Duel d'honneur », Rab bu Ñuul « Ombre de Sokhna ».
- **Statut** : toi en blanc, alliés en vert, ligne « contre » (rouge quand une technique est annoncée ou que Sokhna est enragée), ennemis en rouge ; `▲` = technique préparée, `◈` = voile ou protection ; « LE COMBAT CHANGE » à la rage de Sokhna, « FIN DU COMBAT ».
- **Cartes-titres** : carte espacée puis ligne vide ; **Deret** passe au format carte (« Sang des vivants, sang des morts… »). « Sokhna Diaw » et « Demba Watt » devant leurs répliques.
- **Le joueur réagit** (narration, jamais de réplique à sa place) : après une annonce, voile brisé, rage de Sokhna, chute de Demba, victoire d'un boss.
- **Menu** : `1. Attaquer   2. …   3. …   4. Utiliser un objet   5. Fuir` sur une ligne ; **Utiliser un objet** liste les objets utilisables (numéros ou noms), avec « Tendre une potion à Demba » (quota affiché) et `0. Retour` (ne coûte pas le tour).
- **Clavier** : les touches tapées pendant une animation sont jetées avant chaque saisie (console et fenêtre).
- **Loup-Garou : la nuit seulement** (indice dans la description des Hautes Terres). **Jàpp** accordé (« elle ne peut plus bouger »). Bokk affiche ses dégâts.

# Lot « Combats : paroles, techniques, noms, affichage »
- **Noms** : Rab du Fleuve = **Mbayang** (féminin), Exécuteur = **Malal**, Gardien = **Maodo Ka** (champ `titre` affiché à l'ouverture ; champ `genre` pour les accords : « paralysée », « affaiblie »…).
- **Capacités de classe** : textes réécrits (Dagg, Rey, Simb, Khirou, Door, Weñ) ; Marabout / Borom Xam-Xam / Griot **récitent une incantation** (« … » — NOM !). Plancher de dégâts (≥ moitié du dé) pour Dagg, Rey, Gaañ, Mbott, Simb. **Xas** : un humain humilié passe son tour et frappe moins fort 2 tours ; rab/esprit : 3 dégâts + affaibli 2 tours.
- **Tëgg à mains nues** : **Moytu** (esquive sûre puis une chance sur deux) et **Loxo-weñ** (+3 dégâts).
- **Passifs** : message une fois par combat (Ngor, Jàmbaar, Dëgër, Baraka). Waxtaan et Gëstu n'ont pas encore d'effet codé.
- **Boss** : cartes-titres (`───  N O M  ·  DESCRIPTION  ───`), annonces ⚠ aérées, dialogues par phase (début, 50 %, mort ; Sokhna : 25/50/75 %, variantes Demba / Marabout / Sans-nom / seule), tous dans `textes_combat.py`. Mbayang et le Loup-Garou lancent leur technique à leur 3e action. Aigle : 25 % d'esquive.
- **Gardien** : **Aar** tous les 3 tours, voile de 14 PV qui dure 2 tours, 6 répliques quand il se brise ; **Tëj** remplace son Safara. Rab bu Ñuul : **Lëndëm**.
- **Sokhna** rappelle Rab bu Ñuul (3 apparitions max, 2 tours après sa chute, tour d'incantation sans attaque) ; **Tàng-xol** s'accompagne d'un cri (`sounds/cri_rage_sokhna.wav`).
- **Demba allié** : tours impairs = technique (Jàpp, Feyu, Du la laal, Bokk une fois), tours pairs = coup 6–8 ; Du la laal dit une seule fois ; **soin** : Utiliser → « demba » (1 potion par combat, 2 contre Sokhna ; relève à 30 % s'il est tombé).
- **Affichage** : toi en blanc, alliés en vert, ligne « contre », ennemis en rouge ; poison à côté de ta barre ; Sokhna en format encadré ; symboles remplacés sur la console Windows classique ; barre jamais vide tant qu'on vit.
- **Corrections** : un seul « Butin : » et un seul « +XP » après une seconde vague ; fin du duel de Demba plus noble. Alioune parle de Mbayang. Banc : Sokhna à 80 PV.

# Lot « Boss, combat à plusieurs, fins 6 et 7, Ndéye »
- **Techniques des boss** (une tous les 4 tours, annoncée un tour avant, bruit d'ouverture rejoué) : Exécuteur **Dogal** (coup de grâce ×2 sous 50 % PV) + **Poson** ; Demba (duel) **Feyu** (esquive + riposte ×1,5) + **Ngor** (le duel s'arrête sous 15 % PV) ; Gardien **Aar** (bouclier 8) + **Safara** (1re capacité sans effet) ; Rab du Fleuve **Ndëpp** (tu perds un tour) + **Ndox** (20 % d'esquive) ; Loup-Garou **Woote** (appelle un loup) + **Duma dee** (se relève une fois : 20/35/50 % PV) ; Sokhna **Deret** et **Tàng-xol** (noms).
- **État empoisonné** : −1 PV par tour (jamais mortel), affiché sous ta barre de PV, chassé par un soin ; dissipé en fin de combat.
- **Combat à plusieurs** : listes d'ennemis et d'alliés, barres sans chiffres, « Quelle cible ? 1. … 2. … » seulement s'il y a plusieurs ennemis, chaque ennemi agit (35 % de viser un allié). Si l'ennemi principal tombe, le combat est fini. À plusieurs : fuite deux fois plus dure ; Loup-Garou : seconde vague 10 % quelle que soit la difficulté.
- **Sokhna** appelle **Rab bu Ñuul** à son 2e tour (Ndëpp) et prend la moitié des dégâts tant qu'il vit. **Demba allié (fin 1 seulement)** : Jàpp, Du la laal (cri), Feyu, Bokk. Fin 5/6 : seul, avec la ligne d'isolement. Refuser de SCELLER lance le combat.
- **Lettre** : Sans-nom → remise à Ndéye obligatoire (commande **REMETTRE**) ; les autres → lue ou prise (optionnelle). Sans camp : si tu la gardes → fin 5 ; si Ndéye l'a (remise, ou prise dans les appartements au début de l'acte 3) → fin 6.
- **Ndéye Fatou** : 3 scènes (service discret, ataya de nuit, bracelet de cauris → Foulard) + sauvetage nocturne (en ville ou hors de la ville, combat à plusieurs).
- **Fins** : 6 « Les mains vides du vainqueur », 7 « Le Damel et la Linguère » (mariage), « FIN n SUR 7 », « Le Couronnement » (Noble Amadou, Sokhna au pouvoir) compté à part. Textes des fins 1, 3, 5 réécrits.
- Alerte sonore (`sounds/alerte.wav`) ; bouclier Aar calculé sur les dégâts bruts ; banc : choix « seul / avec Demba » contre Sokhna.
- Lexique : mots des techniques. Banc de test : fins 6, 7 et refus du sceau. Crédits : `CREDITS.md`.

# Lot « Musique de fin »
- **Musique de fin** : `music/fin.ogg` (refrain Suno, 2 min 38, niveau aligné sur les autres musiques) jouée une fois à l'affichage de chaque fin numérotée.

# Lot « Vivres, début de partie, carte vivante, thème jour/nuit »
- **Nourriture** (nouveaux objets, boutiques de Mariama, Mame Diarra, Ndèye) : Thieboudienne, Thiéré, Ataya, Soow, Bissap, Lakh, Kéthiakh, Gerte, Bouye, pain. `MANGER`/`BOIRE` choisissent l'objet le mieux adapté au besoin ; certains ont un effet secondaire (ataya, soow, lakh, bouye).
- **Prologue** : le couteau tombe sur « …est mort. », respirations entre les lignes, musique atténuée sur « Vous avez sept jours. », le bandeau du couronnement clignote en rouge.
- **Bandeau** : seulement « Couronnement dans N jours » (rouge à 2 jours) ; l'heure devient une petite horloge grise sur la carte.
- **Carte minimale** (colonne de droite) : zoom fixe centré sur le curseur, zone actuelle + voisines (« ? » si inconnues), liens avec durée, anneau rouge qui pulse, glissement de 1,8 s avec trace rouge à chaque déplacement, apparition en fondu des zones découvertes, étoiles la nuit. Clic ou `M` : carte complète.
- **Panneau « Tes besoins »** : Fatigue, Faim, Soif, Charge (vert < 50, jaune < 75, rouge ≥ 75).
- **Thème progressif** : l'interface passe du vert sombre (jour) au noir (nuit) selon l'heure du jeu (aube 5h30–9h, crépuscule 16h–20h30).
- **Tutoriel** : étape 7 « Le temps et tes besoins », menu de combat corrigé (5 = Fuir).

# Lot « Combats : seconde vague, duel, équipement, musiques de boss »
- **Seconde vague** (Guerrier/Damel) : le combat continue sans intro ni coupure de musique. Humains : « se relève, plus furieux » (PV max ×2, dégâts +40 %). Autres : « Un autre ennemi surgit de l'ombre ! ». Butin/XP de chaque ennemi abattu.
- **Duel d'honneur** : objets interdits, fuite impossible (affiché dans le menu). Ceddo à mains nues : Gaañ (poing lourd ×1,5, 2 usages) et Mbott (saisie ×2, 1 usage, 40 % d'étourdir) à la place de Dagg/Rey.
- **Exécuteur de la Guilde** : seconde vague obligatoire, même en Initié.
- **Musique du Loup-Garou** : l'ancien thème de boss (`music/loup_garou.ogg`).
- **Boss** : aucun ne capitule (Sokhna, Exécuteur, Rab du Fleuve, Gardien, Loup-Garou) ; seul Demba s'incline en duel.
- **Sokhna Diaw corsée** : 150 PV, dégâts 12, rage à mi-vie (+3), MALÉDICTION DU SANG tous les 3 tours (dégâts ×2, ×1,6 en Initié), ne capitule jamais.
- **Ceddo** : Dagg ×1,5 (2 usages), Rey ×2 (1 usage).
- **Changer d'arme en plein combat** : « Utiliser / équiper un objet » (prend le tour), interdit en duel.
- Barres de PV alignées sur le nom le plus long ; « 1 dégât » au singulier.
- **Musiques de boss** : Sokhna, Rab du Fleuve, Exécuteur, Gardien du gris-gris, Demba (`music/*.ogg`). Son d'ouverture sur « se dresse devant vous », musique lancée avec le titre.

# Lot « Horloge, besoins, bandits, sons de combat »
- **Horloge 24 h** : départ Jour 1 08h00, couronnement Jour 8 08h00. Bandeau `Couronnement dans N jours · Jour J · 22h30 · Nuit`
  (Fajar / Matin / Midi / Après-midi / Timis / Nuit). Chaque déplacement, dialogue, examen, combat, forge coûte du temps.
- **Besoins** : fatigue, faim, soif (barres en haut à gauche, commandes `BESOINS`, `MANGER`, `BOIRE`, `DORMIR`). Nuit hors de la ville :
  plus de rencontres, ennemis plus durs. Boutiques et forge fermées la nuit. Auberge gratuite en Initié, payante sinon. Effondrement : porté à l'auberge (en ville) ou vol/embuscade (dehors).
- **Bandits** voleurs en combat (or, objets), fuite possible, butin récupéré si on les tue. **Rencontres aléatoires corrigées** : elles ne se déclenchaient jamais (clés de difficulté).
- **Classes** : techniques renommées (Ceddo Dagg/Rey, Griot Tagg/Xas), kits de départ propres à chaque classe, tutoriel avec les deux capacités.
- **Quêtes par étapes** : seule l'étape en cours est annoncée, les suivantes se révèlent ; « Choisir ton camp » = Ndéye, Demba, Thierno, puis le choix ;
  refuser les trois camps reste secret (message de solitude, les chefs deviennent Méfiants).
- **PNJ de factions** : Serigne Modou et Talibé Moussa (mosquée), Capitaine Ngagne Sarr et Biram Seck (quartier des nobles), Awa Gueye et Khady Mbaye (arrière-salle de l'auberge).
- **Sons** : voix aléatoires au début des conversations, sons de début/fin de combat par ennemi, coup de poing, vol/fuite du bandit, cri de Sokhna (`detresse_sokhna_2` pour les fins sans combat), musique `sombre` pour le palais.
- Crédits sons : sources Pixabay / Freesound, vérifier les licences avant diffusion publique.

# Lot « 5 fins, compétences, ambiance sonore »
- **Compétences** : 2 actives + 1 passive par classe (Ceddo Fit/Jëm/Ngor, Griot Woy/Kagn/Waxtaan, Marabout Safara/Ñaan/Baraka,
  Borom Xam-Xam Garab/Setlou/Gëstu, Gaïndé Simb/Khirou/Jàmbaar, Tëgg Door/Weñ/Dëgër). Menu de combat : 1 Attaquer, 2-3 capacités, 4 objet, 5 fuir.
- **5 fins** (Ceddos / Marabouts / Sans-nom / Pacte / Damel seul), « Fin N sur 5 » et fins déjà vues mémorisées dans `fins.json`.
  Ndéye Fatou est la fille reconnue du Damel ; le joueur est un garde-enquêteur. Fin « Ceddos » : il faut la Lame de l'Ancêtre.
- **Factions** : refus possible (irréversible) de chaque offre ; refuser les trois ouvre la voie du Pacte ; commande `FACTIONS` (avantages/coûts).
- **Quête de Ndéye** : donner 10 or à Rokhaya (pas à Ndéye). Duel d'honneur avec Demba.
- **Interface** : barre d'XP en haut, jauge de charge colorée sous la mini-carte, or rafraîchi en direct, tableaux alignés à la création.
- **Son** : intro sombre, scène de la mort synchronisée (coup à 10 s), couteau, impact, rire démoniaque en game over. Compte à rebours actif après le prologue.
- **Histoire** : Cayor 1670 (Détié Fou Ndiogou, Amary Ngoné Sobel Fall, Danki) ; plus de Lat Dior.
- **Dialogues** : conditions `relation_min`, `offre_faction`, `par_conversation`, `textes_alt`, etc. ; nouvelle quête `remonter_a_sokhna`.
- Crédit son : rire démoniaque issu de Freesound (freesound_community) ; vérifier la licence avant diffusion publique.


## Lot « Bruitages des fins »
- Nouveaux éléments dans les textes de fin : bruitage `("s", clé, vol)`, ambiance en boucle `("a"/"v", clé, vol)` et coupure `("x",)`. Les ambiances s'arrêtent d'elles-mêmes à la carte de titre, à la fin de l'épilogue ou si tu quittes le sanctuaire.
- Fin 2 (Marabouts) sonorisée : ouverture (gouttes, rire de Sokhna), prière (pas, chapelet, pages du Livre, cri du Rab, bougies, vent, tremblement, pleurs de Sokhna), épilogue (murmure de la foule, étoffe, muezzin, kora, sabots, savane, tambours lointains).
- 14 nouveaux sons dans `sounds/` (voir CREDITS.md).

## Lot « Cadence des fins + Fin 2 en version longue »
- Les fins se lisent plus lentement : machine à écrire à 26 car/s (22 pour les dialogues), pause proportionnelle à la longueur de chaque ligne plus un temps d'impact après chaque réplique ; une touche saute la pause, la vitesse du texte (réglage existant) s'applique.
- Coupures « [ Entrée pour continuer ] » entre les grands blocs des scènes et des épilogues (une toutes les 9 interventions si l'auteur n'en a pas mis), et une ligne vide entre chaque intervention de narration ou de dialogue. Machine à écrire ralentie à 22 car/s (19 en dialogue).
- Carte de titre de la fin plus solennelle (noir, impact sombre, 3,5 s) et pause avant « Xam sa dëkk ».
- Fin 2 (Marabouts) réécrite : ouverture de Sokhna (10 lignes), scène de la prière (30 lignes, le joueur tient la lampe), épilogue (42 lignes) avec versions féminines.

## Lot « Une fin 7 pour chaque genre »
- Fin 7 du héros : « Le Damel et la Linguère » (inchangée, réservée aux hommes). Fin 7 de l'héroïne : **« La Garde de la Linguère »** (même lien avec Ndéye Fatou, sans romance : serment de sœurs d'armes, tu deviens générale de sa garde). Chacun voit 7 fins sur 7.
- Chaîne de Ndéye neutre pour tous : foulard offert comme gage d'abri, ataya « doux comme l'amitié ».
- Les 6 premières fins et leurs épilogues sont féminisés pour une héroïne (guerrière, protectrice, Gardienne, acclamée, nommée…).
- Écran « Fins découvertes » : deux colonnes avec ✔/✘, message « À savoir » sur la fin 7, menu « Et maintenant, que fais-tu ? » détaillé et invite « Tape ce que tu veux faire ». Les fins vues restent dans `fins.json` (jamais dans `sauvegarde.json`).
- Banc : nouvelle entrée « Fin 7 · La Garde de la Linguère » (FEMME).

## Lot « Les fins, plus longues et plus cruelles (ou plus douces) »
- Nouveau `textes_fins.py` : chaque fin a maintenant une scène de dialogues et de narration dans la grotte (avant le titre), puis un long épilogue. Sokhna ouvre la scène par une réplique propre à ta voie (Ceddos, Marabouts, Sans-nom, sans camp, pacte).
- Demande en mariage jouée en scène (narration + dialogue), réservée au personnage masculin.
- Samba ne reste pas auprès de toi dans les fins sans camp : il part à l'aube (Damel seul, Mains vides).
- Si tu as choisi le combat, Ndéye Fatou réagit (elle voulait régler cela autrement) ; si tu as évité le combat, elle le reconnaît.
- Carte de fin : fins découvertes en deux colonnes et commandes `recommencer`, `charger`, `quitter`. Nouvelles commandes `recommencer`/`charger`/`menu` : retour à l'écran de départ (nouvelle partie ou chargement).
- Banc : la musique du sanctuaire démarre dès l'arrivée (tests des fins et campagne d'histoire).

## Banc : mode manuel pour l'histoire
- Par défaut, tu choisis toi-même les répliques des discussions ; le banc affiche les répliques à viser pour remplir l'objectif, et si tu quittes trop tôt (« Mangi dem »), la scène reste bloquée : « Objectif pas encore rempli », tu retournes parler (ou `a` pour laisser le script jouer cette discussion). Touche `m` : manuel/auto.
- Le menu liste toutes les fins (celles pas encore écrites sont marquées) et avertit si la classe est hostile à la faction de la fin (Marabout ↔ Ceddos).

## Lot « Cartes de technique, Feyu boomerang, foule du duel »
- Techniques du perso : même carte-titre que les boss (`D A G G  ·  L E  C R O C  D U  C E D D O`), bruitage « boom » pour un coup, « horror impact » pour un sort ; 16 noms retenus (Croc du Ceddo, Coup de Grâce, Poing du Bélier…). Rugissements pour Simb et Khirou.
- Pause plus longue après le nom de chaque technique (boss, Demba, perso) pour sentir l'impact.
- Feyu en boomerang (duel de Demba) : ta technique se retourne contre toi (dégâts de base, sans multiplicateur ; Mbott/Khirou te paralysent) ; icône « ⛓ Paralysé ». La riposte de Feyu de Demba allié a sa propre carte et son bruitage.
- Violet pour les sorts et malédictions (Deret, Poson, Ndëpp…), au lieu du jaune.
- Duel de Demba en ville : murmure de foule en boucle, tambours, acclamation quand Demba mène, stupeur quand tu domines, chant, réaction finale.
- Combat : alerte sonore sur « Le combat change », Bokk en deux coups, arme qui s'enfonce sur le coup mortel de Rey, Sokhna et le Rab visent Demba une fois sur deux (jamais 3 fois de suite sur toi), saisie de la cible sans perte de frappe.
- Banc : ordre de l'histoire corrigé (Demba, Maodo Ka, Mbayang, Loup-Garou, Malal, Sokhna) avec l'acte de chaque ennemi.

## Banc de test : campagne d'histoire (Fin 1 · Ceddos)
- Nouveau menu « Histoire : suivre une fin de A à Z » (`outils/banc_histoire.py`, `outils/histoire_scripts.py`).
- Pilote le vrai moteur : les discussions sont celles du jeu ; chaque scène affiche l'origine, l'« entre-temps », puis vérifie ses objectifs. Tant qu'ils ne sont pas remplis, on ne passe pas à la suite (nouvelles tentatives automatiques, sinon blocage signalé). Pause entre chaque discussion ; combats joués à la main.
- Fin 1 (Ceddos) : 25 scènes validées de bout en bout. Les autres fins viendront ensuite.

## Banc de test : campagne + Gardien plus agressif
- Gardien Aar : bouclier de 6 PV tous les 2 tours (cumulable, plafond 24), il attaque aussi pendant l'incantation.
- Banc de test : nouveau mode « Campagne » (menu 2). Les combats choisis s'enchaînent, avec un bilan à la fin.
  - Sélection : tous, boss spéciaux, un type (humain, rab, animal, esprit), choix à la main, ou parcours de l'histoire.
  - Ordre : histoire, PV croissants, PV décroissants, par type, aléatoire.
  - Réglages : classe, puissance, jour/nuit, Sokhna seul ou avec Demba, enchaînement automatique ou avec pause.

