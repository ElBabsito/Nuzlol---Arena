# Maquettes des événements (validées le 16/12/2026)

Maquettes seulement : rien de ceci n'est dans le jeu.

- `mq.js` : CSS + icônes (MQI, MQB, MQS) + fonctions de maquette (MQres réserve, MQsanc sanctuaire, MQband/MQfog surprises, MQvoy2 voyageur, MQdefi/MQbandD/MQlock/MQdres/MQresNeg défis). Injecté avec `ctx.add_init_script`.
- Pour les symboles du sentier, la copie de maquette de index.html ajoutait dans mountain(), à la fin de la boucle des `.slot` :
  `const ek=window.MQev&&MQev(i);if(ek)h+=`<span class="evm ${ek}" ...>${MQI[ek]}</span>``
- `shot1.py` (sentier + réserve + sanctuaire), `shot2.py` (surprises), `shot3.py` (défis) : à lancer avec NZROOT=<copie du jeu avec le crochet> et NZFONTS.
- Versions retenues : réserve en colonne (A), sanctuaire « offrandes » en rectangles fermés (A), surprises en bandeau seul (sans carte de révélation), défis comme sur planche_defis.png.
- Attention aux classes déjà prises dans le jeu : `.big` (bouton doré) — d'où `.evbig`.
