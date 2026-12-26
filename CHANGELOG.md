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


## Corrections du bilan (26/12/2026)
- « Mangi dem » → « Ma gui dem » ; PNJ renommés pour lever les doublons : Baye Ibou → Baye Mor, Talibé Moussa → Talibé Ousmane, Guérisseuse Ndèye → Guérisseuse Coumba.
- Message d'inventaire sans accord de genre ni doublon avec « Vous ramassez » ; option Teranga clarifiée ; Mame Diarra : phrase achevée ; quête « Un prisonnier affamé » classée principale ; descriptions de quêtes corrigées (Marchande Mame Diarra) ; « Tenir la clé » → « Obtenir ».
- Musique : en parlant à un personnage, on entend la musique du lieu où il se trouve ; le thème « histoire » de Samba est remplacé par la musique de son lieu.
- Cohérence (session Fin 1) : plongée au fleuve — le Rab attaque AVANT la remise du gris-gris (plus de gris-gris + XP offerts puis perdus à la défaite) ; le Glaive sacré reste proposé dans le menu d'objets en combat (il disparaissait après un changement d'arme) ; Maodo Ka ne proteste plus après le coup mortel ; Ibrahima ne répète plus la même réplique ; Ibou, libéré, n'est plus « Prisonnier » ; vouvoiement → tutoiement dans les messages (combat, inventaire, factions, déplacements) ; « des Ceddos de Watt » ; l'offre d'ingrédients de Mame Diarra disparaît une fois achetés ; objectif « Obtenir le témoignage d'Ibou » ; banc de test : plus d'avertissement « répliques non proposées » quand tu les as choisies, « elle t'attend » pour Ndéye.
- Voix : phonétique wolof des techniques (règles : ë = « eu », x = « kh », c = « tch », j = « dj », ñ = « gn »), cris avec sous-titre (« Dogal ! La sentence ! »).
