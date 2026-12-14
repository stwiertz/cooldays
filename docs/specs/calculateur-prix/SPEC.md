# Calculateur de prix

Statut : validée · Ticket : #3 · Maquette validée : https://claude.ai/artifact/NnAZHfqRXBoh1TkK2TbCM5

## Pourquoi

Aujourd'hui, pour connaître un prix, il faut croiser le calendrier des saisons, la grille
de loyers et la liste des charges. Le visiteur choisit ses dates et son groupe : le site
lui donne le total détaillé. On ne réserve pas sur le site : le prix est **indicatif**,
mais le calcul doit être juste.

## Périmètre

- Inclus : page Tarifs, en FR / NL / DE, sur ordinateur et téléphone ; la demande
  passe par le formulaire de contact, pré-rempli avec le séjour choisi.
- Exclu : réservation, paiement, disponibilités, décembre 2026 (pas de données).

## Règles (confirmées par les propriétaires)

| Formule | Arrivée → départ | Nuits |
|---|---|---|
| Week-end | vendredi → dimanche | 2 |
| Long week-end | vendredi → lundi | 3 |
| Midweek | lundi → vendredi | 4 |
| Semaine | vendredi → vendredi ou lundi → lundi | 7 |
| Tout autre séjour | — | jusqu'à 7 nuits : prix « Semaine » ; au-delà : nous appeler |

- Plus de location de 2 semaines (11/12/2026, #11).
- Week-end, long week-end et midweek ont **le même loyer** : une seule colonne dans la grille.
  Seules les charges changent (énergie et taxe de séjour comptées par nuit).

- Séjour à cheval sur plusieurs saisons : **tout au prix de la saison la plus chère**
  parmi les nuits du séjour (cas rare).
- Gîte 1 : 22 personnes, 9 chambres + mezzanine. Gîte 2 : 20 personnes, 8 chambres + mezzanine.
- Loyer = grille (un gîte) ; les charges s'ajoutent, doublées pour deux gîtes sauf les chiens.

## Critères d'acceptation

- [ ] **C1** WHEN l'arrivée est un vendredi et le départ le dimanche THEN la formule est « Week-end ».
- [ ] **C2** WHEN vendredi → lundi THEN « Long week-end ».
- [ ] **C3** WHEN lundi → vendredi THEN « Midweek ».
- [ ] **C4** WHEN 7 nuits du vendredi au vendredi ou du lundi au lundi THEN « Semaine ».
- [ ] **C5** WHEN les dates ne correspondent à aucune formule THEN le séjour est compté comme une semaine
      (jusqu'à 7 nuits), et c'est indiqué ; WHEN plus de 7 nuits THEN pas de prix, un message
      invite à appeler, le bouton « Demander ces dates » reste disponible.
- [ ] **C6** WHEN les nuits du séjour couvrent plusieurs saisons THEN le loyer est celui de la
      saison la plus chère pour cette formule.
- [ ] **C7** WHEN ≤ 22 personnes et ≤ 9 chambres THEN 1 gîte (« le n°1 ou le n°2 » si ≤ 20 personnes
      et ≤ 8 chambres, sinon « le n°1 ») ; WHEN ≤ 42 personnes et ≤ 17 chambres THEN 2 gîtes ;
      sinon pas de prix et invitation à écrire.
- [ ] **C8** WHEN un prix est calculé THEN total = loyer × gîtes + nettoyage 200 € × gîtes
      + linge 200 € × gîtes + énergie (65 € par nuit du 1/05 au 30/09, sinon 85 €) × gîtes
      + poubelles 25 € × gîtes + taxe de séjour 25 € par nuit × gîtes + 30 € par chien,
      avec le détail ligne par ligne.
- [ ] **C9** WHEN une date est hors du calendrier connu THEN elle ne peut pas être choisie.
- [ ] **C10** WHEN un prix est affiché THEN la mention « prix indicatif, confirmé par e-mail » et
      la caution (500 € par gîte, rendue après le séjour) sont visibles ; la caution n'est
      pas comptée dans le total ; il est rappelé que les disponibilités se confirment par contact.
- [ ] **C11** WHEN on clique « Demander ces dates » THEN le formulaire de contact s'ouvre avec les
      dates et le nombre de personnes remplis, le gîte proposé selon le groupe (pas de préférence,
      le n°1 ou les deux ; le visiteur peut changer), et un encadré « Repris du calculateur »
      (chambres, chiens, prix indiqué) qui part aussi dans l'e-mail.
- [ ] **C12** Le calculateur fonctionne en FR / NL / DE, au clavier, sur téléphone (390 px),
      avec des couleurs au contraste ≥ 4,5:1. Sans JavaScript, il est masqué et le reste de
      la page (tableaux, calendrier) reste utilisable.

## Exemples de référence (calculés à la main, deviennent des tests)

| Séjour | Groupe | Attendu |
|---|---|---|
| ven 16/07/2027 → dim 18/07/2027 | 20 pers., 8 ch., 1 chien | Week-end, haute, 1 gîte : 1 777 + 200 + 200 + 130 + 25 + 50 + 30 = **2 412 €** |
| même séjour | 30 pers., 12 ch., 1 chien | 2 gîtes : 3 554 + 400 + 400 + 260 + 50 + 100 + 30 = **4 794 €** |
| ven 02/07/2027 → ven 09/07/2027 | 20 pers., 0 chien | Semaine, 3 nuits en moyenne A puis 4 en haute → loyer haute : 2 090 + 200 + 200 + 455 + 25 + 175 = **3 145 €** |
| lun 15/11/2027 → ven 19/11/2027 | 20 pers., 0 chien | Midweek, basse, énergie 4 × 85 : 1 110 + 200 + 200 + 340 + 25 + 100 = **1 975 €** |
| mer 14/07/2027 → dim 18/07/2027 | 20 pers., 0 chien | Aucune formule, 4 nuits → prix Semaine, haute : 2 090 + 200 + 200 + 260 + 25 + 100 = **2 875 €** (C5) |
| ven 02/07/2027 → lun 12/07/2027 | — | 10 nuits → pas de prix, nous appeler (C5) |
| ven 16/07/2027 → lun 19/07/2027 | 20 pers., 0 chien | Long week-end : même loyer que le week-end (1 777), 1 nuit de plus → 65 + 25 de plus que le week-end |

## Architecture

Voir `docs/adr/0001-donnees-du-calculateur.md`.

## Questions ouvertes

Aucune.
