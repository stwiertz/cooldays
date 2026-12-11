"""Vérifie le référencement des pages générées (#15), dans les 3 langues.

Usage, depuis la racine du projet :  python tools/test_seo.py
À lancer après python tools/build.py. Aucune dépendance (bibliothèque standard).
"""
import glob
import os
import re
import unittest
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://cooldays.warden.team/"  # adresse publique ; à changer avec build.py à la mise en ligne
FICHIERS = sorted(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in
                  glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "nl", "*.html"))
                  + glob.glob(os.path.join(ROOT, "de", "*.html")) if not os.path.basename(p).startswith("_"))


class Tete(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title, self.desc, self.canonical, self.alternates, self.og, self.h1, self.imgs_sans_alt = "", None, None, {}, {}, 0, 0
        self._t = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title": self._t = True
        if tag == "meta" and a.get("name") == "description": self.desc = a.get("content")
        if tag == "meta" and a.get("property", "").startswith("og:"): self.og[a["property"]] = a.get("content")
        if tag == "link" and a.get("rel") == "canonical": self.canonical = a.get("href")
        if tag == "link" and a.get("rel") == "alternate" and "hreflang" in a: self.alternates[a["hreflang"]] = a["href"]
        if tag == "h1": self.h1 += 1
        if tag == "img" and "alt" not in a: self.imgs_sans_alt += 1

    def handle_endtag(self, tag):
        if tag == "title": self._t = False

    def handle_data(self, d):
        if self._t: self.title += d


def lire(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return f.read()


def analyse(rel):
    t = Tete(); t.feed(lire(rel)); return t


def url(rel):
    return SITE + (rel[:-len("index.html")] if rel.endswith("index.html") else rel)


class TestSeo(unittest.TestCase):
    def test_chaque_page(self):
        self.assertEqual(len(FICHIERS), 21)
        for rel in FICHIERS:
            with self.subTest(page=rel):
                t = analyse(rel)
                self.assertEqual(t.canonical, url(rel), "canonical")
                nom = rel.split("/")[-1]
                attendu = {"fr": url(nom), "nl": url("nl/" + nom), "de": url("de/" + nom), "x-default": url(nom)}
                self.assertEqual(t.alternates, attendu, "hreflang")
                self.assertTrue(t.og.get("og:image", "").startswith(SITE), "og:image absolue")
                self.assertEqual(t.og.get("og:url"), url(rel), "og:url")
                self.assertEqual(t.h1, 1, "un seul h1")
                self.assertEqual(t.imgs_sans_alt, 0, "img sans alt")
                self.assertTrue(30 <= len(t.desc or "") <= 170, f"description de {len(t.desc or '')} caractères")

    def test_titres_et_descriptions_uniques(self):
        pages = [analyse(r) for r in FICHIERS]
        self.assertEqual(len({p.title for p in pages}), len(pages), "titres en double")
        self.assertEqual(len({p.desc for p in pages}), len(pages), "descriptions en double")

    def test_sitemap_et_robots(self):
        plan = lire("sitemap.xml")
        locs = re.findall(r"<loc>([^<]+)</loc>", plan)
        self.assertEqual(sorted(locs), sorted(url(r) for r in FICHIERS))
        self.assertIn("Sitemap: " + SITE + "sitemap.xml", lire("robots.txt"))

    def test_pas_indexe_tant_que_c_est_la_version_de_test(self):
        for rel in FICHIERS:
            self.assertIn('<meta name="robots" content="noindex, nofollow">', lire(rel), rel)


if __name__ == "__main__":
    unittest.main(verbosity=1)
