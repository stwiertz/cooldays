// Tests du calculateur de prix (issue #3), à partir des exemples de la spec :
// docs/specs/calculateur-prix/SPEC.md
// Usage, depuis la racine du projet :  node --test tools/
// Rien à installer : node:test et node:assert sont inclus dans Node.
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.join(__dirname, "..");
const lireJson = (f) => JSON.parse(fs.readFileSync(path.join(ROOT, f), "utf8"));
const donnees = { tarifs: lireJson("assets/data/tarifs.json"), saisons: lireJson("assets/data/saisons.json") };
const { calculer, formule, lienContact } = require("../assets/js/calculateur.js");

const groupe = (personnes, chambres, chiens) => ({ personnes, chambres, chiens });
const prix = (arrivee, depart, g) => calculer({ arrivee, depart, ...g }, donnees);

test("C1 vendredi → dimanche = week-end", () => {
  assert.deepEqual(formule("2027-07-16", "2027-07-18"), { cle: "weekEnd", nuits: 2, standard: true });
});

test("C2 vendredi → lundi = long week-end", () => {
  assert.deepEqual(formule("2027-07-16", "2027-07-19"), { cle: "longWeekEnd", nuits: 3, standard: true });
});

test("C3 lundi → vendredi = midweek", () => {
  assert.deepEqual(formule("2027-11-15", "2027-11-19"), { cle: "midweek", nuits: 4, standard: true });
});

test("C4 vendredi → vendredi ou lundi → lundi = semaine ; plus de location de 2 semaines (#11)", () => {
  assert.deepEqual(formule("2027-07-02", "2027-07-09"), { cle: "semaine", nuits: 7, standard: true });
  assert.deepEqual(formule("2027-07-05", "2027-07-12"), { cle: "semaine", nuits: 7, standard: true });
  assert.equal(formule("2027-07-02", "2027-07-16"), null);
});

test("C5 sans formule : tarif semaine jusqu'à 7 nuits, au-delà rien", () => {
  assert.deepEqual(formule("2027-07-14", "2027-07-18"), { cle: "semaine", nuits: 4, standard: false });
  assert.deepEqual(formule("2027-07-07", "2027-07-14"), { cle: "semaine", nuits: 7, standard: false });
  assert.equal(formule("2027-07-02", "2027-07-10"), null);
  assert.equal(formule("2027-07-02", "2027-07-12"), null);
  assert.equal(formule("2027-07-02", "2027-07-18"), null);
  assert.equal(formule("2027-07-18", "2027-07-18"), null);
  assert.equal(formule("2027-07-18", "2027-07-16"), null);
});

test("Exemple 1 : week-end haute saison, 1 gîte, 1 chien = 2 412 €", () => {
  const r = prix("2027-07-16", "2027-07-18", groupe(20, 8, 1));
  assert.equal(r.ok, true);
  assert.equal(r.saison, "haute");
  assert.equal(r.gites.nombre, 1);
  assert.equal(r.total, 2412);
  assert.deepEqual(r.lignes.map((l) => [l.cle, l.montant]), [
    ["loyer", 1777], ["nettoyage", 200], ["linge", 200], ["energie", 130],
    ["poubelles", 25], ["taxe", 50], ["chiens", 30],
  ]);
});

test("Exemple 2 : même week-end, 30 personnes = 2 gîtes = 4 794 €", () => {
  const r = prix("2027-07-16", "2027-07-18", groupe(30, 12, 1));
  assert.equal(r.gites.nombre, 2);
  assert.equal(r.total, 4794);
});

test("C6 exemple 3 : semaine moyenne A puis haute = prix haute, 3 145 €", () => {
  const r = prix("2027-07-02", "2027-07-09", groupe(20, 8, 0));
  assert.equal(r.saison, "haute");
  assert.equal(r.total, 3145);
});

test("Exemple 4 : midweek basse saison, énergie d'hiver = 1 975 €", () => {
  const r = prix("2027-11-15", "2027-11-19", groupe(20, 8, 0));
  assert.equal(r.saison, "basse");
  assert.equal(r.total, 1975);
});

test("Exemple 5 (C5) : mercredi → dimanche au tarif semaine = 2 875 €", () => {
  const r = prix("2027-07-14", "2027-07-18", groupe(20, 8, 0));
  assert.equal(r.formule.cle, "semaine");
  assert.equal(r.formule.standard, false);
  assert.equal(r.total, 2875);
});

test("Exemple 6 (C5) : 8 nuits ou plus = pas de prix, on appelle", () => {
  for (const depart of ["2027-07-10", "2027-07-12", "2027-07-18"]) {
    const r = prix("2027-07-02", depart, groupe(20, 8, 0));
    assert.equal(r.ok, false);
    assert.equal(r.raison, "duree");
  }
});

test("Week-end, long week-end et midweek : même loyer, seules les charges changent (#11)", () => {
  const we = prix("2027-07-16", "2027-07-18", groupe(20, 8, 0));
  const lwe = prix("2027-07-16", "2027-07-19", groupe(20, 8, 0));
  const loyer = (r) => r.lignes.find((l) => l.cle === "loyer").montant;
  assert.equal(loyer(we), 1777);
  assert.equal(loyer(lwe), 1777);
  // 1 nuit de plus : énergie d'été 65 € + taxe 25 €
  assert.equal(lwe.total - we.total, 65 + 25);
});

test("Énergie nuit par nuit : séjour à cheval sur le 1er octobre", () => {
  // jeu 30/09 → lun 04/10/2027 = 4 nuits hors formule : 1 nuit d'été (65) + 3 d'hiver (85)
  const r = prix("2027-09-30", "2027-10-04", groupe(10, 5, 0));
  assert.equal(r.lignes.find((l) => l.cle === "energie").montant, 65 + 3 * 85);
});

test("C7 nombre de gîtes selon personnes et chambres", () => {
  const g = (p, c) => prix("2027-07-16", "2027-07-18", groupe(p, c, 0)).gites;
  assert.deepEqual(g(20, 8), { nombre: 1, lequel: "unOuDeux" });
  assert.deepEqual(g(21, 8), { nombre: 1, lequel: "un" });
  assert.deepEqual(g(20, 9), { nombre: 1, lequel: "un" });
  assert.deepEqual(g(23, 9), { nombre: 2, lequel: "deux" });
  assert.deepEqual(g(10, 10), { nombre: 2, lequel: "deux" });
  const r = prix("2027-07-16", "2027-07-18", groupe(43, 10, 0));
  assert.equal(r.ok, false);
  assert.equal(r.raison, "groupe");
});

test("C9 dates hors du calendrier connu = pas de prix", () => {
  const r = prix("2026-12-04", "2026-12-06", groupe(20, 8, 0));
  assert.equal(r.ok, false);
  assert.equal(r.raison, "horsCalendrier");
});

test("La page Tarifs contient exactement les données des fichiers (FR, NL, DE)", () => {
  for (const f of ["tarifs.html", "nl/tarifs.html", "de/tarifs.html"]) {
    const html = fs.readFileSync(path.join(ROOT, f), "utf8");
    const m = html.match(/<script type="application\/json" id="calc-donnees">([\s\S]*?)<\/script>/);
    assert.ok(m, `${f} : bloc de données absent`);
    assert.deepEqual(JSON.parse(m[1]), donnees, `${f} : données différentes des fichiers`);
    assert.match(html, /id="calculateur"/, `${f} : section du calculateur absente`);
  }
});

test("Demander ces dates : lien vers le formulaire de contact pré-rempli", () => {
  const sejour = { arrivee: "2027-07-16", depart: "2027-07-18", personnes: 30, chambres: 14, chiens: 1 };
  const url = new URL(lienContact(sejour, "deux", "3 922 € (Week-end, Haute saison)"), "https://x.be/tarifs.html");
  assert.equal(url.pathname, "/contact.html");
  assert.equal(url.hash, "#contact-form");
  const q = url.searchParams;
  assert.equal(q.get("arrivee"), "2027-07-16");
  assert.equal(q.get("depart"), "2027-07-18");
  assert.equal(q.get("personnes"), "30");
  assert.equal(q.get("chambres"), "14");
  assert.equal(q.get("chiens"), "1");
  assert.equal(q.get("gite"), "deux");
  assert.equal(q.get("prix"), "3 922 € (Week-end, Haute saison)");
});

test("Choix du gîte proposé selon le groupe", () => {
  const g = (lequel) => new URL(lienContact({ personnes: 10, chambres: 5, chiens: 0 }, lequel, ""), "https://x.be/").searchParams.get("gite");
  assert.equal(g("unOuDeux"), "egal");
  assert.equal(g("un"), "gite1");
  assert.equal(g("deux"), "deux");
  assert.equal(g("trop"), "deux");
  const sansDates = new URL(lienContact({ personnes: 10, chambres: 5, chiens: 0 }, "un", ""), "https://x.be/").searchParams;
  assert.equal(sansDates.has("arrivee"), false);
  assert.equal(sansDates.has("prix"), false);
});
