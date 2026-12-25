"""Scripts d'histoire : une fin = une suite de scènes jouées dans le vrai moteur du jeu.

Une scène = titre, acte, origine (qui / quoi la déclenche), entre-temps (ce qui s'est passé pour en arriver là),
étapes (« aller » zone, « etat » ajustement silencieux, « cmd » commande réelle + répliques voulues + réponses O/N)
et objectifs (conditions du jeu) à remplir avant de passer à la scène suivante.

Répliques voulues : un morceau du texte de l'option (sans accents ni majuscules), ou ("relation", "Allié") pour poser
les questions du palier jusqu'à ce que la relation atteigne ce niveau. La discussion se ferme (« Mangi dem »)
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
           ("Tenir la clé de fer", "possede:cle_fer")]),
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
           ("Trouver le premier gris-gris", "possede:gris_gris_1")]),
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
          [("Donner à manger à Ibou", "objectif_complete:enquete_meurtre:4")]),
    ]


def acte1_faction_ceddos():
    A1 = "ACTE 1 · L'ENQUÊTE"
    return [
        S(A1, "Ndéye Fatou, la Linguère",
          "Quête « Choisir ton camp » : trois chefs se disputent le trône. Il faut les rencontrer tous les trois "
          "avant de choisir. Première rencontre : Ndéye Fatou, la fille cachée du Damel (camp des Sans-nom).",
          "Tu retournes au palais, où Ndéye Fatou t'attend à l'écart des gardes.",
          [aller("palais_royal"), cmd("parler ndeye", [("relation", "Confiant")])],
          [("Rencontrer Ndéye Fatou", "objectif_complete:choisir_faction:2")]),
        S(A1, "Thierno Kounta, le Marabout",
          "Deuxième chef à rencontrer : Thierno Kounta, chef des Marabouts, à la mosquée.",
          "Tu traverses la place du Marché et pousses la porte de la mosquée.",
          [aller("mosquee"), cmd("parler thierno")],
          [("Rencontrer Thierno Kounta", "objectif_complete:choisir_faction:1")]),
        S(A1, "Demba Watt, le chef des Ceddos",
          "Dernier chef à rencontrer : Demba Watt, au Quartier des Nobles. Les trois chefs rencontrés, tu peux choisir ton camp.",
          "Tu rejoins le Quartier des Nobles. Demba te jauge, puis te propose de marcher avec les Ceddos.",
          [aller("quartier_nobles"), cmd("parler demba", [("relation", "Confiant"), "rejoindre les ceddos"], ["o"])],
          [("Rencontrer Demba Watt", "objectif_complete:choisir_faction:0"),
           ("Rejoindre les Ceddos", "faction:ceddos")],
          bilan="Les quêtes de l'Acte 1 sont terminées : le jeu passe à l'Acte 2."),
    ]


def fin_ceddos():
    return acte1_commun() + acte1_suite() + acte1_faction_ceddos()


FINS_HISTOIRE = {
    "ceddos": ("Fin 1 · Ceddos (avec la Lame, Demba à tes côtés)", fin_ceddos),
}
