"""Extrait la saison de chaque jour depuis les calendriers envoyés par les propriétaires.

Usage, depuis la racine du projet :  python tools/extract_saisons.py
Lit docs/sources/calendrier-AAAA.png et écrit assets/data/saisons.json.
Nécessite Pillow (pip install pillow).

Dans les images, chaque saison a une couleur, plus une teinte foncée qui marque
les vendredis (même saison). Une couleur inconnue arrête le script.
"""
import calendar
import datetime
import json
import os
from collections import Counter

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "sources")
OUT = os.path.join(ROOT, "assets", "data", "saisons.json")

# Couleur exacte (RGB) -> saison. Teinte normale, puis teinte foncée des vendredis.
COULEURS = {
    (102, 204, 51): "basse", (109, 164, 82): "basse",
    (255, 204, 0): "moyenneA", (214, 179, 42): "moyenneA",
    (255, 108, 0): "moyenneB", (217, 92, 0): "moyenneB",
    (210, 0, 0): "haute", (173, 61, 61): "haute",
    (145, 236, 247): "noel", (121, 197, 205): "noel",
    (0, 153, 255): "nouvelAn", (100, 138, 163): "nouvelAn",
    (204, 204, 204): "speciaux", (119, 119, 119): "speciaux",
}

# Position des grilles dans chaque image : haut de la 1re ligne, hauteur d'une ligne,
# bords gauche et droit des cases de jours, nombre de colonnes, mois couverts.
GRILLES = [
    dict(image="calendrier-2027.png", annee=2027, haut=46, ligne=46, x0=54, x1=670, colonnes=31, mois=range(1, 13)),
    dict(image="calendrier-2028.png", annee=2028, haut=36, ligne=46, x0=59, x1=675, colonnes=31, mois=range(1, 13)),
    dict(image="calendrier-2028.png", annee=2029, haut=674, ligne=46, x0=107, x1=675, colonnes=15, mois=[1]),
]


def couleur_case(px, gauche, droite, haut):
    """Couleur dominante d'une bande en haut de la case (là où il n'y a pas de chiffre)."""
    pixels = [px[x, y] for x in range(gauche + 3, droite - 2) for y in range(haut + 4, haut + 10)]
    pixels = [p for p in pixels if not all(c < 90 for c in p)]  # ignore les traits noirs
    return Counter(pixels).most_common(1)[0][0]


def extraire():
    jours = {}
    for g in GRILLES:
        px = Image.open(os.path.join(SRC, g["image"])).convert("RGB").load()
        largeur = (g["x1"] - g["x0"]) / g["colonnes"]
        for i, mois in enumerate(g["mois"]):
            haut = g["haut"] + i * g["ligne"]
            nb_jours = min(calendar.monthrange(g["annee"], mois)[1], g["colonnes"])
            for jour in range(1, nb_jours + 1):
                gauche = int(g["x0"] + (jour - 1) * largeur)
                droite = int(g["x0"] + jour * largeur)
                rgb = couleur_case(px, gauche, droite, haut)
                if rgb not in COULEURS:
                    raise SystemExit(f"Couleur inconnue {rgb} le {jour}/{mois}/{g['annee']}")
                jours[datetime.date(g["annee"], mois, jour)] = COULEURS[rgb]
    return jours


def en_periodes(jours):
    """Regroupe les jours consécutifs de même saison : [{du, au, saison}, ...]."""
    periodes = []
    for date in sorted(jours):
        saison = jours[date]
        precedente = periodes[-1] if periodes else None
        if precedente and precedente["saison"] == saison and \
                datetime.date.fromisoformat(precedente["au"]) + datetime.timedelta(days=1) == date:
            precedente["au"] = date.isoformat()
        else:
            periodes.append({"du": date.isoformat(), "au": date.isoformat(), "saison": saison})
    return periodes


if __name__ == "__main__":
    jours = extraire()
    debut, fin = min(jours), max(jours)
    attendu = (fin - debut).days + 1
    if len(jours) != attendu:
        raise SystemExit(f"Jours manquants : {len(jours)} trouvés, {attendu} attendus")
    data = {
        "source": "Calendriers envoyés par les propriétaires (docs/sources/)",
        "du": debut.isoformat(),
        "au": fin.isoformat(),
        "periodes": en_periodes(jours),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"{len(jours)} jours, {len(data['periodes'])} périodes, du {debut} au {fin} -> {OUT}")
