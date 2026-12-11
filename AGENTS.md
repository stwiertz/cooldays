# Cool Days — site des gîtes

Site vitrine statique des gîtes Cool Days (Sippenaeken), pour les parents de l'utilisateur.
HTML + CSS + un peu de JavaScript natif. Aucune dépendance, aucun framework, aucun serveur.
N'en ajoute pas sans accord explicite.

## Commandes

- Voir le site en local : `python -m http.server 8000`, puis http://localhost:8000
- Régénérer les 21 pages : `python tools/build.py` (Pillow requis : `pip install pillow`)
- Tests (après `python tools/build.py`) :
  - `node --test tools/calculateur.test.js` : calculateur de prix, exemples de la spec
  - `python tools/test_tarifs.py` : prix affichés dans les 3 langues
  - `python tools/test_calendrier.py` : saison de chaque jour du calendrier
  - `python tools/test_contact.py` : numéros en +32, message de secours du formulaire
  - `python tools/test_seo.py` : canonical, hreflang, sitemap, titres uniques
- Prix et saisons : `assets/data/tarifs.json` et `assets/data/saisons.json` (source unique,
  voir `docs/adr/0001-donnees-du-calculateur.md`)

## Pièges

- Les fichiers `.html` sont **générés** par `tools/build.py` à partir des textes de
  `tools/i18n.py` (FR à la racine, `nl/`, `de/`). Modifie `tools/`, jamais les pages
  directement : le script les écrase.
- Chaque texte visible existe en trois langues : FR, NL et DE.
- Toutes les pages gardent `<meta name="robots" content="noindex">` tant que c'est la
  version de test.

## Mise en ligne

- Version de test : https://cooldays.warden.team (GitHub Pages).
- Elle est publiée depuis la branche `stwiertz/scrape-gite-site-update` : tout `git push`
  sur cette branche est en ligne une à deux minutes après.
- Les fichiers `CNAME` et `.nojekyll` servent à GitHub Pages : ne pas les supprimer.

## Tickets

- Le suivi des tâches se fait dans les **issues GitHub** de `stwiertz/cooldays`.
  Tant qu'une issue est ouverte, il reste quelque chose à faire.
- Tout travail part d'une issue. Les commits la citent : `... (#3)`.
- Le label `infos-maman` signale une issue bloquée en attendant une réponse des
  propriétaires. Ne devine pas les règles de prix : pose la question dans l'issue.
- Ferme l'issue une fois le travail en ligne et vérifié (`gh issue close <n>`).
  La fermeture automatique par « Closes #n » ne marche pas ici, car la branche
  publiée n'est pas la branche par défaut.
