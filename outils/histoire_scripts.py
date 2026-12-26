"""Scripts d'histoire : une fin = une suite de scènes jouées dans le vrai moteur du jeu.

Une scène = titre, acte, origine (qui / quoi la déclenche), entre-temps (ce qui s'est passé pour en arriver là),
étapes (« aller » zone, « etat » ajustement silencieux, « cmd » commande réelle + répliques voulues + réponses O/N)
et objectifs (conditions du jeu) à remplir avant de passer à la scène suivante.

Répliques voulues : un morceau du texte de l'option (sans accents ni majuscules), ou ("relation", "Allié") pour poser
les questions du palier jusqu'à ce que la relation atteigne ce niveau. La discussion se ferme (« Ma gui dem »)
quand plus rien de voulu n'est proposé.
"""


def preparer_etat(p, ctx):
    """Départ de l'histoire : le personnage est dans le palais, premier jour."""
    import banc_histoire as H
    if H.AUTO:                                    # tests sans clavier : de quoi traverser les combats
        p.pv_max = p.pv = 999


def _niveau(pv):
    """« Au niveau de l'ennemi » : PV du personnage pour le prochain combat (comme la campagne : 1,5 × PV de l'ennemi)."""
    def f(p, ctx):
        p.pv_max = p.pv = max(p.pv_max, pv)
    return ("etat", f)


def _donner(*cles):
    def f(p, ctx):
        for c in cles:
            ctx[1].ajouter(c)
    return ("etat", f)


def _donner_or(n):
    def f(p, ctx):
        p.or_pieces += n
    return ("etat", f)


def S(acte, titre, origine, entre, etapes, objectifs, bilan=None, essais=3):
    return dict(acte=acte, titre=titre, origine=origine, entre=entre, etapes=etapes,
                objectifs=objectifs, bilan=bilan, essais=essais)


def cmd(c, voulus=(), reponses=()):
    return ("cmd", c, list(voulus), list(reponses))


def aller(z):
    return ("aller", z)


# ═════════════════════════════════════════════════════════════════════════════════════════════
def acte1_commun():
    A1 = "ACTE 1 · L'ENQUÊTE"
    return [
        S(A1, "Le Commandant",
          "Le Damel Lat Soukabé a été assassiné. Tu étais de garde cette nuit-là : Ibrahima te soupçonne. "
          "Quête « Enquêter sur le meurtre du Damel », objectif : l'interroger.",
          "Tu te présentes au palais, sous le regard méfiant des gardes. Tu gagnes la confiance d'Ibrahima, "
          "jusqu'à ce qu'il te remette la clé des appartements du Damel.",
          [aller("palais_royal"), cmd("parler ibrahima", ["rien fait", ("relation", "Allié"), "clé de fer"])],
          [("Interroger le Commandant Ibrahima", "objectif_complete:enquete_meurtre:0"),
           ("Obtenir la clé de fer", "possede:cle_fer")]),
        S(A1, "La servante",
          "Ibrahima a dit que quelqu'un avait une clé : Rokhaya, la servante, est la dernière à avoir approché les lieux.",
          "Tu la retrouves au palais, mal à l'aise. Tu la rassures avant de la questionner.",
          [cmd("parler rokhaya", [("relation", "Confiant"), "ressemblait"])],
          [("Interroger la Servante Rokhaya", "objectif_complete:enquete_meurtre:1")]),
        S(A1, "La scène de crime",
          "Avec la clé d'Ibrahima, les appartements du Damel te sont ouverts. Objectif : examiner la scène de crime.",
          "Tu franchis la porte nord ; les bougies brûlent encore, l'odeur du sang et de l'encens flotte.",
          [aller("appartements_damel"), cmd("examiner bougie"), cmd("examiner amulette"), cmd("prendre amulette")],
          [("Examiner la scène de crime", "objectif_complete:enquete_meurtre:2"),
           ("Prendre l'amulette trouvée dans les appartements", "possede:gris_gris_1")]),
        S(A1, "Le griot",
          "Les indices mènent à une femme du clan Diaw : seul Samba Laobé, le griot, peut dire ce qu'il a vu.",
          "Tu quittes le palais et gagnes la place du Marché, où Samba est assis près d'un étal de tissus.",
          [aller("place_marche"), cmd("parler samba", [("relation", "Neutre"), "la nuit du meurtre"])],
          [("Parler à Samba Laobé", "objectif_complete:enquete_meurtre:3")]),
    ]



def acte1_suite():
    A1 = "ACTE 1 · L'ENQUÊTE"
    return [
        S(A1, "Le prisonnier affamé",
          "Samba t'a mis sur la piste ; le dernier témoin est Ibou, enfermé à la prison royale. "
          "Il refuse de parler sans manger : le jeu ouvre la quête « Un prisonnier affamé ».",
          "Tu descends à la prison royale. Le gardien Oumar somnole ; Ibou, recroquevillé dans sa cellule, réclame à manger.",
          [aller("prison_royale"), cmd("parler ibou")],
          [("Quête « Un prisonnier affamé » ouverte", "quete_active:nourrir_ibou")]),
        S(A1, "Mariama prépare un repas",
          "Ibou ne parlera qu'après un repas : l'Aubergiste Mariama peut en préparer un.",
          "Tu rejoins l'auberge de Mbacké, puis le Marché pour acheter les ingrédients chez Mame Diarra.",
          [aller("auberge"), cmd("parler mariama", ["nourrir"]),
           aller("place_marche"), cmd("parler mame", ["ingr"], ["o"]),
           aller("auberge"), cmd("parler mariama", ["voila les ingredients"])],
          [("Acheter les ingrédients", "objectif_complete:nourrir_ibou:1"),
           ("Recevoir le repas chaud", "possede:repas_ibou")]),
        S(A1, "Le témoignage d'Ibou",
          "Tu portes le repas chaud que Mariama a préparé : Ibou a promis de parler s'il mange.",
          "Tu retournes à la prison, le repas encore tiède entre les mains.",
          [aller("prison_royale"), cmd("parler ibou", ["apporte de quoi manger", ("relation", "Neutre")])],
          [("Obtenir le témoignage d'Ibou", "objectif_complete:enquete_meurtre:4")]),
    ]


CHEFS = {
    "ndeye":   ("sans_nom",   "parler ndeye",   "palais_royal",    "Ndéye Fatou, la Linguère", 2, "Ndéye Fatou, la fille cachée du Damel (camp des Sans-nom)", "rejoindre votre cause"),
    "thierno": ("marabouts",  "parler thierno", "mosquee",         "Thierno Kounta, le Marabout", 1, "Thierno Kounta, chef des Marabouts, à la mosquée", "rejoindre l'ordre des marabouts"),
    "demba":   ("ceddos",     "parler demba",   "quartier_nobles", "Demba Watt, le chef des Ceddos", 0, "Demba Watt, chef des Ceddos, au Quartier des Nobles", "rejoindre les ceddos"),
}
NOMS_FACTION = {"ceddos": "les Ceddos", "marabouts": "les Marabouts", "sans_nom": "les Sans-nom"}


def acte1_faction(faction):
    """Rencontrer les trois chefs ; le chef de `faction` en dernier, pour le rejoindre."""
    A1 = "ACTE 1 · L'ENQUÊTE"
    autres = [k for k, v in CHEFS.items() if v[0] != faction]
    chef = next(k for k, v in CHEFS.items() if v[0] == faction)
    scenes = []
    for k in autres + [chef]:
        fac, commande, zone, titre, idx, desc, rejoindre = CHEFS[k]
        dernier = k == chef
        voulus = [("relation", "Confiant"), rejoindre] if dernier else ([("relation", "Confiant")] if k == "ndeye" else [])
        objectifs = [("Rencontrer " + titre.split(",")[0], f"objectif_complete:choisir_faction:{idx}")]
        if dernier:
            objectifs.append((f"Rejoindre {NOMS_FACTION[faction]}", f"faction:{faction}"))
        scenes.append(S(A1, titre,
            "Quête « Choisir ton camp » : trois chefs se disputent le trône ; il faut les rencontrer tous avant de choisir. "
            + ("Dernier chef : " if dernier else "Rencontre de ") + desc + ".",
            "Tu rejoins le lieu où " + ("elle" if k == "ndeye" else "il") + " t'attend" + (" ; il te propose de marcher avec lui." if dernier else "."),
            ([aller(zone), cmd(commande, voulus, ["o"] if dernier else [])] if not (dernier and faction == "sans_nom") else
             # Sans-nom (héros) : Ndéye exige une preuve : 10 or pour Rokhaya, puis lui dire que c'est fait
             [aller(zone), cmd(commande, voulus), _donner_or(20), aller("palais_royal"), cmd("parler rokhaya", ["10 pieces"]),
              cmd(commande, ["rokhaya a ete aidee"]), cmd(commande, ["rejoindre votre cause"], ["o"])]),
            objectifs,
            bilan="Les quêtes de l'Acte 1 sont terminées : le jeu passe à l'Acte 2." if dernier else None))
    return scenes


def acte1_faction_ceddos():
    return acte1_faction("ceddos")


def acte2(lame=True):
    A2 = "ACTE 2 · LA VÉRITÉ CACHÉE"
    scenes = [
        S(A2, "Le document caché",
          "Acte 2. Ndéye Fatou affirme que le Damel l'avait reconnue dans un document scellé : "
          "elle te demande de le retrouver (quête « Trouver le document scellé »).",
          "Après ton engagement chez les Ceddos, tu repasses au palais ; Ndéye Fatou te parle du document.",
          [aller("palais_royal"), cmd("parler ndeye", [("relation", "Confiant"), "je vais le trouver"])],
          [("Quête « Trouver le document scellé » ouverte", "quete_active:trouver_document")]),
        S(A2, "La lettre scellée",
          "La quête du document mène aux appartements du Damel, que la clé d'Ibrahima t'ouvre.",
          "Tu retournes dans la chambre du Damel et fouilles ce que la première visite avait laissé de côté.",
          [aller("appartements_damel"), cmd("examiner lettre"), cmd("prendre lettre")],
          [("Trouver la lettre scellée", "possede:lettre_scellee")]),
        S(A2, "Le pêcheur du fleuve",
          "Le troisième gris-gris repose au fond du fleuve : seul Alioune, le pêcheur, sait où chercher.",
          "Tu quittes la ville par la route de Thiès, traverses la forêt et les Hautes Terres jusqu'aux bords du fleuve.",
          [aller("bords_fleuve"), cmd("parler alioune", ["etrange dans ce fleuve", "qui est ce rab"])],
          [("Apprendre où brille le gris-gris", "indice:brille au fond")]),
        S(A2, "Ibou demande sa liberté",
          "Ibou a parlé, mais il est toujours enfermé. À Ibou : « Je vais essayer de te faire libérer » ouvre la quête « La liberté d'Ibou ».",
          "Tu retournes à la prison. Ibou, qui a mangé, te supplie de plaider sa cause auprès d'Ibrahima.",
          [aller("prison_royale"), cmd("parler ibou", ["tu en es certain", "que savais-tu", "pourquoi ibrahima", "essayer de te faire liberer"])],
          [("Quête « La liberté d'Ibou » ouverte", "quete_active:liberer_ibou")]),
        S(A2, "La condition d'Ibrahima",
          "La quête d'Ibou renvoie à Ibrahima : il lèvera l'ordre de détention si tu arrêtes d'abord un agitateur "
          "au Quartier des Forgerons (quête « Appréhender le suspect »).",
          "Tu retournes au palais plaider pour Ibou. Ibrahima t'explique ses conditions, en quatre échanges.",
          [aller("palais_royal"), cmd("parler ibrahima", ["libères ibou", ("relation", "Allié")], ["1", "1", "1", "1"])],
          [("Quête « Appréhender le suspect » ouverte", "quete_active:apprehender_suspect")]),
        S(A2, "Le suspect du Quartier des Forgerons",
          "Piste d'Ibrahima : les rumeurs ont commencé au Quartier des Forgerons. Il faut interroger les présents (Tëgg Moussa, Birane), puis démasquer le suspect.",
          "Tu traverses la place du Marché jusqu'au Quartier des Forgerons. Moussa te parle de Birane ; Birane nie, puis tire son arme.",
          [aller("quartier_forgerons"),
           ("etat", lambda p, ctx: ctx[3].completer_objectif("apprehender_suspect", 0)),
           _niveau(30),
           cmd("parler moussa", [("relation", "Neutre")]),
           cmd("parler birane", ["demasquer"])],
          [("Démasquer et vaincre Birane", "objectif_complete:apprehender_suspect:2")]),
        S(A2, "Ibrahima lève l'ordre",
          "Birane est arrêté : Ibrahima a promis de libérer Ibou à ton retour.",
          "Tu rapportes l'arrestation au Commandant, puis tu vas annoncer la bonne nouvelle à Ibou.",
          [aller("palais_royal"), cmd("parler ibrahima"), aller("prison_royale"), cmd("parler ibou", [("relation", "Confiant")])],
          [("Ibrahima informé de l'arrestation", "objectif_complete:apprehender_suspect:3"),
           ("Annoncer la liberté à Ibou", "relation:prisonnier_ibou:Confiant")]),
        S(A2, "Ibou connaît le secret du Glaive",
          "Les armes ordinaires ne blessent pas les Rab. Ibou, qui a déjà mangé, connaît le secret d'un glaive béni.",
          "Tu reviens à la prison royale et gagnes la confiance d'Ibou.",
          [aller("prison_royale"), cmd("parler ibou", [("relation", "Confiant"), "comment tuer un rab"])],
          [("Quête « Le Glaive sacré » ouverte", "quete_active:forger_arme_rab")]),
        S(A2, "Le fer sacré et l'eau du fleuve",
          "La quête « Le Glaive sacré » demande un fragment de fer sacré (Hautes Terres) "
          "et de l'eau sacrée du fleuve.",
          "Tu remontes vers les Hautes Terres ramasser le fer sacré, puis tu descends au fleuve puiser l'eau.",
          [aller("hautes_terres"), cmd("prendre fragment"), aller("bords_fleuve"), cmd("prendre eau")],
          [("Fragment de fer sacré", "possede:fragment_fer_sacre"), ("Eau du fleuve sacrée", "possede:eau_fleuve_sacree")]),
        S(A2, "Tëgg Moussa forge le Glaive sacré",
          "Fer sacré et eau en main, il ne reste qu'à confier le travail au forgeron Tëgg Moussa.",
          "Tu rejoins le Quartier des Forgerons. Moussa travaille jusqu'à l'aube.",
          [aller("quartier_forgerons"), cmd("forger"), cmd("equiper glaive")],
          [("Glaive sacré forgé", "possede:glaive_rab")]),
        S(A2, "Le gardien du gris-gris de Thiès",
          "Quête « Récupérer les trois gris-gris » : le deuxième repose dans la Forêt de Thiès, gardé par un homme-gardien (Maodo Ka).",
          "Tu reprends la route de Thiès. Dans la forêt, une énergie sombre émane de la statuette.",
          [_niveau(60), aller("foret_thies"), cmd("examiner gris", [], ["o"])],
          [("Deuxième gris-gris", "possede:gris_gris_2")]),
        S(A2, "Le Rab du fleuve",
          "Troisième gris-gris, au fond du fleuve ; le Rab qui le garde ne se laisse pas surprendre.",
          "Armé du Glaive sacré, tu retournes au fleuve et plonges. Une masse sombre surgit : Mbayang.",
          [_niveau(80), aller("bords_fleuve"), cmd("examiner gris", [], ["o"])],
          [("Troisième gris-gris", "possede:gris_gris_3"), ("Plumes du Rab vaincu", "possede:plumes_rab")],
          bilan="Les deux quêtes de l'Acte 2 sont terminées : le jeu passe à l'Acte 3 (si le document est aussi trouvé)."),
        S(A2, "La Lame de l'Ancêtre",
          "Avec les plumes du Rab vaincu, Ibou peut t'apprendre à forger la Lame de l'Ancêtre, seule arme qui blesse Sokhna.",
          "Tu rapportes les plumes à la prison, puis au forgeron.",
          [aller("prison_royale"), cmd("parler ibou", [("relation", "Confiant"), "lame de l'ancetre"]),
           aller("quartier_forgerons"), cmd("forger"), cmd("equiper lame")],
          [("Lame de l'Ancêtre forgée", "possede:lame_ibou"), ("Acte 3 atteint", "acte:3")]),
    ]
    return scenes if lame else scenes[:-1]


def acte3_ceddos():
    A3 = "ACTE 3 · LE SANCTUAIRE"
    return [
        S(A3, "Marcher avec Demba",
          "Acte 3. Quête « Marche des Ceddos » : Demba, devenu ton allié, t'attend pour marcher sur le sanctuaire.",
          "Tu retournes au Quartier des Nobles, où Demba t'attend, les poings serrés.",
          [aller("quartier_nobles"), cmd("parler demba", [("relation", "Allié"), "marchons sur le sanctuaire"])],
          [("Quête « Marche des Ceddos » ouverte", "quete_active:acte3_ceddo")]),
        S(A3, "Le sanctuaire de Sokhna Diaw",
          "La quête mène aux Falaises de Dakar, puis au sanctuaire. Sokhna Diaw t'attend au centre de la grotte.",
          "Vous traversez le Port de Dakar et descendez les Falaises ; Demba se tient à ton côté.",
          [_niveau(80), aller("falaises_dakar"), aller("sanctuaire_sokhna"),
           ("etat", lambda p, ctx: __import__("banc_histoire").musique_sanctuaire()),
           ("etat", lambda p, ctx: setattr(p, "_allie_demba", True)),
           cmd("parler sokhna", [], ["1"])],
          [("Affronter Sokhna Diaw : la fin 1 est atteinte", "fin:ceddos")]),
    ]


def fin_ceddos():
    return acte1_commun() + acte1_suite() + acte1_faction_ceddos() + acte2() + acte3_ceddos()


FINS_HISTOIRE = {
    "ceddos": ("Fin 1 · Ceddos (avec la Lame, Demba à tes côtés)", fin_ceddos),
}


def etat_sanctuaire(p, ctx):
    import banc_histoire
    banc_histoire.musique_sanctuaire()


def acte3_sanctuaire(commande_chef, zone_chef, chef_voulus, objectif_quete, rep_sokhna, titre_scene, fin, allie_demba=False):
    """Acte 3 : le chef te convoque (quête d'acte 3), puis le sanctuaire ; rep_sokhna = réponses O/N / choix."""
    A3 = "ACTE 3 · LE SANCTUAIRE"
    etapes_chef = [aller(zone_chef), cmd(commande_chef, chef_voulus)] if commande_chef else []
    scenes = []
    if commande_chef:
        scenes.append(S(A3, "Acte 3 : le chef t'attend",
            "Acte 3. Le chef de ton camp te propose de marcher sur le sanctuaire (quête d'acte 3).",
            "Tu retournes le voir.", etapes_chef,
            [("Quête d'acte 3 ouverte", f"quete_active:{objectif_quete}")]))
    etapes = [_niveau(80), aller("falaises_dakar"), aller("sanctuaire_sokhna"), ("etat", etat_sanctuaire)]
    if allie_demba:
        etapes.append(("etat", lambda p, ctx: setattr(p, "_allie_demba", True)))
    etapes.append(cmd("parler sokhna", [], rep_sokhna))
    scenes.append(S(A3, titre_scene, "La quête mène au sanctuaire de Sokhna Diaw.",
        "Tu descends les Falaises de Dakar jusqu'à la grotte.", etapes,
        [(f"La fin « {fin} » est atteinte", f"fin:{fin}")]))
    return scenes


def refuser_les_trois():
    """Rencontrer les trois chefs jusqu'à la Confiance, puis refuser chacun : le chemin sans camp."""
    A1 = "ACTE 1 · L'ENQUÊTE"
    scenes = []
    ordre = ["thierno", "demba", "ndeye"]
    for k in ordre:
        fac, commande, zone, titre, idx, desc, rejoindre = CHEFS[k]
        scenes.append(S(A1, titre,
            "Quête « Choisir ton camp » : rencontrer " + titre.split(",")[0] + ".",
            "Tu rejoins le lieu où se trouve ce chef.",
            [aller(zone), cmd(commande, [("relation", "Confiant")])],
            [("Rencontrer " + titre.split(",")[0], f"objectif_complete:choisir_faction:{idx}")]))
    for k in ordre:
        fac, commande, zone, titre, idx, desc, rejoindre = CHEFS[k]
        scenes.append(S(A1, "Refuser : " + titre.split(",")[0],
            "Les trois chefs rencontrés, tu peux refuser leur offre (irréversible).",
            "Tu retournes lui dire non.",
            [aller(zone), cmd(commande, ["je ne rejoindrai pas"], ["o"])],
            [("Refuser " + NOMS_FACTION[fac], f"refus:{fac}")]))
    return scenes


def fin_marabouts():
    return (acte1_commun() + acte1_suite() + acte1_faction("marabouts") + acte2(lame=False)
            + acte3_sanctuaire("parler thierno", "mosquee", [("relation", "Allié"), "marchons ensemble"],
                               "acte3_marabout", ["1"], "Le sanctuaire : la prière", "marabouts"))


def remise_lettre():
    return [S("ACTE 2 · LA VÉRITÉ CACHÉE", "La lettre est remise à Ndéye",
              "Les Sans-nom doivent remettre la lettre scellée à Ndéye Fatou en main propre.",
              "Tu retournes au palais et lui tends la lettre.",
              [aller("palais_royal"), cmd("remettre", [], ["o"])],
              [("Lettre remise", "histoire:lettre_remise")])]


def fin_sans_nom():
    return (acte1_commun() + acte1_suite() + acte1_faction("sans_nom") + acte2(lame=False) + remise_lettre()
            + acte3_sanctuaire("parler ndeye", "palais_royal", [("relation", "Allié"), "marchons"],
                               "acte3_reconciliation", ["1", "n", "n"], "Le sanctuaire : la négociation", "sans_nom"))


def fin_pacte():
    return (acte1_commun() + acte1_suite() + refuser_les_trois() + acte2(lame=False)
            + acte3_sanctuaire(None, None, [], None, ["3", "o"], "Le sanctuaire : écouter les Rab", "pacte"))


FINS_HISTOIRE.update({
    "marabouts": ("Fin 2 · Marabouts (prière)", fin_marabouts),
    "sans_nom": ("Fin 3 · Sans-nom (réconciliation, lettre remise)", fin_sans_nom),
    "pacte": ("Fin 4 · Pacte (trois refus, Ibou libéré)", fin_pacte),
})


def samba_allie():
    """Sans camp : Samba devient Allié (récit du Cayor, tissu…) puis ouvre la quête d'acte 3."""
    A3 = "ACTE 3 · LE SANCTUAIRE"
    return [S(A3, "Samba Laobé : la Parole du Griot",
              "Sans camp, la Parole du Griot est une voie : Samba doit être Allié.",
              "Tu retournes sur la place du Marché.",
              [aller("place_marche"), cmd("parler samba", [("relation", "Allié"), "affronter sokhna"])],
              [("Quête d'acte 3 de Samba ouverte", "quete_active:acte3_samba")], essais=4)]


def fin_seul_armes():
    return (acte1_commun() + acte1_suite() + refuser_les_trois() + acte2(lame=True)
            + acte3_sanctuaire(None, None, [], None, ["1"], "Le sanctuaire : les armes en solitaire", "seul"))


def fin_seul_sceller():
    return (acte1_commun() + acte1_suite() + refuser_les_trois() + acte2(lame=True)
            + acte3_sanctuaire(None, None, [], None, ["2", "o"], "Le sanctuaire : sceller le Rab", "seul"))


def fin_mains_vides():
    return (acte1_commun() + acte1_suite() + refuser_les_trois() + acte2(lame=True) + remise_lettre()
            + acte3_sanctuaire(None, None, [], None, ["2", "o"], "Le sanctuaire : sceller le Rab", "mains_vides"))


def fin_parole():
    return (acte1_commun() + acte1_suite() + refuser_les_trois() + acte2(lame=False) + samba_allie()
            + acte3_sanctuaire(None, None, [], None, ["2"], "Le sanctuaire : la Parole du Griot", "seul"))


FINS_HISTOIRE.update({
    "seul": ("Fin 5 · Damel seul (armes en solitaire, tu gardes la lettre)", fin_seul_armes),
    "seul_sceller": ("Fin 5 · Damel seul (sceau)", fin_seul_sceller),
    "mains_vides": ("Fin 6 · Mains vides (sceau, la lettre est chez Ndéye)", fin_mains_vides),
    "seul_parole": ("Fin 5 · Damel seul (Parole du Griot)", fin_parole),
})

