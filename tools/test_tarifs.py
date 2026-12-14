"""Vérifie les prix affichés sur le site (pages déjà générées), dans les 3 langues.

Usage, depuis la racine du projet :  python tools/test_tarifs.py
À lancer après python tools/build.py. Aucune dépendance (bibliothèque standard).
Source des prix : la grille reçue des propriétaires (issue #1).
"""
import os
import re
import unittest
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = {"fr": "", "nl": "nl/", "de": "de/"}

# Loyer pour UN gîte : semaine ; week-end, long week-end ou midweek (même loyer, #11).
GRILLE = [
    [1232, 1110],  # basse saison
    [1565, 1403],  # moyenne saison A
    [1989, 1676],  # moyenne saison B
    [2090, 1777],  # haute saison
    [2555, 2232],  # Noël
    [3009, 2625],  # Nouvel an
    [2282, 1949],  # séjours spéciaux
]
SAISON_SPECIALE = {"fr": "Séjours spéciaux", "nl": "Speciale verblijven", "de": "Sonderaufenthalte"}
COL_COURTE = {"fr": "Week-end, long week-end ou midweek", "nl": "Weekend, lang weekend of midweek", "de": "Wochenende, langes Wochenende oder Midweek"}
GROUPES = {"fr": ["Un gîte · 20 à 22 personnes", "Les deux gîtes · 42 personnes"],
           "nl": ["Eén gîte · 20 tot 22 personen", "Beide gîtes · 42 personen"],
           "de": ["Ein Gîte · 20 bis 22 Personen", "Beide Gîtes · 42 Personen"]}
# Charges : chaque texte doit apparaître sur la page, les anciens ne doivent plus y être.
CHARGES = {
    "fr": ["Linge de lit : 200 €", "Nettoyage : 200 €", "Poubelles : 25 €", "Chien : 30 € par chien",
           "Taxe de séjour : 25 € par nuit", "65 € ou 85 € par nuit", "Caution : 500 €"],
    "nl": ["Beddengoed: € 200", "Schoonmaak: € 200", "Afval: € 25", "Hond: € 30 per hond",
           "Verblijfsbelasting: € 25 per nacht", "€ 65 of € 85 per nacht", "Waarborg: € 500"],
    "de": ["Bettwäsche: 200 €", "Endreinigung: 200 €", "Müll: 25 €", "Hund: 30 € pro Hund",
           "Kurtaxe: 25 € pro Nacht", "65 € oder 85 € pro Nacht", "Kaution: 500 €"],
}
ANCIENS = {
    "fr": ["2 semaines", "deux semaines", "9 € par personne", "par séjour", "Week-ends spéciaux", "1 161", "1 050"],
    "nl": ["2 weken", "twee weken", "€ 9 per persoon", "per verblijf", "Speciale weekends", "1.161", "1.050"],
    "de": ["2 Wochen", "zwei Wochen", "9 € pro Person", "pro Aufenthalt", "Sonderwochenenden", "1.161", "1.050"],
}
A_PARTIR_DE = {"fr": "1 110 €", "nl": "€ 1.110", "de": "1.110 €"}


class Tables(HTMLParser):
    """Récupère le texte de chaque cellule des tableaux de prix."""

    def __init__(self):
        super().__init__()
        self.tables, self.row, self.cell, self.in_head = [], None, None, False

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.tables.append({"head": [], "rows": []})
        elif tag == "thead":
            self.in_head = True
        elif tag == "tbody":
            self.in_head = False
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.cell = ""

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.row is not None:
            self.row.append(self.cell.strip())
            self.cell = None
        elif tag == "tr" and self.row is not None:
            t = self.tables[-1]
            (t["head"] if self.in_head else t["rows"]).append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell += data


def lire(lang, page):
    with open(os.path.join(ROOT, LANGS[lang] + page), encoding="utf-8") as f:
        return f.read()


def montant(texte):
    chiffres = re.sub(r"\D", "", texte)
    return int(chiffres) if chiffres else None


class TestTarifs(unittest.TestCase):
    def test_grille_unique_a_4_colonnes(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                p = Tables()
                p.feed(lire(lang, "tarifs.html"))
                self.assertEqual(len(p.tables), 1, "un seul tableau : un gîte et deux gîtes côte à côte")
                table = p.tables[0]
                self.assertEqual(len(table["head"]), 2, "deux lignes d'en-tête")
                self.assertEqual(table["head"][0][-2:], GROUPES[lang])
                self.assertEqual(len(table["head"][1]), 5, "saison + 4 colonnes de prix")
                self.assertEqual(table["head"][1][2], COL_COURTE[lang])
                self.assertEqual(table["head"][1][4], COL_COURTE[lang])
                self.assertEqual(len(table["rows"]), 7)
                self.assertEqual(table["rows"][-1][0], SAISON_SPECIALE[lang])
                for ligne, (sem, court) in zip(table["rows"], GRILLE):
                    self.assertEqual([montant(c) for c in ligne[1:]], [sem, court, 2 * sem, 2 * court], ligne[0])

    def test_charges(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                page = lire(lang, "tarifs.html")
                for texte in CHARGES[lang]:
                    self.assertTrue(texte in page, f"absent de tarifs ({lang}) : {texte!r}")

    def test_plus_d_anciens_prix(self):
        for lang in LANGS:
            for page in ("tarifs.html", "index.html"):
                with self.subTest(lang=lang, page=page):
                    contenu = lire(lang, page)
                    for texte in ANCIENS[lang]:
                        self.assertFalse(texte in contenu, f"ancien texte encore présent ({lang}/{page}) : {texte!r}")

    def test_a_partir_de_sur_l_accueil(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                self.assertTrue(A_PARTIR_DE[lang] in lire(lang, "index.html"), f"accueil ({lang}) sans {A_PARTIR_DE[lang]!r}")


if __name__ == "__main__":
    unittest.main(verbosity=1)
