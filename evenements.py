"""evenements.py — Événements de voyage hors de la ville.

Chaque arrivée dans une zone sauvage peut déclencher un événement (une seule fois par partie) :
ambiance, trouvaille, épreuve de compétence, dilemme (bonus ET malus) ou combat évitable.
Certains forment des chaînes (champ « apres »). Une ligne de dialogue par événement.
Un événement coûte 10 à 30 minutes. Jamais de blocage de la quête principale.
"""
import random
from colorama import Fore
from ui import afficher_lent, afficher_message, demander_commande, afficher_separateur

PROBA_EVENEMENT = 0.55
PROBA_SUITE = 0.80

# effets : or, pv, xp, faim, soif, fatigue, item, blessure, pv_max, stat:(nom, +n), temps(min)
EVENEMENTS = {
    "route_thies": [
        {"id": "rt_charrette", "type": "dilemme", "temps": 15,
         "texte": "Une charrette de mil est renversée au bord de la route ; son conducteur, un vieux paysan, appelle à l'aide.",
         "ligne": ("Le paysan", "Mon fils, mes bras ne tiennent plus ! Aide-moi avant la nuit !"),
         "choix": [
             {"label": "L'aider à relever la charrette", "texte": "Tu y mets tes épaules. Il te glisse quelques pièces et un pain.",
              "effets": {"or": 5, "item": "pain", "fatigue": 12}},
             {"label": "Passer ton chemin, le temps presse", "texte": "Tu poursuis ta route, la conscience un peu lourde, mais les jambes fraîches.",
              "effets": {"xp": 10}}]},
        {"id": "rt_voyageur", "type": "ambiance", "temps": 10,
         "texte": "Un griot itinérant chante le nom de Lat Soukabé au bord du chemin. Plusieurs voyageurs s'arrêtent pour l'écouter.",
         "ligne": ("Le griot", "Le Damel est tombé, mais le Cayor ne tombera pas tant qu'un homme se souviendra de lui."),
         "effets": {"xp": 15, "fatigue": -8}},
        {"id": "rt_embuscade", "type": "combat", "temps": 10, "monstre": "bandit",
         "texte": "Des branches craquent des deux côtés du chemin : un bandit sort du fourré, lame au poing.",
         "ligne": ("Le bandit", "Ta bourse, ou ta peau !"),
         "evitable": {"stat": "DEX", "dd": 12, "texte": "Tu le vois avant lui, tu bondis hors de portée et tu le sèmes dans les herbes."}},
        {"id": "rt_puits", "type": "epreuve", "temps": 15, "stat": "SAG", "dd": 11,
         "texte": "Un puits abandonné apparaît entre deux baobabs ; l'eau semble claire, mais des os de petits animaux traînent autour.",
         "ligne": ("Toi", "Si les bêtes l'évitent, il y a une raison."),
         "ok": {"texte": "Tu goûtes à peine : une eau saine. Tu remplis tes mains, puis ta calebasse.", "effets": {"soif": -40}},
         "ko": {"texte": "Tu bois sans méfiance : l'eau est croupie. Ton ventre se tord.", "effets": {"soif": -20, "pv": -3}}},
        {"id": "rt_soldats", "type": "dilemme", "temps": 20,
         "texte": "Une patrouille de soldats fatigués réclame un droit de passage sur le chemin.",
         "ligne": ("Le sergent", "Droit de passage, étranger. Ou tu fais demi-tour."),
         "choix": [
             {"label": "Payer 6 or", "texte": "Le sergent encaisse sans un mot et te laisse passer.", "effets": {"or": -6, "fatigue": -5}},
             {"label": "Discuter, gagner du temps", "texte": "Après une longue palabre, ils te laissent passer… mais la discussion t'a coûté une heure.",
              "effets": {"fatigue": 10, "xp": 12}}]},
        {"id": "rt_stele", "type": "ambiance", "temps": 10,
         "texte": "Au carrefour, une pierre dressée porte des entailles anciennes : les marques de passage des caravanes du Cayor.",
         "ligne": ("Toi", "Mille ans de pas, et le chemin tient encore."), "effets": {"xp": 10}},
    ],
    "foret_thies": [
        {"id": "ft_piste", "type": "ambiance", "temps": 15,
         "texte": "Des traces de braise fraîche mènent sous les arbres : quelqu'un a campé là cette nuit.",
         "ligne": ("Toi", "Quelqu'un se cache dans cette forêt."), "effets": {"xp": 10}},
        {"id": "ft_camp", "apres": "ft_piste", "type": "dilemme", "temps": 20,
         "texte": "Les traces mènent à un campement vide : une couverture, un sac, une marmite encore tiède.",
         "ligne": ("Une voix", "Pose ça, étranger. Doucement."),
         "choix": [
             {"label": "Prendre le sac et partir", "texte": "Tu empoches quelques pièces et un remède, mais la forêt te semble soudain plus hostile.",
              "effets": {"or": 8, "item": "potion_soin", "fatigue": 8}},
             {"label": "Tout laisser et appeler le propriétaire", "texte": "Un chasseur sort de l'ombre, méfiant puis reconnaissant. Il te donne de quoi manger.",
              "effets": {"item": "pain", "xp": 25}}]},
        {"id": "ft_chasseur", "apres": "ft_camp", "type": "ambiance", "temps": 15,
         "texte": "Le chasseur t'a laissé une marque d'écorce : elle montre le sentier le plus sûr sous les arbres.",
         "ligne": ("Le chasseur", "Suis l'écorce marquée. Ce que tu verras ailleurs, ne le suis pas."), "effets": {"xp": 15, "fatigue": -6}},
        {"id": "ft_singes", "type": "combat", "temps": 10, "monstre": "singe_agressif",
         "texte": "Une troupe de singes s'agite au-dessus de toi. L'un d'eux, plus gros, descend vers ton sac.",
         "ligne": ("Toi", "Pas mon sac, voleur à poils !"),
         "evitable": {"stat": "CHR", "dd": 11, "texte": "Tu te redresses, tu cries comme un chef : la troupe recule dans les branches."}},
        {"id": "ft_serpent", "type": "epreuve", "temps": 10, "stat": "DEX", "dd": 12,
         "texte": "Un serpent est enroulé au pied d'un arbre, juste sur ton chemin.",
         "ligne": ("Toi", "Ne bouge pas, ne bouge pas…"),
         "ok": {"texte": "Tu contournes lentement, sans un bruit. Il se détourne.", "effets": {"xp": 15}},
         "ko": {"texte": "Ton pas le réveille : il te mord à la cheville avant de fuir.", "effets": {"pv": -4, "blessure": True}}},
        {"id": "ft_arbre", "type": "dilemme", "temps": 20,
         "texte": "Un vieux fromager au tronc creusé abrite un petit sanctuaire d'offrandes : calebasses, perles, cauris.",
         "ligne": ("Toi", "Les ancêtres regardent peut-être. Ou personne."),
         "choix": [
             {"label": "Déposer 5 or en offrande", "texte": "Tu t'inclines. Un calme étrange t'envahit : tes forces reviennent.",
              "effets": {"or": -5, "pv": 6, "fatigue": -15}},
             {"label": "Prendre les cauris", "texte": "Les cauris tintent dans ta main… mais tu sens un regard dans ton dos.",
              "effets": {"or": 10, "pv": -2, "fatigue": 6}}]},
    ],
    "hautes_terres": [
        {"id": "ht_vent", "type": "epreuve", "temps": 20, "stat": "CON", "dd": 11,
         "texte": "Un vent sec et brûlant se lève sur le plateau, chargé de poussière rouge.",
         "ligne": ("Toi", "Tête basse, pas régulier, ça passera."),
         "ok": {"texte": "Tu encaisses la tempête sans broncher.", "effets": {"xp": 12}},
         "ko": {"texte": "La poussière te brûle les yeux et la gorge.", "effets": {"soif": 18, "fatigue": 10}}},
        {"id": "ht_bergers", "type": "dilemme", "temps": 20,
         "texte": "Des bergers peuls font paître un troupeau près d'une mare. Leur chef t'invite, mais te demande un service.",
         "ligne": ("Le berger", "Étranger, une génisse manque. Si tu la retrouves, notre lait est à toi."),
         "choix": [
             {"label": "Aider à chercher la génisse", "texte": "Tu la retrouves derrière un rocher. Le chef te remercie d'une calebasse de lait caillé.",
              "effets": {"item": "calebasse_eau", "faim": -25, "fatigue": 10, "xp": 20}},
             {"label": "Refuser poliment et boire à la mare", "texte": "Tu bois et tu repars sans retard. Le chef te regarde partir, déçu.",
              "effets": {"soif": -30}}]},
        {"id": "ht_lion", "type": "combat", "temps": 10, "monstre": "lion_foret",
         "texte": "Un lion maigre, sorti d'un creux de rocher, te suit depuis un moment. Il va bondir.",
         "ligne": ("Toi", "Si je cours, il m'attrape."),
         "evitable": {"stat": "SAG", "dd": 13, "texte": "Tu lui tends l'os que tu portais, sans le quitter des yeux. Il le saisit et disparaît."}},
        {"id": "ht_filon", "type": "dilemme", "temps": 25,
         "texte": "Un filon de roche sombre affleure dans une paroi. Un petit forgeron itinérant le reconnaît.",
         "ligne": ("Le forgeron", "Ce fer-là ne rouille pas. Je te le vends, ou tu l'arraches toi-même."),
         "choix": [
             {"label": "L'acheter 10 or", "texte": "Tu paies et gardes le fer pour plus tard.", "effets": {"or": -10, "xp": 18}},
             {"label": "L'extraire à la pioche", "texte": "L'effort te brise les mains, mais tu gagnes du poids en or de la revente.",
              "effets": {"or": 12, "fatigue": 18, "pv": -2}}]},
        {"id": "ht_ruines", "type": "ambiance", "temps": 15,
         "texte": "Les restes d'un village abandonné : murs de banco rongés, un grenier vide.",
         "ligne": ("Toi", "Ici aussi, il y avait des cris d'enfants."), "effets": {"xp": 12}},
        {"id": "ht_eclair", "type": "dilemme", "temps": 20,
         "texte": "Un orage éclate. Une grotte s'ouvre à ta droite, un petit sentier continue à gauche sous la pluie.",
         "ligne": ("Toi", "Tout à l'heure, il fera sec — mais quand ?"),
         "choix": [
             {"label": "S'abriter dans la grotte", "texte": "Tu attends que l'orage passe : repos, mais du temps perdu.", "effets": {"fatigue": -15, "pv": 3}},
             {"label": "Marcher sous la pluie", "texte": "Trempé et glacé, tu gagnes du temps et de la détermination.", "effets": {"fatigue": 8, "xp": 15}}]},
    ],
    "bords_fleuve": [
        {"id": "bf_pirogue", "type": "dilemme", "temps": 20,
         "texte": "Un pêcheur sérère te propose de traverser un bras du fleuve en pirogue, mais l'eau est haute.",
         "ligne": ("Le pêcheur", "Cinq pièces, et je te passe. Ou prends le gué, c'est gratuit — mais il mord."),
         "choix": [
             {"label": "Payer 5 or", "texte": "Tu t'assois, il rame, tu arrives sec.", "effets": {"or": -5, "fatigue": -4}},
             {"label": "Passer à gué", "texte": "L'eau te monte aux genoux, le courant te tire. Tu traverses de justesse.", "effets": {"pv": -3, "fatigue": 12, "xp": 15}}]},
        {"id": "bf_hippo", "type": "epreuve", "temps": 15, "stat": "SAG", "dd": 12,
         "texte": "Un hippopotame émerge près de la berge, tout près de toi.",
         "ligne": ("Toi", "Recule, lentement, ne le regarde pas dans les yeux."),
         "ok": {"texte": "Tu t'éloignes sans un geste brusque. Il replonge.", "effets": {"xp": 15}},
         "ko": {"texte": "Il charge, tu esquives de peu mais tu glisses dans la boue.", "effets": {"pv": -4}}},
        {"id": "bf_rab", "type": "combat", "temps": 15, "monstre": "rab_fleuve",
         "texte": "L'eau est trop calme. Un murmure t'appelle depuis les roseaux, en wolof, avec la voix d'une personne que tu connais.",
         "ligne": ("La voix", "Viens, viens… l'eau est douce…"),
         "evitable": {"stat": "SAG", "dd": 13, "texte": "Tu te bouches les oreilles, tu récites un verset du Coran et tu t'éloignes sans te retourner."}},
        {"id": "bf_lavandieres", "type": "ambiance", "temps": 10,
         "texte": "Des lavandières chantent en battant le linge sur les pierres plates.",
         "ligne": ("Une lavandière", "Le fleuve nous nourrit, même si on ne sait plus qui le nourrit."), "effets": {"fatigue": -8, "soif": -10}},
        {"id": "bf_noyade", "type": "dilemme", "temps": 20,
         "texte": "Un enfant s'accroche à un tronc dérivant, à vingt pas de la berge.",
         "ligne": ("L'enfant", "Aide-moi, s'il te plaît, j'ai peur !"),
         "choix": [
             {"label": "Plonger le chercher", "texte": "Tu le sors de l'eau, trempé et fier. Sa mère te couvre de remerciements et t'offre un repas.",
              "effets": {"pv": -3, "fatigue": 12, "item": "thiere", "xp": 35}},
             {"label": "Lui lancer une corde depuis la berge", "texte": "Tu le ramènes en tirant : moins glorieux, mais efficace.",
              "effets": {"fatigue": 6, "xp": 20}}]},
        {"id": "bf_crocodile", "type": "epreuve", "temps": 10, "stat": "DEX", "dd": 12,
         "texte": "Un crocodile guette sous la surface, près d'un gué que tu dois passer.",
         "ligne": ("Toi", "Les yeux, juste les yeux. Ne les perds pas de vue."),
         "ok": {"texte": "Tu passes en deux bonds, sans qu'il ait le temps de réagir.", "effets": {"xp": 18}},
         "ko": {"texte": "Un coup de queue t'attrape aux jambes.", "effets": {"pv": -5, "blessure": True}}},
    ],
    "port_dakar": [
        {"id": "pd_docker", "type": "dilemme", "temps": 15,
         "texte": "Un docker te propose un travail rapide : décharger des caisses. Pas de questions.",
         "ligne": ("Le docker", "Vingt minutes, huit pièces. Et tu ne regardes pas dans les caisses."),
         "choix": [
             {"label": "Accepter", "texte": "Tu portes, tu transpires, tu empoches. Une des caisses sent le tabac et autre chose.",
              "effets": {"or": 8, "fatigue": 14}},
             {"label": "Refuser", "texte": "Il hausse les épaules. Tu gardes tes forces.", "effets": {"xp": 8}}]},
        {"id": "pd_rumeur", "type": "epreuve", "temps": 15, "stat": "CHR", "dd": 12,
         "texte": "Un vieux marin tire sur sa pipe devant un cargo. Il observe le port depuis longtemps.",
         "ligne": ("Le marin", "Ici, tout ce qui compte se dit à voix basse. Si tu sais écouter."),
         "ok": {"texte": "Il te raconte que des étrangers armés surveillent les quais, la nuit.", "effets": {"xp": 20}},
         "ko": {"texte": "Il se tait, méfiant. Tu as l'air trop pressé.", "effets": {"fatigue": 4}}},
        {"id": "pd_voleur", "type": "combat", "temps": 10, "monstre": "bandit",
         "texte": "Une main plonge dans ta ceinture. Un voleur de quai, rapide, t'a choisi.",
         "ligne": ("Le voleur", "Merci pour la bourse, soldat !"),
         "evitable": {"stat": "DEX", "dd": 12, "texte": "Tu lui attrapes le poignet avant qu'il ne referme les doigts. Il lâche et fuit."}},
        {"id": "pd_bateau", "type": "dilemme", "temps": 25,
         "texte": "Un capitaine rentre de mer avec une cale pleine ; il vend du poisson sec à prix cassé, mais la livraison dure.",
         "ligne": ("Le capitaine", "Dix pièces la caisse. Ou aide-moi à la décharger, et c'est ma part pour toi."),
         "choix": [
             {"label": "Acheter 8 or", "texte": "Tu repars avec de quoi manger plusieurs jours.", "effets": {"or": -8, "item": "kethiakh", "faim": -20}},
             {"label": "Aider à décharger", "texte": "Après trois heures de sueur, il te glisse du poisson et deux pièces.",
              "effets": {"or": 2, "item": "kethiakh", "fatigue": 16}}]},
        {"id": "pd_sirene", "type": "ambiance", "temps": 10,
         "texte": "Au loin, une sirène de navire étranger résonne ; les mouettes tournent.",
         "ligne": ("Toi", "Le monde entier passe par ce port, sauf peut-être la vérité."), "effets": {"xp": 8}},
        {"id": "pd_garde", "type": "dilemme", "temps": 20,
         "texte": "Un garde du port refuse de te laisser passer sans « contribution ».",
         "ligne": ("Le garde", "Pour la sécurité du quai. Cinq pièces."),
         "choix": [
             {"label": "Corrompre : payer 5 or", "texte": "Il te laisse passer sans un mot.", "effets": {"or": -5}},
             {"label": "Argumenter", "texte": "Tu lui fais honte devant ses camarades : il cède, grincheux.", "effets": {"xp": 15, "fatigue": 8}}]},
    ],
    "village_lebou": [
        {"id": "vl_peche", "type": "ambiance", "temps": 15,
         "texte": "Les pêcheurs lébous tirent leurs filets sur la plage en chantant ; la prise est abondante.",
         "ligne": ("Un pêcheur", "Prends ta part, voyageur, la mer est généreuse aujourd'hui."), "effets": {"item": "soow", "faim": -15}},
        {"id": "vl_lutte", "type": "dilemme", "temps": 25,
         "texte": "Des jeunes préparent un combat de lutte sur le sable. On t'invite à entrer dans le cercle.",
         "ligne": ("Un lutteur", "Un tour, étranger ? La gloire ou la poussière !"),
         "choix": [
             {"label": "Lutter", "texte": "Un corps à corps brutal, mais tu t'en sors avec les honneurs.", "effets": {"pv": -4, "xp": 30, "fatigue": 15}},
             {"label": "Observer et applaudir", "texte": "Tu te mêles à la foule, tu apprends de leur garde.", "effets": {"xp": 12}}]},
        {"id": "vl_tempete", "type": "epreuve", "temps": 20, "stat": "FOR", "dd": 11,
         "texte": "Une vague plus forte arrache une pirogue ; il faut la tirer sur le sable avant qu'elle ne se brise.",
         "ligne": ("Un homme", "Tire ! Tire !"),
         "ok": {"texte": "Ensemble, vous sauvez la pirogue. On te donne du poisson fumé.", "effets": {"item": "kethiakh", "xp": 25}},
         "ko": {"texte": "La pirogue se fend ; tu t'écorches les mains.", "effets": {"pv": -3}}},
        {"id": "vl_chien", "type": "combat", "temps": 10, "monstre": "chien_errant",
         "texte": "Un chien errant, maigre et agressif, te barre le passage devant les cases.",
         "ligne": ("Un enfant", "Fais attention, il mord !"),
         "evitable": {"stat": "CHR", "dd": 10, "texte": "Tu lui parles doucement, tu lui tends un reste. Il t'accompagne un moment puis s'éloigne."}},
        {"id": "vl_ancien", "type": "dilemme", "temps": 20,
         "texte": "Un ancien du village t'offre de l'eau et un récit, mais ne veut rien d'autre qu'un peu de ton temps.",
         "ligne": ("L'ancien", "Reste, assieds-toi. Le Cayor a beaucoup de visages."),
         "choix": [
             {"label": "L'écouter", "texte": "Son histoire te touche : tu repars l'esprit apaisé.", "effets": {"xp": 22, "soif": -20, "fatigue": -8}},
             {"label": "Poursuivre ta route", "texte": "Tu t'excuses, il sourit tristement.", "effets": {"xp": 5}}]},
        {"id": "vl_gue", "type": "ambiance", "temps": 10,
         "texte": "Au bord de l'eau, une femme sérère offre des cauris à la mer pour un mort récent.",
         "ligne": ("La femme", "La mer prend, mais la mer rend."), "effets": {"xp": 8}},
    ],
    "falaises_dakar": [
        {"id": "fd_vertige", "type": "epreuve", "temps": 15, "stat": "DEX", "dd": 12,
         "texte": "Le sentier longe le vide ; la roche s'effrite sous tes pieds.",
         "ligne": ("Toi", "Ne regarde pas en bas. Ne regarde pas en bas."),
         "ok": {"texte": "Tu passes, le cœur battant, sans perdre pied.", "effets": {"xp": 18}},
         "ko": {"texte": "Tu glisses, tu te rattrapes à une racine, les mains en sang.", "effets": {"pv": -4, "blessure": True}}},
        {"id": "fd_aigle", "type": "combat", "temps": 10, "monstre": "aigle_falaise",
         "texte": "Un aigle plonge d'une corniche vers ta tête, les serres ouvertes.",
         "ligne": ("Toi", "Baisse-toi !"),
         "evitable": {"stat": "DEX", "dd": 13, "texte": "Tu t'aplatis contre la roche. Il passe en sifflant et s'éloigne."}},
        {"id": "fd_grotte", "type": "dilemme", "temps": 25,
         "texte": "Une grotte s'ouvre dans la paroi ; des traces de pas humaines mènent à l'intérieur.",
         "ligne": ("Toi", "Rien de bon ne se cache dans une grotte de falaise."),
         "choix": [
             {"label": "Explorer la grotte", "texte": "Tu trouves la cache d'un contrebandier : des pièces et un remède, mais tu y laisses un peu de sang.",
              "effets": {"or": 12, "item": "potion_soin", "pv": -3, "fatigue": 10}},
             {"label": "Passer sans entrer", "texte": "Tu poursuis ta route, prudent.", "effets": {"xp": 10}}]},
        {"id": "fd_epave", "type": "ambiance", "temps": 15,
         "texte": "En contrebas, l'épave d'un voilier échoué rouille parmi les écueils.",
         "ligne": ("Toi", "La mer garde ses secrets, et les falaises aussi."), "effets": {"xp": 10}},
        {"id": "fd_marabout", "type": "dilemme", "temps": 20,
         "texte": "Un ermite, assis face à l'océan, te demande de partager le silence avec lui.",
         "ligne": ("L'ermite", "Asseyons-nous. Le monde ira sans nous un moment."),
         "choix": [
             {"label": "Partager le silence", "texte": "L'horizon calme tes pensées. Il te donne de l'eau bénie.",
              "effets": {"pv": 5, "fatigue": -12, "soif": -15}},
             {"label": "Lui demander une bénédiction contre un peu d'or", "texte": "Il sourit, accepte tes 5 pièces et trace un signe sur ton front.",
              "effets": {"or": -5, "stat": ("SAG", 1)}}]},
        {"id": "fd_pacte_rab", "type": "dilemme", "temps": 20, "cond": "rab",
         "texte": "Seul face à la mer, tu sens une présence : ceux qui n'appartiennent à personne entendent parfois ce que les autres ne perçoivent pas.",
         "ligne": ("Une voix sans corps", "Les hommes oublient leurs morts. Nous, nous nous souvenons. Veux-tu marcher avec nous ?"),
         "choix": [
             {"label": "Accepter le pacte des Rab (tu devras rester seul : appel d'un Rab en combat)", "texte": "Tu tends la main vers le vide. L'ombre répond.",
              "effets": {"faction": "rab", "pv_max": -2}},
             {"label": "Refuser et garder ta solitude", "texte": "La voix se retire, sans colère. Elle sait attendre.", "effets": {"xp": 10}}]},
        {"id": "fd_nuit", "type": "combat", "temps": 10, "monstre": "rab_mauvais", "nuit": True,
         "texte": "Dans la brume de la nuit, une silhouette d'ombre se détache de la falaise.",
         "ligne": ("L'ombre", "Tu n'aurais pas dû venir ici…"),
         "evitable": {"stat": "SAG", "dd": 14, "texte": "Tu murmures une invocation. L'ombre hésite, puis se dissout dans le vent."}},
    ],
}


def _appliquer(personnage, inventaire, eff):
    if not eff:
        return
    if "or" in eff:
        personnage.or_pieces = max(0, personnage.or_pieces + eff["or"])
        afficher_message(f"  {'+' if eff['or'] > 0 else ''}{eff['or']} or", Fore.GREEN if eff["or"] > 0 else Fore.RED)
    if "pv" in eff:
        if eff["pv"] > 0:
            personnage.soigner(eff["pv"])
            afficher_message(f"  +{eff['pv']} PV", Fore.GREEN)
        else:
            personnage.pv = max(1, personnage.pv + eff["pv"])
            afficher_message(f"  {eff['pv']} PV", Fore.RED)
            personnage._rafraichir_hud()
    if "xp" in eff:
        personnage.gagner_xp(eff["xp"])
        afficher_message(f"  +{eff['xp']} XP", Fore.GREEN)
    for b in ("faim", "soif", "fatigue"):
        if b in eff:
            setattr(personnage, b, max(0, min(100, getattr(personnage, b, 0) + eff[b])))
    if eff.get("blessure"):
        personnage.blessure = True
        afficher_message("  Tu es blessé : une plaie reste ouverte (soigne-la : potion ou auberge).", Fore.RED)
    if eff.get("item") and inventaire is not None:
        if inventaire.ajouter(eff["item"]):
            afficher_message(f"  + {inventaire.catalogue.get(eff['item'], {}).get('nom', eff['item'])}", Fore.GREEN)
    if eff.get("pv_max"):
        personnage.pv_max = max(5, personnage.pv_max + eff["pv_max"])
        personnage.pv = min(personnage.pv, personnage.pv_max)
        afficher_message(f"  PV max {eff['pv_max']:+d} (définitif)", Fore.RED)
    if eff.get("faction"):
        try:
            import pnj
            pnj._rejoindre_faction(eff["faction"], personnage, None)
        except Exception:
            personnage.faction = eff["faction"]
    if eff.get("stat"):
        nom, n = eff["stat"]
        personnage.stats[nom] = personnage.stats.get(nom, 10) + n
        afficher_message(f"  {nom} +{n} (définitif)", Fore.GREEN)
    try:
        personnage._rafraichir_hud()
    except Exception:
        pass


def _jet(personnage, stat, dd):
    mod = personnage.calculer_modificateur(stat)
    de = random.randint(1, 20)
    total = de + mod
    ok = total >= dd
    afficher_lent(f"  [{stat} : dé {de} {mod:+d} = {total} contre {dd}]  {'RÉUSSITE' if ok else 'ÉCHEC'}",
                  Fore.GREEN if ok else Fore.RED, delai=0.02)
    return ok


def _choisir(options):
    for i, o in enumerate(options, 1):
        afficher_message(f"  {i}. {o}", Fore.GREEN, mode="liste")
    while True:
        c = demander_commande().strip()
        if c.isdigit() and 1 <= int(c) <= len(options):
            return int(c) - 1
        afficher_message("  Choix invalide.", Fore.RED)


def eligibles(personnage, zone_cle):
    faits = getattr(personnage, "_evts", None) or set()
    import temps
    nuit = temps.est_nuit(personnage)
    res = []
    for e in EVENEMENTS.get(zone_cle, []):
        if e["id"] in faits:
            continue
        if e.get("apres") and e["apres"] not in faits:
            continue
        if e.get("nuit") and not nuit:
            continue
        if e.get("cond") == "rab" and not (getattr(personnage, "solitaire", False) and not getattr(personnage, "faction", None)
                                           and len(getattr(personnage, "factions_refusees", ())) >= 3):
            continue
        res.append(e)
    return res


def declencher(personnage, monde, inventaire, zone_cle, force=False):
    """Appelé à l'arrivée dans une zone sauvage. Retourne 'defaite'-like (resultat de combat) ou None."""
    liste = eligibles(personnage, zone_cle)
    if not liste:
        return None
    suites = [e for e in liste if e.get("apres")]
    if suites and random.random() < PROBA_SUITE:
        e = random.choice(suites)
    elif force or random.random() < PROBA_EVENEMENT:
        base = [e for e in liste if not e.get("apres")] or liste
        e = random.choice(base)
    else:
        return None
    if getattr(personnage, "_evts", None) is None:
        personnage._evts = set()
    personnage._evts.add(e["id"])
    afficher_message("", Fore.WHITE)
    afficher_lent("  ✦ " + e["texte"], Fore.YELLOW, delai=0.03, mode="lecture", cps=40)
    qui, phrase = e["ligne"]
    afficher_lent(f"  {qui} : « {phrase} »", Fore.WHITE, delai=0.03, mode="lecture", cps=40)
    resultat = None
    t = e["type"]
    if t == "ambiance":
        _appliquer(personnage, inventaire, e.get("effets"))
    elif t == "epreuve":
        if _jet(personnage, e["stat"], e["dd"]):
            afficher_lent("  " + e["ok"]["texte"], Fore.GREEN, delai=0.03)
            _appliquer(personnage, inventaire, e["ok"].get("effets"))
        else:
            afficher_lent("  " + e["ko"]["texte"], Fore.RED, delai=0.03)
            _appliquer(personnage, inventaire, e["ko"].get("effets"))
    elif t == "dilemme":
        afficher_message("", Fore.WHITE)
        i = _choisir([c["label"] for c in e["choix"]])
        afficher_lent("  " + e["choix"][i]["texte"], Fore.WHITE, delai=0.03)
        _appliquer(personnage, inventaire, e["choix"][i].get("effets"))
    elif t == "combat":
        ev = e.get("evitable")
        afficher_message("", Fore.WHITE)
        pris = True
        if ev:
            if _choisir(["Tenter d'éviter le combat (" + ev["stat"] + ")", "Se battre"]) == 0:
                if _jet(personnage, ev["stat"], ev["dd"]):
                    afficher_lent("  " + ev["texte"], Fore.GREEN, delai=0.03)
                    personnage.gagner_xp(15)
                    pris = False
                else:
                    afficher_lent("  Ça ne marche pas : le combat devient inévitable !", Fore.RED, delai=0.03)
        if pris:
            from combat import combat as lancer
            resultat = lancer(personnage, e["monstre"], inventaire)
    try:
        import temps
        temps.avancer_minutes(personnage, e.get("temps", 15), (getattr(monde, "session", None) or {}).get("gpnj"))
    except Exception:
        pass
    return resultat
