# -*- coding: utf-8 -*-
"""Tous les textes des combats : capacités des classes, techniques des boss, annonces, dialogues.

Rien ici ne calcule quoi que ce soit : combat.py choisit le moment, ce module fournit les mots.
Les mots wolof (Dogal, Aar, Tëj, Lëndëm, Moytu…) sont à faire valider par un locuteur.
"""

# ── Capacités de classe ─────────────────────────────────────────────────────────────────────────
# Guerriers : une action narrée. Incantations (Marabout, Borom Xam-Xam, Griot) : une parole, puis le nom.
NARRATION = {
    "dagg":     "DAGG ! D'un seul geste net, tu tailles l'ennemi de l'épaule à la hanche !",
    "rey":      "REY ! Tu ne retiens plus rien : ce coup est fait pour tuer !",
    "gaañ":     "GAAÑ ! Ton poing part comme un bélier.",
    "mbott":    "MBOTT ! Tu saisis ton adversaire et le projettes au sol !",
    "simb":     "SIMB ! Tel un lion, tu bondis sur ta proie sans un bruit !",
    "khirou":   "KHIROU ! Tu rugis comme le gaynde : la peur saisit l'ennemi.",
    "khirou_esprit": "KHIROU ! Tu rugis… mais les esprits ne craignent pas un rugissement.",
    "door":     "DOOR ! Tu frappes comme on bat le fer : un seul coup, de toute ta force !",
    "weñ":      "WEÑ ! Tu resserres ta prise, tu sens le métal vibrer comme sur l'enclume : ton arme pèsera plus lourd à chaque coup.",
    "moytu":    "MOYTU ! Tu plies les genoux, l'œil rivé sur chaque geste de ton adversaire : le prochain coup ne te touchera pas.",
    "loxo-weñ": "LOXO-WEÑ ! Tu serres les poings jusqu'à les sentir durcir comme le fer : chaque coup pèsera plus lourd.",
}

INCANTATIONS = {     # (parole, nom de la technique)
    "safara_soin":   ("Au nom du Très-Haut, Celui qui guérit et qui apaise : que cette eau bénie referme mes plaies !", "SAFARA"),
    "safara_rab":    ("Par le Nom que les rabs redoutent, que cette eau bénie vous consume, vous qui hantez les eaux et les nuits !", "SAFARA"),
    "safara_sokhna": ("Par le Nom du Très-Haut, Celui qui voit ce qui se cache : ombre qui la tiens captive, lâche ta proie ou brûle sous l'eau sainte !", "SAFARA"),
    "ñaan":   ("Seigneur, Maître des mondes, étends ton voile sur ton serviteur : que nul fer ni nul souffle mauvais ne franchisse ta protection !", "ÑAAN"),
    "garab":  ("Par la racine et par la feuille, par la sève que les anciens m'ont confiée : que le mal quitte ce corps !", "GARAB"),
    "setlou": ("Par la calebasse percée et le fleuve qui s'enfuit : que ta force coule hors de toi comme l'eau d'entre les doigts !", "SETLOU"),
    "tagg":   ("Je chante mon nom et mes aïeux s'en souviennent : le sang des braves ne s'éteint pas !", "TAGG"),
    "xas":    ("Tout ton lignage rougit de toi, et jusqu'aux enfants de ton village savent ta honte !", "XAS"),
}

PASSIFS = {
    "ngor":    "NGOR ! L'honneur du Ceddo refuse de plier : mourir debout vaut mieux que reculer !",
    "jambaar": "JÀMBAAR ! Le courage du lion guide ton bras.",
    "degher":  "DËGËR ! Tes mains de forgeron ont connu pire : le coup glisse sur toi.",
    "baraka":  "BARAKA ! La bénédiction du Très-Haut rend ton soin plus fort.",
}

# ── Techniques des boss : (parole ou narration, nom, description) ───────────────────────────────
# parole=True : entre guillemets, dite par le boss ; False : narrée (les rabs ne parlent pas).
TECHNIQUES = {
    "dogal":    ("La Guilde a rendu sa sentence : ta vie s'arrête ici !", "Dogal", "La sentence", True),
    "poson":    ("Cette lame boit le venin de la Guilde : il est déjà dans ta chair !", "Poson", "Le venin", True),
    "aar":      ("Esprits de mes pères, couvrez-moi de votre ombre !", "Aar", "Le voile des ancêtres", True),
    "tej":      ("Ce qui s'ouvre, je le referme : ta première force m'est interdite !", "Tëj", "Le sceau", True),
    "ndepp":    ("Le fleuve se referme sur tes chevilles, monte le long de tes jambes, entre dans ta bouche…",
                 "Ndëpp", "L'emprise du fleuve", False),
    "lendem":   ("Une ombre te couvre les yeux, plus noire que la nuit sans lune.", "Lëndëm", "Les ténèbres", False),
    "woote":    ("Un hurlement déchire la nuit : un loup surgit du taillis à son appel.", "Woote", "L'appel de la meute", False),
    "feyu":     ("Demba se fait léger comme l'air : le prochain coup que tu lui porteras te sera rendu.",
                 "Feyu", "L'esquive qui riposte", False),
    "duma":     ("Le Loup-Garou s'écroule… puis se redresse en grondant : « DUMA DEE ! » (je ne mourrai pas)",
                 "Duma dee", "Le refus de mourir", False),
    "deret":    ("Sang des vivants, sang des morts, entends ma voix : tourne-toi contre celui qui te porte !",
                 "Deret", "Malédiction du sang", True),
    "tang_xol": ("Vous voulez ma colère ? Alors goûtez-la !", "Tàng-xol", "La rage", True),
}

# ── Annonces (un tour avant) : (ce qu'on voit, ce qu'on sent venir) ─────────────────────────────
ANNONCES = {
    "executeur_guilde": ("Malal lève sa lame, le regard fixé sur ta gorge… il prépare DOGAL.",
                         "Celui qui chancelle ne se relèvera pas."),
    "duel_demba":       ("Demba ralentit son souffle, ses pieds glissent sans bruit sur le sol… il prépare FEYU.",
                         "Un coup mal placé te sera rendu."),
    "gardien_coffre":   ("Maodo Ka embrasse son gris-gris, les perles se mettent à luire… il prépare AAR.",
                         "Quelque chose se dresse entre vous."),
    "rab_fleuve":       ("L'eau se tait. Plus un clapotis. Tu sens quelque chose te saisir les chevilles… Mbayang prépare NDËPP.",
                         "Ton corps ne t'appartiendra bientôt plus."),
    "loup_garou":       ("Le Loup-Garou lève le museau vers la lune : tout le taillis retient son souffle… il prépare WOOTE.",
                         "Des yeux brillent dans l'ombre."),
    "rab_bu_nuul":      ("Les ombres se tendent vers toi comme des mains… Rab bu Ñuul prépare LËNDËM.",
                         "Tes membres se font lourds."),
    "sokhna_diaw_boss": ("Sokhna Diaw lève lentement les mains, le sang pulse dans ses veines… elle prépare DERET.",
                         "Elle ne vise pas ta chair, mais ton sang."),
}

# ── Gardien : le bouclier se brise (alternance, jamais deux fois la même d'affilée) ──────────────
BOUCLIER_BRISE = [
    "Mon sceau ! Tu oses déchirer ce que les anciens ont tissé !",
    "Impossible… le voile des pères ne cède jamais !",
    "Les ancêtres me tournent le dos…",
    "Tu brises le voile, mais pas ma garde !",
    "Encore ! Je le refermerai autant de fois qu'il faudra.",
    "Le fer d'un impie… les pères sont en colère !",
]

# ── Sokhna rappelle Rab bu Ñuul (3 incantations en rotation) ────────────────────────────────────
APPEL_RAB = [
    "Ombre sans visage, toi qui dors dans la pierre et bois la lumière des vivants : éveille-toi ! Rab bu Ñuul… viens !",
    "Par le sang de mes pères et la nuit qui m'obéit : Rab bu Ñuul, sors de ton sommeil et dévore-les !",
    "Ce que le jour refuse, la nuit me le donne : Rab bu Ñuul, mon ombre, mon bouclier… viens !",
]

# ── Dialogues de combat ─────────────────────────────────────────────────────────────────────────
# Un événement = liste de (qui, texte). qui = nom du locuteur ; None = narration.
# Un événement peut être un dict de variantes : demba / marabouts / sans_nom / seul.
DIALOGUES = {
    "bandit_embuscade": {                              # embuscade contre Ndéye Fatou (forêt) : trois hommes à la fois
        "debut": [("Bandit", "Un soldat, tout seul ! Vous avez entendu, les gars ? Il croit qu'il peut nous arrêter."),
                  ("{nom}", "Je ne crois rien. Passez d'abord par moi."),
                  (None, "Ndéye Fatou recule d'un pas, le dos contre le tronc, sa branche cassée serrée à deux mains. "
                         "Elle ne te quitte pas des yeux.")],
        "50":    [("Ndéye Fatou", "Sur ta gauche !"),
                  ("Bandit", "Finissez-la d'abord ! Celle-là vaut plus que dix soldats !"),
                  (None, "Les deux autres resserrent le cercle autour de vous. Personne ne fuit.")],
    },
    "sbire_embuscade": {                               # embuscade contre Ndéye Fatou (ville) : trois hommes de la Guilde
        "debut": [("Sbire de la Guilde", "La Guilde a payé pour elle seule. Toi, tu n'étais pas prévu : tant pis pour toi."),
                  ("{nom}", "Alors elle a payé trop peu. Passez d'abord par moi."),
                  (None, "Ndéye Fatou, acculée au mur de la ruelle, reprend son souffle. Elle ne crie plus.")],
        "50":    [("Ndéye Fatou", "Attention, il tient un couteau !"),
                  ("Sbire de la Guilde", "Plus vite ! Si le guet arrive, on ne touchera rien !"),
                  (None, "Le couteau siffle contre ton épaule. Ndéye plaque une main sur sa bouche, mais ne détourne pas le regard.")],
    },
    "executeur_guilde": {
        "debut":  [("Malal", "La Guilde a un nom pour chaque homme. Le tien vient d'être gravé sur ma lame.")],
        "50":     [("Malal", "Tu te bats bien. Dommage : la Guilde paie pour des cadavres.")],
        "releve": [("Malal", "Tu crois m'avoir fini ? La Guilde ne meurt pas.")],
        "mort":   [("Malal", "…La Guilde… n'oublie jamais…")],
    },
    "duel_demba": {
        "debut": [("Demba Watt", "Pas d'arme, pas de témoin : toi, moi et notre honneur. Montre-moi ce que vaut un homme du Cayor !")],
        "50":    [("Demba Watt", "Tu as du cœur. Encore !")],
    },
    "gardien_coffre": {
        "debut": [("Maodo Ka", "Le coffre ne s'ouvre qu'à celui que les ancêtres ont jugé. Tu n'es pas de ceux-là.")],
        "50":    [("Maodo Ka", "Mes pères me protègent. Ton fer n'est qu'un souffle de vent !")],
        "mort":  [("Maodo Ka", "Les pères… m'ont abandonné…")],
    },
    "rab_fleuve": {
        "debut": [(None, "L'eau s'immobilise, noire comme un miroir. Quelque chose t'observe depuis le fond.")],
        "50":    [(None, "Le fleuve gronde. Les rives tremblent.")],
        "mort":  [(None, "L'eau se retire en un long soupir. Le fleuve retrouve son murmure.")],
    },
    "loup_garou": {
        "debut": [(None, "Sous la lune, l'homme a disparu : il ne reste que la bête.")],
        "50":    [(None, "Le loup halète, la gueule écumante, les yeux fous.")],
        "mort":  [(None, "Le loup s'effondre. Sous la fourrure, un visage d'homme, enfin en paix.")],
    },
    "rab_bu_nuul": {
        "mort":  [(None, "L'ombre se déchire en un cri muet.")],
    },
    "sokhna_diaw_boss": {
        "debut": {
            "demba": [("Demba Watt", "Ce n'est pas la première fois que ton sang goûte à la terre du Cayor, Sokhna. Ce sera la dernière."),
                      ("Sokhna Diaw", "Demba Watt… le chien des Ceddos, fidèle jusqu'à la tombe.")],
            "marabouts": [("Sokhna Diaw", "Un marabout… Tu portes les versets du Très-Haut comme un bouclier de paille. "
                                     "Ici, ces mots ne brûleront que ta langue !")],
            "sans_nom": [("Sokhna Diaw", "Les Sans-nom… les oubliés, les sans-père, les sans-terre. Même eux se dressent contre moi ? "
                                    "Alors le Cayor est plus malade que je le croyais.")],
            "seul": [("Sokhna Diaw", "Seul devant Sokhna Diaw ? Le courage a un goût amer, étranger. Tu en connaîtras bientôt la fin.")],
        },
        "rab_mort": [("Sokhna Diaw", "Mon rab… Tu me le paieras !")],
        "75":  [("Sokhna Diaw", "Tu saignes mon sol, et tu crois déjà tenir la victoire ?")],
        "50":  [("Sokhna Diaw", "Les anciens m'avaient prévenue : le Cayor engendre des têtus. Voyons ton sang.")],
        "25":  [("Sokhna Diaw", "Non… pas ici… pas devant ces gens !")],
        "demba_tombe": [("Sokhna Diaw", "Voilà ton chien couché. Seras-tu le prochain ?"),
                        ("Demba Watt", "Je ne suis… pas fini. Ngor.")],
        "mort": {
            "demba": [("Sokhna Diaw", "Le Cayor… ne se laissera pas… tenir…"), ("Demba Watt", "C'est fini, Sokhna.")],
            "seul":  [("Sokhna Diaw", "Le Cayor… ne se laissera pas… tenir…")],
        },
    },
}

# ── Demba, allié ────────────────────────────────────────────────────────────────────────────────
DEMBA = {
    "jàpp":       "Demba saisit {cible} à bras-le-corps : {pron} ne peut plus bouger.",
    "feyu":       "Demba glisse hors de portée, les poings prêts : le prochain coup, il le rendra.",
    "feyu_riposte": "Demba esquive et riposte : {n} {deg} à {cible}. (Feyu)",
    "bokk":       "Demba et toi frappez d'un seul élan : le coup de deux hommes s'abat sur {cible} : {n} {deg}.",
    "du_la_laal": "Demba se jette entre {agresseur} et toi, et encaisse le coup.",
    "frappe":     "Demba frappe {cible} : {n} {deg}.",
    "soin_ok":    "Tu lui tends la potion. Demba la boit d'un trait : « Je te dois une vie, frère. »",
    "soin_refus": "Demba : « Garde-la pour toi, frère. Je tiens encore. »",
    "soin_quota": "Demba repousse ta main : « Tu m'as déjà soigné. Ménage tes forces. »",
    "relever":    "Demba se redresse, essoufflé : « Ce n'est pas fini. »",
}

# ── Duel d'honneur avec Demba : la fin (Ngor) ──────────────────────────────────────────────────
# Techniques de Demba (allié) : (réplique, nom, description) — carte : réplique, titre espacé, narration
DEMBA_TECH = {
    "jàpp":       ("Reste là !", "Jàpp", "L'étreinte"),
    "feyu":       ("Frappe-moi, si tu l'oses !", "Feyu", "L'esquive"),
    "du_la_laal": ("DU LA LAAL ! Pas lui !", "Du la laal", "Le bouclier"),
    "bokk":       ("Ensemble, Ceddo ! Un seul élan, une seule lance !", "Bokk", "Le coup à deux"),
}

# Avertissement avant l'Appel de l'ombre (pas un ▲ ATTENTION : ce n'est pas un coup)
AVERTISSEMENT_APPEL = "Sokhna Diaw recule d'un pas, ses lèvres murmurent dans une langue morte…"

# Le loup appelé s'enfuit quand le Loup-Garou tombe
LOUP_FUIT = "Le loup appelé gémit, la queue basse, et s'enfuit dans les fourrés."

# Ta défaite : (voix, locuteur ou None, réplique ou narration, narration de fin)
DEFAITES = {
    "executeur_guilde": ("voix_malal_hmm", "Malal",
                         "Tu as reçu ta sentence. La Guilde t'avait nommé : désormais, ce nom est rayé.", None),
    "gardien_coffre":   ("voix_maodo_souffle", "Maodo Ka",
                         "Le coffre garde son secret. Que les ancêtres te jugent.", None),
    "rab_fleuve":       ("voix_rab", "Mbayang", "Reste avec moi… dans le fleuve.",
                         "L'eau se referme sur toi, sans un bruit."),
    "loup_garou":       ("loup_hurlement", None,
                         "Le hurlement s'éteint dans ta tête. Il ne reste que la lune.", None),
    "duel_demba":       ("voix_demba_hmph", "Demba Watt",
                         "Relève-toi, Ceddo. Reviens quand ton cœur sera prêt.", None),
}
CHUTE_JOUEUR = "Tes jambes cèdent. Le sol vient à ta rencontre."
SOKHNA_DEFAITE_SEUL = ("Voilà ce que vaut le fer des Ceddos contre le sang du Cayor. Tu croyais porter la lumière ? "
                       "Les ancêtres m'ont donné la nuit, et la nuit ne perd jamais. Dors, têtu : le sanctuaire "
                       "garde les siens… et il gardera ton nom.")
SOKHNA_DEFAITE_DEMBA = ("Et toi, chien des Ceddos, tu verras tomber ton compagnon avant de rejoindre la terre. "
                        "Le Cayor m'appartient. Dormez, têtus : nul ne m'a jamais défiée deux fois.")
DEMBA_DEFAITE_SOKHNA = "Ceddo ! … Non…"

NGOR_VICTOIRE = ("Demba pose un genou, essuie sa lèvre et sourit : « Ce coup, je l'ai senti jusqu'aux ancêtres. "
                 "Le duel est à toi, Ceddo. Ngor. »")
NGOR_DEFAITE = "Demba baisse les poings : « Un Ceddo ne frappe pas un homme à terre. Relève-toi, on se mesurera encore. »"

# ── Alioune parle de Mbayang (dialogue hors combat) ────────────────────────────────────────────
ALIOUNE_MBAYANG = [
    "On l'appelle Mbayang. Les anciens disent qu'elle était là avant le premier village. "
    "Nous ne jetons jamais un filet sans lui laisser un peu de poisson sur la rive.",
    "Ceux qui l'oublient la sentent, la nuit. Une main froide aux chevilles, et le fleuve qui monte… "
    "Ceux-là ne reviennent pas toujours.",
    "Si tu vas là-bas, ne lui tourne jamais le dos.",
]


# ── Le joueur réagit (narration à la 2e personne, jamais de réplique à sa place) ───────────────
REACTION_ANNONCE = "Tu serres ton arme : quelque chose va s'abattre sur toi."
REACTION_VOILE = "Le voile se déchire sous ton coup : la voie est ouverte."
REACTION_RAGE = "Un frisson te traverse : ce qui se tient devant toi n'est plus tout à fait humain."
REACTION_DEMBA_TOMBE = "Tu vois Demba s'effondrer : il ne faut pas rester seul."
REACTION_VICTOIRE = "Tu reprends ton souffle. Le silence retombe."
REACTION_VICTOIRE_SOKHNA = "Tu reprends ton souffle. Le silence retombe sur le sanctuaire."
EFFET_DERET = "Ton propre sang se retourne contre toi."

# Technique préparée par chaque boss (affichée dans la barre de l'ennemi)
PREPARE = {"executeur_guilde": "DOGAL", "duel_demba": "FEYU", "gardien_coffre": "AAR", "rab_fleuve": "NDËPP",
           "loup_garou": "WOOTE", "rab_bu_nuul": "LËNDËM", "sokhna_diaw_boss": "DERET"}


# ── Fuite ────────────────────────────────────────────────────────────────────────────────────
# Quand tu tentes de fuir un boss : sa réplique (qui, texte), dite avant le jet de fuite.
FUITE_TENTATIVE = {
    "executeur_guilde": ("Malal", "Fuir ? La Guilde a un nom pour chaque homme, et le tien est déjà gravé sur ma lame. "
                                  "Personne ne quitte la Guilde, Ceddo : on y entre vivant, on en sort en silence."),
    "gardien_coffre":   ("Maodo Ka", "Fuir ? Le sceau que je porte garde ce lieu depuis plus longtemps que ta lignée. "
                                     "Ce qui entre ici ne ressort que si le coffre y consent."),
    "rab_fleuve":       ("Mbayang", "Le fleuve ne lâche pas ce qu'il a goûté. Cours, si tu veux : l'eau est déjà dans tes pas, "
                                    "et elle est patiente."),
    "duel_demba":       ("Demba Watt", "On ne tourne pas le dos à un duel d'honneur, Ceddo. Reste. Si tu dois tomber, tombe en face."),
    "sokhna_diaw_boss": ("Sokhna Diaw", "Où irais-tu, petit ? Les murs de ce sanctuaire ont déjà bu le sang de ceux qui voulaient partir. "
                                        "Tu es venu jusqu'ici : finis ce que tu as commencé."),
    "rab_bu_nuul":      (None, "L'ombre se referme autour de toi : on n'échappe pas aux ténèbres."),
    "loup_garou":       (None, "Le loup montre les crocs : sous la lune, on n'échappe pas à la meute."),
}

# Quand ta fuite réussit contre un ennemi ordinaire : sa réplique (qui ou None, texte), puis ta ligne.
FUITE_REUSSIE = {
    "bandit":            ("{nom}", "Cours, mouton ! Le chemin te connaît, lui !"),
    "sbire_guilde":      ("{nom}", "La Guilde n'oublie pas les fuyards."),
    "homme_main_guilde": ("{nom}", "La Guilde n'oublie pas les fuyards."),
    "soldat_ronde":      ("{nom}", "Déserteur ! Le Commandant Ibrahima entendra parler de ta fuite."),
    "garde_palais":      ("{nom}", "Déserteur ! Le Commandant Ibrahima entendra parler de ta fuite."),
    "cultiste":          ("{nom}", "Fuis… la nuit finira par te retrouver."),
    "rab_mauvais":       ("{nom}", "Le rab rit dans ton dos : les eaux te rappelleront."),
}
FUITE_REUSSIE_ANIMAL = "La bête te suit du regard, mais ne te poursuit pas."
FUITE_REUSSIE_TOI = "Tu cours sans te retourner."


# ── Le duel de Demba se joue en ville : la foule regarde ─────────────────────────────────────
FOULE = {
    "debut": [
        "Le bruit court : un duel d'honneur ! Les marchands lâchent leurs étals, les enfants grimpent sur les murets, "
        "et un cercle de curieux se referme autour de vous. Quelqu'un frappe un rythme sur une calebasse.",
        "En un instant la place s'emplit : griots, porteurs d'eau, guerriers et commères font cercle. "
        "Tous savent qui est Demba Watt ; personne ne sait encore qui tu es.",
    ],
    "demba": [
        "La foule s'enjaille : « Demba ! Demba ! » Les tambours s'emballent, les femmes lancent des you-yous. Chez lui, le chef des Ceddos règne.",
        "Un grand cri monte du cercle : « Montre-lui, Demba ! » On tape dans les mains, on bat la mesure du pied.",
        "Les Ceddos massés au premier rang rugissent d'orgueil : leur chef tient la place, et chacun le sait.",
    ],
    "joueur": [
        "Un « Oooh ! » stupéfait parcourt la foule. Personne n'imaginait qu'un inconnu tiendrait tête à Demba Watt.",
        "Le cercle se tait, bouche bée. Les tambours hésitent, puis se taisent : on n'a jamais vu Demba reculer.",
        "Des murmures incrédules : « Qui est cet homme ? » Les vieux hochent la tête, les jeunes retiennent leur souffle.",
    ],
    "chant": [
        "Le cercle scande en rythme, tous les poings levés : l'honneur du Cayor se joue sur cette place !",
        "La foule frappe dans les mains, la place entière vibre au rythme des tambours.",
    ],
    "fin_demba": [
        "La foule explose en acclamations : Demba a tenu son rang. On le porte presque en triomphe.",
    ],
    "fin_joueur": [
        "Un silence stupéfait… puis la foule éclate : on n'a jamais vu cela ! Ton nom court déjà de bouche en bouche.",
    ],
}
