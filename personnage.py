from ui import *


def _nom_zone(cle):
    from journal import nom_zone_affichable
    return nom_zone_affichable(cle)


class Personnage:
    BONUS_RACE = {
        "Wolof":     {"CHR": 2, "SAG": 1},
        "Sérère":    {"SAG": 2, "INT": 1},
        "Peul":      {"DEX": 2, "CON": 1},
        "Mandingue": {"FOR": 2, "CON": 2},
        "Lébou":     {"INT": 2, "CHR": 1},
        "Soninké":   {"INT": 2, "SAG": 1},
        "Diola":     {"CON": 2, "DEX": 1}
    }

    PV_BASE = {
        "Ceddo":         20,
        "Gaïndé":        20,
        "Griot":         16,
        "Marabout":      16,
        "Tëgg":          16,
        "Borom Xam-Xam": 12,
    }

    DES_DE_VIE = {
        "Ceddo":         10,
        "Gaïndé":        10,
        "Griot":         8,
        "Marabout":      8,
        "Tëgg":          8,
        "Borom Xam-Xam": 6,
    }

    NIVEAU_MAX = 9
    XP_PAR_NIVEAU = {
        1: 300,
        2: 600,
        3: 900,
        4: 1200,
        5: 1800,
        6: 2400,
        7: 3000,
        8: 4000,
    }

    NOMS_FACTIONS_AFFICHAGE = {
        "ceddos":    "Ceddos de Watt",
        "marabouts": "Ordre de Thierno Kounta",
        "sans_nom":  "Sans-nom de Ndéye Fatou",
        "rab":       "Les Rab",
    }

    def __init__(self, nom, genre, race, classe, difficulte):
        self.nom = nom
        self.genre = genre
        self.race = race
        self.classe = classe
        self.difficulte = difficulte
        self.niveau = 1
        self.xp = 0
        self.or_pieces = 10
        self.faction = None
        self.acte = 1
        self.zone_actuelle = "palais_royal"
        self.stats = {
            "FOR": 10, "DEX": 10, "CON": 10,
            "INT": 10, "SAG": 10, "CHR": 10,
        }
        self.appliquer_bonus_race()
        self.pv_max = self.calculer_pv_max()
        self.pv = self.pv_max
    
    def appliquer_bonus_race(self):
        bonus = self.BONUS_RACE.get(self.race, {})
        for stat, valeur in bonus.items():
            self.stats[stat] += valeur
    
    def calculer_modificateur(self, stat):
        return (self.stats[stat] - 10) // 2
    
    def calculer_pv_max(self):
        pv_base = self.PV_BASE.get(self.classe, 14)
        mod_con = self.calculer_modificateur("CON")
        return pv_base + mod_con
    
    def est_vivant(self):
        return self.pv > 0
    
    def soigner(self,quantite):
        self.pv = min(self.pv + quantite, self.pv_max)
    
    def prendre_degats(self, quantite):
        self.pv = max(0, self.pv - quantite)

    def gagner_xp(self,quantite):
        self.xp += quantite
        try:
            from music import jouer_son
            jouer_son("xp")
        except Exception:
            pass
        # Plusieurs niveaux d'un coup possibles (récompenses de quête) ; plafond niveau 9
        while self.niveau in self.XP_PAR_NIVEAU and self.xp >= self.XP_PAR_NIVEAU[self.niveau]:
            self.monter_de_niveau()

    def monter_de_niveau(self):
        self.niveau += 1
        gain = self.DES_DE_VIE.get(self.classe, 8) // 2 + self.calculer_modificateur("CON")
        self.pv_max += gain
        self.pv += gain
        try:
            from music import jouer_son
            jouer_son("up")
        except Exception:
            pass
        afficher_lent(f"✦ {self.nom} passe au niveau {self.niveau} !", Fore.GREEN, delai= 0.05)
        afficher_lent(f"  PV max augmentés de {gain}.", Fore.GREEN, delai= 0.05)
    
    def afficher_stats(self):
        afficher_separateur()
        afficher_fiche(f"  {self.nom.upper()} — {self.race} {self.classe}", Fore.YELLOW, delai=0.04)
        xp_suivant = self.XP_PAR_NIVEAU.get(self.niveau)
        txt_xp = f"{self.xp}/{xp_suivant}" if xp_suivant else f"{self.xp} (niveau max)"
        afficher_fiche(f"  Niveau {self.niveau}  |  XP : {txt_xp}  |  Or : {self.or_pieces} pièces", Fore.YELLOW, delai=0.04)
        afficher_separateur()
        afficher_fiche(f"  FOR  {self.stats['FOR']}  ({self.calculer_modificateur('FOR'):+})       PV      {self.pv}/{self.pv_max}", Fore.GREEN, delai=0.02)
        afficher_fiche(f"  DEX  {self.stats['DEX']}  ({self.calculer_modificateur('DEX'):+})       Zone    {_nom_zone(self.zone_actuelle)}", Fore.GREEN, delai=0.02)
        afficher_fiche(f"  CON  {self.stats['CON']}  ({self.calculer_modificateur('CON'):+})       Acte    {self.acte}", Fore.GREEN, delai=0.02)
        nom_faction = self.NOMS_FACTIONS_AFFICHAGE.get(self.faction, self.faction) if self.faction else "Aucune"
        afficher_fiche(f"  INT  {self.stats['INT']}  ({self.calculer_modificateur('INT'):+})       Faction {nom_faction}", Fore.GREEN, delai=0.02)
        afficher_fiche(f"  SAG  {self.stats['SAG']}  ({self.calculer_modificateur('SAG'):+})", Fore.GREEN, delai=0.02)
        afficher_fiche(f"  CHR  {self.stats['CHR']}  ({self.calculer_modificateur('CHR'):+})", Fore.GREEN, delai=0.02)
        afficher_separateur()
    
    def __str__(self):
        return f"{self.nom} — {self.race} {self.classe} Niv.{self.niveau} | PV {self.pv}/{self.pv_max} | Or {self.or_pieces}"
    
if __name__ == "__main__":
    # Test 1 — Ceddo Mandingue
    p1 = Personnage("Bamba Diop", "homme", "Mandingue", "Ceddo", "Guerrier")
    print(p1)
    p1.afficher_stats()

    # Test 2 — Borom Xam-Xam Sérère
    p2 = Personnage("Aïssatou", "femme", "Sérère", "Borom Xam-Xam", "Initié")
    print(p2)
    p2.afficher_stats()

    # Test 3 — PV et dégâts
    p1.prendre_degats(5)
    print(f"Après 5 dégâts : {p1.pv} PV")
    p1.soigner(100)
    print(f"Après soin excessif : {p1.pv} PV")  # ne doit pas dépasser pv_max

    # Test 4 — XP et montée de niveau
    p1.gagner_xp(150)
    print(f"XP : {p1.xp}")
    p1.gagner_xp(150)  # doit déclencher monter_de_niveau()
    print(p1)

    # Test 5 — Modificateurs
    print(f"Modificateur FOR : {p1.calculer_modificateur('FOR')}")
    print(f"Modificateur CON : {p1.calculer_modificateur('CON')}")