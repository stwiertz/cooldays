"""Vérifie les coordonnées sur toutes les pages (lot D, #8), dans les 3 langues.

Usage, depuis la racine du projet :  python tools/test_contact.py
À lancer après python tools/build.py. Aucune dépendance (bibliothèque standard).
"""
import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = sorted(glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "nl", "*.html"))
               + glob.glob(os.path.join(ROOT, "de", "*.html")))
PAGES = [p for p in PAGES if not os.path.basename(p).startswith("_")]
SECOURS = {"": "Rien ne s'ouvre ?", "nl": "Opent er niets?", "de": "Öffnet sich nichts?"}


def lire(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def texte(html):
    html = re.sub(r"<script.*?</script>", " ", html, flags=re.S)
    return re.sub(r"<[^>]+>", " ", html)


class TestContact(unittest.TestCase):
    def test_numeros_au_format_international(self):
        self.assertEqual(len(PAGES), 21)
        for p in PAGES:
            with self.subTest(page=os.path.relpath(p, ROOT)):
                html = lire(p)
                local = re.findall(r"(?<![\d+])0(?:87|495|474)[ \d]{6,}", texte(html))
                self.assertEqual(local, [], "numéro sans +32")
                for tel in re.findall(r'href="tel:([^"]+)"', html):
                    self.assertTrue(tel.startswith("+32"), tel)

    def test_secours_si_la_messagerie_ne_s_ouvre_pas(self):
        for dossier, phrase in SECOURS.items():
            with self.subTest(langue=dossier or "fr"):
                html = lire(os.path.join(ROOT, dossier, "contact.html"))
                self.assertIn(phrase, html)
                bloc = html[html.index(phrase):html.index(phrase) + 400]
                self.assertIn('href="tel:+3287785307"', bloc)
                self.assertIn('href="mailto:info@cooldays.be"', bloc)

    def test_choix_du_gite(self):
        for dossier in SECOURS:
            with self.subTest(langue=dossier or "fr"):
                html = lire(os.path.join(ROOT, dossier, "contact.html"))
                m = re.search(r'<select id="gite" name="gite">(.*?)</select>', html, re.S)
                self.assertTrue(m, "liste de choix du gîte absente")
                self.assertEqual(re.findall(r'<option value="([^"]+)"', m.group(1)), ["egal", "gite1", "gite2", "deux"])

    def test_calculateur_mene_au_formulaire(self):
        for dossier in SECOURS:
            with self.subTest(langue=dossier or "fr"):
                html = lire(os.path.join(ROOT, dossier, "tarifs.html"))
                m = re.search(r'<a class="[^"]*calc-mail[^"]*" href="([^"]+)"', html)
                self.assertTrue(m)
                self.assertEqual(m.group(1), "contact.html#contact-form")


if __name__ == "__main__":
    unittest.main(verbosity=1)
