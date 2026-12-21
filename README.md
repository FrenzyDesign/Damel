# DAMEL

RPG textuel situé dans le Cayor (Sénégal), en 1670. Une nuit, un roi mort, sept jours pour trouver le coupable.
Python 3.10+, interface Tkinter, `colorama`, `pygame-ce` (musique et sons).

## Lancer
```
pip install colorama pygame-ce
python main.py
```
## Construire l'exe
Placer les dossiers `music/` et `sounds/` à la racine (non versionnés ici), puis :
```
pyinstaller --clean DAMEL.spec
```
## Contenu
- `data/` : zones, PNJ, quêtes, objets, monstres (JSON)
- `damel_carte.html`, `damel_guide.html` : carte et guide du joueur
- `CHANGELOG.md` : historique des corrections

Mode développement : `MODE_DEV = True` dans `ui.py` ajoute le bouton « Copier la partie ».
