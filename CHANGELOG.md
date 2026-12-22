# Lot « retours de test » (après ton tutoriel)
- **Outil de dev** : bouton « 📋 Copier la partie » (bandeau) + commande `COPIER` → tout le texte de la partie + un résumé de l'état
  (personnage, acte, zone, relations, quêtes, indices) dans le presse-papiers ET dans `session_dev.txt`. Pour le retirer : `MODE_DEV = False` dans `ui.py`.
- **Intro de création** : écran d'ambiance + aperçu des 5 étapes avant le nom.
- **Rythme** : texte ~40 car./s (plafond 2,5 s/ligne), pauses de création rallongées ; `VITESSE` = lecture / normale / rapide / instantanée,
  mémorisée dans `reglages.json`. Taper une touche affiche tout le texte d'un coup.
- **Samba** : « Comment pourrais-je enquêter sur le crime ? » après « qu'as-tu vu » (+ note de journal) ; le discours sur le tissu n'est dit qu'une fois ;
  l'option « histoire du Cayor » disparaît une fois le récit entendu ; son 1er choix ne cite plus Sokhna Diaw avant le premier indice.
- **Tutoriel** : « le boss final » (plus de Sokhna Diaw, aussi à l'écran de difficulté) ; plus aucune quête créée ; OK accepte `o/ok/oui/Entrée` ;
  texte du caillou corrigé ; barre joueur et carte se mettent à jour.
- **Mini-carte** (colonne de droite) : silhouette complète, noms seulement pour les zones visitées, zones verrouillées grisées ; clic ou `M` = grande carte.
  Fenêtre élargie à 1200×740.

# DAMEL v6-fusion = v5 (corrections) + contenu de ta version « v6 »

## Repris de ta v6
- Barre joueur dans le bandeau (nom, niv., PV, arme, or, zone), mise à jour à chaque commande et pendant les combats.
- Quêtes secondaires : Les courses de Kofi, Objets perdus (carnet de Mariama), Escorte de Baye Ibou ; PNJ Baye Ibou et Kofi.
- Récits de Samba (lore 1/2/3) avec la musique « histoire » ; musique « boss » pour Sokhna Diaw ; « Mangi dem. » entre guillemets ;
  réplique d'Ibrahima Allié ; Mame Diarra ne vend les ingrédients qu'après avoir parlé à Mariama ; bannière de commandes retirée du texte
  (elle est déjà en bas de la fenêtre).
- Libération d'Ibou : mécanisme de la v5 (testé) + répliques de la v6.
## Terminé / corrigé dans cette fusion
- **relique_forgeron** (Moussa, minerai des Hautes Terres) et **rumeurs_port** (Alioune → Ndèye → Alioune) : maintenant jouables.
- **Escorte** : acte 2 uniquement ; Baye te suit (affiché dans la zone, sauvegardé) ; fuir ou perdre un combat = échec, quête à reprendre.
- Récompenses de la v6 comptées deux fois (or donné en dur + or de la quête) → une seule fois.
- Conditions multiples (`a&b`), `possede:`, `avant_acte:`, `quete_absente:`.
- ⚠ Les récits de Samba (v6) parlent de Lat Dior, des Français et de 1886 alors que le jeu se passe en 1670 : conservés tels quels à ta demande implicite — à trancher.

# DAMEL v5 — corrections et nouveautés (par rapport à DAMEL_v4)

## Fluidité (le « jeu lent » et la saisie qui ne s'applique pas)
- **Cause n°1 de la saisie lente** : `interface._ecrire_sync()` était appelée par le thread Tk lui-même
  (au moment de valider une commande) et attendait 2 s un événement que ce même thread devait déclencher
  → gel de 2 s à chaque Entrée. Corrigé.
- **Cause n°2** : `afficher_message`/`afficher_lent`/`afficher_separateur` faisaient `sleep(0.5–0.7)` par ligne
  (une description de zone = ~8 s). Supprimé ; `pause()` est désormais court et réglable.
- **Effet machine à écrire** (flush) rendu **par Tkinter** (aucun blocage), durée plafonnée à 0,35 s par ligne.
  Taper une touche affiche tout de suite le texte ; commande **VITESSE** : normale / rapide / instantanée.
- Saisie par file d'attente : plus de commande perdue ; si le jeu n'attend pas de saisie, le texte tapé reste
  dans le champ (pas d'envoi par erreur dans une confirmation O/N).
- Le titre s'anime AVANT le démarrage du jeu (les lignes ne se mélangent plus).

## Blocages de progression corrigés
- **Gris-gris n°1** impossible à ramasser (EXAMINER ne le donnait pas, PRENDRE renvoyait vers EXAMINER) → PRENDRE.
- **Gris-gris n°2** : après la victoire sur le gardien, l'objet n'était jamais donné → corrigé (+ gardien mémorisé).
- **Gris-gris n°3** : combat contre le Rab du fleuve impossible sans arme sacrée → avertissement, PV, **Glaive sacré**.
- **Quête « La liberté d'Ibou »** ne se terminait jamais (objectif 3 jamais coché) → Ibou devenait jamais Confiant
  → Lame de l'Ancêtre inobtenable. Corrigé.
- **Allié inatteignable** pour Demba, Thierno, Ndéye Fatou, Samba et Ibou (aucune réplique « relation+ » au niveau
  Confiant) → ajoutées (Allié = membre de la faction du chef / Acte 3 pour Samba et Ibou).
- **Forge** : `eau_fleuve_sacree` n'existait nulle part, `glaive_rab` n'était donné par personne, `forger_arme_rab`
  n'était jamais activée, les plumes demandaient de tuer un Rab avec une arme inefficace. Chaîne refaite :
  Ibou (Neutre) → Glaive sacré (fer sacré + eau, `FORGER`) → plumes du Rab du fleuve → Lame de l'Ancêtre.
- **Fin du jeu** : après le boss il ne se passait rien et les quêtes d'Acte 3 ne progressaient jamais.
  Scène finale avec **4 fins** (armes, Parole du Griot, Voie de la Foi, Règne de Ndéye Fatou) ; objectifs d'Acte 3 cochés.
- Objectifs « faits avant que la quête soit active » restaient bloqués → **synchronisation automatique** après chaque commande.
- `Ibrahima : « Pourquoi as-tu emprisonné Ibou ? »` n'apparaissait jamais (monde non relié aux PNJ) → corrigé.
- Après CHARGEMENT d'une partie : quêtes sans récompense/passage d'acte, journal non relié, objets déjà ramassés
  qui réapparaissaient, PNJ déplacés oubliés → tout est sauvegardé et relié.
- Défaite **Guerrier** : ne rechargeait pas la sauvegarde (le joueur continuait à 0 PV) ; défaite **Damel** :
  `sys.exit()` figeait la fenêtre → `FinDePartie` propre ; défaite **Initié** : réveil à l'Auberge.
- Les options exclusives de **race** (Wolof/Teranga, Mandingue, Sérère) n'apparaissaient jamais ; celle du genre
  « femme » non plus (casse) → corrigé.
- `relation++` pouvait sauter le niveau Confiant (donc le choix de faction du Marabout) → plafonné à Confiant.
- Birane : le dialogue restait ouvert après le combat ; il est maintenant conduit en prison.
- Touches « n » / « o » dans un dialogue choisissaient la 1re réplique contenant la lettre → 3 lettres minimum.
- `l` lançait REGARDER alors que l'aide disait LEXIQUE → `l` = lexique, `r` = regarder.
- Armure (DEF) et amulette de protection n'avaient aucun effet en combat → appliquées. Arme à DEX (arc) utilise DEX.
- Sokhna Diaw était de type `rab` (les règles « sokhna » du code ne s'appliquaient jamais) → type `sokhna`.
- Double combat : le résultat de l'ennemi supplémentaire était ignoré. Niveaux d'XP : multi-niveaux et plafond (KeyError au niv. 9).
- Après un combat, la musique repasse sur celle du lieu (et non sur « menu »).
- Tutoriel : plus de bannière ni de quêtes parasites, XP/or restaurés à la fin.
- Départ : sabre de garde équipé + 1 potion ; commande `REPOS` à l'Auberge (il n'y avait aucun moyen de se soigner).

## Incohérences de contenu
- Samba parlait de Lat Dior, des Français et du chemin de fer (1886) dans un jeu situé en **1670** → Détié Fou Ndiogou.
- Abdou : « il y a vingt ans / sa mère mourante » vs Samba : « quinze ans / père mort de chagrin » → harmonisés.
- Quête « ingrédients chez la Marchande Fatou » → Mame Diarra ; gris-gris n°1 « Palais Royal » → Appartements ;
  Samba : « premier gris-gris sous le trône » → appartements du Damel.
- Journal et stats affichaient des clés (`place_marche`) → noms réels.
- Résumé de sauvegarde : nom de zone réel.

## Nouveautés
- **Carte intégrée** : commande `CARTE` (ou `M`) → fenêtre générée automatiquement depuis `zones.json`
  (position, zones visitées, verrouillées par acte, clé de fer), mise à jour à chaque déplacement.
- `damel_carte.html` corrigé (Est/Ouest du Marché inversés, sorties/PNJ/objets manquants, restrictions non codées).
- `damel_guide.html` aligné sur le jeu (4 fins, gris-gris, factions, forge, difficultés).

## Fichiers modifiés
interface.py, ui.py, jeu.py, pnj.py, quetes.py, monde.py, combat.py, sauvegarde.py, personnage.py, journal.py,
music.py, tutoriel.py, main.py, utils.py, **carte.py (nouveau)**, DAMEL.spec, data/{pnj,quetes,zones,monstres}.json,
damel_carte.html, damel_guide.html. (`music/`, `sounds/`, `damel.ico` : inchangés — à garder chez toi.)

## Compte à rebours, traits de race, factions
- Compte à rebours de 7 jours (bandeau en haut), événements aux jours 3, 5, 6, 7 ; fin « Couronnement » si le temps s'écoule.
- Races : avantages et inconvénients réels, affichés à la création ; classes et genre détaillés.
- Ndéye Fatou : une femme rejoint directement, un homme doit prouver sa valeur (quête). « Rejoindre votre cause » toujours présent avec credo.
- Carte sans spoiler, PV du bandeau synchronisés, examiner avant de prendre aux appartements, amulette identifiée par Samba.
