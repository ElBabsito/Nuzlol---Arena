# Nuzlocke Arena

Appli mobile de défi Nuzlocke pour le mode Arena de League of Legends : on gravit une montagne game après game, une défaite envoie le champion au cimetière, une capture toutes les 3 games, camp de base toutes les 10 games.

Site installable (PWA) : ouvrir le lien GitHub Pages dans Chrome sur Android, menu ⋮ puis « Installer l'application ».

### Sur PC (Windows)

1. Ouvrir https://elbabsito.github.io/Nuzlol---Arena/ dans Chrome ou Edge.
2. Cliquer sur l'icône « Installer » au bout de la barre d'adresse (un écran avec une flèche), puis sur « Installer ». Sinon : menu ⋮ (Chrome) ou … (Edge) › « Installer Nuzlocke Arena » / « Applications › Installer ce site en tant qu'application ».
3. Le jeu s'ouvre dans sa propre fenêtre, avec une icône dans le menu Démarrer et la barre des tâches. Il se met à jour tout seul.

Sur grand écran : la montagne au centre, la cordée en bas à gauche. Touches : Échap = Options, Tab = Équipe, Espace = revenir à la montagne, F11 = plein écran (gardé pour la prochaine fois). La sauvegarde du PC est séparée de celle du téléphone. Pour passer de l'un à l'autre : Options › Sauvegarde › Exporter (fichier ou code à copier), puis Importer sur l'autre appareil (ou « Importer une sauvegarde » sur l'accueil).

### Sur téléphone

Le jeu s'affiche comme sur PC, uniquement en paysage (`tel.html` : le jeu dans un cadre de 1280 px réduit à l'écran). En portrait, un écran demande de tourner le téléphone. Le plein écran se met au premier appui.

## Rangs et évolutions

Chaque champion monte de rang avec ses victoires : 2 Aguerri (un changement de build), 3 Vétéran (évolution), 5 Héros (évolution et build à volonté), 7 Légende (cadre légendaire, et un skin rare pour certaines lignées). La première évolution tire une lignée au hasard ; avec un top 1 depuis le dernier rang, ou pour un shiny, on la choisit. Une évolution est instable si le champion a été surmené, sauvé par un bouclier ou délaissé, sauf top 1 entre-temps.

- `lignees.json` : les lignées lues par le jeu, fabriquées par `tools/lignees.py` (les choix de `tools/lignees/choix.jsonl` passent toujours avant).
- `evo.js` : moteur des animations et des images instables, chargé à la demande.

## Inspiration

Projet de fan non officiel, fortement inspiré du concept du streamer Splinter. Fait pour y jouer sans attendre la sortie de son projet et le partager avec des proches. Gratuit, sans but commercial.

Sons et ambiance : enregistrements libres de droits (CC0) d'OpenGameArt, détail dans snd/CREDITS.txt.

Nuzlocke Arena n'est pas approuvé par Riot Games et ne reflète pas les opinions de Riot Games ni de quiconque officiellement impliqué dans la production ou la gestion des propriétés de Riot Games. Riot Games et toutes les propriétés associées sont des marques commerciales ou déposées de Riot Games, Inc.
