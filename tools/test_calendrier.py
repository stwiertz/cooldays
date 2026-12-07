"""Vérifie le calendrier des saisons de la page Tarifs (pages déjà générées), dans les 3 langues.

Usage, depuis la racine du projet :  python tools/test_calendrier.py
À lancer après python tools/build.py. Aucune dépendance (bibliothèque standard).
Source : assets/data/saisons.json (extrait des calendriers des propriétaires, issue #2).
"""
import datetime
import json
import os
import unittest
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = {"fr": "", "nl": "nl/", "de": "de/"}
ANNEES = [2027, 2028]
CLASSE = {"basse": "s-basse", "moyenneA": "s-moyA", "moyenneB": "s-moyB", "haute": "s-haute",
          "noel": "s-noel", "nouvelAn": "s-nouvel", "speciaux": "s-speciaux"}
VENDREDI = {"fr": "Vendredi", "nl": "Vrijdag", "de": "Freitag"}


def saisons_attendues():
    with open(os.path.join(ROOT, "assets", "data", "saisons.json"), encoding="utf-8") as f:
        data = json.load(f)
    jours = {}
    for p in data["periodes"]:
        d, fin = datetime.date.fromisoformat(p["du"]), datetime.date.fromisoformat(p["au"])
        while d <= fin:
            if d.year in ANNEES:
                jours[d] = p["saison"]
            d += datetime.timedelta(days=1)
    return jours


class Calendrier(HTMLParser):
    """Relève les cases de jours, les boutons d'année et les périodes listées."""

    def __init__(self):
        super().__init__()
        self.jours, self.boutons, self.periodes, self.images = {}, [], 0, []
        self._bouton = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get("class") or "").split()
        if tag == "img":
            self.images.append(a.get("src", ""))
        if "d" in classes and "data-date" in a:
            self.jours[datetime.date.fromisoformat(a["data-date"])] = set(classes)
        if tag == "button" and "data-year" in a:
            self.boutons.append(a["data-year"])
        if tag == "li" and "periode" in classes:
            self.periodes += 1


def lire(lang):
    with open(os.path.join(ROOT, LANGS[lang] + "tarifs.html"), encoding="utf-8") as f:
        return f.read()


class TestCalendrier(unittest.TestCase):
    attendu = saisons_attendues()

    def analyser(self, lang):
        p = Calendrier()
        p.feed(lire(lang))
        return p

    def test_plus_d_image(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                images = self.analyser(lang).images
                self.assertFalse(any("calendrier-saisons" in src for src in images), "l'ancienne image est encore là")

    def test_chaque_jour_a_la_bonne_saison(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                jours = self.analyser(lang).jours
                self.assertEqual(sorted(jours), sorted(self.attendu), "jours affichés ≠ jours des données")
                faux = [f"{d} : {sorted(jours[d] & set(CLASSE.values()))} au lieu de {CLASSE[s]}"
                        for d, s in self.attendu.items() if CLASSE[s] not in jours[d]]
                self.assertEqual(faux, [], f"{len(faux)} jours avec une mauvaise saison")

    def test_vendredis_marques(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                jours = self.analyser(lang).jours
                faux = [str(d) for d, c in jours.items() if ("ven" in c) != (d.weekday() == 4)]
                self.assertEqual(faux, [], "vendredis mal marqués")
                self.assertIn(VENDREDI[lang], lire(lang), "légende des vendredis absente")

    def test_boutons_annee_et_liste_des_periodes(self):
        for lang in LANGS:
            with self.subTest(lang=lang):
                p = self.analyser(lang)
                self.assertEqual(p.boutons, [str(a) for a in ANNEES])
                # Une période par changement de saison, comptée séparément dans chaque année.
                attendu, prec = 0, None
                for d in sorted(self.attendu):
                    cle = (d.year, self.attendu[d])
                    if cle != prec:
                        attendu += 1
                    prec = cle
                self.assertEqual(p.periodes, attendu)


if __name__ == "__main__":
    unittest.main(verbosity=1)
