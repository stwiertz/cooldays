# 0001 — Où le calculateur de prix trouve ses données

Date : 2026-12-07 · Statut : acceptée

## Contexte

Le calculateur (#3) tourne dans le navigateur et a besoin de la grille des loyers, des
charges et des saisons. Aujourd'hui, la grille est dans `tools/build.py` et les saisons
dans `assets/data/saisons.json`. Le site n'a aucune dépendance et doit le rester.

## Options

1. **Données écrites dans la page par `build.py`** (un bloc `<script type="application/json">`
   dans tarifs.html) ; la logique dans `assets/js/calculateur.js`, en fonctions pures
   testées avec `node --test` (inclus dans Node, rien à installer).
   + une seule source de vérité (celle qui affiche déjà les tableaux) ; marche hors ligne
   et en ouvrant le fichier directement ; aucune requête en plus.
   − la page Tarifs grossit un peu (quelques Ko).
2. **Fichiers JSON chargés à la volée** (`fetch`).
   + page plus légère.
   − ne marche pas en ouvrant le fichier en local ; une requête de plus ; deux formats à garder.
3. **Données recopiées dans le JavaScript.**
   + le plus simple à écrire.
   − deux copies des prix : le jour où l'une change, le site affiche deux prix différents.

## Décision

Option 1, avec les prix sortis de `build.py` : la grille des loyers, les charges et la
capacité des gîtes vont dans **`assets/data/tarifs.json`** (souhait des propriétaires : un
fichier de données facile à relire). `build.py` lit ce fichier pour les tableaux et
l'écrit, avec `saisons.json`, dans la page Tarifs pour le calculateur.

## Conséquences

- Changer un prix = modifier `assets/data/tarifs.json`, régénérer : tableaux et calculateur suivent ensemble.
- Les tests du calculateur (`node --test tools/`) lisent les mêmes données que la page.
