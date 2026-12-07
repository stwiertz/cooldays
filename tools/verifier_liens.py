"""Vérifie les liens externes des pages du site (issue #4).

Usage, depuis la racine du projet :  python tools/verifier_liens.py
Aucune dépendance. Affiche chaque lien externe avec son état, puis le nombre de liens
à regarder. À relancer de temps en temps : les sites des autres changent sans prévenir.

« Bloque les robots » (403, 429, 503) veut souvent dire que le site marche dans un vrai
navigateur mais refuse les programmes : à vérifier à la main avant de corriger.
"""
import glob
import html
import os
import re
import ssl
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAVIGATEUR = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"


def liens():
    trouves = {}
    for f in glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "*", "*.html")):
        with open(f, encoding="utf-8") as h:
            for url in re.findall(r'href="(https?://[^"]+)"', h.read()):
                trouves.setdefault(html.unescape(url), set()).add(os.path.relpath(f, ROOT))
    return trouves


def etat(url):
    req = urllib.request.Request(url, headers={"User-Agent": NAVIGATEUR, "Accept-Language": "fr-BE,fr;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return "ok", f"{r.status} → {r.geturl()}" if r.geturl().rstrip("/") != url.rstrip("/") else str(r.status)
    except urllib.error.HTTPError as e:
        if e.code in (403, 429, 503):
            return "robots", f"{e.code} (bloque les robots ?)"
        return "casse", str(e.code)
    except urllib.error.URLError as e:
        raison = e.reason
        if isinstance(raison, ssl.SSLError) or "CERTIFICATE" in str(raison).upper():
            return "casse", "certificat de sécurité invalide"
        return "casse", f"injoignable ({raison})"
    except Exception as e:  # délai dépassé, connexion coupée…
        return "casse", f"injoignable ({e.__class__.__name__})"


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    trouves = liens()
    a_voir = 0
    for url in sorted(trouves):
        sorte, detail = etat(url)
        marque = {"ok": "OK  ", "robots": "??  ", "casse": "KO  "}[sorte]
        a_voir += sorte != "ok"
        print(f"{marque}{url}\n      {detail} · {len(trouves[url])} page(s), ex. {sorted(trouves[url])[0]}")
    print(f"\n{len(trouves)} liens externes, {a_voir} à regarder.")
    sys.exit(1 if a_voir else 0)
