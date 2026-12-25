# Voix des personnages — mode d'emploi

Moteur : **Chatterbox Multilingual** (Resemble AI, licence **MIT**, usage commercial permis), lancé sur **Google Colab** (GPU gratuit).
Chaque réplique devient un fichier `<id>.ogg` (ex. `SC_priere_05.ogg`). Les ids sont expliqués dans `extraire_repliques.py`.

## 1. Choisir les voix de référence (la partie importante)
Il faut **un échantillon de 10 à 20 secondes par personnage**, voix claire, sans musique, sans écho. Enregistre-les en `.wav` :

| Fichier | Personnage | Voix recherchée |
|---|---|---|
| `sokhna.wav` | Sokhna Diaw | femme mûre, voix rauque, un peu fatiguée |
| `thierno.wav` | Thierno Kounta | homme âgé, grave, posé |
| `ndeye.wav` | Ndéye Fatou | jeune femme, claire, tendue |
| `demba.wav` | Demba Watt | homme grave, puissant |
| `samba.wav` | Samba Laobé | homme, voix de griot, chaleureuse |
| `rab.wav` | Voix des Rab | voix très grave (ou une voix d'homme ralentie) |
| `figurant_h.wav` | Garde, Conseil… | homme neutre |
(`ibou.wav` est aussi demandé si une réplique d'Ibou existe.)

**Où trouver des voix dont tu as les droits**
1. **Un proche qui accepte** de lire 15 secondes avec son téléphone (le plus sûr, et la voix « du pays » : un accent sénégalais est possible).
2. **Common Voice** (Mozilla, licence **CC0**) : <https://commonvoice.mozilla.org> — des voix françaises, dont des accents du Sénégal et de Côte d'Ivoire, données volontairement par leurs auteurs.
3. **LibriVox** (livres audio du domaine public, en français) : <https://librivox.org> — découpe 15 secondes d'une lecture claire.

À savoir : une licence CC0 / domaine public règle le **droit d'auteur** de l'enregistrement. Ne clone pas la voix d'une personne connue, d'un acteur ou d'un influenceur, et note dans `CREDITS.md` d'où vient chaque échantillon (nom du projet, lien, licence).
Pour obtenir un `.wav` propre à partir d'un `.mp3` : `ffmpeg -i extrait.mp3 -ac 1 -ar 24000 sokhna.wav` (et `-ss 12 -t 15` pour couper 15 secondes à partir de la 12e).

## 2. Lancer la génération
1. Mets tes `.wav` dans un dossier `voix_refs/`, compresse-le en **`voix_refs.zip`**.
2. Ouvre <https://colab.research.google.com>, **Fichier ▸ Importer un notebook** ▸ `generer_voix_colab.ipynb`.
3. Active le GPU (Exécution ▸ Modifier le type d'exécution). Suis les cellules dans l'ordre : envoie `voix_refs.zip`, `repliques.csv`, `generer_voix.py`.
4. La cellule 4 génère **la scène de la prière** pour test. Écoute, dis-moi ce que tu en penses, puis lance la cellule 5.
5. Télécharge `voix_sortie.zip` et envoie-le-moi (ou mets-le dans `E:\GitHub\Damel\voix\`).

## 3. Régler le ton d'une réplique
Dans `repliques.csv`, deux colonnes par ligne :
- `exaggeration` (0,3 à 1) : plus c'est haut, plus la voix joue l'émotion (cris, colère). Défaut 0,5 ; 0,7 pour les cris.
- `cfg_weight` (0 à 1) : plus c'est bas, plus le débit est lent et posé. Défaut 0,5 ; 0,3 pour les scènes dramatiques.
Modifie la ligne, relance avec `--filtre <id>` et `--refaire`.

## 4. Limites connues
- Je n'ai pas pu tester la génération moi-même (pas de GPU ici) : le premier essai est à faire ensemble.
- Les noms wolof (Aïssatou, Mbacké, Cayor, Ndéye…) peuvent être mal prononcés : écris-les phonétiquement dans `repliques.csv` si besoin (ex. « Aïssatou » → « Aïssatou » avec accents, ou « Ai-sa-tou »).
- Les moments très émotifs (pleurs, rage) restent plus faibles que des acteurs : on peut les garder en bruitage (`sokhna_pleure`, `cri_rage_sokhna`) et ne mettre la voix que sur le texte.
