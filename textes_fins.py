"""Textes des fins : scènes dans la grotte (avant le titre) et épilogues (après).

Un élément est :
    ("n", texte)                narration
    ("d", qui, texte)           dialogue (qui : « Sokhna Diaw », « Thierno Kounta »…)
    ("p", texte)                pause dramatique (ligne vide + texte court), facultatif
Un 3e champ optionnel est une CONDITION : elle doit être dans l'ensemble de drapeaux de la partie.
Placeholders genrés : {soldat} {protecteur} {Gardien} {le_seul}.
Éléments sonores : ("s", clé, volume) bruitage ; ("a", clé, volume) ambiance en boucle (canal 6) ;
("v", clé, volume) seconde ambiance (canal 7) ; ("x",) coupe les ambiances en fondu. Un ("b",) = coupure « Entrée ».
Drapeaux : combat, sans_combat, femme, homme, samba, ibou, ndeye_allie, lettre_ndeye.
Dans les textes : {nom} = nom du personnage, {e} = « e » si le personnage est une femme.
"""

# ══════════════════════════════════════════════════════════════════════════════════════════════════
#  OUVERTURE : ce que dit Sokhna quand tu entres, selon la voie que tu as prise
# ══════════════════════════════════════════════════════════════════════════════════════════════════
OUVERTURE = {
    None: [
        ("n", "Au centre de la grotte, Sokhna Diaw se tient entre les bougies. Boubou indigo, cauris dans les cheveux. "
              "Elle ne se retourne pas : elle t'a entendu{e} bien avant que tu n'atteignes la roche."),
        ("d", "Sokhna Diaw", "Personne ne vient jusqu'ici sans que le Rab l'ait laissé venir. Tu n'as ni bannière, ni prière, ni roi derrière toi. "
                             "Seul{e} devant moi… Tu sais au moins ce que tu es venu{e} chercher ?"),
        ("d", "Sokhna Diaw", "Le Damel m'a pris ma terre ; je lui ai pris la vie. Que veux-tu, toi ?"),
    ],
    "ceddos": [
        ("n", "Au centre de la grotte, Sokhna Diaw se tient entre les bougies. Boubou indigo, cauris dans les cheveux. "
              "Elle renifle l'air comme un chien de chasse."),
        ("d", "Sokhna Diaw", "Je sens la poussière des Ceddos sur tes épaules et le fer de Demba Watt dans ton ombre. "
                             "Il t'envoie finir ce que son roi n'a jamais osé commencer ?"),
        ("d", "Sokhna Diaw", "Le Damel m'a pris ma terre ; je lui ai pris la vie. Que veux-tu, {soldat} ?"),
    ],
    "marabouts": [
        ("a", "ambiance_grotte", 0.30),
        ("n", "La grotte sent la cire, le sel et quelque chose de plus vieux : une terre qui se souvient. Les murs sont couverts de signes "
              "que personne ne sait lire, tracés à la main, couche sur couche, pendant des années de nuits sans sommeil."),
        ("n", "Au centre, entre les bougies, Sokhna Diaw se tient droite. Boubou indigo, cauris dans les cheveux. "
              "Les flammes se couchent un instant, comme devant une prière que personne n'a encore dite."),
        ("d", "Sokhna Diaw", "De l'encens… et du papier sacré. J'en ai le goût de cendre sur la langue."),
        ("n", "Elle tourne enfin la tête. Elle a le visage creusé de ceux qui ne dorment plus, et des yeux qui ne cillent pas. "
              "Derrière toi, à l'entrée, Thierno Kounta est resté sur le seuil, le chapelet serré dans le poing. Il ne franchit pas encore la pierre."),
        ("d", "Sokhna Diaw", "Thierno Kounta t'a mis son Livre dans la main, et c'est toi qu'on m'envoie pour me demander pardon ?"),
        ("d", "Sokhna Diaw", "Ses pères ont brûlé mes pères. Et lui, aujourd'hui, m'envoie un{e} inconnu{e} avec des versets plein les poches."),
        ("s", "voix_sokhna_rire", 0.5),
        ("n", "Elle rit, un rire bref, sans joie, qui se brise sur la roche et revient en écho. Les bougies tremblent. "
              "Dans l'ombre, quelque chose se déplace, patient, comme un animal qui reconnaît l'odeur d'un ancien ennemi."),
        ("d", "Sokhna Diaw", "Le Damel m'a pris ma terre ; je lui ai pris la vie. Que veux-tu ?"),
        ("n", "Le silence qui suit est plein. Tu entends l'eau couler quelque part dans la roche, et ton propre cœur, qui bat plus fort que tu ne voudrais."),
        ("n", "Elle attend ta réponse sans bouger, les mains ouvertes, et tu comprends qu'elle te laisse choisir : "
              "personne, avant toi, n'a eu ce droit ici."),
    ],
    "sans_nom": [
        ("n", "Au centre de la grotte, Sokhna Diaw se tient entre les bougies. Boubou indigo, cauris dans les cheveux. "
              "À l'entrée, derrière toi, Ndéye Fatou s'est arrêtée : elle ne franchit pas le seuil, mais elle écoute."),
        ("d", "Sokhna Diaw", "Tu m'amènes la fille du Damel, sa lettre… et trois gris-gris qui ne sont pas à toi. Les gris-gris de mon clan. "
                             "Qui t'a dit que tu pouvais les toucher ?"),
        ("d", "Sokhna Diaw", "Le Damel m'a pris ma terre ; je lui ai pris la vie. Parle. Je n'ai plus beaucoup de patience."),
    ],
}

OUVERTURE_PACTE = [
    ("n", "Sous le murmure des bougies, une voix sans corps, venue de la roche, t'appelle par ton nom. "
          "Pas celui de ton père. Pas celui qu'on t'a donné. Un autre, plus ancien."),
    ("d", "Voix des Rab", "Nous t'avons suivi{e} de la fosse au fleuve, de la forge à la falaise. Tu n'as dit oui à personne. "
                          "Nous savons pourquoi."),
]

# ══════════════════════════════════════════════════════════════════════════════════════════════════
#  SCÈNES (avant le titre de la fin)
# ══════════════════════════════════════════════════════════════════════════════════════════════════
SCENES = {}

SCENES["armes_ceddos"] = [          # après le combat, avec Demba
    ("s", "ef_gouttes_grotte", 0.3),
    ("s", "ef_lame_chair", 0.9),
    ("n", "La Lame de l'Ancêtre s'enfonce une dernière fois, et la grotte se fige. Sokhna Diaw reste debout un instant, "
          "les deux mains sur la lame, comme si elle voulait la retenir. Puis ses genoux cèdent."),
    ("s", "ef_corps_tombe", 0.6),
    ("d", "Sokhna Diaw", "Aïssatou… c'était ma mère. Elle s'appelait Aïssatou. Quelqu'un doit savoir qu'elle avait un nom."),
    ("d", "Demba Watt", "Je le dirai. Je le dirai aux griots. Mais il n'y aura pas de grâce, Sokhna. Pas pour celle qui a tué le roi."),
    ("d", "Sokhna Diaw", "Un roi… qui a pris un champ à une veuve pour agrandir son verger. Vous les appelez comme vous voulez, vos rois."),
    ("s", "ef_bougie_eteinte", 0.9),
    ("s", "ef_grondement", 0.4),
    ("s", "fin_rab", 0.8),
    ("n", "Les bougies s'éteignent, une à une, comme si la grotte retenait son souffle. Le Rab se dissout dans la pierre. "
          "Le dernier cri n'est pas celui d'une sorcière : c'est celui d'une enfant."),
    ("s", "detresse_sokhna_2", 0.6),
    ("n", "Demba Watt se tient près de toi, le visage couvert de poussière et de sang. Il pose la main sur ton épaule, "
          "une seule seconde, comme un homme qui hésite à toucher ce qu'il vient de voir."),
    ("d", "Demba Watt", "Je n'aurais pas pu porter ce coup. Ni mon poing, ni mon honneur ne l'auraient porté. Toi, si."),
]

SCENES["armes_seul"] = [            # après le combat, sans camp
    ("s", "ef_gouttes_grotte", 0.3),
    ("s", "ef_lame_chair", 0.9),
    ("n", "La Lame de l'Ancêtre s'enfonce une dernière fois, et la grotte se fige. Sokhna Diaw s'adosse à la pierre, glisse, "
          "s'assied au milieu des bougies éteintes. Personne ne te tient la main, personne ne te félicite. "
          "Il n'y a que ton souffle, et le sien qui s'éteint."),
    ("s", "ef_corps_tombe", 0.5),
    ("d", "Sokhna Diaw", "Tu ne dis rien… C'est bien. Ceux qui parlent après avoir tué mentent toujours."),
    ("d", "{nom}", "Je ne sais pas quoi dire. Je ne suis pas venu{e} te haïr. Je suis venu{e} finir ce que d'autres ont laissé commencer."),
    ("d", "Sokhna Diaw", "Écoute : ma mère s'appelait Aïssatou. Le Damel avait un verger, et elle avait un champ. Voilà toute l'histoire."),
    ("d", "{nom}", "Aïssatou… Je m'en souviendrai. Même si je suis le seul{e} à le faire."),
    ("n", "Elle sourit, et c'est presque doux. Ses cauris glissent de ses cheveux, un à un, sur la roche."),
    ("d", "Sokhna Diaw", "Tu es seul{e}. Je le vois à la façon dont tu me regardes. Tu verras : on ne tue pas pour rien. "
                         "Quelqu'un finit toujours par demander ce que cela a coûté."),
    ("s", "ef_bougie_eteinte", 0.9),
    ("s", "ef_grondement", 0.4),
    ("s", "fin_rab", 0.8),
    ("n", "Le Rab se dissout dans la roche avec un cri que seuls les morts entendent. La grotte devient pierre et silence."),
    ("n", "Tu restes un long moment à genoux, la lame sur les cuisses. Personne ne t'attend à la sortie."),
    ("d", "{nom}", "Voilà. C'est fini. Et il n'y a personne à qui le dire."),
    ("d", "{nom}", "Je rapporterai la lettre. Je dirai ce que j'ai vu. Même si personne ne m'écoute."),
]

SCENES["parole"] = [                # Samba raconte
    ("n", "Samba Laobé pose son tambour sur la roche, sans un mot. Ses doigts hésitent, puis frappent : un battement lent, "
          "comme un cœur qui ne sait pas s'il doit repartir."),
    ("d", "Samba Laobé", "Je ne te chante pas la gloire, Sokhna Diaw. Je te chante ce que tu as perdu. Écoute-moi."),
    ("n", "Il raconte. Le champ de mil au bord du fleuve, la maison d'argile à toit de paille, la veuve Aïssatou qui vendait "
          "des beignets au marché pour payer l'eau. Le verger du Damel qui s'agrandissait chaque saison, les gardes, "
          "les rires, la charrue des soldats dans les sillons. Une petite fille qui regarde, cachée derrière un mur."),
    ("d", "Sokhna Diaw", "…Arrête."),
    ("d", "Samba Laobé", "Je ne peux pas. Une histoire dite à moitié est un mensonge. Elle regardait. Elle avait neuf ans. "
                         "Elle a juré de ne plus jamais regarder sans agir."),
    ("n", "Chaque mot dissout un enchantement. Les bougies vacillent, les symboles se fendent sur les murs. "
          "Le Rab gémit dans la pierre, comme un chien qu'on prive de sa gamelle."),
    ("d", "Sokhna Diaw", "Personne n'a jamais raconté ça. Personne. Même pas moi."),
    ("n", "Elle s'agenouille. Pas par défaite : par fatigue. Le dernier cauri tombe de ses cheveux."),
    ("n", "Samba range son tambour. Il te regarde, et il y a dans ses yeux quelque chose qui n'y était pas hier : une distance."),
    ("d", "Samba Laobé", "Je t'ai servi parce que la vérité devait être dite. Elle l'est. Mais un griot ne chante pas "
                         "celui que personne ne suit. Ne m'en veux pas, {nom}. Je ne reste pas."),
    ("n", "Il passe devant toi, et la grotte ne garde que le bruit de ses sandales sur la roche, qui s'éloigne, puis rien."),
]

SCENES["sceller"] = [               # sceau sans combat
    ("n", "Tu poses les trois gris-gris au sol, en cercle, comme on te l'a enseigné. La roche frémit. Sokhna Diaw recule d'un pas, "
          "puis de deux."),
    ("d", "Sokhna Diaw", "Tu ne sais pas ce que tu fais. Ce sont les os de mon clan. Si tu les assembles, tu enfermes aussi ce qu'il y a en moi."),
    ("d", "Sokhna Diaw", "Tu me tuerais, de cette façon ? Lentement ? Sans même une lame ?"),
    ("n", "Tu ne réponds pas. Les cauris au sol s'allument d'une lueur verte, la même que dans les yeux du Rab. "
          "Sa voix vient de partout : d'abord un grondement, puis une plainte."),
    ("d", "Voix des Rab", "Ne… ne fais pas ça… Elle nous a nourris. Elle nous a gardés. Nous n'avons que… elle…"),
    ("n", "La grotte se referme sur le Rab, pierre après pierre. Sokhna crie, une seule fois, un cri d'enfant arraché à un jeu, "
          "et la lumière quitte ses yeux."),
    ("n", "Elle s'effondre, vidée. Ses doigts cherchent quelque chose sur le sol — peut-être un cauri, peut-être ta main. "
          "Tu ne lui offres rien."),
    ("n", "Les bougies s'éteignent d'elles-mêmes. Tu restes seul{e}, debout, avec la certitude d'avoir fait ce qu'il fallait. Et rien d'autre."),
]

SCENES["priere"] = [                # Marabouts : environ 30 lignes
    ("a", "ambiance_grotte", 0.30),
    ("s", "pas", 0.5),
    ("n", "Thierno Kounta franchit le seuil le premier, son chapelet serré dans le poing. Les bougies vacillent à son passage, "
          "comme si la flamme elle-même hésitait à le reconnaître. Sokhna ne se retourne pas."),
    ("s", "chapelet", 0.6),
    ("n", "Il avance lentement, sans arme, sans escorte. Ses sandales claquent sur la pierre humide ; chaque pas résonne dans la grotte "
          "comme un battement de cœur trop lent."),
    ("d", "Sokhna Diaw", "Un marabout dans la maison des Rab ? Thierno Kounta… Tes pères ont brûlé mes pères."),
    ("d", "Thierno Kounta", "Mes pères ont eu tort de brûler. Et moi, j'ai eu tort de te laisser seule vingt ans avec ta rancœur. "
                            "Mais ce que tu portes n'est plus de la rancœur, Sokhna. C'est un pacte. Et il te dévore."),
    ("d", "Sokhna Diaw", "Le Damel m'a pris ma terre, mon nom, mon clan. Le Rab, lui, m'a tout rendu."),
    ("d", "Thierno Kounta", "Il t'a rendu la colère. Regarde tes mains."),
    ("n", "Elle baisse les yeux. Ses doigts sont gris, presque transparents, comme si la pierre de la grotte les avait déjà reprises."),
    ("d", "Sokhna Diaw", "…Je ne sens plus le froid. Je ne sens plus rien depuis longtemps."),
    ("d", "{nom}", "Ses mains… Elle disparaît, Thierno. Il faut faire vite."),
    ("n", "Thierno se tourne vers toi. Dans ses yeux, il n'y a ni ordre ni prière : seulement la fatigue d'un vieil homme "
          "qui sait qu'il ne peut pas faire cela seul."),
    ("d", "Thierno Kounta", "{nom}, tiens la lampe. Et quoi qu'elle dise, quoi qu'elle fasse, ne lâche pas la lumière."),
    ("d", "{nom}", "Je tiens la lampe. Fais ce que tu dois faire."),
    ("b",),
    ("n", "Tu lèves la lampe. La flamme tremble dans ta main ; le visage de Sokhna passe de l'ombre à l'or, de l'or à l'ombre, "
          "et tu comprends que ce visage a été beau, autrefois."),
    ("d", "Sokhna Diaw", "Qu'est-ce que tu cherches, toi ? Un trône ? Une place à l'ombre de quelqu'un ?"),
    ("d", "{nom}", "Je cherche la fin. Pour toi, pour Ndéye Fatou, pour le Cayor. Je n'ai pas d'autre raison."),
    ("n", "Elle te regarde longtemps. Quelque chose bouge dans ses yeux, très loin, comme un poisson sous l'eau noire d'un puits."),
    ("d", "Thierno Kounta", "Alors laisse-moi te rendre ce que tu as perdu : le froid, la faim, le sommeil. Le droit de pleurer."),
    ("s", "livre_pages", 0.7),
    ("n", "Il ouvre le Livre. Sa voix monte dans la roche, grave, patiente, et les murs la renvoient comme un chant. "
          "Le Rab comprend avant elle. Il hurle."),
    ("s", "debut_rab", 0.8),
    ("d", "Sokhna Diaw", "Non… pas lui… Il est tout ce qui me reste…"),
    ("d", "{nom}", "Ne l'écoute pas, Sokhna. Ce n'est pas toi qui parles, c'est lui."),
    ("d", "Thierno Kounta", "Il n'est pas ce qui te reste. Il est ce qui t'a pris le reste."),
    ("s", "ef_bougie_eteinte", 0.9),
    ("v", "vent_grotte", 0.35),
    ("n", "Les bougies se couchent une à une. Un vent sans origine traverse la grotte et fait claquer les pages du Livre. "
          "Ta lampe brûle droit dans ta main, la seule flamme qui ne plie pas."),
    ("b",),
    ("d", "Voix des Rab", "Elle est à nous. Elle nous a appelés quand personne ne répondait."),
    ("d", "{nom}", "Elle n'est à personne. Elle appartient à sa mère, à son champ."),
    ("d", "Thierno Kounta", "Elle vous a appelés parce qu'on ne l'entendait pas. C'est fini."),
    ("s", "impact_sombre", 0.7),
    ("n", "Le sol tremble. Des éclats de roche se détachent du plafond et s'écrasent autour de vous, "
          "mais Thierno ne cesse pas de réciter, et sa voix, pour la première fois, ne tremble pas."),
    ("d", "Sokhna Diaw", "Mère… Aïssatou… Je n'ai pas su garder ton champ…"),
    ("d", "{nom}", "Tiens bon. Regarde la lumière, regarde-moi."),
    ("s", "fin_rab", 0.9),
    ("n", "Quelque chose cède. Un cri sans bouche traverse la grotte de part en part, puis un silence plus lourd que le bruit."),
    ("d", "Thierno Kounta", "Au nom d'Allah, que ce pacte soit brisé."),
    ("x",),
    ("s", "detresse_sokhna_2", 0.9),
    ("n", "Les symboles des Rab s'effacent des murs comme du sable sous l'eau. Sokhna Diaw tombe à genoux, vide, "
          "minuscule, une femme de cinquante ans qui n'a plus rien à venger."),
    ("d", "Sokhna Diaw", "…Dis-leur que ma mère s'appelait Aïssatou. Que c'était notre terre."),
    ("d", "Thierno Kounta", "Je le dirai devant le conseil. Je te le jure sur le Livre."),
    ("d", "{nom}", "Je serai là, devant le conseil. Je dirai ce que j'ai vu."),
    ("s", "ef_sokhna_sanglots", 0.8),
    ("n", "Elle pleure, enfin. Sans bruit d'abord, puis comme on pleure à sept ans, la bouche ouverte, tout le corps secoué. "
          "Thierno s'agenouille devant elle et pose la main sur ses cheveux, sans rien dire."),
    ("n", "Tu baisses la lampe. Dans la grotte redevenue pierre et silence, on n'entend plus que ce pleur, "
          "et c'est, pour la première fois depuis vingt ans, le bruit de quelqu'un qui revient."),
]

SCENES["reconciliation_negocie"] = [   # Sans-nom : première partie, avant la demande en mariage éventuelle
    ("a", "ambiance_grotte", 0.28),
    ("s", "pas", 0.5),
    ("n", "Ndéye Fatou franchit le seuil. Elle tient la lettre scellée du Damel contre sa poitrine ; ses doigts tremblent, "
          "mais sa voix ne tremble pas."),
    ("d", "Ndéye Fatou", "Sokhna Diaw. Je suis la fille de l'homme que tu as tué. Je ne viens pas te demander ta vie. Je viens te donner ce qu'on t'a volé."),
    ("d", "Sokhna Diaw", "Une fille de roi qui me parle de justice. Comme c'est commode."),
    ("d", "Ndéye Fatou", "Lis. Pas à haute voix, si tu ne veux pas. Lis."),
    ("s", "ef_lettre_enveloppe", 0.7),
    ("n", "Elle déroule la lettre. Le sceau du Damel est brisé. Sokhna ne la prend pas ; elle la regarde, longtemps, "
          "comme on regarde un objet dont on a trop rêvé."),
    ("d", "Ndéye Fatou", "Il avait écrit. Un an avant sa mort. Il reconnaît ton clan, la terre prise, le nom d'Aïssatou. "
                         "Il demande pardon. Il ne l'a jamais envoyée parce qu'il avait peur."),
    ("d", "Sokhna Diaw", "…Peur. Lui qui n'avait jamais peur des autres."),
    ("s", "drop", 0.6),
    ("s", "sort", 0.4),
    ("n", "Tu déposes les trois gris-gris devant elle, l'un après l'autre. Ils retrouvent la lumière de la pierre. "
          "Le Rab, privé de la rancœur qui le nourrissait, se retire de la grotte comme une marée basse."),
    ("s", "fin_rab", 0.6),
    ("x",),
    ("n", "Sokhna Diaw baisse enfin les mains. Elle s'agenouille. La lettre tombe sur ses genoux, ouverte."),
    ("s", "ef_sokhna_sanglots", 0.5),
    ("d", "Sokhna Diaw", "On ne tue pas une promesse tenue. Je… je ne savais pas qu'il y en avait une."),
]

SCENES["mariage_invitation"] = [
    ("n", "Le conseil se retire et se réunira à l'aube. Ndéye Fatou te retient du regard, la lettre entre les mains. "
          "Autour de vous, personne ne respire."),
    ("d", "Ndéye Fatou", "Ce soir, j'aurai du thé et personne avec qui le partager. Tu viens ?"),
]

SCENES["garde_invitation"] = [
    ("n", "Le conseil se retire et se réunira à l'aube. Ndéye Fatou te retient du regard, la lettre entre les mains. "
          "Autour de vous, personne ne respire."),
    ("d", "Ndéye Fatou", "Ce soir, le palais de mon père est trop grand pour une seule personne. Veille avec moi. Tu tiendras la porte."),
]

SCENES["reconciliation_fin"] = [     # Sans-nom sans mariage
    ("s", "pas", 0.5),
    ("s", "livre_pages", 0.5),
    ("n", "Le conseil entre à son tour, les torches basses, et personne ne parle fort. Ndéye Fatou lit la lettre jusqu'au bout, "
          "d'une voix qu'elle contrôle à peine."),
    ("n", "Sa voix faiblit, puis se tait. Et dans la grotte, c'est une autre voix qui continue, grave, lasse, venue de très loin : "
          "celle du roi mort, comme si le papier lui-même se mettait à parler."),
    ("s", "vent_grotte", 0.35),
    ("d", "Voix du Damel", "Ma fille Ndéye. Si tu lis ces mots, je ne suis plus là pour te les dire, et la peur qui m'a fait taire toute ma vie ne me retient plus."),
    ("d", "Voix du Damel", "Je te reconnais devant le Cayor. Tu es ma fille, de mon sang et de mon nom, et ce qui fut à moi te revient. Je n'ai pas osé l'écrire plus tôt."),
    ("d", "Voix du Damel", "J'ai pris à une veuve du clan Diaw son champ, au bord du fleuve, pour agrandir mon verger. Elle s'appelait Aïssatou. "
                            "Elle est morte de cette perte, et sa fille a grandi dans la haine que j'ai semée."),
    ("d", "Voix du Damel", "Que cette fille sache que je regrette. Qu'on lui rende la terre. Qu'on grave le nom d'Aïssatou sur la pierre du puits. "
                            "Et qu'on ne verse pas de sang pour racheter le mien."),
    ("d", "Voix du Damel", "Gouverne par la loi, ma fille, et non par la peur. Pardonne-moi. Lat Soukabé, Damel du Cayor."),
    ("x",),
    ("n", "La dernière phrase reste suspendue sous la voûte, puis s'éteint. Pendant un long moment, personne n'ose rompre le silence."),
    ("d", "Ndéye Fatou", "Voilà la parole du Damel. Voilà ce qu'il avait écrit, et ce que nous n'avons pas voulu lire."),
    ("n", "Sokhna Diaw est conduite devant le conseil, sans chaînes, sans cris. Aucune goutte de sang ne coule."),
    ("d", "{nom}", "Elle mérite d'être entendue."),
    ("d", "Ndéye Fatou", "Elle le sera. Et nous aussi."),
]

SCENES["ecouter"] = [                # Pacte
    ("a", "ambiance_grotte", 0.28),
    ("n", "Tu poses les trois gris-gris au sol. Les bougies s'éteignent, toutes ensemble, et la grotte n'est plus une grotte : "
          "c'est une bouche immense, ouverte sur la nuit."),
    ("d", "Voix des Rab", "Lat Soukabé avait rompu le pacte des ancêtres. Il avait promis à la terre ce qu'il avait ensuite donné à ses vergers. "
                          "Nous avons réclamé notre dû. Sokhna Diaw n'était que notre main."),
    ("d", "Sokhna Diaw", "Ce n'est pas vrai… je n'étais pas une main… J'avais une mère…"),
    ("d", "Voix des Rab", "Tu avais une mère, enfant. Nous avons pleuré avec toi. Mais c'est nous qui avons rempli ta colère."),
    ("n", "Sokhna tombe à genoux. Elle ne crie plus. Elle écoute, comme on écoute enfin la vérité après une longue maladie."),
    ("d", "{nom}", "Vous parlez de pacte comme d'une dette. Qui vous a donné le droit de réclamer un roi contre une terre ?"),
    ("d", "Voix des Rab", "La terre elle-même. Chaque pas que tu fais l'écrase un peu ; chaque récolte la vide. Nous sommes ce qui reste quand on oublie de remercier."),
    ("d", "{nom}", "Alors dites-moi ce que vous voulez, sans détour. Je n'ai ni camp, ni roi derrière moi : personne ne m'écoute, sauf vous."),
    ("d", "Voix des Rab", "{nom}. Tu as refusé trois camps. Tu n'as juré fidélité à personne. C'est pour cela que nous te parlons."),
    ("d", "Voix des Rab", "Rétablis le pacte. Donne-nous une Damel que nous reconnaissons : la fille du roi mort, qui porte son sang et son remords. "
                          "En échange, la terre se tait. Le Cayor mange. Plus aucun roi ne mourra sans raison."),
    ("n", "Tu hésites. Dans ta poitrine, quelque chose d'ancien répond avant ta bouche."),
    ("d", "{nom}", "Si je dis non, Sokhna continuera. Elle tuera encore, ou on la tuera. Si je dis oui, je ne serai plus jamais seul{e} dans ma tête."),
    ("d", "Voix des Rab", "Aucun des deux choix n'est sans prix. Mais l'un d'eux finit dans le sang, et l'autre dans le silence."),
    ("d", "{nom}", "Le silence, alors. Je le préfère au sang, même quand il pèse plus lourd."),
    ("d", "{nom}", "J'accepte. Mais Sokhna est libérée de vous."),
    ("d", "Voix des Rab", "Elle l'est déjà."),
    ("n", "Sokhna Diaw se tourne vers toi. Elle pleure, enfin, et ses larmes sont les premières à toucher la roche depuis un siècle."),
    ("d", "Sokhna Diaw", "Merci. Même si je ne sais pas si je dois te maudire."),
    ("d", "{nom}", "Maudis-moi si tu veux. Tu es libre, c'est tout ce que j'ai pu t'offrir."),
    ("x",),
]

# ══════════════════════════════════════════════════════════════════════════════════════════════════
#  ÉPILOGUES (après le titre de la fin)
# ══════════════════════════════════════════════════════════════════════════════════════════════════
EPILOGUES = {}

EPILOGUES["ceddos"] = [               # environ 40 lignes
    ("a", "foule_tambours", 0.25),
    ("n", "Le corps de Sokhna Diaw est porté hors de la grotte avant l'aube, sous un linceul de coton écru. Personne ne veut le toucher "
          "à mains nues, et personne ne veut le laisser seul. Les Ceddos le déposent sur un lit de branches, au pied d'un baobab, "
          "et reculent en silence."),
    ("s", "pas", 0.4),
    ("n", "On n'élève pas de tombe. Demba Watt fait seulement tourner sa lance au-dessus de la dépouille, une fois, "
          "comme on referme une porte qu'on ne rouvrira pas."),
    ("d", "Demba Watt", "Qu'elle repose. Ce qu'elle a fait, elle l'a payé. Ce qu'on lui a fait, personne ne le paiera jamais."),
    ("d", "{nom}", "Tu as promis de dire le nom d'Aïssatou aux griots. Tiens parole, Demba."),
    ("d", "Demba Watt", "Je tiendrai. Les griots le chanteront, mais ils le chanteront bas. Un nom n'est pas une grâce."),
    ("x",),
    ("l", "PLACE DE MBACKÉ"),
    ("s", "foule_murmure", 0.35),
    ("n", "Trois jours plus tard, les Ceddos se rassemblent sur la place de Mbacké. Ils sont des milliers. Ils ont laissé leurs lances au sol, "
          "pour que chacun voie que personne ne vient en ennemi. Demba Watt se tient au centre, les mains vides."),
    ("s", "foule_chant", 0.5),
    ("n", "Les anciens des villages défilent un à un, posent la main sur la terre, puis sur sa poitrine. "
          "C'est ainsi que les Ceddos reconnaissent un chef : ils ne le couronnent pas, ils lui prêtent leur poids."),
    ("s", "plaque_metal", 0.35),
    ("s", "ef_epee_degaine", 0.6),
    ("n", "Tu t'agenouilles devant eux, et tu jures le serment ceddo : Ngor, jusqu'à la mort. Puis tu déposes la Lame de l'Ancêtre aux pieds de Demba Watt."),
    ("d", "Demba Watt", "Tu as juré de servir, pas de régner. C'est pour cela que je peux te confier ma vie."),
    ("d", "{nom}", "Je ne veux pas régner, Demba. Je veux seulement que ce serment vaille quelque chose."),
    ("s", "ef_foule_stade", 0.6),
    ("n", "Il lève le poing. Les Ceddos l'acclament : ce n'est pas une lignée qu'ils couronnent, c'est l'épée. Demba Watt est Damel."),
    ("d", "Demba Watt", "Je n'ai pas de palais dans le cœur, {soldat}. Je prends celui de Mbacké parce qu'il faut bien que quelqu'un dorme "
                        "sous ce toit, et qu'il se souvienne de qui l'a construit."),
    ("d", "{nom}", "Alors dors-y sans oublier d'où tu viens. C'est tout ce que je te demande."),
    ("b",),
    ("n", "Ndéye Fatou traverse la foule, la lettre du Damel à la main. Elle la lève devant le conseil ; sa voix tremble, "
          "mais elle lit jusqu'au bout la volonté du roi mort, noir sur blanc."),
    ("d", "Ndéye Fatou", "Mon père m'a reconnue. Le trône me revient, par son écriture et par son sang."),
    ("d", "Demba Watt", "Ton père écrivait bien, Linguère. Mais l'encre ne garde pas une frontière. Dis-moi : qui, sur cette place, lèvera la lance pour ce papier ?"),
    ("s", "foule_stupeur", 0.5),
    ("n", "Personne ne répond. Le conseil baisse les yeux ; les Ceddos se resserrent d'un pas derrière leur chef. "
          "Une lettre ne pèse rien contre des milliers de lances."),
    ("n", "Ndéye replie le parchemin lentement, sans le déchirer. Quand tu passes devant elle, elle ne te salue pas."),
    ("d", "{nom}", "Ndéye, attends. Cette lettre est vraie. Je ne dirai jamais le contraire."),
    ("d", "Ndéye Fatou", "Alors dis-le à ceux qui ont des lances."),
    ("d", "Ndéye Fatou", "J'aurais pu lui parler, {nom}. Je le voulais. Elle m'aurait écoutée, à la fin. Tu as tué là où je voulais parler.", "combat"),
    ("d", "Ndéye Fatou", "Tu ne m'as pas demandé mon avis. Personne ne me le demande plus, maintenant.", "combat"),
    ("d", "{nom}", "Elle aurait tué encore, Ndéye. Je n'avais pas le temps de te demander.", "combat"),
    ("d", "Ndéye Fatou", "Il y a toujours le temps de demander. C'est pour cela qu'on a des bouches.", "combat"),
    ("d", "{nom}", "Je ne peux pas défaire ce qui est fait. Mais tant que je porterai cette lance, personne ne te touchera."),
    ("d", "Ndéye Fatou", "Une protection offerte par ceux qui m'ont tout pris. Je l'accepterai… faute de mieux."),
    ("s", "ef_chaines", 0.4),
    ("n", "Elle est écartée du palais avant la fin de la semaine. On lui laisse une maison au bord du marché, un garde à la porte, "
          "et le droit de ne plus jamais être appelée Linguère."),
    ("n", "Les Marabouts, accusés d'avoir pactisé avec les Rab, sont chassés de Mbacké. "
          "Les mosquées se vident, les marchés se remplissent d'hommes en armes."),
    ("d", "Thierno Kounta", "Tu as choisi la lance, {nom}. Sache que la lance se retourne toujours contre celui qui la tend. Nous attendrons.", "combat"),
    ("d", "{nom}", "J'ai choisi de finir ce qui devait finir, Thierno. Je n'ai pas choisi de vous haïr."),
    ("d", "Thierno Kounta", "Garde cela longtemps : c'est rare. Que Dieu te garde de devenir ce que tu as combattu."),
    ("s", "pas", 0.5),
    ("n", "Il quitte la ville à pied, un sac de cuir sur l'épaule, suivi de ses disciples. Il ne se retourne pas. "
          "Les vieilles femmes, au bord de la route, se couvrent la tête sur son passage."),
    ("b",),
    ("l", "PALAIS ROYAL DE MBACKÉ"),
    ("s", "etoffe", 0.6),
    ("s", "ef_porte_fer", 0.6),
    ("n", "On te nomme capitaine du Damel. On te remet un boubou rouge sombre, la couleur des Ceddos, et une lance à la hampe gravée de ton nom. "
          "Les griots chantent ton nom ; les enfants rejouent la bataille de la grotte avec des bâtons."),
    ("n", "Chaque soir, on t'invite à la table des chefs, et chaque soir tu cherches, parmi les convives, un visage qui n'y est pas."),
    ("d", "Demba Watt", "Le Cayor est fort. Il est craint. C'est le prix de la paix, {soldat} : on ne la fabrique pas avec des mots."),
    ("d", "{nom}", "Et si la paix qu'on fabrique ainsi ne dure que ce que dure la peur ?"),
    ("d", "Demba Watt", "Alors nous aurons la peur pour sentinelle. J'ai vu pire sentinelle."),
    ("d", "{nom}", "Dis-moi une chose, Demba. Le jour où ton peuple te demandera de poser la lance, la poseras-tu ?"),
    ("d", "Demba Watt", "Le jour où il me le demandera sans trembler. Je n'ai pas encore vu ce jour."),
    ("n", "Ibou, libéré, passe un jour par Mbacké. Il ne dit rien, ne te salue pas ; il regarde la lance à ta ceinture, hoche la tête, et repart vers le sud.", "ibou"),
    ("b",),
    ("l", "FRONTIÈRES DU CAYOR"),
    ("s", "ef_galop", 0.5),
    ("n", "Aux frontières, les cavaliers ceddos remplacent les gardes du Damel. On ne les voit presque jamais sourire, "
          "mais les caravanes passent sans être pillées, et les marchands, par prudence, ont appris à les saluer."),
    ("n", "Les premiers mois, les tambours résonnent chaque nuit. Les griots racontent la mort du Damel, la ruse de Sokhna, "
          "la grotte, la Lame. Chaque griot ajoute un détail, et bientôt personne ne sait plus quelle version est la vraie."),
    ("n", "Dans les villages marabouts, on prie à voix basse. Les écoles coraniques ferment une à une. Les enfants apprennent à manier la lance "
          "avant d'apprendre à lire, et les mères n'osent pas s'en plaindre."),
    ("l", "PLACE DU MARCHÉ"),
    ("s", "kora", 0.5),
    ("n", "Sur la place, un vieux griot accorde sa kora à voix basse. Il chante un air que tu ne connais pas, "
          "et quand tu t'approches, il s'arrête, sourit sans te regarder, et change de chanson."),
    ("l", "REMPARTS DE MBACKÉ"),
    ("s", "vent_grotte", 0.25),
    ("n", "Tu marches seul{e} sur les remparts. De là, tu vois au loin les feux des villages marabouts, qui ne s'éteignent plus. "
          "Un garde suit ton regard."),
    ("d", "Garde", "Ils attendent. Ils attendent toujours."),
    ("d", "{nom}", "Qu'ils attendent. Le jour viendra où il faudra leur répondre."),
    ("d", "Garde", "Capitaine, vous avez l'air de quelqu'un qui compte ses morts."),
    ("d", "{nom}", "Je les compte. C'est la seule façon de ne pas les oublier."),
    ("b",),
    ("l", "PALAIS ROYAL DE MBACKÉ"),
    ("s", "ef_enclume", 0.5),
    ("n", "Les années passent. Demba Watt gouverne comme il se bat : de face, sans détour, sans pardonner. "
          "Les révoltes sont brisées avant d'éclore ; les complots, étouffés avant d'être murmurés."),
    ("n", "Tu deviens un nom que l'on prononce avec respect, et parfois avec crainte. On dit que tu as tué la femme qui avait tué le roi. "
          "On ne dit pas ce qu'elle avait perdu avant."),
    ("d", "{nom}", "Aïssatou. Quelqu'un sait encore son nom. Cela suffira peut-être."),
    ("s", "foule_tambours", 0.25),
    ("n", "Dans les mosquées, on murmure déjà la guerre qui viendra. Dans la nuit, quelque part, un tambour de griot cesse de jouer."),
    ("p", "Tu as choisi la lance. Le Cayor est debout, mais il ne sait plus se tenir autrement qu'armé."),
]

EPILOGUES["marabouts"] = [           # environ 40 lignes
    ("a", "foule_murmure", 0.25),
    ("n", "Le jugement a lieu trois jours plus tard, sur la grande place de Mbacké. Un ciel blanc, sans vent. "
          "Toute la ville est venue, et personne ne parle."),
    ("n", "Sokhna Diaw est amenée, enchaînée, mais sans violence : plus personne n'a peur d'elle. Elle marche pieds nus, "
          "le boubou indigo lavé, les cauris défaits. On dirait une vieille femme qui se rend à un mariage qui n'est pas le sien."),
    ("s", "ef_parchemin", 0.6),
    ("n", "Thierno Kounta se lève devant le conseil et tient parole."),
    ("d", "Thierno Kounta", "Elle s'appelait Aïssatou, la mère de cette femme. Elle avait un champ, au bord du fleuve. Le Damel le lui a pris. "
                            "Que ceux qui ont ri à l'époque s'en souviennent."),
    ("x",),
    ("n", "Il y a un silence. Quelques vieux baissent la tête. Une femme, au premier rang, porte la main à sa bouche : elle se souvient."),
    ("d", "Thierno Kounta", "La sentence est l'exil sur la terre de ses pères, sous la garde des marabouts. Elle vivra. "
                            "C'est tout ce que nous lui devons, et c'est tout ce que nous lui laissons."),
    ("n", "Sokhna lève la tête. Pour la première fois, ses yeux croisent les tiens ; elle incline le menton, à peine, "
          "comme on remercie quelqu'un qu'on ne reverra plus."),
    ("d", "Thierno Kounta", "La lignée des Damel s'arrête ici. Elle s'est bâtie sur un mensonge, et ce mensonge a tué un roi. "
                            "Le Cayor sera conduit par la loi du Livre, et je le conduirai."),
    ("n", "Personne ne proteste. La peur de l'invisible a laissé les gens las, prêts à obéir à qui promet que cela ne recommencera pas."),
    ("b",),
    ("s", "etoffe", 0.6),
    ("n", "On t'appelle devant le conseil. Les sages se lèvent, un à un, et le plus âgé pose sur ton épaule un pan de laine blanche : "
          "l'écharpe de l'ordre. Elle est plus lourde qu'elle n'en a l'air."),
    ("n", "Tu reçois la charge de {protecteur} de l'ordre : ta lame sert désormais la sentence des sages."),
    ("s", "chapelet", 0.5),
    ("n", "Tu prêtes serment sur le Livre, la main à plat, devant les sages. La formule est courte. Ce qu'elle interdit est long."),
    ("d", "Thierno Kounta", "Tu as tenu la lumière quand je n'avais plus de voix. Le Livre n'oublie pas ces choses-là."),
    ("d", "{nom}", "Je n'ai fait que ce que tu m'as demandé{e}."),
    ("n", "À la porte de la place, Demba Watt, les poings serrés, a tout vu. Ses Ceddos sont derrière lui, tendus comme des cordes."),
    ("d", "Demba Watt", "Un roi sans couronne, un marabout sans partage… Le Cayor n'est pas fait pour s'agenouiller. Je ne t'en veux pas, {soldat}. "
                        "Mais un jour, je reviendrai."),
    ("d", "{nom}", "Demba… je n'ai rien contre toi. Mais le Cayor a besoin de paix."),
    ("n", "Il crache dans la poussière, sans insulte, comme on scelle un contrat, puis s'éloigne entre ses hommes. "
          "Les lances se relèvent derrière lui, une à une, dans un bruit de bois sec."),
    ("n", "Sur la place, les gens s'écartent devant Demba. Certains lui jettent des regards de reproche, d'autres de soulagement. "
          "Tu ne sais pas lesquels sont les plus nombreux."),
    ("d", "Ndéye Fatou", "Il l'a prise en pitié, lui, la meurtrière de mon père. Et moi ? Il ne m'a même pas regardée. "
                         "Ils ont fait un tribunal de mon deuil.", "sans_combat"),
    ("d", "{nom}", "Ce n'était pas du pardon, Ndéye. C'était une dette à payer.", "sans_combat"),
    ("d", "Ndéye Fatou", "Tu aurais pu me laisser dehors, comme les autres. Je ne l'oublierai pas, {nom}. "
                         "Mais je ne suis pas sûre que ce qu'ils ont bâti ici ait encore besoin de moi.", "ndeye_allie"),
    ("b",),
    ("s", "muezzin", 0.85),
    ("n", "Le soir, la ville est calme. Il n'y a plus de tambours dans les rues, plus de griots sur les places, "
          "seulement la voix des muezzins et le pas régulier des gardes."),
    ("n", "Les premiers temps, on t'honore. On t'offre du lait caillé, des dattes, des étoffes. "
          "Les enfants te suivent en chuchotant ; les mères les rappellent d'un mot."),
    ("n", "Puis tu remarques les changements, un à un. Les tambours sont interdits la nuit. Les masques de danse, remisés. "
          "Les chants de circoncision s'ouvrent désormais par un verset."),
    ("s", "kora", 0.5),
    ("n", "Sur la place, un vieux griot accorde sa kora à voix basse, comme on cache un livre défendu."),
    ("n", "Tu marches seul{e} sur les remparts. De là, tu vois au loin les feux des villages ceddo, qui ne s'éteignent plus. "
          "Un garde suit ton regard."),
    ("d", "Garde", "Ils attendent. Ils attendent toujours."),
    ("d", "{nom}", "Qu'ils attendent. Le jour viendra où il faudra leur répondre."),
    ("n", "On ne chante plus le Damel mort. On l'appelle seulement « le roi d'avant », comme on parle d'une maladie dont on est guéri, "
          "ou que l'on croit guérie."),
    ("n", "Chaque matin, tu rends la justice avec les sages. Ta lame ne tranche plus que ce que le Livre a déjà tranché. "
          "Tu apprends à ne plus poser de questions."),
    ("b",),
    ("s", "sabots", 0.5),
    ("s", "ef_coq_matin", 0.3),
    ("n", "On fait partir Sokhna à l'aube, sur une mule, entre deux marabouts silencieux. Elle ne se retourne pas sur Mbacké. "
          "Elle ne regarde que la route, et le fleuve qui l'attend au bout."),
    ("a", "ambiance_savane", 0.3),
    ("n", "À la saison des pluies, un voyageur raconte avoir vu Sokhna Diaw sur la terre de sa mère, au bord du fleuve. "
          "Elle y a planté un manguier. Elle ne parle à personne, mais elle l'arrose chaque soir."),
    ("n", "Les vieilles du village lui apportent du lait caillé et ne lui parlent pas. Elles posent le bol sur la pierre du puits et s'en vont."),
    ("n", "Tu fais graver le nom d'Aïssatou sur cette pierre. Le nom est neuf. Personne ne demande qui l'a ordonné."),
    ("n", "Les années passent. Thierno vieillit, et c'est toi qui lis, maintenant, certaines sentences à sa place. "
          "Tu t'aperçois que ta voix a pris la sienne."),
    ("d", "Thierno Kounta", "Une vérité dite à voix haute vaut mieux qu'une victoire. Mais n'oublie pas, {nom} : "
                            "on peut aussi étouffer un pays sous une vérité trop bien gardée."),
    ("d", "{nom}", "Je m'en souviendrai, Thierno. Même quand tu ne seras plus là."),
    ("x",),
    ("n", "Thierno Kounta s'éteint un matin de saison sèche, en récitant. On le porte en terre sans tambours, comme il l'a demandé. "
          "Sur sa tombe, on grave seulement : Il a tenu parole."),
    ("s", "livre_pages", 0.6),
    ("n", "On te remet le Livre. Il est plus lourd que tu ne pensais."),
    ("n", "Chaque vendredi, tu pries au rang des sages. Tu t'étonnes de ne presque rien ressentir, et de continuer pourtant, "
          "par fidélité à ce que tu as choisi."),
    ("b",),
    ("n", "Ibou, libéré, passe un jour par Mbacké. Il ne dit rien, ne te salue pas ; il te regarde, hoche la tête, et repart vers le sud.", "ibou"),
    ("n", "Un soir, une enfant te demande ce qu'était un Damel. Tu cherches une réponse et tu n'en trouves aucune qui ne soit une accusation."),
    ("n", "Demba ne revient pas, ni cette année-là, ni la suivante. Mais ses messagers passent aux frontières, et chaque saison ils comptent les gardes."),
    ("n", "Le Cayor est en paix. La paix est propre, la paix est silencieuse, et chacun, à Mbacké, a appris à baisser un peu la voix."),
    ("s", "foule_tambours", 0.25),
    ("n", "La nuit, quand la ville dort, tu entends parfois, très loin, un tambour qui essaie de se souvenir d'un rythme."),
    ("p", "Tu as brisé le pacte. Il fallait peut-être le briser. Mais plus personne, au Cayor, n'aura le droit de rêver autrement."),
]

EPILOGUES["sans_nom"] = [             # environ 40 lignes
    ("l", "SALLE DU CONSEIL DE MBACKÉ"),
    ("a", "ef_conseil_murmure", 0.22),
    ("n", "Ndéye Fatou est proclamée Linguère devant le conseil réuni. Le trône reste vide : elle gouverne en régente, au nom d'un roi mort "
          "dont elle porte désormais, noir sur blanc, le repentir."),
    ("n", "Les anciens défilent devant elle, un à un, et posent la main sur la lettre avant de la poser sur son front. "
          "Ce n'est pas un couronnement : c'est un serment de bonne foi, que chacun sait fragile."),
    ("s", "livre_pages", 0.5),
    ("d", "Ndéye Fatou", "Je ne veux pas du trône. Je veux d'un pays où l'on puisse lire une lettre sans craindre de la lire."),
    ("d", "{nom}", "Alors commence par ceci : que personne ne soit jugé sans avoir été entendu. Pas même elle."),
    ("d", "Ndéye Fatou", "Tu es mon bras droit, {nom}. Mais je te demande une chose : ne me demande jamais de choisir entre la loi et mon père."),
    ("d", "Ndéye Fatou", "Tu as posé ton épée, quand tu pouvais la tirer. Je n'oublierai pas ce que cela signifie.", "sans_combat"),
    ("d", "{nom}", "Je serai ton bras droit tant que tu resteras fidèle à cette lettre. Le jour où tu l'oublieras, je serai le premier à te le dire."),
    ("d", "Ndéye Fatou", "C'est exactement ce que j'attends de toi."),
    ("b",),
    ("l", "PUITS DE MBACKÉ"),
    ("x",),
    ("s", "ef_pas_pierre", 0.4),
    ("n", "Sokhna Diaw est condamnée sans qu'une goutte de sang ne coule : la terre de sa mère lui est rendue, le nom d'Aïssatou gravé "
          "sur la pierre du puits de Mbacké. Elle y vit seule, entourée de vieilles femmes qui lui apportent du lait caillé et ne lui parlent pas."),
    ("n", "Le jour où la pierre est posée, tu accompagnes Ndéye jusqu'au puits. Le nom est gravé en creux, et la poussière rouge le remplit déjà."),
    ("s", "ef_the_verse", 0.4),
    ("n", "Sokhna est là, pieds nus, un bol de lait caillé entre les mains. Elle ne le boit pas : elle le pose au pied de la pierre, "
          "comme on dépose une offrande."),
    ("d", "Sokhna Diaw", "Elle avait un nom. Maintenant, tout le monde peut le lire."),
    ("d", "Ndéye Fatou", "Je ne te demande pas de me pardonner. Je te demande de rester vivante, et de regarder ce pays changer."),
    ("d", "{nom}", "Une pierre ne rend pas une mère. Mais elle empêche qu'on l'oublie."),
    ("n", "Sokhna ne répond pas. Elle essuie le sable sur le nom, du pouce, avec le soin qu'on réserve aux enfants endormis."),
    ("b",),
    ("l", "PALAIS ROYAL DE MBACKÉ"),
    ("s", "ef_sabar", 0.25),
    ("n", "Les Ceddos grondent. Les Marabouts réclament leur part. Ni armée, ni clergé derrière vous : votre pouvoir ne tient qu'à la vérité, "
          "et la vérité est lente."),
    ("d", "Demba Watt", "Une Linguère sans épée, une loi sans poing… Je vous laisse un an. Ensuite, nous reparlerons du Cayor."),
    ("d", "{nom}", "Laisse-lui cette année, Demba. Si le Cayor tient sans qu'on lève une seule lance, tu auras gagné toi aussi."),
    ("d", "Demba Watt", "Je ne gagne que ce que je prends, {soldat}. Mais je sais compter. Un an."),
    ("s", "chapelet", 0.5),
    ("n", "Thierno Kounta vient à son tour, un livre sous le bras et une requête : que les écoles coraniques rouvrent, et que les tambours "
          "restent à leur place."),
    ("d", "Thierno Kounta", "Un pays se lit comme un livre, Linguère. On ne déchire pas les pages qui dérangent."),
    ("d", "Ndéye Fatou", "Alors nous les relirons ensemble, Thierno. Les tambours le jour, les prières à l'heure. Personne n'aura tout, et personne ne sera chassé."),
    ("b",),
    ("l", "PLACE DE MBACKÉ"),
    ("a", "ef_marche", 0.2),
    ("n", "Les premiers mois sont lents. Sous le grand arbre de la place, Ndéye tient audience en public : plaintes de veuves, disputes de champs, "
          "vieilles dettes que personne n'osait plus réclamer. Le conseil s'impatiente. Elle écoute quand même, jusqu'au dernier."),
    ("d", "{nom}", "Tu les écoutes tous. Tu n'as pas peur qu'ils en profitent ?"),
    ("d", "Ndéye Fatou", "Mon père n'écoutait personne, et il est mort entouré de gens qui se taisaient. Je préfère le bruit."),
    ("n", "Ibou, libéré, passe un jour par Mbacké. Il ne dit rien, ne te salue pas ; il te regarde, hoche la tête, et repart vers le sud.", "ibou"),
    ("n", "Peu à peu, les routes se rouvrent. Les Ceddos et les marabouts se croisent aux marchés sans baisser les yeux. Rien n'est réglé, "
          "mais plus personne ne règle rien par le fer."),
    ("b",),
    ("l", "TERRASSE DU PALAIS"),
    ("x",),
    ("s", "ef_ataya", 0.5),
    ("a", "vent_grotte", 0.2),
    ("n", "Un soir de pluie, vous vous retrouvez sur la terrasse du palais, Ndéye et toi, devant une théière d'ataya refroidie."),
    ("d", "Ndéye Fatou", "Tu crois qu'il m'aurait aimée, mon père, s'il avait osé envoyer la lettre ?"),
    ("d", "{nom}", "Je crois qu'il a aimé ce qu'il n'a pas su dire. C'est peut-être la même chose."),
    ("d", "Ndéye Fatou", "Et toi, {nom} ? Tu resteras, quand le Cayor n'aura plus besoin d'un soldat ?"),
    ("d", "{nom}", "Je resterai tant qu'il y aura quelqu'un à entendre. Les soldats servent aussi à ça."),
    ("n", "Elle sourit à moitié, pour la première fois depuis la mort de son père. La pluie tombe sur la terrasse, et la théière refroidie "
          "reste sur la table, intacte, comme un témoin."),
    ("s", "kora", 0.4),
    ("x",),
    ("p", "Le Cayor respire. Il ne dort pas."),
]

EPILOGUES["pacte"] = [
    ("l", "SANCTUAIRE DE SOKHNA DIAW"),
    ("a", "ambiance_grotte", 0.25),
    ("s", "ef_resonance", 0.35),
    ("v", "ef_coeur", 0.22),
    ("n", "Ndéye Fatou est couronnée à l'aube, dans la grotte même, devant vingt témoins qui n'oseront jamais raconter ce qu'ils y ont vu. "
          "Les murs murmurent son nom ; les bougies, d'elles-mêmes, se rallument."),
    ("d", "Ndéye Fatou", "Je ne comprends pas ce qu'ils attendent de moi. Ils ne me parlent pas, et pourtant je les entends."),
    ("d", "{nom}", "Ils attendent que tu régnes comme si chaque décision pesait sur la terre elle-même. Parce que c'est vrai."),
    ("n", "Autour de vous, les témoins se tiennent à distance. Personne ne te regarde en face : ils ont compris que tu n'es pas tout à fait des leurs, "
          "et que tu n'es plus tout à fait seul{e} non plus."),
    ("d", "Ndéye Fatou", "Tu ne dis rien aux autres. Même à moi, tu n'as raconté que la moitié. Pourquoi ?"),
    ("d", "{nom}", "Parce que la moitié suffit pour régner. L'autre moitié n'est bonne qu'à être portée."),
    ("d", "Ndéye Fatou", "Je ne sais pas si je dois te remercier ou te craindre."),
    ("d", "{nom}", "Fais les deux. C'est ce qu'on devrait faire de tout ce qui nous sauve."),
    ("n", "Elle hoche la tête, lentement, et pose la main sur la pierre où les gris-gris reposent. La pierre est tiède, comme une peau."),
    ("x",),
    ("b",),
    ("l", "ROUTE DE THIÈS"),
    ("s", "ef_vent_desert", 0.3),
    ("n", "Sokhna Diaw, libérée de leur emprise, quitte la grotte à pied, sans escorte. Tu la rattrapes au premier tournant de la route de Thiès. "
          "Elle marche vers l'est, un seul cauri dans la main."),
    ("d", "{nom}", "Sokhna. Où vas-tu ?"),
    ("d", "Sokhna Diaw", "Là où la terre ne me connaît pas. Je n'ai plus de voix qui me dicte. C'est… très silencieux, tu sais."),
    ("d", "{nom}", "Tu n'as pas à partir. Ndéye ne te demandera pas de comptes."),
    ("d", "Sokhna Diaw", "Le conseil, lui, m'en demandera. Je préfère m'en aller avant que Ndéye n'ait à choisir entre moi et le pays."),
    ("d", "{nom}", "Que feras-tu de ta liberté ?"),
    ("d", "Sokhna Diaw", "Je chercherai le champ de ma mère. Ce qu'il en reste. Je dirai son nom une fois, tout bas, et je verrai si la terre répond sans eux."),
    ("d", "{nom}", "Si elle répond, je l'entendrai. C'est ce qu'on m'a laissé."),
    ("d", "Sokhna Diaw", "Alors tu entendras trop de choses, Gardien. Je te plains. Et je te remercie, même si je ne sais toujours pas comment l'écrire dans mon cœur."),
    ("n", "Elle ne se retourne pas. On la voit encore longtemps sur la route, de plus en plus petite, puis le soleil l'efface."),
    ("b",),
    ("l", "LE CAYOR"),
    ("n", "Les récoltes sont abondantes cette année-là, et la suivante. Les puits ne tarissent pas. Les fièvres reculent. "
          "Nul ne sait pourquoi le Cayor prospère, et Ndéye Fatou garde le secret comme on garde une dette."),
    ("d", "{nom}", "Les puits sont pleins. Les enfants courent. Et je sais ce que cela coûte, moi qui suis seul{e} à le savoir."),
    ("s", "ef_murmures", 0.4),
    ("n", "La nuit, tu entends le Cayor respirer sous tes pieds. Ce n'est pas une voix, pas encore : un battement lent, comme celui d'un grand animal endormi."),
    ("d", "Voix des Rab", "Tu écoutes. Nous aimons cela."),
    ("d", "{nom}", "Je n'ai pas le choix. Vous avez laissé la fenêtre ouverte."),
    ("d", "Voix des Rab", "Nous ne ferons jamais rien de ce que tu ne nous auras pas permis. C'est cela, un pacte."),
    ("d", "{nom}", "Alors permettez ceci : que personne ne meure de soif tant que je vivrai."),
    ("d", "Voix des Rab", "C'est déjà écrit."),
    ("b",),
    ("l", "PALAIS ROYAL DE MBACKÉ"),
    ("n", "Thierno Kounta se présente à la porte du palais, un livre sous le bras, sans escorte. Il ne vient pas demander une audience : "
          "il vient te regarder."),
    ("d", "Thierno Kounta", "On dit que le Cayor prospère sans raison. Je ne connais qu'une chose qui prospère sans raison : ce qui a été payé en secret."),
    ("d", "{nom}", "Alors ne me demande pas le prix, Thierno. Prie plutôt pour celui qui le paie."),
    ("d", "Thierno Kounta", "Je prierai pour toi. Cela, personne ne peut me l'interdire, pas même eux."),
    ("n", "Demba Watt, adossé à un pilier, a tout entendu. Il ne sourit pas."),
    ("d", "Demba Watt", "Un pays qui ne manque de rien, sans une lance levée : ça sent le marché conclu avec plus fort que moi."),
    ("d", "{nom}", "Tu as le nez fin, Demba."),
    ("d", "Demba Watt", "Je me suis trompé sur toi une fois. Pas deux. Garde ton secret : il me suffit de savoir que tu le gardes."),
    ("n", "Samba Laobé compose un chant sur les puits qui ne tarissent pas. Il te le chante un soir, sans demander d'où vient l'eau. "
          "Il a toujours su quelles questions ne se posent pas.", "samba"),
    ("n", "Ibou, libéré, passe par Mbacké. Il te regarde longtemps, comme on regarde un homme qui a changé de rive, puis il touche son front de deux doigts et repart.", "ibou"),
    ("b",),
    ("l", "FRONTIÈRE DU CAYOR"),
    ("s", "ef_chant_grave", 0.4),
    ("n", "Tu es nommé{e} {Gardien} du pacte. Un jour, tu essaies de franchir la frontière, pour voir. Une soif étrange te prend la gorge, "
          "sèche, immédiate, comme si la terre elle-même te retenait par la manche."),
    ("d", "{nom}", "Jusqu'ici. Pas un pas de plus. Je comprends."),
    ("s", "ef_gorgee", 0.5),
    ("n", "Tu reviens sur tes pas, boitant presque. À mesure que tu rentres, la soif s'éteint, et l'air du Cayor te semble plus doux que jamais."),
    ("d", "{nom}", "Ce n'est pas une chaîne. Ce n'est pas non plus une maison. C'est ce qui reste quand on a dit oui à quelque chose de plus vieux que soi."),
    ("d", "Voix des Rab", "Nous ne t'avons pas pris. Nous t'avons reconnu."),
    ("s", "ef_lampe", 0.3),
    ("n", "Tu rentres à Mbacké à la nuit tombée. Au bout de la rue, une lampe t'attend, allumée par quelqu'un que tu ne verras pas."),
    ("p", "Le Cayor prospère. Quelque part, une terre se tait, et personne ne demande pourquoi."),
]

EPILOGUES["seul"] = [
    ("l", "SALLE DU CONSEIL DE MBACKÉ"),
    ("n", "Le conseil se réunit dans la nuit, à la hâte, comme on réunit des hommes autour d'un cadavre. Personne ne veut décider, "
          "et quelqu'un doit le faire. Les regards se tournent vers toi."),
    ("d", "Conseil de Mbacké", "C'est toi qui as démasqué la meurtrière. Tu n'as pas de faction, pas de dette, pas de serment. "
                               "Tu es {le_seul} à qui personne ne peut rien reprocher."),
    ("d", "{nom}", "Je n'ai demandé ni couronne, ni siège. Je voulais seulement que la vérité sorte de cette grotte."),
    ("d", "Conseil de Mbacké", "La vérité ne gouverne pas. Quelqu'un doit porter la lettre. Quelqu'un doit répondre de tout ce qui suivra."),
    ("d", "{nom}", "Alors je répondrai. Mais ne me demandez pas d'être aimé{e} : je n'ai personne pour me le promettre."),
    ("n", "Tu gardes la lettre scellée du Damel ; sans preuve, Ndéye Fatou ne peut rien contre toi. Tu es acclamé{e} Damel."),
    ("s", "ef_applaudit_fin", 0.5),
    ("n", "Les acclamations sont rapides, un peu trop. Chacun regarde son voisin, comme pour savoir si l'on peut cesser d'applaudir."),
    ("d", "{nom}", "Ils crient mon nom comme on crie à un puits pour vérifier qu'il est profond."),
    ("b",),
    ("l", "APPARTEMENTS DU DAMEL"),
    ("s", "ef_pas_salle", 0.5),
    ("n", "La nuit même, tu dors mal. Tu changes de chambre trois fois avant l'aube. Un Damel seul n'a ni armée, ni clergé, ni réseau, "
          "et chaque ombre, dans les couloirs, ressemble à une main qui cherche ta gorge."),
    ("s", "ef_cle_serrure", 0.6),
    ("d", "{nom}", "Qui goûtera ma nourriture ? Qui gardera ma porte ? Personne ne m'a prêté serment : personne ne mourra pour moi."),
    ("d", "Garde", "Je garde la porte, Damel. On me paie pour cela."),
    ("d", "{nom}", "Alors garde-la bien. Et si tu entends quelqu'un marcher dans le couloir, ne demande pas son nom : appelle-moi."),
    ("d", "Garde", "Bien, Damel. … Vous ne dormez donc jamais ?"),
    ("d", "{nom}", "Si. Mal. C'est déjà beaucoup."),
    ("d", "Ndéye Fatou", "Tu as gardé la lettre. Je sais ce qu'elle dit, {nom}. Je sais ce qu'il aurait voulu. Tu m'as volé mon père une seconde fois.", "combat"),
    ("d", "Ndéye Fatou", "Tu aurais pu me parler. Tu as préféré la lame. Je ne l'oublierai pas.", "combat"),
    ("d", "{nom}", "Je n'ai pas eu le temps, Ndéye. Elle allait tuer encore.", "combat"),
    ("d", "Ndéye Fatou", "Il y a toujours le temps de demander. C'est pour cela qu'on a des bouches.", "combat"),
    ("n", "Ndéye Fatou, tenue à l'écart, devient ton ennemie. Elle ne lève pas d'armée : elle écrit, elle parle, elle attend. Mbacké l'écoute.", "sans_combat"),
    ("d", "{nom}", "Elle n'a pas tort de me haïr. Je n'ai pas tort de me taire. Voilà tout le malheur du Cayor : personne n'a tort.", "sans_combat"),
    ("b",),
    ("l", "MBACKÉ"),
    ("n", "Samba Laobé a quitté la ville à l'aube. Sa maison est fermée, son tambour parti avec lui. Aucun griot ne chante plus ton nom : "
          "on ne chante pas quelqu'un que personne ne suit.", "samba"),
    ("d", "{nom}", "Samba, tu avais raison de te taire. Il n'y a plus rien à chanter ici.", "samba"),
    ("n", "Tu traverses la place, escorté{e} de deux gardes qui ne te parlent pas. Les marchands baissent la voix à ton passage ; "
          "les mères tirent leurs enfants contre elles."),
    ("d", "{nom}", "Je voulais que le Cayor soit juste. Il est seulement silencieux."),
    ("n", "Les Ceddos te saluent d'un geste sec. Les Marabouts te saluent de loin. Personne ne te refuse rien ; personne ne te donne rien non plus."),
    ("d", "Demba Watt", "Un Damel sans lance, sans prière, sans parole. Je ne te trahirai pas. Je regarderai, c'est tout."),
    ("d", "{nom}", "C'est déjà plus que ce que j'espérais, Demba."),
    ("b",),
    ("l", "APPARTEMENTS DU DAMEL"),
    ("n", "Le Rab que tu as réduit au silence n'a pas pardonné. Chaque nuit, tu l'entends gratter sous le sol de ta chambre, "
          "faible, patient. Tu dors avec ton arme à portée de la main."),
    ("a", "vent_grotte", 0.2),
    ("d", "{nom}", "Je sais que tu es là. Tu n'as plus de bouche, plus de main, plus de maître. Que veux-tu encore ?"),
    ("s", "ef_souffle_nerveux", 0.4),
    ("n", "Le grattement s'arrête. Pendant un long moment, tu n'entends que ton propre souffle. Puis, très bas, quelque chose reprend, plus loin, "
          "sous une autre pierre."),
    ("d", "{nom}", "Alors continue. Gratte jusqu'à l'aube. Je serai debout avant toi."),
    ("x",),
    ("s", "ef_lettre_enveloppe", 0.7),
    ("n", "Tu ouvres la lettre du Damel une dernière fois. Le papier est doux, usé aux plis. Tu en connais maintenant chaque mot par cœur, "
          "et il n'y a personne à qui les dire."),
    ("d", "{nom}", "“ Qu'on ne verse pas de sang pour racheter le mien. ” Et moi, j'en ai versé. Pour cette phrase-là.", "combat"),
    ("d", "{nom}", "“ Qu'on ne verse pas de sang pour racheter le mien. ” Je n'en ai pas versé, et pourtant personne ne me croira.", "sans_combat"),
    ("d", "{nom}", "J'ai gagné. J'ai gagné, et il n'y a personne à qui le dire."),
    ("s", "ef_tambour_lointain", 0.35),
    ("n", "Tu replies la lettre avec soin. Dehors, un tambour de griot cesse de jouer, quelque part, sans raison."),
    ("p", "Tu as gardé la vérité, et il n'y avait personne à qui la dire."),
]

EPILOGUES["mains_vides"] = [
    ("l", "SALLE DU CONSEIL DE MBACKÉ"),
    ("n", "Le conseil te désigne Damel dans la nuit, pour quelques jours, le temps d'un deuil. Personne n'ose regarder le corps de Sokhna Diaw que l'on a descendu de la grotte, "
          "et personne n'ose non plus regarder celui qui l'a tuée."),
    ("d", "Conseil de Mbacké", "Tu as livré le Cayor de sa meurtrière. Prends le sceau, prends la chambre du roi. Nous verrons ensuite ce qu'il reste à décider."),
    ("d", "{nom}", "Je n'ai rien demandé. Je ne sais même pas si c'est une victoire."),
    ("d", "Conseil de Mbacké", "C'en est une, tant que personne ne la conteste. Dors, Damel. Demain, il faudra juger."),
    ("n", "Tu dors dans la chambre du roi mort, sous un baldaquin qui sent la cire. Personne ne t'a donné la clé de la salle des archives, "
          "et personne ne t'a dit où le Damel rangeait ses papiers."),
    ("b",),
    ("l", "APPARTEMENTS DU DAMEL"),
    ("a", "vent_grotte", 0.15),
    ("d", "{nom}", "Je cherche une preuve dans une chambre vide. Un registre, un pli, une lettre. Quelque chose qui dise pourquoi elle l'a tué, et pourquoi je ne l'ai pas su avant."),
    ("s", "ef_porte_grince", 0.5),
    ("n", "Tu ouvres les coffres l'un après l'autre. Du linge, des sceaux de cire, un chapelet qui n'est pas celui d'un roi. "
          "Aucune page ne porte l'écriture de Lat Soukabé. Tu comprends, trop tard, que celui qui détient la parole du Damel détient le Cayor."),
    ("d", "{nom}", "J'ai tué la seule personne qui savait où elle était. Je n'ai plus de témoin, et je n'ai pas de papier."),
    ("x",),
    ("n", "Ndéye Fatou paraît à l'aube, la lettre scellée du Damel à la main : la volonté du roi mort, noir sur blanc. "
          "Elle n'élève pas la voix. Elle n'en a pas besoin."),
    ("s", "pas", 0.5),
    ("d", "Ndéye Fatou", "Je n'ai pas demandé cette couronne. Je ne la voulais pas. Mais mon père avait écrit. Et tu n'avais rien."),
    ("d", "{nom}", "Je n'avais que la vérité. Elle était dans la grotte, avec Sokhna, et je l'ai laissée mourir avec elle."),
    ("d", "Ndéye Fatou", "On ne gouverne pas avec ce qu'on a vu. On gouverne avec ce qu'on peut montrer."),
    ("b",),
    ("l", "SALLE DU CONSEIL DE MBACKÉ"),
    ("n", "Le conseil se retourne ; la garde, lasse, ne bouge pas. Tu es dépouillé{e} du titre avant d'avoir porté la couronne."),
    ("d", "Conseil de Mbacké", "La loi est la loi. La lettre est celle du roi. Le sceau revient à sa fille."),
    ("d", "{nom}", "Alors lisez-la devant tous. Si elle dit ce que je crois, elle ne me condamnera pas. Elle dira pourquoi on a tué le roi."),
    ("d", "Ndéye Fatou", "Elle le dit. Et elle dit aussi que je dois régner, pas toi. Je n'ai rien à ajouter."),
    ("s", "ef_sceau", 0.6),
    ("n", "Un silence. Personne n'ose contester ni l'un, ni l'autre. Le sceau change de main sans bruit."),
    ("d", "Ndéye Fatou", "Tu as tué pour moi, {nom}. Je ne te l'avais pas demandé. J'aurais voulu parler à Sokhna, la regarder, comprendre. "
                         "Tu m'as laissé un cadavre et une couronne.", "combat"),
    ("d", "{nom}", "Je croyais t'épargner un danger. Je t'ai seulement épargné la peine de choisir.", "combat"),
    ("d", "Ndéye Fatou", "Tu m'as épargné la peine de comprendre. C'est pire.", "combat"),
    ("n", "Samba Laobé est parti avant l'aube. Il n'a pas laissé de message. Sa maison, au fond de l'impasse, a la porte ouverte et les murs nus.", "samba"),
    ("d", "{nom}", "Il a emporté son tambour. Un griot qui s'en va, c'est un pays qui n'a plus envie de se souvenir.", "samba"),
    ("n", "Ibou, libéré, te regarde partir de loin, la main levée. Il est le seul à t'adresser ce geste.", "ibou"),
    ("b",),
    ("l", "PLACE DE MBACKÉ"),
    ("n", "Tu traverses la place avant que les marchands n'ouvrent leurs étals. Les gardes se détournent. Personne ne te crache dessus, personne ne te salue : "
          "on laisse passer quelqu'un dont on ne veut plus savoir le nom."),
    ("d", "Garde", "Tu pars sans escorte ?"),
    ("d", "{nom}", "Je n'ai plus personne à escorter, ni personne pour m'escorter."),
    ("d", "Garde", "On dit que tu as sauvé le Cayor. On dit aussi que tu as tué une femme qui pleurait sa mère. Lequel des deux est vrai ?"),
    ("d", "{nom}", "Les deux. C'est ce qui rend la chose difficile à raconter."),
    ("s", "pas", 0.5),
    ("b",),
    ("l", "ROUTE DE MBACKÉ"),
    ("n", "Tu quittes Mbacké avec ta victoire, et rien dedans. Personne ne ferme la porte derrière toi. "
          "Il n'y a pas de cérémonie, pas de remerciement, pas même d'insulte."),
    ("a", "ambiance_savane", 0.25),
    ("d", "{nom}", "Quarante lieues de savane devant moi. Je n'ai ni titre, ni dette, ni camp. Voilà donc ce que pèse une victoire sans preuve."),
    ("s", "ef_eau_calebasse", 0.5),
    ("n", "Au premier puits, une vieille femme te tend une calebasse d'eau sans te demander ton nom. Tu bois. Tu lui demandes ce qu'on raconte, au village. "
          "Elle répond sans te regarder : que la sorcière est morte, que le Damel avait volé la terre d'une veuve, que celui qui l'a tuée est parti sans rien demander."),
    ("d", "{nom}", "Et qu'en pensent les gens ?"),
    ("n", "Elle hausse les épaules. Ils pensent que celui qui ne demande rien finit toujours par demander plus tard. « Bois, voyageur. L'eau ne juge personne. »"),
    ("s", "ef_marche_sable", 0.45),
    ("v", "ef_vent_sec", 0.2),
    ("n", "Tu repars. Derrière toi, dans le vent sec, quelqu'un chante déjà ton histoire, sans ton nom, et sans la fin."),
    ("x",),
    ("b",),
    ("l", "ROUTE DE MBACKÉ"),
    ("n", "Des mois plus tard, un marchand de passage te parle de Mbacké. Ndéye Fatou y règne, prudemment, sous la garde du conseil. "
          "La lettre de son père est lue chaque vendredi sur la place. Le nom d'Aïssatou n'y est jamais prononcé."),
    ("d", "{nom}", "Quelqu'un finira par le dire. Quelqu'un finit toujours par demander ce que cela a coûté."),
    ("p", "Une victoire sans preuve se laisse reprendre par la première main qui ouvre la bonne porte."),
]

EPILOGUES["mariage"] = [
    ("l", "TERRASSE DU PALAIS"),
    ("s", "ef_ataya", 0.5),
    ("s", "ef_grillons", 0.25),
    ("n", "Mbacké dort à demi. Ndéye Fatou t'a fait chercher : elle t'attend sur la terrasse, là même où elle t'a versé l'ataya, la première nuit. "
          "Le charbon rougeoie sous la théière, et des lanternes de papier tremblent dans le vent tiède."),
    ("n", "Elle verse de haut, trois fois, comme le veut l'usage. Dans la lumière des braises, elle n'a plus rien d'une héritière : "
          "elle a l'air d'une fille qui rit déjà de quelque chose avant de l'avoir dit."),
    ("d", "Ndéye Fatou", "Le premier verre est amer comme la vie. Le deuxième est doux comme l'amour. Le troisième…"),
    ("d", "{nom}", "…suave comme la mort. Ma grand-mère le disait aussi."),
    ("d", "Ndéye Fatou", "Souviens-toi de la première nuit. Tu as bu le thé d'un trait, tu t'es brûlé la langue, et tu as juré que c'était voulu."),
    ("d", "{nom}", "C'était voulu. Je voulais voir si tu rirais. Tu as ri. Je n'ai plus jamais senti ma langue."),
    ("n", "Elle rit, la main devant la bouche, puis renonce à se cacher. Le rire monte, et il est contagieux : "
          "tu ris aussi, pour la première fois depuis la mort du roi."),
    ("d", "Ndéye Fatou", "Et le jour où tu t'es mis devant moi, sans armure, face à ces trois hommes ! "
                         "Tu n'as pas reculé d'un pas, et tu as dit d'une voix ferme : « Passez d'abord par moi. »"),
    ("d", "{nom}", "Je les ai laissés croire que j'étais seul. Ils ont compris trop tard que ce n'était pas un avantage pour eux."),
    ("n", "Elle verse un deuxième tour, mousseux. Vous vous racontez le reste en vous coupant la parole. Elle rit encore. "
          "Puis le silence revient, plus doux qu'avant."),
    ("n", "Tu portes encore, noué à ta ceinture, le foulard indigo qu'elle t'a glissé dans la main la nuit où elle avait peur. "
          "Tu le détaches. Elle le regarde sans le prendre."),
    ("d", "{nom}", "Tu me l'as donné cette nuit-là. Je ne l'ai jamais rendu."),
    ("d", "Ndéye Fatou", "Je ne te l'ai pas demandé."),
    ("n", "Tu ne dis rien encore. Tu poses le foulard sur la natte, entre vous, à côté du plateau. "
          "Ndéye Fatou baisse les yeux sur ses mains, puis les relève."),
    ("d", "Ndéye Fatou", "Je ne sais pas dire ces choses-là. Chez nous, on les fait dire par les tantes. "
                         "Alors je les dis mal, et vite : depuis le premier soir, quand tu entres quelque part, je ne vois plus que toi."),
    ("d", "Ndéye Fatou", "Chaque matin, je te cherchais des yeux avant même de chercher la lumière. Et quand tu riais, j'oubliais le poids de tout ce qui m'attendait."),

    # ───── l'aube : le conseil, le choix de Ndéye ─────
    ("d", "{nom}", "Moi aussi, je les dis mal. Depuis la nuit de l'ataya, je ne me bats plus seulement pour le Cayor. "
                   "Je me bats pour que tu rentres vivante, et pour t'entendre rire encore."),
    ("n", "Le charbon craque. Aucun de vous deux ne bouge, comme si le moindre geste pouvait refermer ce qui vient de s'ouvrir. "
          "Sa main trouve la tienne sur la natte."),
    ("d", "{nom}", "Je ne suis pas un roi, Ndéye. Je n'ai ni armée, ni lignée. J'ai seulement ceci : chaque pas que j'ai fait depuis cette nuit, "
                   "je l'ai fait en pensant à ta personne. Pas à la Linguère. À toi."),
    ("d", "{nom}", "Je veux te voir verser le thé quand nous serons vieux, et te regarder trop longtemps, et que tu fasses semblant de ne pas t'en apercevoir. "
                   "Je veux m'endormir avec ton rire dans l'oreille et me réveiller en te cherchant des yeux, comme tu me cherches. "
                   "Ndéye Fatou, veux-tu m'épouser ?"),
    ("n", "Elle ne répond pas tout de suite. Elle verse le deuxième verre, celui qui est doux comme l'amour, le pose entre vous, "
          "et pour une fois personne ne se presse de le boire."),
    ("d", "Ndéye Fatou", "Doux comme l'amour, disait-on. Je n'y croyais pas, avant. Maintenant, chaque fois que j'en bois un, c'est ton nom que je goûte."),
    ("d", "Ndéye Fatou", "Tout est plus clair quand tu es là, et plus drôle aussi. Je l'ai su dès la nuit de l'ataya, et je n'osais pas te le dire. Oui. Mille fois oui."),
    ("n", "Elle prend le foulard, le noue autour de ton poignet, puis autour du sien : un seul nœud pour deux mains. "
          "Ce n'est pas encore une promesse, c'est la place où elle sera faite."),
    ("d", "Ndéye Fatou", "Mais pas avant l'aube. D'abord la lettre. Mon père m'a laissé un devoir avant de me laisser un mari."),
    ("n", "Vous restez là jusqu'à ce que les braises pâlissent, épaule contre épaule, à rire doucement des mêmes souvenirs. "
          "Le troisième verre refroidit, intact."),
    ("b",),
    ("l", "SALLE DU CONSEIL DE MBACKÉ"),
    ("s", "pas", 0.5),
    ("s", "ef_oiseaux_aube", 0.3),
    ("n", "Le conseil se réunit à l'aube, les torches basses, et personne ne parle fort. Sokhna Diaw est sous bonne garde, la lettre est posée ouverte sur la table. "
          "Ndéye Fatou se tient debout devant les anciens, le foulard indigo noué à son poignet."),
    ("d", "Conseil de Mbacké", "Ndéye Fatou, fille de Lat Soukabé, la lettre est vraie, et nul ici ne la conteste. Nous te reconnaissons Linguère du Cayor."),
    ("d", "Ndéye Fatou", "Cayor, regardez cet homme."),
    ("n", "Tu t'avances devant l'assemblée, seul au milieu de la salle. Les anciens se redressent sur leurs nattes, les gardes retiennent leur souffle, "
          "et les torches basses tirent des visages graves, tendus, ceux de tout un peuple qui attend. Personne ne parle."),
    ("d", "Ndéye Fatou", "Regardez-le bien, car vous ne le reverrez pas ainsi : debout devant vous, sans titre, sans nom, "
                         "et pourtant le seul ici que je n'aie pas eu à convaincre."),
    ("n", "Ndéye Fatou descend d'un pas vers le centre de la salle, puis d'un autre, et s'arrête à ta hauteur. "
          "Un frisson d'étonnement parcourt la foule : la Linguère vient de quitter sa place."),
    ("d", "Ndéye Fatou", "Cet homme a marché derrière moi quand personne ne me suivait. Il s'est tenu devant moi, sans armure, face à trois lames. "
                         "Il est descendu seul dans la grotte. "
                         "Sans lui, il n'y aurait pas de paix, et je ne me tiendrais pas devant vous pour que vous me reconnaissiez."),
    ("d", "Ndéye Fatou", "Cet homme avait la garde du roi, et il n'a pas su le sauver. Alors il a sauvé son royaume, sans verser une goutte de sang. "
                         "Sa valeur ne tient pas à son nom, il n'en a pas : elle tient à ce qu'il a fait quand personne ne regardait."),
    ("d", "Ndéye Fatou", "Alors écoutez-moi, Cayor. Moi, Ndéye Fatou Yacine Fall, fille de Lat Soukabé Fall et de la Linguère Awa Samb, je choisis cet homme et je le reconnais comme Damel. "
                         "Moi, je serai sa Linguère : je marcherai à ses côtés, je suivrai ses pas, et je les guiderai quand ils hésiteront."),
    ("n", "Un silence stupéfait, puis les chuchotements montent de toutes parts : des anciens se regardent, des gardes baissent la tête. "
          "Toi, tu restes immobile, la gorge serrée. Tout ce que tu as traversé te revient d'un coup, et tu sens ta main trembler dans la sienne, sous le foulard."),
    ("n", "Le plus âgé des anciens se lève, regarde le foulard noué à vos poignets, puis la lettre."),
    ("d", "L'ancien du conseil", "Le roi a écrit : « Gouverne par la loi. » Mais la loi n'est qu'une ombre, tant qu'un homme ne la porte pas. "
                                 "Un nom se reçoit ; une valeur se prouve. La fille du Damel a le droit de choisir, et elle a choisi en connaissance de ce qu'il a fait. "
                                 "Que Thierno Kounta unisse ce que vous avez déjà noué."),
    ("b",),
    # ───── du deuil à la cérémonie ─────
    ("l", "MBACKÉ"),
    ("n", "Le conseil a parlé : le mariage attendra la fin du deuil. Pendant quarante jours, Mbacké pleure son Damel. On ne chante pas, on ne danse pas ; "
          "chaque vendredi, les marabouts récitent, et les femmes cuisent pour les pauvres. Au quarantième jour, une dernière prière, et le deuil est levé."),
    ("d", "Ndéye Fatou", "Quarante jours, c'est long. Mon père m'a fait attendre toute ma vie. Je peux bien attendre encore un peu pour lui rendre ses honneurs."),
    ("d", "{nom}", "Je ne bougerai pas d'ici. Les soldats savent attendre : c'est la seule chose qu'ils savent faire."),
    ("b",),
    ("l", "CASERNE DE MBACKÉ"),
    ("n", "Tu n'as ni père, ni oncle, ni village. La coutume veut que ce soit la famille du fiancé qui vienne demander. Alors tu vas voir ton chef."),
    ("d", "{nom}", "Commandant, je n'ai personne à envoyer. Je n'ai que vous."),
    ("d", "Commandant Ibrahima", "C'est déjà plus que beaucoup de soldats n'ont. Je te connais depuis ta première garde. Je ne parlerai pas pour un inconnu : je parlerai pour un des miens."),
    ("n", "Le lendemain, à la tombée de la nuit, Ibrahima se présente en grand boubou à la porte de l'ancien du conseil, celui qui a posé la main sur la lettre. "
          "Il tient une calebasse de noix de cola, la tête couverte, et attend qu'on l'invite à entrer."),
    ("d", "Commandant Ibrahima", "Salam aleykoum. Je viens au nom d'un homme qui n'a ni famille ni terre. C'est moi qui parle pour lui. "
                                 "Il demande la main de la fille de Lat Soukabé, et il t'apporte ces noix de cola."),
    ("d", "L'ancien du conseil", "Nous avons entendu. On ne répond jamais le jour même. Reviens quand la parole aura mûri."),
    ("n", "Ndéye n'a pas de mère pour la conseiller, mais elle a des tantes, et elles se réunissent trois nuits de suite. "
          "Quand Ibrahima revient, on devine derrière le rideau une silhouette qui écoute et ne dira rien, comme l'usage le veut. "
          "L'ancien tend à Ibrahima des noix de cola blanches."),
    ("d", "L'ancien du conseil", "Les tantes ont parlé. Les anciens ont parlé. La fille a parlé aussi, à sa façon. Ces noix sont blanches : c'est oui. Que la dot soit dite."),
    ("n", "Les deux côtés se retrouvent dans la cour de l'ancien, assis sur les nattes. Les griots récitent les lignées. "
          "On n'aborde la dot qu'après les salutations, sans éclats, comme on déplie un tissu précieux."),
    ("d", "Commandant Ibrahima", "Il offre sa lame de soldat, la seule chose qui lui appartienne, et sa parole de la protéger. Si elle manque, qu'elle serve à le juger."),
    ("d", "L'ancien du conseil", "Un soldat qui donne son arme donne sa vie à garder. Pour la fille d'un roi, aucune dot ne se compte en or. J'accepte."),
    ("d", "Thierno Kounta", "Je propose un vendredi, après la prière. C'est un jour béni, et il tombe après la fin du deuil."),
    ("n", "Pendant trois jours, les tantes s'emparent de Ndéye : bain de lait et de plantes, tresses, henné sur les mains et les pieds, encens qui parfume le boubou. "
          "Elle rit, elle proteste, et on ne la laisse pas partir. De loin, on entend les chants des femmes."),
    ("n", "Toi, on te rase et on te baigne, puis on te donne un grand boubou blanc. Demba Watt te le noue lui-même."),
    ("d", "Demba Watt", "Un soldat ne devrait pas savoir être beau. Tiens-toi droit, Damel : demain, tout Mbacké te regarde."),
    ("b",),
    ("l", "PLACE DE MBACKÉ"),
    ("a", "foule_murmure", 0.22),
    ("s", "ef_sabar", 0.3),
    ("n", "La cérémonie a lieu sur la place de Mbacké, au coucher du soleil, pour que tout le peuple soit là. Les tambours se taisent pour la prière. "
          "Ndéye est en boubou blanc, les mains et les pieds teints au henné par les tantes, un voile indigo sur les cheveux. "
          "Les griots récitent la lignée de Lat Soukabé, et les enfants portent les noix de cola. Demba Watt et Ibou se tiennent à ton côté : ce sont tes deux témoins."),
    ("d", "Thierno Kounta", "Bismillah. Louange à Celui qui unit les cœurs. Ndéye Fatou n'a plus de père pour la conduire : qui est son répondant, et qui la remet à cet homme ?"),
    ("n", "Le doyen du conseil, celui qui a posé la main sur la lettre, s'avance en grand boubou. Il est le répondant de Ndéye, son wali. "
          "Il prend sa main et la place dans la tienne. À ton côté, le commandant Ibrahima se tient droit, comme à la parade : c'est lui qui répond de toi."),
    ("d", "L'ancien du conseil", "Son père n'est plus, alors je réponds d'elle devant le Cayor. Je te la donne, {nom}, avec la bénédiction de sa famille. Prends soin de ce qu'on te confie."),
    ("d", "Commandant Ibrahima", "Il n'a ni famille ni terre. C'est moi qui parle pour lui, et je l'ai vu tenir toutes ses paroles."),
    ("d", "Thierno Kounta", "{nom}, quelle dot offres-tu à ton épouse ?"),
    ("d", "{nom}", "Ma lame de soldat, la seule chose qui m'appartienne, et ma parole de la protéger. Si je manque à ma parole, qu'elle serve à me juger."),
    ("d", "Thierno Kounta", "Une lame offerte par un soldat qui n'a rien d'autre : c'est la plus belle des dots. Ndéye Fatou, fille de Lat Soukabé, consens-tu à prendre cet homme pour époux ?"),
    ("d", "Ndéye Fatou", "Je consens."),
    ("d", "Thierno Kounta", "{nom}, soldat de la garde, consens-tu à prendre cette femme pour épouse, et à la défendre devant le Cayor ?"),
    ("d", "{nom}", "Je consens. Devant Dieu, devant le Cayor, et devant Lat Soukabé."),
    ("n", "Thierno Kounta pose une main sur la lettre, l'autre sur vos mains jointes, le foulard indigo noué entre elles. La foule retient son souffle."),
    ("n", "Les deux témoins confirment d'un mot que le consentement a été donné. Thierno Kounta lève les mains, et la place entière récite avec lui la Fatiha."),
    ("s", "ef_femmes_applaudissent", 0.5),
    ("d", "Thierno Kounta", "Que Dieu bénisse votre union et rassemble vos deux vies dans le bien. Ce que Dieu a noué, que nul ne le dénoue. Que cette maison soit une maison de loi, et non de peur."),
    ("x",),
    ("b",),
    # ───── après la cérémonie ─────
    ("a", "foule_murmure", 0.22),
    ("s", "ef_sabar", 0.3),
    ("n", "À la fin de la prière, les anciens, les marabouts et les tantes viennent poser la main sur vos têtes. Chacun fait un vœu à voix haute : "
          "des enfants, la paix, une maison toujours pleine. Ibrahima n'a pas de vœu à faire ; il te serre l'épaule et détourne le visage."),
    ("n", "Les tantes de Ndéye défilent avec pagnes, calebasses et encens, et les griots annoncent chaque offrande à voix haute : on est généreux sous les yeux de tous. "
          "Puis on s'assoit en cercles autour des grands plats de thiéboudiène, les enfants passent l'eau, les noix de cola, et l'ataya trois fois, bien sucré."),
    ("n", "La nuit, le sabar prend la place. Les griots composent déjà vingt chants différents sur la nuit de la grotte, et chacun la raconte autrement. "
          "Même Sokhna, au bord de la foule, bat la mesure d'un doigt, et esquisse un sourire : le premier depuis vingt ans."),
    ("d", "Demba Watt", "Un Damel et une Linguère… Je n'aurais pas parié sur ce mariage. Mais j'ai vu ta lame trembler, une fois, le jour où tu as vu Ndéye blessée. "
                        "Je sais reconnaître quelqu'un que quelque chose retient."),
    ("d", "{nom}", "Tu sais aussi reconnaître quelqu'un qui n'a pas peur de se tromper, Demba. Je te le dis sans détour : j'aurai besoin de ta lance, pas de ta méfiance."),
    ("d", "Demba Watt", "Tu auras les deux. Les Ceddos ne se donnent pas à moitié. Ils te surveilleront, et ils te défendront."),
    ("x",),
    ("b",),
    ("l", "PALAIS DE MBACKÉ"),
    ("n", "Elle ne quitte pas le palais : c'est sa maison, celle où elle a grandi. Les tantes la conduisent en chantant, une torche à chaque main, "
          "à travers la cour qu'elle connaît par cœur, jusqu'à l'aile du palais qui devient la vôtre. "
          "À la porte, elle se retourne une dernière fois vers la cour de son enfance. Une tante lui prend les mains."),
    ("d", "Une tante de Ndéye", "Sois patiente avec lui, et fais-toi respecter de lui. Tu seras Linguère devant le Cayor, mais dans cette chambre, tu es sa femme."),
    ("n", "Elle entre. Ibrahima te pousse doucement vers la porte, et tu entres derrière elle. "
          "La porte se ferme, le tambour s'éloigne, et le reste n'appartient qu'à vous deux."),
    ("n", "Pendant sept jours, les tantes, les voisins et les anciens viennent saluer le couple, avec du lait caillé, des beignets et des conseils dont personne n'a besoin. "
          "Ndéye rit de tout, et toi, tu apprends à recevoir."),
    ("b",),
    ("l", "TERRASSE DU PALAIS"),
    ("s", "ef_ataya", 0.5),
    ("n", "Le matin, avant les affaires du royaume, Ndéye verse le thé sur la terrasse. Elle tend le premier verre, le plus amer, toujours à toi."),
    ("d", "{nom}", "Pourquoi toujours le plus fort pour moi ?"),
    ("d", "Ndéye Fatou", "Pour que tu n'oublies jamais la vie. Le deuxième, tu le sais déjà."),
    ("n", "La paix est fragile ; elle tient à deux. Chaque soir, vous retrouvez la terrasse, l'ataya, le foulard noué sur ta main."),
    ("d", "Ndéye Fatou", "J'avais peur de régner. J'ai appris une chose : on n'a pas peur à deux."),
    ("d", "{nom}", "Moi, j'avais peur de rester. J'ai passé ma vie à passer. Le Cayor est le premier endroit où l'on m'attende."),
    ("n", "Un matin, Thierno Kounta vient, un livre sous le bras. Il ne vient plus bénir : il vient demander."),
    ("d", "Thierno Kounta", "Un pays se lit comme un livre. Vous en avez tourné la page la plus lourde. Veillez à ne pas déchirer la suivante. "
                            "Je ne demande qu'une chose : que l'on rouvre les écoles coraniques."),
    ("d", "{nom}", "Les écoles rouvriront dès la prochaine lune. Je te le promets devant elle."),
    ("d", "Ndéye Fatou", "Et que les filles aient leur place sur les nattes, comme les garçons. Mon père n'a pas osé l'écrire. Moi, je l'ordonne."),
    ("n", "Samba Laobé compose le chant de la grotte, version courte, sans la fin. Il te le chante un soir sur la terrasse, et ne te regarde pas."
          " Il a toujours su ce qu'on ne chante pas.", "samba"),
    ("n", "Ibou, libéré, passe par Mbacké. Il ne dit rien, ne te salue pas ; il regarde Ndéye, puis toi, hoche la tête et repart vers le sud.", "ibou"),
    ("b",),
    ("l", "PUITS DE MBACKÉ"),
    ("s", "ef_puits", 0.4),
    ("n", "Sokhna Diaw, quand elle a été jugée, a demandé une seule chose : que le nom de sa mère soit gravé sur le puits. "
          "Ndéye l'a fait faire le jour même, par un maçon qui ne sait pas lire."),
    ("d", "Sokhna Diaw", "Vous êtes venus voir la pierre ? Elle est de travers. Aïssatou n'aurait pas aimé qu'on la fasse parfaite."),
    ("d", "{nom}", "Elle est bien comme elle est. Un nom gravé de travers est un nom qu'on a voulu graver."),
    ("d", "Sokhna Diaw", "Vous avez de la chance, vous deux. Moi, j'ai perdu quelqu'un avant de le lui dire."),
    ("n", "Elle essuie le sable sur la pierre, du pouce, avec le soin qu'on réserve aux enfants endormis."),
    ("b",),
    ("l", "CIMETIÈRE DE MBACKÉ"),
    ("s", "ef_vent_cimetiere", 0.3),
    ("n", "Un jour, tu retrouves, dans la fosse commune du cimetière de Mbacké, une pierre plate où quelqu'un a gravé, d'une main maladroite : "
          "AÏSSATOU. Le nom est neuf. Tu ne demandes pas qui l'a gravé."),
    ("d", "{nom}", "Quelqu'un se souvient. Cela suffit pour commencer."),
    ("n", "Tu restes un moment devant la pierre. Au loin, un tambour de griot reprend, plus doux, comme s'il demandait pardon d'avoir tant frappé."),
    ("p", "Le Cayor respire. Il ne dort pas."),
]

EPILOGUES["garde"] = [
    # ───── la veille : le serment de sœurs d'armes ─────
    ("l", "TERRASSE DU PALAIS"),
    ("s", "ef_ataya", 0.5),
    ("n", "Mbacké dort à demi. Ndéye Fatou t'attend sur la terrasse, là même où elle t'a versé l'ataya, la première nuit. "
          "Le charbon rougeoie sous la théière. Elle te tend le premier verre, le plus amer, sans rien dire."),
    ("d", "Ndéye Fatou", "Le premier verre est amer comme la vie. Le deuxième est doux comme l'amour. Le troisième… "),
    ("d", "{nom}", "…suave comme la mort. Ma grand-mère le disait aussi."),
    ("n", "Vous buvez en silence, côte à côte, le regard sur les toits de Mbacké. Puis Ndéye Fatou baisse les yeux sur le foulard indigo, "
          "celui qu'elle t'a glissé dans la main la nuit où elle avait peur."),
    ("d", "Ndéye Fatou", "Ma mère n'a pas eu de sœur. Mon père n'a pas eu d'armée à lui. Demain, on voudra me faire régner entre des courtisans, et je n'ai personne."),
    ("d", "{nom}", "Je n'ai ni lignée, ni armée, Ndéye. Mais le jour où tu régneras, je veux être celle qui tient la porte. Prends mon épée."),
    ("s", "ef_epee_tire", 0.7),
    ("n", "Un silence. Elle regarde le foulard, la lettre, toi. Puis elle tire de sa ceinture un petit couteau de cérémonie, "
          "s'entaille la paume, et te tend la lame."),
    ("d", "Ndéye Fatou", "Je te nomme générale de la garde de la Linguère. Si quelqu'un lève la main sur toi, c'est sur moi qu'il la lève."),
    ("s", "ef_lame_tissu", 0.6),
    ("n", "Tu prends la lame, tu t'entailles la paume à ton tour, et vos mains se referment, serrées, sur le foulard indigo. "
          "À l'entrée de la terrasse, Demba Watt frappe le sol de sa lance, puis un autre garde, puis tous : le bruit roule jusqu'au bas du palais."),
    ("s", "ef_lance_bois", 0.5),
    ("d", "Demba Watt", "Je suis Ceddo, je ne jure pas deux fois. Mais je mourrai devant elle avant de la laisser seule. Et devant toi aussi."),
    ("b",),
    # ───── l'aube : le conseil ─────
    ("l", "SALLE DU CONSEIL DE MBACKÉ"),
    ("a", "foule_murmure", 0.22),
    ("s", "ef_torche", 0.25),
    ("n", "Le conseil se réunit à l'aube, les torches basses, et personne ne parle fort. Sokhna Diaw est sous bonne garde, la lettre est posée ouverte sur la table. "
          "Ndéye Fatou se tient debout devant les anciens, le foulard indigo noué à son poignet."),
    ("d", "Conseil de Mbacké", "Ndéye Fatou, fille de Lat Soukabé, la lettre est vraie, et nul ici ne la conteste. Nous te reconnaissons Linguère du Cayor."),
    ("d", "Ndéye Fatou", "Cayor, regardez cette femme."),
    ("n", "Tu t'avances devant l'assemblée, seule au milieu de la salle. Les anciens se redressent sur leurs nattes, les gardes retiennent leur souffle, "
          "et les torches basses tirent des visages graves, tendus, ceux de tout un peuple qui attend. Personne ne parle."),
    ("d", "Ndéye Fatou", "Regardez-la bien, car vous ne la reverrez pas ainsi : debout devant vous, sans titre, sans lignée, "
                         "et pourtant la seule ici que je n'aie pas eu à convaincre."),
    ("n", "Ndéye Fatou descend d'un pas vers le centre de la salle, puis d'un autre, et s'arrête à ta hauteur. "
          "Un frisson d'étonnement parcourt la foule : la Linguère vient de quitter sa place."),
    ("d", "Ndéye Fatou", "Cette femme a marché derrière moi quand personne ne me suivait. Elle s'est tenue devant moi, sans armure, face à trois lames. "
                         "Elle est descendue seule dans la grotte. "
                         "Sans elle, il n'y aurait pas de paix, et je ne me tiendrais pas devant vous pour que vous me reconnaissiez."),
    ("d", "Ndéye Fatou", "Cette femme avait la garde du roi, et elle n'a pas su le sauver. Alors elle a sauvé son royaume, sans verser une goutte de sang. "
                         "Sa valeur ne tient pas à son nom, elle n'en a pas : elle tient à ce qu'elle a fait quand personne ne regardait."),
    ("d", "Ndéye Fatou", "Alors écoutez-moi, Cayor. Moi, Ndéye Fatou Yacine Fall, fille de Lat Soukabé Fall et de la Linguère Awa Samb, je la choisis et je la nomme "
                         "générale de la garde de la Linguère. Elle tiendra ma porte, elle me suivra, et elle me dira quand je me tromperai. "
                         "Si quelqu'un lève la main sur elle, c'est sur moi qu'il la lève."),
    ("s", "ef_foule_reaction", 0.5),
    ("n", "Un silence stupéfait, puis les chuchotements montent de toutes parts : des anciens se regardent, des gardes baissent la tête. "
          "Toi, tu restes immobile, la gorge serrée. Tout ce que tu as traversé te revient d'un coup, et tu sens ta main trembler dans la sienne, sous le foulard."),
    ("d", "Conseil de Mbacké", "Une femme sans sang royal à la tête de la garde de la Linguère. Le Cayor n'a pas l'habitude."),
    ("d", "{nom}", "Le Cayor n'avait pas non plus l'habitude d'un roi qui écrit ses regrets. On apprend à tout, quand il le faut."),
    ("d", "Ndéye Fatou", "Elle commandera la garde parce que je lui confie ma vie. Ceux qui veulent la contester peuvent le faire devant moi, en face."),
    ("n", "Le plus âgé des anciens se lève, regarde le foulard noué à ton poignet, puis la lettre."),
    ("d", "L'ancien du conseil", "Le roi a écrit : « Gouverne par la loi. » Mais la loi n'est qu'une ombre, tant qu'une main ne la porte pas. "
                                 "Un nom se reçoit ; une valeur se prouve. La fille du Damel a le droit de choisir celle qui tient sa porte, et elle a choisi en connaissance de ce qu'elle a fait. "
                                 "Que la garde de la Linguère soit à toi."),
    ("n", "Le plus âgé pose la main sur la lettre, puis sur ton bras. Un à un, les anciens baissent la tête : la garde est à toi."),
    ("x",),
    ("b",),
    ("l", "PLACE DE MBACKÉ"),
    ("s", "ef_sabar", 0.3),
    ("n", "Quarante jours de deuil, puis de fête, de tambours, d'ataya versé sur toutes les places. Les griots composent vingt chants sur la nuit de la grotte, et aucun ne la raconte pareil."),
    ("d", "{nom}", "On me dit que je suis dans toutes les chansons. Aucune ne dit que j'avais peur."),
    ("d", "Ndéye Fatou", "Moi, je dirai à ceux qui m'écoutent que tu avais peur et que tu as avancé quand même. C'est la seule définition du courage que je connaisse."),
    ("n", "Les premiers temps, on jase : une femme sans sang royal à la tête de la garde de la Linguère. Puis, quand vous refusez le premier tribut, "
          "quand vous ouvrez les greniers pendant la sécheresse, les langues se taisent."),
    ("n", "Le foulard indigo est taillé en quatre. Un quart reste à ton poignet ; les trois autres deviennent les fanions de la garde, "
          "et on dit dans les casernes qu'il porte chance à ceux qui jurent devant lui."),
    ("b",),
    ("l", "CASERNE DE LA GARDE"),
    ("s", "plaque_metal", 0.3),
    ("n", "Tu inspectes la garde au lever du jour. Trois cents hommes et femmes en rang, la lance au pied, qui ne savent pas encore s'ils doivent te craindre ou te suivre."),
    ("d", "{nom}", "Je ne vous demande pas de m'aimer. Je vous demande de tenir la ligne le jour où elle voudra plier. C'est tout ce que je promets en retour : tenir avec vous."),
    ("d", "Garde", "Générale… Si la Linguère tombe, nous mourrons avant elle."),
    ("d", "{nom}", "Si la Linguère tombe, nous aurons mal gardé. Ne mourez pas pour réparer. Vivez, et gardez mieux."),
    ("d", "Demba Watt", "Une Linguère et sa générale… Les Ceddos grondent, je ne te le cache pas. Mais ils t'ont vue tenir la ruelle. "
                        "Ils ne grondent pas fort."),
    ("d", "{nom}", "Dis-leur que ma lance est à la Linguère, pas contre eux. Le jour où ils auront besoin d'une porte, ils sauront qui la garde."),
    ("b",),
    ("l", "TERRASSE DU PALAIS"),
    ("s", "ef_ataya", 0.5),
    ("s", "ef_garde_nuit", 0.4),
    ("n", "La paix est fragile ; elle tient à deux. Chaque nuit, tu fais le tour des remparts avant de retrouver la terrasse et l'ataya de Ndéye. "
          "Elle sait ce que tu as fait, et elle sait aussi ce que tu n'as pas fait."),
    ("d", "Ndéye Fatou", "J'avais peur de régner. J'ai appris une chose : on ne règne pas seule quand quelqu'un tient la porte."),
    ("d", "{nom}", "Et moi, j'ai appris qu'on ne garde pas bien quand on ne sait pas ce qu'on garde. Maintenant, je le sais."),
    ("d", "Ndéye Fatou", "Tu aurais pu tuer Sokhna. Tu ne l'as pas fait. C'est ce qui m'a décidée.", "sans_combat"),
    ("d", "{nom}", "Je ne voulais pas gagner contre elle. Je voulais qu'elle puisse enfin dire ce qu'elle avait à dire.", "sans_combat"),
    ("n", "Thierno Kounta vient un matin, un livre sous le bras. Il vous bénit sans cérémonie et demande seulement que l'on rouvre les écoles coraniques."),
    ("d", "Thierno Kounta", "Une garde qui écoute avant de frapper est rare. Gardez cette habitude."),
    ("d", "{nom}", "Les écoles rouvriront dès la prochaine lune. Tu as ma parole, Thierno, et celle de la Linguère."),
    ("n", "Samba Laobé compose le chant de la grotte, version courte, sans la fin. Il te le chante un soir sur les remparts, et ne te regarde pas. "
          "Il a toujours su ce qu'on ne chante pas.", "samba"),
    ("n", "Ibou, libéré, passe par Mbacké. Il ne dit rien, ne te salue pas ; il regarde la lance à ta ceinture, hoche la tête et repart vers le sud.", "ibou"),
    ("b",),
    ("l", "PUITS DE MBACKÉ"),
    ("s", "ef_puits", 0.4),
    ("n", "Sokhna Diaw, quand elle a été jugée, a demandé une seule chose : que le nom de sa mère soit gravé sur le puits. "
          "Ndéye l'a fait faire le jour même, par un maçon qui ne sait pas lire."),
    ("d", "Sokhna Diaw", "Vous êtes venue voir la pierre ? Elle est de travers. Aïssatou n'aurait pas aimé qu'on la fasse parfaite."),
    ("d", "{nom}", "Elle est bien comme elle est. Un nom gravé de travers est un nom qu'on a voulu graver."),
    ("d", "Sokhna Diaw", "Gardez-vous l'une l'autre. Quand ils ont pris mon champ, je n'avais personne."),
    ("b",),
    ("l", "CIMETIÈRE DE MBACKÉ"),
    ("s", "ef_vent_cimetiere", 0.3),
    ("n", "Un jour, tu retrouves, dans la fosse commune du cimetière de Mbacké, une pierre plate où quelqu'un a gravé, d'une main maladroite : "
          "AÏSSATOU. Le nom est neuf. Tu ne demandes pas qui l'a gravé."),
    ("d", "{nom}", "Quelqu'un se souvient. Cela suffit pour commencer."),
    ("n", "Tu restes un moment devant la pierre. Au loin, un tambour de griot reprend, plus doux, comme s'il demandait pardon d'avoir tant frappé."),
    ("p", "Le Cayor respire. Il ne dort pas."),
]

# ── Titre du lieu pendant les épilogues ─────────────────────────────────────────────────────────────
# Les épilogues quittent le sanctuaire : on insère des éléments ("l", "NOM DU LIEU") avant l'élément d'indice i
# (indices de la liste d'origine, sans les marqueurs). Le jeu change alors le titre de la page ; muet pour les voix.
_SALLE = "SALLE DU CONSEIL DE MBACKÉ"
_LIEUX_EPILOGUES = {
    "marabouts": {1: "PLACE DE MBACKÉ", 12: _SALLE, 18: "PLACE DE MBACKÉ", 27: "MBACKÉ", 31: "PLACE DU MARCHÉ",
                  33: "REMPARTS DE MBACKÉ", 36: _SALLE, 39: "ROUTE DE MBACKÉ", 42: "BORD DU FLEUVE", 45: _SALLE},
}
for _cle, _lieux in _LIEUX_EPILOGUES.items():
    for _i in sorted(_lieux, reverse=True):
        EPILOGUES[_cle].insert(_i, ("l", _lieux[_i]))
