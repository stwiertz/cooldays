// Cool Days — petits plus en JavaScript, sans dépendance.
// Le site fonctionne sans : menu visible, photos ouvertes dans un nouvel onglet,
// formulaire envoyé via le logiciel de messagerie.

(function () {
  "use strict";

  var LANG = (document.documentElement.lang || "fr").slice(0, 2);
  var TXT = {
    fr: { photo: "Photo agrandie", close: "Fermer", prev: "Photo précédente", next: "Photo suivante",
          subject: "Demande Cool Days", sent: "Si votre messagerie s'est ouverte, il ne reste qu'à envoyer le message.",
          err: { nom: "Indiquez votre nom.", email: "Indiquez votre adresse e-mail.", emailFormat: "Cette adresse e-mail semble incomplète (exemple : nom@exemple.be).", message: "Écrivez votre message.", personnes: "Indiquez un nombre entre 1 et 60." },
          f: ["Nom", "E-mail", "Téléphone", "Gîte souhaité", "Arrivée", "Départ", "Nombre de personnes"],
          calc: { titre: "Repris du calculateur", chambres: "Chambres", chiens: "Chiens", prix: "Prix indiqué sur le site" } },
    nl: { photo: "Vergrote foto", close: "Sluiten", prev: "Vorige foto", next: "Volgende foto",
          subject: "Aanvraag Cool Days", sent: "Als uw e-mailprogramma geopend is, hoeft u het bericht alleen nog te versturen.",
          err: { nom: "Vul uw naam in.", email: "Vul uw e-mailadres in.", emailFormat: "Dit e-mailadres lijkt onvolledig (voorbeeld: naam@voorbeeld.nl).", message: "Schrijf uw bericht.", personnes: "Vul een aantal in tussen 1 en 60." },
          f: ["Naam", "E-mail", "Telefoon", "Gewenste gîte", "Aankomst", "Vertrek", "Aantal personen"],
          calc: { titre: "Overgenomen uit de prijsberekening", chambres: "Kamers", chiens: "Honden", prix: "Prijs vermeld op de website" } },
    de: { photo: "Vergrößertes Foto", close: "Schließen", prev: "Vorheriges Foto", next: "Nächstes Foto",
          subject: "Anfrage Cool Days", sent: "Wenn sich Ihr E-Mail-Programm geöffnet hat, müssen Sie die Nachricht nur noch senden.",
          err: { nom: "Bitte geben Sie Ihren Namen an.", email: "Bitte geben Sie Ihre E-Mail-Adresse an.", emailFormat: "Diese E-Mail-Adresse scheint unvollständig (Beispiel: name@beispiel.de).", message: "Bitte schreiben Sie Ihre Nachricht.", personnes: "Bitte eine Zahl zwischen 1 und 60 angeben." },
          f: ["Name", "E-Mail", "Telefon", "Gewünschter Gîte", "Anreise", "Abreise", "Anzahl Personen"],
          calc: { titre: "Aus dem Preisrechner übernommen", chambres: "Zimmer", chiens: "Hunde", prix: "Auf der Website angegebener Preis" } }
  }[LANG] || null;
  if (!TXT) TXT = { photo: "Photo", close: "×", prev: "‹", next: "›", subject: "Cool Days", sent: "", err: null, f: ["", "", "", "", "", "", ""] };

  // ---------- Menu mobile ----------
  var header = document.querySelector(".site-header");
  var toggle = document.querySelector(".menu-toggle");
  if (header && toggle) {
    toggle.addEventListener("click", function () {
      var open = header.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && header.classList.contains("is-open")) {
        header.classList.remove("is-open");
        toggle.setAttribute("aria-expanded", "false");
        toggle.focus();
      }
    });
  }

  // ---------- Barre de menu collante : plus fine dès qu'on a défilé (lot B) ----------
  // Accueil : elle s'affine quand le grand logo sort de l'écran. Écart entre les deux seuils
  // pour éviter un clignotement, puisque la barre change de hauteur en s'affinant.
  if (header) {
    var grandLogo = document.querySelector(".hero-logo");
    var compact = false, enAttente = false;
    // Sans grand logo d'accueil visible, le logo de la barre rétrécit dès qu'on défile (#13).
    var seuil = function () {
      var r = grandLogo && grandLogo.getBoundingClientRect();
      return r && r.height ? r.bottom + window.pageYOffset - 60 : 40;
    };
    var majEntete = function () {
      enAttente = false;
      var y = window.pageYOffset, s = seuil();
      var c = compact ? y > s - Math.min(60, s / 2) : y > s;
      if (c !== compact) { compact = c; header.classList.toggle("is-compact", c); }
    };
    window.addEventListener("scroll", function () {
      if (!enAttente) { enAttente = true; window.requestAnimationFrame(majEntete); }
    }, { passive: true });
    majEntete();
  }

  // ---------- Visionneuse de photos ----------
  var links = Array.prototype.slice.call(document.querySelectorAll(".gallery a"));
  if (links.length && typeof HTMLDialogElement === "function") {
    var dialog = document.createElement("dialog");
    dialog.className = "lightbox";
    dialog.setAttribute("aria-label", TXT.photo);
    dialog.innerHTML =
      '<figure><img alt=""><figcaption></figcaption></figure>' +
      '<button type="button" class="lb-btn lb-close" aria-label="' + TXT.close + '">' + icon("M18 6 6 18M6 6l12 12") + "</button>" +
      '<button type="button" class="lb-btn lb-prev" aria-label="' + TXT.prev + '">' + icon("M15 18l-6-6 6-6") + "</button>" +
      '<button type="button" class="lb-btn lb-next" aria-label="' + TXT.next + '">' + icon("M9 18l6-6-6-6") + "</button>";
    document.body.appendChild(dialog);

    var img = dialog.querySelector("img");
    var caption = dialog.querySelector("figcaption");
    var current = 0;
    // On ne navigue qu'entre les photos de la même galerie.
    var group = links;

    var show = function (i) {
      current = (i + group.length) % group.length;
      var a = group[current];
      var thumb = a.querySelector("img");
      img.src = a.getAttribute("href");
      img.alt = thumb ? thumb.alt : "";
      caption.textContent = (thumb && thumb.alt ? thumb.alt + " · " : "") + (current + 1) + " / " + group.length;
    };

    links.forEach(function (a) {
      a.addEventListener("click", function (e) {
        e.preventDefault();
        var gallery = a.closest(".gallery");
        group = Array.prototype.slice.call(gallery.querySelectorAll("a"));
        show(group.indexOf(a));
        dialog.showModal();
      });
    });

    dialog.querySelector(".lb-close").addEventListener("click", function () { dialog.close(); });
    dialog.querySelector(".lb-prev").addEventListener("click", function () { show(current - 1); });
    dialog.querySelector(".lb-next").addEventListener("click", function () { show(current + 1); });
    dialog.addEventListener("click", function (e) { if (e.target === dialog) dialog.close(); });
    dialog.addEventListener("keydown", function (e) {
      if (e.key === "ArrowLeft") show(current - 1);
      if (e.key === "ArrowRight") show(current + 1);
    });

    // Glisser du doigt sur mobile
    var startX = null;
    dialog.addEventListener("touchstart", function (e) { startX = e.touches[0].clientX; }, { passive: true });
    dialog.addEventListener("touchend", function (e) {
      if (startX === null) return;
      var dx = e.changedTouches[0].clientX - startX;
      if (Math.abs(dx) > 50) show(current + (dx < 0 ? 1 : -1));
      startX = null;
    });
  }

  function icon(d) {
    return '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>';
  }

  // ---------- Diaporama des gîtes (lot C) ----------
  // Défile seul toutes les 5 s ; s'arrête quand l'onglet est caché. Pas de pause au survol :
  // la photo occupe presque tout l'écran, la souris s'y trouve souvent et le diaporama restait figé.
  // Bouton Pause (WCAG 2.2.2). Pas de défilement automatique si l'utilisateur limite les animations.
  Array.prototype.forEach.call(document.querySelectorAll(".diapo"), function (d) {
    var imgs = d.querySelectorAll(".diapo-img"), ctrl = d.querySelector(".diapo-ctrl");
    var pause = d.querySelector(".diapo-pause"), num = d.querySelector(".diapo-num");
    if (imgs.length < 2) return;
    var i = 0, timer = null;
    var arrete = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var montre = function (k) {
      imgs[i].classList.remove("is-active");
      i = (k + imgs.length) % imgs.length;
      imgs[i].loading = "eager";
      imgs[(i + 1) % imgs.length].loading = "eager"; // la suivante se charge à l'avance
      imgs[i].classList.add("is-active");
      num.textContent = (i + 1) + " / " + imgs.length;
    };
    var planifie = function () {
      clearInterval(timer); timer = null;
      if (!arrete && !document.hidden) timer = setInterval(function () { montre(i + 1); }, 5000);
    };
    var majBouton = function () {
      pause.textContent = arrete ? pause.getAttribute("data-lecture") : pause.getAttribute("data-pause");
    };
    ctrl.hidden = false;
    d.querySelector(".diapo-prec").addEventListener("click", function () { montre(i - 1); planifie(); });
    d.querySelector(".diapo-suiv").addEventListener("click", function () { montre(i + 1); planifie(); });
    pause.addEventListener("click", function () { arrete = !arrete; majBouton(); planifie(); });
    document.addEventListener("visibilitychange", planifie);
    imgs[1].loading = "eager";
    majBouton();
    planifie();
  });

  // ---------- Formulaire de contact ----------
  // Pas de serveur : on prépare un e-mail dans le logiciel de messagerie du visiteur.
  var form = document.querySelector("#contact-form");
  if (form) {
    // Arrivée depuis le calculateur de prix : on reprend le séjour choisi (dates, groupe, gîte, prix).
    var repris = [];
    var q = window.URLSearchParams ? new URLSearchParams(window.location.search) : null;
    if (q && q.has("personnes")) {
      ["arrivee", "depart", "personnes"].forEach(function (n) {
        if (q.get(n) && form.elements[n]) form.elements[n].value = q.get(n);
      });
      var choix = form.elements.gite;
      if (choix && choix.querySelector('option[value="' + q.get("gite") + '"]')) choix.value = q.get("gite");
      if (TXT.calc) {
        if (q.get("chambres")) repris.push(TXT.calc.chambres + " : " + q.get("chambres"));
        if (+q.get("chiens") > 0) repris.push(TXT.calc.chiens + " : " + q.get("chiens"));
        if (q.get("prix")) repris.push(TXT.calc.prix + " : " + q.get("prix"));
      }
      if (repris.length) {
        var boite = document.createElement("p");
        boite.className = "form-repris field--full";
        var titre = document.createElement("strong");
        titre.textContent = TXT.calc.titre;
        boite.appendChild(titre);
        repris.forEach(function (l) {
          boite.appendChild(document.createElement("br"));
          boite.appendChild(document.createTextNode(l));
        });
        form.querySelector("h2").insertAdjacentElement("afterend", boite);
      }
    }

    // Erreurs écrites sous chaque champ plutôt que dans les bulles du navigateur (WCAG 3.3.1).
    var controle = ["nom", "email", "personnes", "message"];
    var erreurDe = function (el) {
      var v = el.validity;
      if (el.name === "email" && v.typeMismatch) return TXT.err.emailFormat;
      if (v.valid) return "";
      return TXT.err[el.name] || el.validationMessage;
    };
    var montrer = function (el, msg) {
      var id = "err-" + el.name, p = document.getElementById(id);
      if (!msg) {
        if (p) p.remove();
        el.removeAttribute("aria-invalid");
        el.removeAttribute("aria-describedby");
        return;
      }
      if (!p) {
        p = document.createElement("p");
        p.id = id; p.className = "field-error";
        el.parentNode.appendChild(p);
      }
      p.textContent = msg;
      el.setAttribute("aria-invalid", "true");
      el.setAttribute("aria-describedby", id);
    };
    if (TXT.err) {
      form.noValidate = true;
      controle.forEach(function (n) {
        var el = form.elements[n];
        // Une fois signalée, l'erreur disparaît dès que le champ est corrigé.
        el.addEventListener("input", function () { if (el.getAttribute("aria-invalid")) montrer(el, erreurDe(el)); });
      });
    }
    form.addEventListener("submit", function (e) {
      if (TXT.err) {
        var premier = null;
        controle.forEach(function (n) {
          var el = form.elements[n], msg = erreurDe(el);
          montrer(el, msg);
          if (msg && !premier) premier = el;
        });
        if (premier) { e.preventDefault(); premier.focus(); return; }
      } else if (!form.checkValidity()) return;
      e.preventDefault();
      var get = function (name) {
        var el = form.elements[name];
        return el && el.value ? el.value.trim() : "";
      };
      var names = ["nom", "email", "telephone", "gite", "arrivee", "depart", "personnes"];
      var lines = names.map(function (n, i) {
        var el = form.elements[n];
        var v = el && el.tagName === "SELECT" ? el.options[el.selectedIndex].text : get(n);
        return TXT.f[i] + " : " + v;
      });
      lines = lines.concat(repris);
      lines.push("", get("message"));
      var subject = TXT.subject + (get("arrivee") ? " — " + get("arrivee") : "") + " — " + get("nom");
      var href = "mailto:" + form.dataset.to +
        "?subject=" + encodeURIComponent(subject) +
        "&body=" + encodeURIComponent(lines.join("\n"));
      window.location.href = href;
      var status = form.querySelector(".form-status");
      if (status) {
        status.textContent = TXT.sent;
      }
    });
  }

  // ---------- Calendrier des saisons : une année à la fois ----------
  // Sans JavaScript, toutes les années restent affichées l'une sous l'autre.
  var yearBtns = Array.prototype.slice.call(document.querySelectorAll(".year-tabs button"));
  var yearBoxes = Array.prototype.slice.call(document.querySelectorAll(".year"));
  function showYear(y) {
    yearBoxes.forEach(function (el) { el.hidden = el.getAttribute("data-year") !== y; });
    yearBtns.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-year") === y ? "true" : "false"); });
  }
  if (yearBtns.length) {
    yearBtns.forEach(function (b) {
      b.addEventListener("click", function () { showYear(b.getAttribute("data-year")); });
    });
    var thisYear = String(new Date().getFullYear());
    var hasThisYear = yearBtns.some(function (b) { return b.getAttribute("data-year") === thisYear; });
    showYear(hasThisYear ? thisYear : yearBtns[0].getAttribute("data-year"));
  }
})();
