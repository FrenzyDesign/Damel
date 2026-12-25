"""Textes des fins : scènes dans la grotte (avant le titre) et épilogues (après).

Un élément est :
    ("n", texte)                narration
    ("d", qui, texte)           dialogue (qui : « Sokhna Diaw », « Thierno Kounta »…)
    ("p", texte)                pause dramatique (ligne vide + texte court), facultatif
Un 3e champ optionnel est une CONDITION : elle doit être dans l'ensemble de drapeaux de la partie.
Placeholders genrés : {soldat} {protecteur} {Gardien} {le_seul}.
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
        ("n", "Au centre de la grotte, Sokhna Diaw se tient entre les bougies. Boubou indigo, cauris dans les cheveux. "
              "Les flammes se couchent un instant, comme devant une prière que personne n'a encore dite."),
        ("d", "Sokhna Diaw", "De l'encens… et du papier sacré. J'en ai le goût de cendre sur la langue. Thierno Kounta t'a mis son Livre dans la main, "
                             "et c'est toi qu'on m'envoie pour me demander pardon ?"),
        ("d", "Sokhna Diaw", "Le Damel m'a pris ma terre ; je lui ai pris la vie. Que veux-tu ?"),
    ],
    "sans_nom": [
        ("n", "Au centre de la grotte, Sokhna Diaw se tient entre les bougies. Boubou indigo, cauris dans les cheveux. "
              "À l'entrée, derrière toi, Ndéye Fatou s'est arrêtée : elle ne franchit pas le seuil, mais elle écoute."),
        ("d", "Sokhna Diaw", "Tu portes la lettre du Damel… et trois gris-gris qui ne sont pas à toi. Les gris-gris de mon clan. "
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
    ("n", "La Lame de l'Ancêtre s'enfonce une dernière fois, et la grotte se fige. Sokhna Diaw reste debout un instant, "
          "les deux mains sur la lame, comme si elle voulait la retenir. Puis ses genoux cèdent."),
    ("d", "Sokhna Diaw", "Aïssatou… c'était ma mère. Elle s'appelait Aïssatou. Quelqu'un doit savoir qu'elle avait un nom."),
    ("d", "Demba Watt", "Je le dirai. Je le dirai aux griots. Mais il n'y aura pas de grâce, Sokhna. Pas pour celle qui a tué le roi."),
    ("d", "Sokhna Diaw", "Un roi… qui a pris un champ à une veuve pour agrandir son verger. Vous les appelez comme vous voulez, vos rois."),
    ("n", "Les bougies s'éteignent, une à une, comme si la grotte retenait son souffle. Le Rab se dissout dans la pierre. "
          "Le dernier cri n'est pas celui d'une sorcière : c'est celui d'une enfant."),
    ("n", "Demba Watt se tient près de toi, le visage couvert de poussière et de sang. Il pose la main sur ton épaule, "
          "une seule seconde, comme un homme qui hésite à toucher ce qu'il vient de voir."),
    ("d", "Demba Watt", "Je n'aurais pas pu porter ce coup. Ni mon poing, ni mon honneur ne l'auraient porté. Toi, si."),
]

SCENES["armes_seul"] = [            # après le combat, sans camp
    ("n", "La Lame de l'Ancêtre s'enfonce une dernière fois, et la grotte se fige. Sokhna Diaw s'adosse à la pierre, glisse, "
          "s'assied au milieu des bougies éteintes. Personne ne te tient la main, personne ne te félicite. "
          "Il n'y a que ton souffle, et le sien qui s'éteint."),
    ("d", "Sokhna Diaw", "Tu ne dis rien… C'est bien. Ceux qui parlent après avoir tué mentent toujours."),
    ("d", "Sokhna Diaw", "Écoute : ma mère s'appelait Aïssatou. Le Damel avait un verger, et elle avait un champ. Voilà toute l'histoire."),
    ("n", "Elle sourit, et c'est presque doux. Ses cauris glissent de ses cheveux, un à un, sur la roche."),
    ("d", "Sokhna Diaw", "Tu es seul{e}. Je le vois à la façon dont tu me regardes. Tu verras : on ne tue pas pour rien. "
                         "Quelqu'un finit toujours par demander ce que cela a coûté."),
    ("n", "Le Rab se dissout dans la roche avec un cri que seuls les morts entendent. La grotte devient pierre et silence."),
    ("n", "Tu restes un long moment à genoux, la lame sur les cuisses. Personne ne t'attend à la sortie."),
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

SCENES["priere"] = [                # Marabouts
    ("n", "Thierno Kounta franchit le seuil le premier, son chapelet serré dans le poing. Les bougies vacillent à son passage, "
          "comme si la flamme elle-même hésitait à le reconnaître. Sokhna ne se retourne pas."),
    ("d", "Sokhna Diaw", "Un marabout dans la maison des Rab ? Thierno Kounta… Tes pères ont brûlé mes pères."),
    ("d", "Thierno Kounta", "Mes pères ont eu tort de brûler. Et moi, j'ai eu tort de te laisser seule vingt ans avec ta rancœur. "
                            "Mais ce que tu portes n'est plus de la rancœur, Sokhna. C'est un pacte. Et il te dévore."),
    ("d", "Sokhna Diaw", "Le Damel m'a pris ma terre, mon nom, mon clan. Le Rab, lui, m'a tout rendu."),
    ("d", "Thierno Kounta", "Il t'a rendu la colère. Regarde tes mains."),
    ("n", "Elle baisse les yeux. Ses doigts sont gris, presque transparents, comme si la pierre de la grotte les avait déjà reprises."),
    ("d", "Sokhna Diaw", "…Je ne sens plus le froid. Je ne sens plus rien depuis longtemps."),
    ("d", "Thierno Kounta", "Alors laisse-moi te le rendre."),
    ("n", "Il ouvre le Livre. Sa voix monte dans la roche, grave, patiente, et les murs la renvoient comme un chant. "
          "Le Rab comprend avant elle. Il hurle."),
    ("d", "Sokhna Diaw", "Non… pas lui… Il est tout ce qui me reste…"),
    ("d", "Thierno Kounta", "Il n'est pas ce qui te reste. Il est ce qui t'a pris le reste."),
    ("n", "Les bougies se couchent une à une. Un cri sans bouche traverse la grotte, puis un silence plus lourd que le bruit."),
    ("d", "Thierno Kounta", "Au nom d'Allah, que ce pacte soit brisé."),
    ("n", "Le sol tremble. Les symboles des Rab s'effacent des murs comme du sable sous l'eau. Sokhna Diaw tombe à genoux, vide, "
          "minuscule, une femme de cinquante ans qui n'a plus rien à venger."),
    ("d", "Sokhna Diaw", "…Dis-leur que ma mère s'appelait Aïssatou. Que c'était notre terre."),
    ("d", "Thierno Kounta", "Je le dirai devant le conseil. Je te le jure sur le Livre."),
]

SCENES["reconciliation_negocie"] = [   # Sans-nom : première partie, avant la demande en mariage éventuelle
    ("n", "Ndéye Fatou franchit le seuil. Elle tient la lettre scellée du Damel contre sa poitrine ; ses doigts tremblent, "
          "mais sa voix ne tremble pas."),
    ("d", "Ndéye Fatou", "Sokhna Diaw. Je suis la fille de l'homme que tu as tué. Je ne viens pas te demander ta vie. Je viens te donner ce qu'on t'a volé."),
    ("d", "Sokhna Diaw", "Une fille de roi qui me parle de justice. Comme c'est commode."),
    ("d", "Ndéye Fatou", "Lis. Pas à haute voix, si tu ne veux pas. Lis."),
    ("n", "Elle déroule la lettre. Le sceau du Damel est brisé. Sokhna ne la prend pas ; elle la regarde, longtemps, "
          "comme on regarde un objet dont on a trop rêvé."),
    ("d", "Ndéye Fatou", "Il avait écrit. Un an avant sa mort. Il reconnaît ton clan, la terre prise, le nom d'Aïssatou. "
                         "Il demande pardon. Il ne l'a jamais envoyée parce qu'il avait peur."),
    ("d", "Sokhna Diaw", "…Peur. Lui qui n'avait jamais peur des autres."),
    ("n", "Tu déposes les trois gris-gris devant elle, l'un après l'autre. Ils retrouvent la lumière de la pierre. "
          "Le Rab, privé de la rancœur qui le nourrissait, se retire de la grotte comme une marée basse."),
    ("n", "Sokhna Diaw baisse enfin les mains. Elle s'agenouille. La lettre tombe sur ses genoux, ouverte."),
    ("d", "Sokhna Diaw", "On ne tue pas une promesse tenue. Je… je ne savais pas qu'il y en avait une."),
]

SCENES["mariage_demande"] = [        # après la demande : réponse de Ndéye
    ("n", "Ndéye Fatou lit la lettre devant le conseil réuni à l'entrée de la grotte, puis te cherche du regard. "
          "Tu as traversé le Cayor avec elle : l'ataya de cette nuit-là, le foulard qu'elle t'a glissé dans la main, "
          "la ruelle où tu n'as pas hésité."),
    ("d", "{nom}", "Je ne suis pas un roi, Ndéye. Je n'ai ni armée, ni lignée. Mais je ne veux pas être ailleurs que là où tu es. "
                   "Veux-tu de moi ?"),
    ("n", "Un silence. Elle regarde la lettre, le conseil, la grotte, toi. Puis elle sourit, cette fois sans fatigue."),
    ("d", "Ndéye Fatou", "Je ne veux pas régner seule. Je l'ai su dès la nuit de l'ataya. Je n'osais pas te le dire."),
    ("n", "Quelqu'un parmi les gardes rit, étouffé, et le rire se propage, soulagé, jusqu'au fond de la grotte. "
          "Même Sokhna Diaw, à genoux, esquisse un sourire, le premier depuis vingt ans."),
    ("d", "Sokhna Diaw", "Vous avez de la chance. Moi, j'ai perdu quelqu'un avant de le lui dire."),
]

SCENES["garde_serment"] = [          # fin 7 de l'héroïne : le serment de sœurs d'armes
    ("n", "Ndéye Fatou lit la lettre devant le conseil réuni à l'entrée de la grotte, puis te cherche du regard. "
          "Tu as traversé le Cayor avec elle : l'ataya de cette nuit-là, le foulard indigo qu'elle t'a glissé dans la main, "
          "la ruelle où tu n'as pas hésité."),
    ("d", "{nom}", "Je n'ai ni lignée, ni armée, Ndéye. Mais le jour où tu régneras, je veux être celle qui tient la porte. "
                   "Prends mon épée."),
    ("n", "Un silence. Elle regarde la lettre, le conseil, la grotte, toi. Puis elle tire de sa ceinture un petit couteau de cérémonie, "
          "s'entaille la paume, et te tend la lame."),
    ("d", "Ndéye Fatou", "Ma mère n'a pas eu de sœur. Mon père n'a pas eu d'armée à lui. Je ne veux pas régner entre des courtisans."),
    ("d", "Ndéye Fatou", "Je te nomme générale de la garde de la Linguère. Si quelqu'un lève la main sur toi, c'est sur moi qu'il la lève."),
    ("n", "Tu prends la lame, tu t'entailles la paume à ton tour, et vos mains se referment, serrées, sur le foulard indigo. "
          "Quelqu'un parmi les gardes frappe le sol de sa lance, puis un autre, puis tous : le bruit roule jusqu'au fond de la grotte."),
    ("d", "Demba Watt", "Je suis Ceddo, je ne jure pas deux fois. Mais je mourrai devant elle avant de la laisser seule. Et devant toi aussi."),
    ("d", "Sokhna Diaw", "Gardez-vous l'une l'autre. Quand ils ont pris mon champ, je n'avais personne."),
]

SCENES["reconciliation_fin"] = [     # Sans-nom sans mariage
    ("n", "Le conseil entre à son tour, les torches basses, et personne ne parle fort. Ndéye Fatou lit la lettre jusqu'au bout, "
          "d'une voix qu'elle contrôle à peine."),
    ("d", "Ndéye Fatou", "Voilà la parole du Damel. Voilà ce qu'il avait écrit, et ce que nous n'avons pas voulu lire."),
    ("n", "Sokhna Diaw est conduite devant le conseil, sans chaînes, sans cris. Aucune goutte de sang ne coule."),
    ("d", "{nom}", "Elle mérite d'être entendue."),
    ("d", "Ndéye Fatou", "Elle le sera. Et nous aussi."),
]

SCENES["ecouter"] = [                # Pacte
    ("n", "Tu poses les trois gris-gris au sol. Les bougies s'éteignent, toutes ensemble, et la grotte n'est plus une grotte : "
          "c'est une bouche immense, ouverte sur la nuit."),
    ("d", "Voix des Rab", "Lat Soukabé avait rompu le pacte des ancêtres. Il avait promis à la terre ce qu'il avait ensuite donné à ses vergers. "
                          "Nous avons réclamé notre dû. Sokhna Diaw n'était que notre main."),
    ("d", "Sokhna Diaw", "Ce n'est pas vrai… je n'étais pas une main… J'avais une mère…"),
    ("d", "Voix des Rab", "Tu avais une mère, enfant. Nous avons pleuré avec toi. Mais c'est nous qui avons rempli ta colère."),
    ("n", "Sokhna tombe à genoux. Elle ne crie plus. Elle écoute, comme on écoute enfin la vérité après une longue maladie."),
    ("d", "Voix des Rab", "{nom}. Tu as refusé trois camps. Tu n'as juré fidélité à personne. C'est pour cela que nous te parlons."),
    ("d", "Voix des Rab", "Rétablis le pacte. Donne-nous une Damel que nous reconnaissons : la fille du roi mort, qui porte son sang et son remords. "
                          "En échange, la terre se tait. Le Cayor mange. Plus aucun roi ne mourra sans raison."),
    ("n", "Tu hésites. Dans ta poitrine, quelque chose d'ancien répond avant ta bouche."),
    ("d", "{nom}", "J'accepte. Mais Sokhna est libérée de vous."),
    ("d", "Voix des Rab", "Elle l'est déjà."),
    ("n", "Sokhna Diaw se tourne vers toi. Elle pleure, enfin, et ses larmes sont les premières à toucher la roche depuis un siècle."),
    ("d", "Sokhna Diaw", "Merci. Même si je ne sais pas si je dois te maudire."),
]

# ══════════════════════════════════════════════════════════════════════════════════════════════════
#  ÉPILOGUES (après le titre de la fin)
# ══════════════════════════════════════════════════════════════════════════════════════════════════
EPILOGUES = {}

EPILOGUES["ceddos"] = [
    ("n", "Trois jours plus tard, les Ceddos se rassemblent sur la place de Mbacké. Ils sont des milliers. Ils ont laissé leurs lances au sol, "
          "pour que chacun voie que personne ne vient en ennemi. Demba Watt se tient au centre, les mains vides."),
    ("n", "Tu t'agenouilles devant eux, et tu jures le serment ceddo : Ngor, jusqu'à la mort. Puis tu déposes la Lame de l'Ancêtre aux pieds de Demba Watt."),
    ("d", "Demba Watt", "Tu as juré de servir, pas de régner. C'est pour cela que je peux te confier ma vie."),
    ("n", "Il lève le poing. Les Ceddos l'acclament : ce n'est pas une lignée qu'ils couronnent, c'est l'épée. Demba Watt est Damel."),
    ("n", "Ndéye Fatou, debout à l'écart sous le porche du palais, regarde la scène sans bouger. La lettre du Damel est restée dans sa main, "
          "intacte, inutile. Quand tu passes devant elle, elle ne te salue pas."),
    ("d", "Ndéye Fatou", "J'aurais pu lui parler, {nom}. Je le voulais. Elle m'aurait écoutée, à la fin. Tu as tué là où je voulais parler.", "combat"),
    ("d", "Ndéye Fatou", "Tu ne m'as pas demandé mon avis. Personne ne me le demande plus, maintenant.", "combat"),
    ("n", "Elle est écartée du palais avant la fin de la semaine. Les Marabouts, accusés d'avoir pactisé avec les Rab, sont chassés de Mbacké. "
          "Les mosquées se vident, les marchés se remplissent d'hommes en armes."),
    ("d", "Thierno Kounta", "Tu as choisi la lance, {nom}. Sache que la lance se retourne toujours contre celui qui la tend. Nous attendrons.", "combat"),
    ("n", "On te nomme capitaine du Damel. Les griots chantent ton nom ; les enfants rejouent la bataille de la grotte avec des bâtons. "
          "Chaque soir, on t'invite à la table des chefs, et chaque soir tu cherches, parmi les convives, un visage qui n'y est pas."),
    ("d", "Demba Watt", "Le Cayor est fort. Il est craint. C'est le prix de la paix, {soldat} : on ne la fabrique pas avec des mots."),
    ("n", "Dans les mosquées, on murmure déjà la guerre qui viendra. Dans la nuit, quelque part, un tambour de griot cesse de jouer."),
]

EPILOGUES["marabouts"] = [
    ("n", "Le jugement a lieu trois jours plus tard, sur la grande place de Mbacké. Sokhna Diaw est amenée, enchaînée, mais sans violence : "
          "plus personne n'a peur d'elle. Thierno Kounta se lève devant le conseil et tient parole."),
    ("d", "Thierno Kounta", "Elle s'appelait Aïssatou, la mère de cette femme. Elle avait un champ, au bord du fleuve. Le Damel le lui a pris. "
                            "Que ceux qui ont ri à l'époque s'en souviennent."),
    ("n", "Il y a un silence. Quelques vieux baissent la tête. La sentence est l'exil sur la terre de ses pères, sous la garde des marabouts. "
          "Elle est vivante, c'est tout ce qu'on lui laisse."),
    ("d", "Thierno Kounta", "La lignée des Damel s'arrête ici. Elle s'est bâtie sur un mensonge, et ce mensonge a tué un roi. "
                            "Le Cayor sera conduit par la loi du Livre, et je le conduirai."),
    ("n", "Personne ne proteste. La peur de l'invisible a laissé les gens las, prêts à obéir à qui promet que cela ne recommencera pas. "
          "Tu reçois la charge de {protecteur} de l'ordre : ta lame sert désormais la sentence des sages."),
    ("n", "À la porte de la place, Demba Watt, les poings serrés, a tout vu. Ses Ceddos sont derrière lui, tendus comme des cordes."),
    ("d", "Demba Watt", "Un roi sans couronne, un marabout sans partage… Le Cayor n'est pas fait pour s'agenouiller. Je ne t'en veux pas, {soldat}. "
                        "Mais un jour, je reviendrai."),
    ("d", "Ndéye Fatou", "Il l'a prise en pitié, lui, la meurtrière de mon père. Et moi ? Il ne m'a même pas regardée. "
                         "Ils ont fait un tribunal de mon deuil.", "sans_combat"),
    ("n", "Le soir, la ville est calme. Il n'y a plus de tambours dans les rues, plus de griots sur les places, seulement la voix des muezzins "
          "et le pas régulier des gardes. Tu marches seul{e} sur les remparts."),
    ("n", "Tu as gagné la paix. Elle sent l'encens et l'obéissance, et chacun, à Mbacké, a appris à baisser un peu la voix."),
    ("p", "Tu as brisé le pacte. Il fallait peut-être le briser. Mais plus personne, au Cayor, n'aura le droit de rêver autrement."),
]

EPILOGUES["sans_nom"] = [
    ("n", "Ndéye Fatou est proclamée Linguère devant le conseil réuni. Le trône reste vide : elle gouverne en régente, au nom d'un roi mort "
          "dont elle porte désormais, noir sur blanc, le repentir."),
    ("n", "Sokhna Diaw est condamnée sans qu'une goutte de sang ne coule : la terre de sa mère lui est rendue, le nom d'Aïssatou gravé "
          "sur la pierre du puits de Mbacké. Elle y vit seule, entourée de vieilles femmes qui lui apportent du lait caillé et ne lui parlent pas."),
    ("d", "Ndéye Fatou", "Tu es mon bras droit, {nom}. Mais je te demande une chose : ne me demande jamais de choisir entre la loi et mon père."),
    ("d", "Ndéye Fatou", "Tu as posé ton épée, quand tu pouvais la tirer. Je n'oublierai pas ce que cela signifie.", "sans_combat"),
    ("n", "Les Ceddos grondent. Les Marabouts réclament leur part. Ni armée, ni clergé derrière vous : votre pouvoir ne tient qu'à la vérité, "
          "et la vérité est lente."),
    ("d", "Demba Watt", "Une Linguère sans épée, une loi sans poing… Je vous laisse un an. Ensuite, nous reparlerons du Cayor."),
    ("n", "Un soir de pluie, vous vous retrouvez sur la terrasse du palais, Ndéye et toi, devant une théière d'ataya refroidie."),
    ("d", "Ndéye Fatou", "Tu crois qu'il m'aurait aimée, mon père, s'il avait osé envoyer la lettre ?"),
    ("d", "{nom}", "Je crois qu'il a aimé ce qu'il n'a pas su dire. C'est peut-être la même chose."),
    ("p", "Le Cayor respire. Il ne dort pas."),
]

EPILOGUES["pacte"] = [
    ("n", "Ndéye Fatou est couronnée à l'aube, dans la grotte même, devant vingt témoins qui n'oseront jamais raconter ce qu'ils y ont vu. "
          "Les murs murmurent son nom ; les bougies, d'elles-mêmes, se rallument."),
    ("d", "Ndéye Fatou", "Je ne comprends pas ce qu'ils attendent de moi. Ils ne me parlent pas, et pourtant je les entends."),
    ("d", "{nom}", "Ils attendent que tu régnes comme si chaque décision pesait sur la terre elle-même. Parce que c'est vrai."),
    ("n", "Sokhna Diaw, libérée de leur emprise, quitte la grotte à pied, sans escorte. On la voit une dernière fois sur la route de Thiès, "
          "marchant vers l'est. Elle ne se retourne pas. Dans sa main, un seul cauri."),
    ("n", "Les récoltes sont abondantes cette année-là, et la suivante. Les puits ne tarissent pas. Les fièvres reculent. "
          "Nul ne sait pourquoi le Cayor prospère, et Ndéye Fatou garde le secret comme on garde une dette."),
    ("n", "Tu es nommé{e} {Gardien} du pacte. Tu ne quitteras plus jamais le Cayor : à chaque fois que tu franchis la frontière, "
          "une soif étrange te prend la gorge, et tu rentres. Les Rab sont ton serment — et tu es le leur."),
    ("d", "Voix des Rab", "Nous ne t'avons pas pris. Nous t'avons reconnu."),
    ("p", "Le Cayor prospère. Quelque part, une terre se tait, et personne ne demande pourquoi."),
]

EPILOGUES["seul"] = [
    ("n", "Le conseil se réunit dans la nuit, à la hâte, comme on réunit des hommes autour d'un cadavre. Personne ne veut décider, "
          "et quelqu'un doit le faire. Les regards se tournent vers toi."),
    ("d", "Conseil de Mbacké", "C'est toi qui as démasqué la meurtrière. Tu n'as pas de faction, pas de dette, pas de serment. "
                               "Tu es {le_seul} à qui personne ne peut rien reprocher."),
    ("n", "Tu gardes la lettre scellée du Damel ; sans preuve, Ndéye Fatou ne peut rien contre toi. Tu es acclamé{e} Damel."),
    ("n", "La nuit même, tu dors mal. Tu changes de chambre trois fois avant l'aube. Un Damel seul n'a ni armée, ni clergé, ni réseau, "
          "et chaque ombre, dans les couloirs, ressemble à une main qui cherche ta gorge."),
    ("d", "Ndéye Fatou", "Tu as gardé la lettre. Je sais ce qu'elle dit, {nom}. Je sais ce qu'il aurait voulu. Tu m'as volé mon père une seconde fois.", "combat"),
    ("d", "Ndéye Fatou", "Tu aurais pu me parler. Tu as préféré la lame. Je ne l'oublierai pas.", "combat"),
    ("n", "Ndéye Fatou, tenue à l'écart, devient ton ennemie. Elle ne lève pas d'armée : elle écrit, elle parle, elle attend. Mbacké l'écoute.", "sans_combat"),
    ("n", "Samba Laobé a quitté la ville à l'aube. Sa maison est fermée, son tambour parti avec lui. Aucun griot ne chante plus ton nom : "
          "on ne chante pas quelqu'un que personne ne suit.", "samba"),
    ("n", "Le Rab que tu as réduit au silence n'a pas pardonné. Chaque nuit, tu l'entends gratter sous le sol de ta chambre, "
          "faible, patient. Tu dors avec ton arme à portée de la main."),
    ("d", "{nom}", "J'ai gagné. J'ai gagné, et il n'y a personne à qui le dire."),
    ("p", "Tu as gardé la vérité, et il n'y avait personne à qui la dire."),
]

EPILOGUES["mains_vides"] = [
    ("n", "Le conseil te désigne Damel dans la nuit — pour quelques jours, le temps d'un deuil. Tu dors dans la chambre du roi mort, "
          "sous un baldaquin qui sent la cire. Personne ne t'a donné la clé de la salle des archives."),
    ("n", "Puis Ndéye Fatou paraît à l'aube, la lettre scellée du Damel à la main : la volonté du roi mort, noir sur blanc. "
          "Elle n'élève pas la voix. Elle n'en a pas besoin."),
    ("d", "Ndéye Fatou", "Je n'ai pas demandé cette couronne. Je ne la voulais pas. Mais mon père avait écrit. Et tu n'avais rien."),
    ("n", "Le conseil se retourne ; la garde, lasse, ne bouge pas. Tu es dépouillé{e} du titre avant d'avoir porté la couronne."),
    ("d", "Ndéye Fatou", "Tu as tué pour moi, {nom}. Je ne te l'avais pas demandé. J'aurais voulu parler à Sokhna, la regarder, comprendre. "
                         "Tu m'as laissé un cadavre et une couronne.", "combat"),
    ("n", "Samba Laobé est parti avant l'aube. Il n'a pas laissé de message. Sa maison, au fond de l'impasse, a la porte ouverte et les murs nus.", "samba"),
    ("n", "Ibou, libéré, te regarde partir de loin, la main levée. Il est le seul à t'adresser ce geste.", "ibou"),
    ("n", "Tu quittes Mbacké avant l'aube, avec ta victoire — et rien dedans. Personne ne ferme la porte derrière toi. "
          "Il n'y a pas de cérémonie, pas de remerciement, pas même d'insulte."),
    ("p", "Une victoire sans preuve se laisse reprendre par la première main qui ouvre la bonne porte."),
]

EPILOGUES["mariage"] = [
    ("n", "Le conseil, qui ne peut contester la lettre, s'incline. Le Cayor a un Damel et une Linguère. Quarante jours de fête, de tambours, "
          "d'ataya versé sur toutes les places. Les griots composent vingt chants différents sur la nuit de la grotte, et chacun la raconte autrement."),
    ("n", "Les premiers temps, on jase : un soldat sans sang royal épouse la fille du roi. Puis, quand vous refusez le premier tribut, "
          "quand vous ouvrez les greniers pendant la sécheresse, les langues se taisent."),
    ("d", "Ndéye Fatou", "J'avais peur de régner. J'ai appris une chose : on n'a pas peur à deux."),
    ("d", "Demba Watt", "Un Damel et une Linguère… Je n'aurais pas parié sur ce mariage. Mais j'ai vu ta lame trembler, une fois, le jour où tu as vu Ndéye "
                        "blessée. Je sais reconnaître quelqu'un que quelque chose retient."),
    ("n", "La paix est fragile ; elle tient à deux. Chaque soir, vous retrouvez la terrasse, l'ataya, le foulard noué sur ta main. "
          "Elle sait ce que tu as fait, et elle sait aussi ce que tu n'as pas fait."),
    ("d", "Ndéye Fatou", "Tu aurais pu tuer Sokhna. Tu ne l'as pas fait. C'est ce qui m'a décidée.", "sans_combat"),
    ("n", "Un jour, tu retrouves, dans la fosse commune du cimetière de Mbacké, une pierre plate où quelqu'un a gravé, d'une main maladroite : "
          "AÏSSATOU. Le nom est neuf. Tu ne demandes pas qui l'a gravé."),
    ("p", "Le Cayor respire. Il ne dort pas."),
]

EPILOGUES["garde"] = [
    ("n", "Le conseil, qui ne peut contester la lettre, s'incline. Le Cayor a une Linguère et une générale de sa garde. Quarante jours de fête, "
          "de tambours, d'ataya versé sur toutes les places. Les griots composent vingt chants sur la nuit de la grotte, et aucun ne la raconte pareil."),
    ("n", "Les premiers temps, on jase : une femme sans sang royal à la tête de la garde de la Linguère. Puis, quand vous refusez le premier tribut, "
          "quand vous ouvrez les greniers pendant la sécheresse, les langues se taisent."),
    ("n", "Le foulard indigo est taillé en quatre. Un quart reste à ton poignet ; les trois autres deviennent les fanions de la garde, "
          "et on dit dans les casernes qu'il porte chance à ceux qui jurent devant lui."),
    ("d", "Ndéye Fatou", "J'avais peur de régner. J'ai appris une chose : on ne règne pas seule quand quelqu'un tient la porte."),
    ("d", "Demba Watt", "Une Linguère et sa générale… Les Ceddos grondent, je ne te le cache pas. Mais ils t'ont vue tenir la ruelle. "
                        "Ils ne grondent pas fort."),
    ("n", "La paix est fragile ; elle tient à deux. Chaque nuit, tu fais le tour des remparts avant de retrouver la terrasse et l'ataya de Ndéye. "
          "Elle sait ce que tu as fait, et elle sait aussi ce que tu n'as pas fait."),
    ("d", "Ndéye Fatou", "Tu aurais pu tuer Sokhna. Tu ne l'as pas fait. C'est ce qui m'a décidée.", "sans_combat"),
    ("n", "Un jour, tu retrouves, dans la fosse commune du cimetière de Mbacké, une pierre plate où quelqu'un a gravé, d'une main maladroite : "
          "AÏSSATOU. Le nom est neuf. Tu ne demandes pas qui l'a gravé."),
    ("p", "Le Cayor respire. Il ne dort pas."),
]
