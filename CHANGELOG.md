## Lot B : dialogues
- **Tests de compétence (Oumar SAG, Mame Diarra CHR) :** la narration de la tentative vient d'abord, le résultat ensuite, **plus de dé affiché**. Une réussite débloque une suite utile (Oumar : « Ces ordres qui te pèsent… », avec indice au journal). L'épreuve reste proposée tant qu'elle n'a pas réussi (un échec dure jusqu'à demain).
- **Chefs de faction :** nouvelle option « Parle-moi de ton camp » (Demba, Thierno, Ndéye) ; « Rencontrer » ne se coche plus au simple contact, sauf pour un chef qui te chasse (classe hostile).
- **Lettre de Ndéye :** trois options (« J'ai trouvé la lettre » = remise, « Je n'ai rien trouvé » = mensonge, possible hors Sans-nom, « Pas encore allé aux appartements » = piste). Remettre la lettre après avoir menti a sa propre réplique.
- **Demba :** réplique d'accueil différente après un duel perdu.
- **Samba :** « (Rester près de lui…) » est narré et prend 30 minutes ; les questions sur la femme sans nom passent au palier suivant.
- **Oumar et Pape Samb :** nouvelles salutations après la livraison du message.
- Voix : 25 nouvelles lignes listées dans `outils/voix/a_faire_lotB.txt` (et ajoutées à `repliques_pnj.csv`). Les narrations n'ont pas encore de voix.

## Lot C : confort
- **Menu de combat :** Garde passe en 2 (1 Attaquer, 2 Garde, 3 et 4 capacités, 5 Objet, 6 Fuir, 7 Rab). Tutoriel et aide mis à jour.
- **État du joueur :** une ligne « États » sous les besoins (saignement, poison, blessure, recherché), en combat comme hors combat.
- **Faim, soif, fatigue :** les messages disent la commande à taper et où/comment (aliment du sac, repas chez Mariama, points d'eau gratuits, DORMIR).
- **MANGER / BOIRE + nom** fonctionnent (ex. `manger thieboudienne`, `boire calebasse`). À l'auberge, `manger` sert un repas directement à table (thiéboudienne 12 or, thiéré 3 or).
- **Récupération en ville :** 1 PV toutes les 30 minutes (hors sommeil, hors faim ou soif critiques).

## Lot D : événements à la place des combats d'entrée
- **Plus aucun combat à l'entrée d'un lieu.** Ennemis fixes et rencontres aléatoires deviennent des événements : une amorce narrée, une réplique, puis le choix de se battre ou de tenter l'évitement (DEX ; un échec te coûte 3 PV et le combat commence par surprise).
- **Hautes Terres (Rab) et Falaises (Exécuteur)** restent des combats obligatoires, mais vécus comme un événement.
- **Garde :** une attaque de garde sans raison est un événement (payer 8 or, calmer par CHR, ou se battre). Se défendre ne te rend **jamais** « recherché ».
- **Événements en ville** (marché, forges, quartier des nobles, mosquée, auberge) : rares (22 %), jamais de combat.
- Les événements ne sont plus bloqués par un combat précédent (sauf les événements de combat).
- **Dilemmes :** chaque choix a désormais un bonus ET un malus.
- **Tests de compétence des événements :** le dé n'est plus affiché, seule la narration du résultat reste.

## Fenêtres de texte
- **Journal, aide, lexique, inventaire, fiche, enquête, factions, besoins et « où j'en suis »** s'ouvrent dans une fenêtre séparée, comme la carte (Échap pour fermer). Une seule fenêtre par sujet : la relancer la met à jour. La zone de jeu reste lisible.

## Lot A : cohérence des quêtes (retour de test du 31/12)
- **Servante Rokhaya** : l'objectif « Interroger la Servante Rokhaya » ne se coche qu'après ses deux réponses (ordre libre).
- **Noble Amadou et Ibou** : ils ont enfin une réplique au premier contact (plus de « rien de plus à te dire »). Ibou ouvre lui-même la quête « Un prisonnier affamé » dans la discussion.
- **Appréhender le suspect** : Birane ne peut être confronté qu'après avoir interrogé Tëgg Moussa (l'objectif « Interroger Moussa » ne se coche plus tout seul) ; rappel des horaires de Moussa (8h-18h) à l'arrivée aux forges ; la réplique d'accusation cite Moussa.
- **La mémoire du Cayor II** : la quête ne s'ouvre qu'à la révélation du nom de Sokhna (avant, son objectif était impossible).
- **Annonce d'acte** : elle explique maintenant la partie de la carte débloquée (texte seul, sans voix).
- Voix à générer : 9 lignes dans `outils/voix/a_faire_lotA.txt` (muettes d'ici là).


## Renommage : Marchand Kofi devient Marchand Pape Samb
- Kofi est un prénom akan ; le marché du Cayor wolof a maintenant **Pape Samb** (nom affiché, quête « Les courses de Pape Samb », carte, guide). Identifiants internes inchangés (`marchand_kofi`).
- Voix à régénérer : 10 lignes dans `outils/voix/a_faire_pape_samb.txt` (8 du narrateur, 2 du joueur). D'ici là ces lignes sont muettes ; les anciens fichiers `NV_8a1e195d` etc. ne sont plus appelés.

## Confort et fin de partie
- **3 emplacements de sauvegarde** (SAUVEGARDER 1/2/3) + **sauvegarde automatique avant chaque boss** (emplacement « A » au menu de départ).
- **Bilan de fin** : jours, combats, événements vécus, niveau, faction, compagnon.
- **Partie+** : après avoir vu une fin, +1 à une qualité à la création (aucun contenu essentiel caché).
- **Journal d'erreurs automatique** `damel_erreurs.log` (à côté de l'exe) pour les événements et patrouilles.

## Compagnons, solitude, Rab
- Rejoindre une faction (Ceddos, Marabouts, Sans-nom) propose un compagnon (pas le chef) : Bakary Ndiaye (lancier), Souleymane Sy (talibé, soigne), Yaya l'Ombre (croc-en-jambe). Combat à tes côtés, **aucun effet sur les fins**. À terre : indisponible jusqu'à une nuit à l'auberge.
- Continuer seul (ou refuser les trois chefs) : **+15 % d'XP**.
- Faction des Rab (réservée à ceux qui ont refusé les trois camps, pacte proposé aux falaises de Dakar) : action de combat **7. Appeler un Rab** (−8 PV, 3 tours, une fois par combat), pacte = −2 PV max définitif.

## Événements de voyage
- Nouveau module `evenements.py` : 42 événements dans les 7 zones sauvages (6 par zone), une fois par partie, 10 à 30 min chacun. Types : ambiance, épreuve de compétence, dilemme (bonus ET malus, dont une bénédiction à +1 SAG), combat évitable par un test. Chaînes (forêt de Thiès : traces → campement → chasseur). Une ligne de dialogue par événement.
- Déclenchés à l'arrivée (55 %, 80 % pour une suite de chaîne), jamais juste après un combat.
- **Recherché** (`garde.py`) : fuir ou abattre un garde monte ton niveau de recherche (1 à 3, −1 par jour). En ville, patrouilles qui te barrent la route : payer 8 or, te battre, fuir (DEX) ou te rendre. Arrestation = Prison Royale (3 h, 10 or) avec une évasion en 4 choix (serrure DEX, geôlier CHR, fers FOR, attendre). Avec Ibrahima allié, sa garde ne te touche pas. Jamais de blocage de la quête principale.

## Enquête et épreuves
- Commande **OÙ** (ou « où j'en suis », BILAN) : jour, délai, mission principale, prochain pas, alertes de santé.
- Commande **ENQUETE** : tableau des suspects interrogés (mobile, alibi, ce que dit ton camp) ; **ACCUSER [nom]** sans preuve coûte une relation et 1 h 30, sans fermer la quête.
- Épreuves de compétence visibles dans les dialogues : `[CHR : dé 12 +1 = 13 contre 11] RÉUSSITE / À MOITIÉ / ÉCHEC` (l'échec ferme le sujet jusqu'au lendemain). Premiers exemples : la marchande (CHR) et le gardien Oumar (SAG).

## Combat : Garde, enchaînements, états
- Nouvelle action **6. Garde** (+2 fatigue) : absorbe 50 % du prochain coup ; si elle absorbe, ta prochaine attaque gagne +3 dégâts. Trois gardes de suite : la garde faiblit (25 %).
- Enchaînement : attaque après une garde, une technique ou un objet = +1 dégât. Trois attaques de suite : −1 dégât (lassitude).
- Les techniques se rechargent : une utilisation revient toutes les 3 tours.
- Ennemis humains et animaux : un COUP LOURD annoncé au tour 2 (×1,5), à parer par la garde.
- Saignement (−1 PV par tour, plaie qui reste après le combat : −1 dégât jusqu'à potion ou auberge) et peur des Rab (−1 dégât).
- Maodo Ka : si le combat traîne (8 tours), son voile Aar est plus dense.
- Boutiques : stock qui évolue par jour (lance et armure lourde chez Moussa dès le jour 2/3, amulette forte chez Mourtada dès le jour 3, etc.), remise de 15 % chez les marchands de ta faction.
- Fatigue critique : 20 % de chances que ton attaque parte trop lente.

## Session : cohérence et confort
- Embuscade contre Ndéye Fatou réécrite : trois assaillants à la fois, texte narratif et dialogues au début, pendant le combat et à la fin, indice dans le journal, relation Allié.
- Tutoriel : n'efface plus les états du joueur, la quête « Histoire du Cayor » revient. Carte : plus de « ? » sur une zone déjà découverte. Boutiques : boutons conservés après un achat.
- Annonces des actes dites par le narrateur (3 voix à générer). Compte à rebours : « Jour 2 : il reste 6 jours ».
- Carnet rendu avant d'accepter la quête : la quête se clôt. Plus de seconde rencontre juste après un combat fixe. Étiquettes Pain/Soow/Calebasse corrigées. Objectif « Mame Diarra ».
- Duel de Demba : le Ngor se déclenche à 20 % de PV. Recensement des lignes sans voix : `outils/voix/lignes_sans_voix.md`.

## Bruitages des fins
- 49 nouveaux sons `ef_*.wav` (portes, enclume, galop, foule, thé, sabar, cœur, vent, puits, épée, torche, grotte…) branchés dans les fins 1 à 7 et les scènes de la grotte (Sokhna).
- Enveloppe de la lettre (Zenosounds) quand la lettre est dépliée devant Sokhna et dans la fin 5.
- Ancien bruitage remplacé dans la grotte : lame, chute du corps, bougie, sanglots de Sokhna.
## Voix du narrateur : quêtes, objectifs, tutoriel
- 350 voix (NV_*) : nouvelle quête, objectif accompli, nouvel objectif, quête accomplie, et les lignes du tutoriel.

## Voix du narrateur à la création du personnage et PNJ lot 2
- Le narrateur lit le genre, les peuples, les classes, les difficultés, la confirmation et la question du tutoriel (CR_*).
- Voix des PNJ du lot 2 : Rokhaya, Mame Diarra, Mariama, Noble Amadou, Tëgg Moussa ; EP_garde_12 regénéré avec « Fâl ».

## Correctif : Dogal
- Le son d'annonce de Dogal (`tech_dogal`) est rétabli ; le coup de hache retentit après la carte-titre.

## Correctifs : quête de Samba et musique du récit
- La quête « La mémoire du Cayor — I » n'apparaît plus avant d'avoir parlé à Samba Laobé (elle s'active quand il demande le tissu).
- Le thème « histoire » rejoue pendant les trois récits de Samba (la musique du lieu revient à la fin du récit).

## Fins 7 réécrites (mariage et garde de la Linguère)
- Après la lettre (identique à la fin 3), Ndéye Fatou invite le joueur (terrasse / veille) : O → fin 7, N → fin 3.
- Nouveaux épilogues complets (deuil, mariage coutumier, conseil, vie à deux / serment de sœurs d'armes) ; nouveaux locuteurs « L'ancien du conseil » et « Une tante de Ndéye ».
- La dernière phrase de chaque fin est dite à voix haute (« guerrier » / « guerrière »).
- Sokhna : l'appel devient « RAB BU ÑUUL — LE PACTE DE L'OMBRE », annoncé avec l'intonation du cri de Deret.
- Voix : Conseil de Mbacké = nouvelle voix d'ancien (distincte de la garde).

## Son : la musique baisse pendant les voix
- Quand une voix parle (discussion avec un personnage, tutoriel, scène de fin), la musique baisse à 35 % de son volume, puis remonte doucement 1,5 s après la dernière voix. Si la musique change entre-temps, on n'y touche pas.

## Fins : titre du lieu, voix de Sokhna, accord voix / texte
- Épilogues des 8 fins : le titre du lieu change avec la scène (place de Mbacké, salle du conseil, remparts, terrasse du palais…) au lieu de rester « sanctuaire de Sokhna » ; il revient au vrai lieu dès qu'on bouge.
- Début du combat final : « Ngor. Je ne te laisserai pas seul avec elle. » (Demba) et « Alors meurs, soldat. » (Sokhna) ont maintenant une voix (ENT_*).
- Quand une voix parle, le texte s'écrit à son rythme (il finit avec elle) quelle que soit la vitesse du texte.
- Voix de Sokhna : trois tons (menace, rage, brisée) au lieu d'une seule référence plate ; `outils/voix/regler_voix_sokhna.py` + notebook `generer_voix_sokhna_colab.ipynb`. « Linguère » se lit « Lingaire ».

# Lot « Dialogues Ibou / Samba / Demba »

## Interface : icônes, coins, grande carte, combat
- Coins du livre arrondis (cuir et pages).
- Icônes dessinées sur chaque jauge des besoins (lune, bol, goutte, sac) et devant chaque objet du sac (arme, armure, soin, nourriture, eau, amulette, potion, clé, document, quête, indice, matériau).
- Nouvelle grande carte (M ou clic sur la carte) : cadre de cuir, disques à icône, brume, durées de trajet, zones inconnues en pointillés, anneau qui bat sur la position ; Échap pour fermer.
- Icône du jeu sur la barre de titre des fenêtres ; barre de titre sombre (Windows 10) et brune (Windows 11) ; damel.ico ajouté aux .spec.
- Pendant un combat, le titre du lieu devient « ⚔ COMBAT — adversaire ⚔ » en rouge qui bat, puis revient au nom du lieu.

## Interface : le livre à trois colonnes (format 6)
- Disposition Journal + apparence Grimoire : cadre de cuir, signet rouge, trois pages.
  - Page de gauche : nom, classe, barre de PV (rouge) au-dessus de la barre d'XP, besoins, sac, relations (personnages déjà rencontrés).
  - Page du milieu : nom du lieu en titre, récit (inchangé : machine à écrire, défilement, saut de pause).
  - Page de droite : la carte dynamique et les quêtes actives (★ principales, ☆ secondaires, objectifs visibles).
- Bandeau du haut allégé : compte à rebours au centre, arme équipée (nom) et or à droite.
- Bas : frise des 7 jours sous le livre, saisie, « Parler à » (pastilles cliquables des personnages présents, objets de la zone), dock de commandes cliquable (N/O/E/S selon les sorties réelles, Regarder, Parler, Inventaire, Journal, Carte, Aide, Quitter).
- Les boutons ne fonctionnent que sur l'invite d'exploration ; ils se grisent pendant les dialogues, combats et menus.
- Fidèle à la maquette « format 6 » : cadre brun, bandeau sans bande colorée, PV (cœur) et XP (étoile) avec valeur à droite, besoins en barres fines, filets dorés entre les sections, carte dans un simple cadre, pastilles et boutons arrondis avec badge de touche, signet à 120 px du bord droit.
- Fenêtre : 1280x740 au départ, minimum 1240x680.

## Interface : bandeau, carte, besoins
- Bandeau : `⏳ Couronnement dans 5 jours · Jour 3/7 · 🌙 22h30`, avec une icône par moment (🌅 Fajar, ☀️ Matin, 🌞 Midi, 🌤️ Après-midi, 🌄 Timis, 🌙 Nuit).
- Colonne de droite = 27 % de la fenêtre : carte en haut (36 % de la hauteur), besoins en bas (36 %), un vide entre les deux. Besoins sobres (polices et barres presque à taille fixe).
- Mini-carte refaite d'après `apercu_carte_fluide2` : zoom fixe, caméra douce, zones et liens en fondu, cercle de rayon dégradé, anneau qui pulse en s'élargissant, piste rouge qui reste sur les liens parcourus, flèches de sortie, noms cerclés.
- Prison royale : les rencontres sont des gardes du palais (plus de Sbire de la Guilde dans la prison du Damel).
- Panneaux carte et besoins embellis : cadres à ornements dorés, cartouche du lieu, disques sous les icônes, étiquettes de durée en pastille, halo du curseur ; besoins en cartes arrondies avec icône, état (Frais/Gêné/Critique), barre dégradée vert-jaune-rouge et pulsation quand c'est critique.
- Fluidité de la carte : polices en cache, ciel (étoiles) en couche séparée redessinée ~8 fois/s, une seule ombre de texte, cadence adaptée au temps de dessin. Animations : pointillés des liens qui défilent, disques qui respirent, onde à l'arrivée.
- Frise du temps sous le bandeau : 7 segments (un par jour), avancement doré→rouge, marqueur soleil / lune.
- Texte : une ligne écrite lettre par lettre est maintenant attendue jusqu'au bout (avant, si Tk était occupé, les lignes suivantes s'insèraient au milieu de la description) ; la carte se calme pendant l'écriture.
- Duel d'honneur perdu : la musique du duel s'arrête et celle du lieu revient.
- La carte glisse dès que tu tapes une direction + Entrée, pendant le bruit de pas (plus après l'affichage de la zone).

- **Ibou (avant sa libération)** : chaîne étape par étape : « Tu en es certain ? » → « Pourquoi Ibrahima t'a-t-il emprisonné ? » → « Protéger qui ? Avoir peur de quoi ? » → « Mais qui est-elle ? » (« Libère-moi, et je te dirai tout ») → « Je vais essayer de te faire libérer ». Il ne nomme plus personne.
- **Ibou (après sa libération)** : il explique que la femme est liée aux Rab ; puis « Les Rab ? Comment les combattre ? » lance la quête du Glaive sacré (plus de « Comment tuer un Rab » avant d'avoir croisé un Rab). Tëgg Moussa ne propose le Glaive qu'une fois cette quête lancée.
- **Témoignage d'Ibou** : l'objectif ne se coche plus à la remise du repas, mais quand Ibou parle.
- **Samba** : « Nouvel objectif : témoignage d'Ibou » n'apparaît plus dès sa première réplique mais quand il parle de la nuit du meurtre (qui renvoie au prisonnier) ; l'option inutile « Comment pourrais-je enquêter sur le crime ? » est supprimée ; sa réplique de palier Neutre ne dit plus « tu poses les bonnes questions » à qui n'a rien demandé.
- **Quête « Un prisonnier affamé »** : annoncée après la discussion avec Ibou, plus avant.
- **Espacement** : une ligne d'air après chaque réplique, avant le menu suivant.
- **Duel de Demba** : pour un Ceddo, le Ngor devient le passage obligé (« Je cherche des alliés » lui est masqué) ; une fois gagné, Demba propose de rejoindre les Ceddos dans la même discussion. Le dernier chef rencontré propose désormais son offre de faction dès la première discussion.
- **Mame Diarra** : réplique propre quand tu n'as pas assez d'or pour les ingrédients.
- **Accueils** : Ndéye, Demba et Thierno ont un accueil adapté avant l'acte 3 et après la lettre ; Thierno ne parle du « second gris-gris » qu'une fois le premier trouvé.
- **Banc de test** : le nom de Sokhna est masqué comme dans le vrai jeu ; scripts mis à jour (réplique facultative « ?x »).

# Lot « Audit des fins » (26/12/2026)
- **Factions** : une fois la faction rejointe, les options « Rejoindre… / Je ne rejoindrai pas » (Demba, Thierno, Ndéye…) ne s'affichent plus.
- **Prison** : après la libération, la liste des présents n'affiche plus « Prisonnier Ibou » ET « Ibou ».
- **Rokhaya** : l'option du don de 10 pièces (preuve pour Ndéye) existe aussi au palier Confiant : la voie Sans-nom n'est plus bloquée.
- **Sokhna (fin 3)** : elle n'accuse plus de porter « la lettre du Damel » ; elle parle de la fille du Damel et de sa lettre.
- **Banc de test** : scripts de fins 2, 3, 4, 5 (armes, sceau, Parole du Griot) et 6.

# Lot « Voix de combat » (26/12/2026)
- **Fichiers** : 139 répliques et cris de combat (`voix/CB_*.ogg`, voix Qwen3-TTS) + 16 répliques de la Fin 2 régénérées (Dyaw, Tiéddo, Sorkna, Ndaye). `voix/index_combat.json` relie chaque texte/cri à son fichier (prêt pour le branchement).
- **Ordre** : bruitage du locuteur, 1,2 s de silence, puis la voix.
- **Duel de Demba** : après « Le duel est à toi, Ceddo », il ne dit plus « Tu as du cœur. Encore ! » (plus de réplique de seuil une fois le combat fini).
- **Duel de Demba** : il ne « capitule » plus (jet de moral à 25 %) : le duel finit toujours par le Ngor, à 15 % de PV.
- **Samba Laobé (logique de la discussion)** : l’amulette est montrée AVANT « Peux-tu m’aider ? » (plus de passage à Confiant sans l’avoir montrée) ; « les deux autres » n’a de sens qu’après l’amulette ; il ne donne plus les lieux avant de te faire confiance ; sa réplique de palier Neutre répond à ta question ; « Reviens avec les trois gris-gris » remplacé par une phrase qui explique pourquoi ; « Comment enquêter » ne renvoie plus vers ce que tu as déjà fait.
- **Équité** : quand un boss lance une technique de soutien (Aar de Maodo Ka), il ne frappe plus dans le même tour.
- **Branchées** : réplique des boss, de Demba et de Ngor, incantations des classes, cri de chaque technique (carte-titre), passifs ; voix homme/femme selon le héros, musique baissée pendant la voix. La commande VOIX les coupe aussi. Murmure de la foule du duel déplacé sur le canal 4 (le 5 est celui des voix).

# Lot « Voix des scènes de fin »
- **Voix** : chaque réplique des scènes de fin joue sa voix (`voix/<id>.ogg`, variante `_h`/`_f` selon le genre) ; le texte s'affiche pendant que la voix parle, la suivante attend la fin. Pour l'instant : Fin 2 (Marabouts). Une réplique sans fichier garde l'ancien rythme.
- **Commande VOIX** : active ou coupe les voix (mémorisé dans `reglages.json`).
- **Exe** : le dossier `voix/` est embarqué dans `DAMEL.spec`.


## BANC.exe
- `BANC.spec` : compile le banc de test en `dist\BANC.exe` : la vraie fenêtre de DAMEL (mêmes données/sons/voix que DAMEL.exe) avec le banc dedans. `banc_test.py` détecte l'exe (`sys._MEIPASS`) ; hors exe, `python outils\banc_test.py --fenetre` ouvre la même fenêtre.

## Voix de la Fin 1 (Ceddos)
- 56 répliques ajoutées dans `voix/` : ouverture, scène des armes, épilogue (narrateur, Sokhna, Demba, Ndéye Fatou, Thierno, joueur H/F, garde).
- Références de Demba, Ndéye et Thierno tirées des voix existantes ; prononciation validée (Tiéddo, Sorkna, Ndaye, Dyaw) appliquée par le script Chatterbox.

## Lot « Camps différés, bruitages de quêtes, Fin 1 »
- Choix de camp : les offres « Rejoindre / Refuser » n'apparaissent dans les discussions qu'APRÈS la rencontre des trois chefs (le message du jeu invite alors à retourner voir le chef choisi).
- Bruitages (synthèse maison, `outils/sons/generer_sons_quetes.py`) : nouvel objectif, objectif complété, nouvelle quête, quête terminée, forge (Glaive et Lame).
- Format de pause unifié « · · · [ Entrée pour continuer ] · · · », aussi après « Ma gui dem ».
- Samba : option Teranga reformulée. Alioune : Damel → fleuve → Rab → rumeurs. Moussa donne la piste vers Birane (objectifs « lame courte » plus de spoiler).
- Gardien du gris-gris de Thiès : échange de dialogues avant le combat. Révélation du nom de Sokhna : carte-titre + impact.
- Fin 1 : épilogue allongé (≈ 40 lignes) ; Ndéye tente de faire valoir la lettre mais personne ne lève la lance pour elle (cohérent avec la Fin 6, où le Damel n'a ni armée ni lettre).
- Écran des fins découvertes affiché ligne par ligne (flush + pauses).
- Voix Fin 1 : `repliques.csv` régénéré, notebook Colab `generer_voix_fin1_colab.ipynb`.

## Lot « Cohérence des dialogues et des annonces de quêtes »
- Samba : texte Neutre neutre ; chaque option de confiance a sa propre réaction (écoute, femme sans nom, Teranga, Griot, Sokhna).
- Ibrahima : l'arrestation de Birane est annoncée DANS la discussion (option « C'est fait… »), plus après « Ma gui dem ».
- Birane : approche plus subtile ; objectif « Confondre le suspect » (plus de spoiler).
- Quêtes : objectifs déjà remplis affichés ✔ à l'annonce, ligne vide avant les messages d'objectif, nom de Sokhna révélé avant l'objectif.
- Mariama : étape de préparation du repas ; accueil différent après la première visite.
- Discussions réduites à « Ma gui dem » : fin directe (« n'a rien de plus à te dire »).
- Acte 3 : répliques de Demba, Thierno, Ndéye et Samba à l'option « Marchons ».
- Voix : le cri de Feyu de Demba réutilise la voix du cri de Feyu ; titre « L'APPEL DE L'OMBRE » branché sur une voix (CB_C_appel_ombre, audio à générer) ; Bokk : 1 s entre les deux coups.
- Banc : scènes redondantes retirées, scripts alignés sur le jeu.

## Corrections du bilan (26/12/2026)
- « Mangi dem » → « Ma gui dem » ; PNJ renommés pour lever les doublons : Baye Ibou → Baye Mor, Talibé Moussa → Talibé Ousmane, Guérisseuse Ndèye → Guérisseuse Coumba.
- Message d'inventaire sans accord de genre ni doublon avec « Vous ramassez » ; option Teranga clarifiée ; Mame Diarra : phrase achevée ; quête « Un prisonnier affamé » classée principale ; descriptions de quêtes corrigées (Marchande Mame Diarra) ; « Tenir la clé » → « Obtenir ».
- Musique : en parlant à un personnage, on entend la musique du lieu où il se trouve ; le thème « histoire » de Samba est remplacé par la musique de son lieu.
- Cohérence (session Fin 1) : plongée au fleuve — le Rab attaque AVANT la remise du gris-gris (plus de gris-gris + XP offerts puis perdus à la défaite) ; le Glaive sacré reste proposé dans le menu d'objets en combat (il disparaissait après un changement d'arme) ; Maodo Ka ne proteste plus après le coup mortel ; Ibrahima ne répète plus la même réplique ; Ibou, libéré, n'est plus « Prisonnier » ; vouvoiement → tutoiement dans les messages (combat, inventaire, factions, déplacements) ; « des Ceddos de Watt » ; l'offre d'ingrédients de Mame Diarra disparaît une fois achetés ; objectif « Obtenir le témoignage d'Ibou » ; banc de test : plus d'avertissement « répliques non proposées » quand tu les as choisies, « elle t'attend » pour Ndéye.
- Voix : phonétique wolof des techniques (règles : ë = « eu », x = « kh », c = « tch », j = « dj », ñ = « gn »), cris avec sous-titre (« Dogal ! La sentence ! »).

## Interface : espacements de la colonne gauche, titre de combat
- Colonne gauche : espacements réguliers de 12 px comme la maquette (plus de grands vides) ; le sac et les relations prennent la hauteur de leur contenu (le sac défile à la molette au-delà de 7 lignes).
- Titre de combat : le nom de Sokhna reste « Celle qu'on ne nomme pas » jusqu'à l'Acte 3 (même règle que dans le texte).

## Réglages
- Barre d'expérience : plus de « XP », seulement « 0/300 ».
- Texte du centre : police 11 → 10.
- Banc : le personnage est en Acte 3, le nom de Sokhna est connu partout (dialogues et combat) ; combat : le vrai nom s'affiche dès qu'on l'affronte.

## Fenêtre maximisée, voix de la Fin 1 plus expressives
- Le jeu s'ouvre toujours maximisé (`state("zoomed")`).
- Voix Fin 1 : `generer_voix.py` donne un ton par phrase (« ! » plus intense, « ? » plus vive, « … » lente), des silences selon la ponctuation et `--temperature 0.95` ; `regler_tons_fin1.py` règle exaggeration/cfg par personnage (56 répliques). À régénérer sur Colab (notebook mis à jour, avec `--refaire`).
- Voix Fin 1 avec le moteur de la Fin 2 : `outils/voix/generer_voix_fin1_qwen_colab.ipynb` (Qwen3-TTS, mêmes voix que la Fin 2 ; références jamais prises dans la Fin 1).
