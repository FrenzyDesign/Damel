import sys
import traceback
from creation import _dire as _dire_creation, _fin_voix as _fin_voix_creation
from colorama import Fore
from interface import InterfaceJeu
from ui import set_interface, afficher_message, afficher_lent, demander_commande


def main():
    interface = InterfaceJeu()
    set_interface(interface)

    def lancer():
        try:
            _lancer_jeu()
        except Exception:
            # Affiche l'erreur complète dans l'interface au lieu de mourir en silence
            erreur = traceback.format_exc()
            afficher_message("═══ ERREUR FATALE ═══", Fore.RED)
            for ligne in erreur.splitlines():
                afficher_message(ligne, Fore.RED)
            afficher_message("═══ Signalez cette erreur ═══", Fore.RED)

    def _lancer_jeu():
        # ── Musique ────────────────────────────────────────────────────────
        try:
            from music import jouer_musique
            jouer_musique("menu")
        except Exception as e:
            afficher_message(f"[Musique] {e}", Fore.RED)

        # ── Imports différés (évite les crashes silencieux à l'import) ─────
        from creation import creer_personnage, afficher_prologue
        from sauvegarde import (sauvegarde_existe, afficher_resume_sauvegarde,
                                charger, supprimer_sauvegarde)
        from monde import Monde
        from jeu import initialiser_jeu, boucle_jeu as _boucle

        def boucle_jeu(*args):
            if _boucle(*args) == "menu":            # « recommencer » / « charger » : retour à l'écran de départ
                _lancer_jeu()

        monde = Monde()

        import sauvegarde as _sv
        _slots = _sv.slots_existants()
        if _slots:
            afficher_message("Parties sauvegardées :", Fore.YELLOW)
            for _n in _slots:
                afficher_message("  " + str(_n if _n else "A") + ". " + (_sv.resume_slot(_n) or "illisible"), Fore.GREEN)
            afficher_message("  Tape le numéro (ou A pour l'auto) pour continuer, N pour une nouvelle partie.", Fore.YELLOW)
            _valides = [str(_n) if _n else "a" for _n in _slots] + ["n"]
            choix = ""
            while choix not in _valides:
                choix = demander_commande(choix=[(v, "Nouvelle partie" if v == "n" else ("Auto" if v == "a" else f"Emplacement {v}")) for v in _valides]).strip().lower()

            if choix != "n":
                _sv.definir_slot(0 if choix == "a" else int(choix))
                resultat = charger(monde)
                if _sv.SLOT == 0:
                    _sv.definir_slot(1)            # reprise depuis l'auto : on continuera d'écrire dans l'emplacement 1
                if resultat is None:
                    afficher_message("Erreur de chargement.", Fore.RED)
                    return
                personnage, inventaire, journal, gq, gpnj = resultat
                boucle_jeu(personnage, monde, inventaire, journal, gq, gpnj)

            else:
                _sv.definir_slot(_sv.premier_slot_libre())
                if len([n for n in _slots if n]) >= 3:
                    afficher_message("  Les 3 emplacements sont pleins : la nouvelle partie remplacera l'emplacement 1.", Fore.RED)
                supprimer_sauvegarde()
                personnage = creer_personnage()

                if True:
                    _dire_creation("CR_tuto")
                    afficher_message("\n  Voulez-vous un tutoriel rapide ? (O/N)", Fore.YELLOW)
                    _fin_voix_creation()
                    tuto_choix = demander_commande(choix=[("o", "Oui, tutoriel"), ("n", "Non, jouer")])
                    if tuto_choix == "o":
                        from tutoriel import lancer_tutoriel
                        monde_t, inv_t, j_t, gq_t, gpnj_t = initialiser_jeu(personnage, silencieux=True)
                        lancer_tutoriel(personnage, monde_t, inv_t, j_t, gq_t, gpnj_t)

                afficher_prologue(personnage)
                monde, inventaire, journal, gq, gpnj = initialiser_jeu(personnage)
                boucle_jeu(personnage, monde, inventaire, journal, gq, gpnj)

        else:
            personnage = creer_personnage()

            if True:
                _dire_creation("CR_tuto")
                afficher_message("\n  Voulez-vous un tutoriel rapide ? (O/N)", Fore.YELLOW)
                _fin_voix_creation()
                tuto_choix = demander_commande(choix=[("o", "Oui, tutoriel"), ("n", "Non, jouer")])
                if tuto_choix == "o":
                    from tutoriel import lancer_tutoriel
                    monde_t, inv_t, j_t, gq_t, gpnj_t = initialiser_jeu(personnage, silencieux=True)
                    lancer_tutoriel(personnage, monde_t, inv_t, j_t, gq_t, gpnj_t)

            afficher_prologue(personnage)
            monde, inventaire, journal, gq, gpnj = initialiser_jeu(personnage)
            boucle_jeu(personnage, monde, inventaire, journal, gq, gpnj)

    interface.lancer(lancer)


if __name__ == "__main__":
    main()