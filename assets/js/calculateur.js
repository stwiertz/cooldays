// Cool Days — calculateur de prix (issue #3, spec : docs/specs/calculateur-prix/SPEC.md).
// Sans dépendance. Les données (prix, saisons) et les textes sont écrits dans la page
// par tools/build.py, depuis assets/data/tarifs.json et assets/data/saisons.json.
// Sans JavaScript, la section reste masquée : les tableaux et le calendrier suffisent.

(function (racine) {
  "use strict";

  // ================= Calcul (fonctions pures, testées par tools/calculateur.test.js) =================

  var JOUR = 86400000;
  function versDate(iso) { var p = iso.split("-"); return Date.UTC(+p[0], +p[1] - 1, +p[2]); }
  function versIso(t) { return new Date(t).toISOString().slice(0, 10); }
  function jourSemaine(iso) { return new Date(versDate(iso)).getUTCDay(); } // 0 = dimanche, 5 = vendredi
  function nbNuits(arrivee, depart) { return Math.round((versDate(depart) - versDate(arrivee)) / JOUR); }

  // Formule appliquée à un séjour, ou null si aucun prix n'est possible (0 nuit ou plus de 7 : #11).
  function formule(arrivee, depart) {
    var n = nbNuits(arrivee, depart), j = jourSemaine(arrivee);
    if (j === 5 && n === 2) return { cle: "weekEnd", nuits: n, standard: true };
    if (j === 5 && n === 3) return { cle: "longWeekEnd", nuits: n, standard: true };
    if (j === 1 && n === 4) return { cle: "midweek", nuits: n, standard: true };
    var debutOk = j === 5 || j === 1;
    if (n === 7 && debutOk) return { cle: "semaine", nuits: n, standard: true };
    if (n >= 1 && n <= 7) return { cle: "semaine", nuits: n, standard: false };
    return null;
  }

  function saisonDu(iso, periodes) {
    for (var i = 0; i < periodes.length; i++) {
      if (iso >= periodes[i].du && iso <= periodes[i].au) return periodes[i].saison;
    }
    return null;
  }

  function gites(personnes, chambres, liste) {
    var grand = liste[0], petit = liste[1];
    if (personnes <= grand.personnes && chambres <= grand.chambres) {
      return { nombre: 1, lequel: personnes <= petit.personnes && chambres <= petit.chambres ? "unOuDeux" : "un" };
    }
    if (personnes <= grand.personnes + petit.personnes && chambres <= grand.chambres + petit.chambres) {
      return { nombre: 2, lequel: "deux" };
    }
    return { nombre: 0, lequel: "trop" };
  }

  function estEte(iso, ete) { var md = iso.slice(5); return md >= ete.du && md <= ete.au; }

  // sejour : { arrivee, depart, personnes, chambres, chiens } ; donnees : { tarifs, saisons }
  function calculer(sejour, donnees) {
    var t = donnees.tarifs;
    var f = formule(sejour.arrivee, sejour.depart);
    var g = gites(sejour.personnes, sejour.chambres, t.gites);
    if (!f) return { ok: false, raison: "duree", gites: g };
    // Week-end, long week-end et midweek partagent la même colonne de loyer (#11).
    var col = t.colonnes.indexOf(t.formules[f.cle]);
    var saison = null, ete = 0, hiver = 0;
    for (var i = 0; i < f.nuits; i++) {
      var nuit = versIso(versDate(sejour.arrivee) + i * JOUR);
      var s = saisonDu(nuit, donnees.saisons.periodes);
      if (!s) return { ok: false, raison: "horsCalendrier", gites: g };
      // À cheval sur plusieurs saisons : tout au prix de la plus chère (spec, C6).
      if (!saison || t.loyerUnGite[s][col] > t.loyerUnGite[saison][col]) saison = s;
      if (estEte(nuit, t.ete)) ete++; else hiver++;
    }
    if (!g.nombre) return { ok: false, raison: "groupe", gites: g, formule: f, saison: saison };
    var c = t.chargesParGite, n = g.nombre, e = c.energieParNuit;
    var lignes = [
      { cle: "loyer", montant: t.loyerUnGite[saison][col] * n },
      { cle: "nettoyage", montant: c.nettoyage * n },
      { cle: "linge", montant: c.linge * n },
      { cle: "energie", montant: (ete * e.ete + hiver * e.hiver) * n, ete: ete, hiver: hiver },
      { cle: "poubelles", montant: c.poubelles * n },
      { cle: "taxe", montant: c.taxeParNuit * f.nuits * n }
    ];
    if (sejour.chiens > 0) lignes.push({ cle: "chiens", montant: t.chien * sejour.chiens });
    var total = 0;
    for (var k = 0; k < lignes.length; k++) total += lignes[k].montant;
    return { ok: true, formule: f, saison: saison, gites: g, lignes: lignes, total: total };
  }

  // Lien vers le formulaire de contact, pré-rempli avec le séjour choisi (main.js lit ces paramètres).
  // lequel : réponse de gites() ; estimation : texte du prix déjà mis en forme, ou "".
  var CHOIX_GITE = { unOuDeux: "egal", un: "gite1", deux: "deux", trop: "deux" };
  function lienContact(sejour, lequel, estimation) {
    var q = [];
    function ajoute(k, v) { q.push(k + "=" + encodeURIComponent(v)); }
    if (sejour.arrivee) ajoute("arrivee", sejour.arrivee);
    if (sejour.depart) ajoute("depart", sejour.depart);
    ajoute("personnes", sejour.personnes);
    ajoute("chambres", sejour.chambres);
    ajoute("chiens", sejour.chiens);
    ajoute("gite", CHOIX_GITE[lequel] || "egal");
    if (estimation) ajoute("prix", estimation);
    return "contact.html?" + q.join("&") + "#contact-form";
  }

  var api = { formule: formule, gites: gites, calculer: calculer, saisonDu: saisonDu, lienContact: lienContact };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (typeof document === "undefined") return;

  // ================= Affichage dans la page Tarifs =================

  var section = document.getElementById("calculateur");
  if (!section) return;
  var donnees = JSON.parse(document.getElementById("calc-donnees").textContent);
  var T = JSON.parse(document.getElementById("calc-textes").textContent);
  var LANG = T.lang;
  var tarifs = donnees.tarifs, periodes = donnees.saisons.periodes;
  var $ = function (sel) { return section.querySelector(sel); };

  function euro(v) {
    var s = String(v).replace(/\B(?=(\d{3})+(?!\d))/g, LANG === "fr" ? " " : ".");
    return LANG === "nl" ? "€ " + s : s + " €";
  }
  function dateLongue(iso) {
    var d = new Date(versDate(iso)), j = T.joursCourts[(d.getUTCDay() + 6) % 7];
    var mois = T.mois[d.getUTCMonth()], jour = d.getUTCDate();
    if (LANG === "de") return j + " " + jour + ". " + mois + " " + d.getUTCFullYear();
    return j + " " + jour + " " + mois.toLowerCase() + " " + d.getUTCFullYear();
  }
  function remplir(modele, valeurs) {
    return modele.replace(/\{(\w+)\}/g, function (_, k) { return valeurs[k]; });
  }
  function nuits(n) { return n + " " + (n === 1 ? T.nuit : T.nuits); }

  var aujourdhui = versIso(Date.now() - new Date().getTimezoneOffset() * 60000);
  var premier = periodes[0].du, dernier = periodes[periodes.length - 1].au;
  var debutVue = aujourdhui > premier ? aujourdhui : premier;
  var etat = {
    annee: +debutVue.slice(0, 4), mois: +debutVue.slice(5, 7),
    arrivee: null, depart: null, personnes: 20, chambres: 8, chiens: 0
  };
  // Au-delà de la capacité des deux gîtes, le calculateur invite à écrire (spec, C7).
  var LIMITES = { personnes: [1, 60], chambres: [1, 25], chiens: [0, 9] };

  // ---------- Calendrier à cliquer ----------
  function moisApres(a, m, k) { var t = a * 12 + (m - 1) + k; return [Math.floor(t / 12), (t % 12) + 1]; }
  function choisir(iso) {
    if (!etat.arrivee || etat.depart || iso <= etat.arrivee) { etat.arrivee = iso; etat.depart = null; }
    else etat.depart = iso;
    afficher();
    // Les boutons sont recréés : on remet le focus sur le jour choisi (navigation au clavier).
    var bouton = section.querySelector('.calc-day[data-iso="' + iso + '"]');
    if (bouton) bouton.focus();
  }
  function grilleMois(a, m) {
    var bloc = document.createElement("div");
    bloc.className = "calc-month";
    var titre = document.createElement("h3");
    titre.textContent = T.mois[m - 1] + " " + a;
    bloc.appendChild(titre);
    var entete = document.createElement("div");
    entete.className = "wk";
    entete.setAttribute("aria-hidden", "true");
    T.jours.forEach(function (j) { var s = document.createElement("span"); s.textContent = j; entete.appendChild(s); });
    bloc.appendChild(entete);
    var grille = document.createElement("div");
    grille.className = "calc-days";
    var nb = new Date(Date.UTC(a, m, 0)).getUTCDate();
    for (var d = 1; d <= nb; d++) {
      var iso = a + "-" + (m < 10 ? "0" : "") + m + "-" + (d < 10 ? "0" : "") + d;
      var s = saisonDu(iso, periodes);
      // Le lendemain du dernier jour connu peut servir de jour de départ.
      var departSeul = !s && etat.arrivee && !etat.depart && iso > etat.arrivee &&
        saisonDu(versIso(versDate(iso) - JOUR), periodes);
      var b = document.createElement("button");
      b.type = "button";
      b.textContent = d;
      b.setAttribute("data-iso", iso);
      b.className = "calc-day" + (s ? " " + T.classes[s] : "");
      if (d === 1) b.style.gridColumnStart = (jourSemaine(iso) + 6) % 7 + 1;
      if (departSeul) {
        b.setAttribute("aria-label", dateLongue(iso));
        b.addEventListener("click", choisir.bind(null, iso));
      } else if (!s || iso < aujourdhui) {
        b.disabled = true;
        b.setAttribute("aria-label", dateLongue(iso) + ", " + T.indisponible);
      } else {
        var debutOuFin = iso === etat.arrivee || iso === etat.depart;
        var dedans = etat.arrivee && etat.depart && iso > etat.arrivee && iso < etat.depart;
        if (debutOuFin) b.className += " is-end";
        else if (dedans) b.className += " is-in";
        b.setAttribute("aria-pressed", debutOuFin ? "true" : "false");
        b.setAttribute("aria-label", dateLongue(iso) + ", " + T.saisons[s]);
        b.addEventListener("click", choisir.bind(null, iso));
      }
      grille.appendChild(b);
    }
    bloc.appendChild(grille);
    return bloc;
  }
  function afficherMois() {
    var zone = $(".calc-months");
    zone.innerHTML = "";
    var suivant = moisApres(etat.annee, etat.mois, 1);
    zone.appendChild(grilleMois(etat.annee, etat.mois));
    zone.appendChild(grilleMois(suivant[0], suivant[1]));
    var debut = etat.annee + "-" + (etat.mois < 10 ? "0" : "") + etat.mois;
    var second = suivant[0] + "-" + (suivant[1] < 10 ? "0" : "") + suivant[1];
    $(".calc-prev").disabled = debut <= premier.slice(0, 7);
    $(".calc-next").disabled = second >= dernier.slice(0, 7);
  }
  $(".calc-prev").addEventListener("click", function () {
    var p = moisApres(etat.annee, etat.mois, -1); etat.annee = p[0]; etat.mois = p[1]; afficherMois();
  });
  $(".calc-next").addEventListener("click", function () {
    var p = moisApres(etat.annee, etat.mois, 1); etat.annee = p[0]; etat.mois = p[1]; afficherMois();
  });

  // ---------- Compteurs ----------
  Array.prototype.forEach.call(section.querySelectorAll(".calc-cpt"), function (cpt) {
    var cle = cpt.getAttribute("data-cle");
    Array.prototype.forEach.call(cpt.querySelectorAll("button"), function (b) {
      b.addEventListener("click", function () {
        var v = etat[cle] + Number(b.getAttribute("data-pas"));
        etat[cle] = Math.max(LIMITES[cle][0], Math.min(LIMITES[cle][1], v));
        afficher();
      });
    });
  });

  // ---------- Résultat ----------
  // Le total d'abord ; le détail est replié sur les écrans bas (#14) et garde l'état choisi.
  var detailOuvert = window.matchMedia("(min-height: 900px)").matches;
  function detail(l, r) {
    var deux = r.gites.nombre === 2 ? " " + T.foisDeux : "";
    var e = tarifs.chargesParGite.energieParNuit;
    if (l.cle === "loyer") return T.formules[r.formule.cle] + " · " + T.saisons[r.saison] + deux;
    if (l.cle === "energie") {
      var parts = [];
      if (l.ete) parts.push(nuits(l.ete) + " × " + euro(e.ete));
      if (l.hiver) parts.push(nuits(l.hiver) + " × " + euro(e.hiver));
      return parts.join(" + ") + deux;
    }
    if (l.cle === "taxe") return nuits(r.formule.nuits) + " × " + euro(tarifs.chargesParGite.taxeParNuit) + deux;
    if (l.cle === "chiens") return etat.chiens + " × " + euro(tarifs.chien);
    return deux.trim();
  }
  function afficher() {
    afficherMois();
    $(".calc-arr").textContent = etat.arrivee ? dateLongue(etat.arrivee) : "—";
    $(".calc-dep").textContent = etat.depart ? dateLongue(etat.depart) : "—";
    ["personnes", "chambres", "chiens"].forEach(function (k) { $(".calc-cpt[data-cle=" + k + "] output").textContent = etat[k]; });

    var r = etat.arrivee && etat.depart ? calculer(etat, donnees) : null;
    var g = gites(etat.personnes, etat.chambres, tarifs.gites);
    $(".calc-gites").textContent = T.gites[g.lequel];

    var formule_ = $(".calc-formule"), saison = $(".calc-saison");
    formule_.hidden = saison.hidden = true;
    if (r && r.formule) {
      formule_.textContent = T.formules[r.formule.cle] + " · " + nuits(r.formule.nuits);
      formule_.hidden = false;
    }
    if (r && r.saison) {
      saison.textContent = T.saisons[r.saison];
      saison.className = "calc-saison season-chip " + T.classes[r.saison];
      saison.hidden = false;
    }

    var zone = $(".calc-detail"), barre = $(".calc-barre"), annonce = $(".calc-annonce");
    zone.innerHTML = "";
    barre.hidden = true;
    if (!r || !r.ok) {
      var p = document.createElement("p");
      p.className = "calc-message";
      p.textContent = !etat.arrivee ? T.messages.arrivee : !etat.depart ? T.messages.depart : T.messages[r.raison];
      zone.appendChild(p);
      annonce.textContent = p.textContent;
    } else {
      // Annonce courte pour les lecteurs d'écran (le détail complet reste lisible au besoin).
      annonce.textContent = T.total + " : " + euro(r.total);
      if (!r.formule.standard) {
        var info = document.createElement("p");
        info.className = "calc-message";
        info.textContent = remplir(T.messages.horsFormule, { f: T.formules[r.formule.cle] });
        zone.appendChild(info);
      }
      var total = document.createElement("p");
      total.className = "calc-total";
      total.innerHTML = "<span></span><strong></strong>";
      total.firstChild.textContent = T.total;
      total.lastChild.textContent = euro(r.total);
      zone.appendChild(total);
      var plus = document.createElement("details");
      plus.className = "calc-plus";
      plus.open = detailOuvert;
      plus.addEventListener("toggle", function () { detailOuvert = plus.open; });
      var resume = document.createElement("summary");
      resume.textContent = T.voirDetail;
      plus.appendChild(resume);
      var liste = document.createElement("ul");
      liste.className = "calc-lignes";
      r.lignes.forEach(function (l) {
        var li = document.createElement("li");
        var nom = document.createElement("span");
        nom.textContent = T.lignes[l.cle] + " ";
        var precision = document.createElement("small");
        precision.textContent = detail(l, r);
        nom.appendChild(precision);
        var montant = document.createElement("strong");
        montant.textContent = euro(l.montant);
        li.appendChild(nom); li.appendChild(montant);
        liste.appendChild(li);
      });
      plus.appendChild(liste);
      zone.appendChild(plus);
      var note = document.createElement("p");
      note.className = "calc-note";
      note.textContent = remplir(T.messages.note, { caution: euro(tarifs.chargesParGite.caution) });
      zone.appendChild(note);
      barre.hidden = false;
      barre.querySelector("strong").textContent = euro(r.total);
    }
    var estimation = r && r.ok ? euro(r.total) + " (" + T.formules[r.formule.cle] + ", " + T.saisons[r.saison] + ")" : "";
    $(".calc-mail").href = lienContact(etat, g.lequel, estimation);
  }

  section.hidden = false;
  afficher();
})(this);
