/* Shared site script: tag manager, lead-source capture, Calendly, lead form, conversion events. */
(function () {
  "use strict";

  // Paste the Google Tag Manager container ID here (e.g. "GTM-ABC1234") to switch tracking on.
  var GTM_ID = "GTM-MXB9G7K";
  var CAL_URL = "https://calendly.com/amir-mirsaeed/free-consultation";
  var ATTR_KEY = "amir_attr";
  var ATTR_DAYS = 90;
  var ATTR_FIELDS = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid"];

  window.dataLayer = window.dataLayer || [];
  function track(obj) { window.dataLayer.push(obj); }

  /* ---------- Google Tag Manager ---------- */
  // GTM itself is installed with Google's standard snippet in each page's <head>.
  // This loader only runs on a page that lacks that snippet.
  if (GTM_ID && !window.google_tag_manager && !document.querySelector('script[src*="googletagmanager.com/gtm.js"]')) {
    track({ "gtm.start": Date.now(), event: "gtm.js" });
    var g = document.createElement("script");
    g.async = true;
    g.src = "https://www.googletagmanager.com/gtm.js?id=" + encodeURIComponent(GTM_ID);
    document.head.appendChild(g);
  }

  /* ---------- Lead source: UTMs + gclid from the URL, kept for 90 days ---------- */
  function readAttr() {
    try {
      var a = JSON.parse(localStorage.getItem(ATTR_KEY) || "null");
      if (a && Date.now() - a.ts < ATTR_DAYS * 864e5) return a;
    } catch (e) {}
    return null;
  }
  var attr = readAttr();
  (function capture() {
    var q = new URLSearchParams(location.search), found = {}, any = false;
    ATTR_FIELDS.forEach(function (k) {
      var v = q.get(k);
      if (v) { found[k] = v.slice(0, 200); any = true; }
    });
    if (!any) return;
    found.ts = Date.now();
    found.landing_page = location.pathname;
    attr = found;
    try { localStorage.setItem(ATTR_KEY, JSON.stringify(found)); } catch (e) {}
  })();
  window.amirAttribution = function () { return attr || {}; };

  /* ---------- Calendly: inline embeds, popups, booking redirect ---------- */
  var calReady = null;
  function loadCal() {
    if (calReady) return calReady;
    calReady = new Promise(function (res, rej) {
      var l = document.createElement("link");
      l.rel = "stylesheet";
      l.href = "https://assets.calendly.com/assets/external/widget.css";
      document.head.appendChild(l);
      var s = document.createElement("script");
      s.src = "https://assets.calendly.com/assets/external/widget.js";
      s.async = true;
      s.onload = function () { window.Calendly ? res() : rej(); };
      s.onerror = rej;
      document.head.appendChild(s);
    });
    return calReady;
  }
  function calUtm() {
    var a = attr || {};
    return { utmSource: a.utm_source, utmMedium: a.utm_medium, utmCampaign: a.utm_campaign, utmTerm: a.utm_term, utmContent: a.utm_content };
  }
  function calUrl() { return CAL_URL + "?hide_gdpr_banner=1"; }

  // Inline embeds: <div class="cal-embed"></div> is filled when it nears the screen.
  var embeds = document.querySelectorAll(".cal-embed");
  function fill(el) {
    if (el.dataset.ready) return;
    el.dataset.ready = "1";
    loadCal().then(function () {
      el.innerHTML = "";
      window.Calendly.initInlineWidget({ url: calUrl(), parentElement: el, utm: calUtm() });
    }).catch(function () { el.dataset.failed = "1"; });
  }
  if (embeds.length) {
    if ("IntersectionObserver" in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) { if (en.isIntersecting) { io.unobserve(en.target); fill(en.target); } });
      }, { rootMargin: "600px 0px" });
      embeds.forEach(function (el) { io.observe(el); });
    } else {
      embeds.forEach(fill);
    }
  }

  // Popups: any link to Calendly opens the booking window on the page instead of a new tab.
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href^="https://calendly.com/"]');
    if (!a) return;
    if (window.Calendly) {
      ev.preventDefault();
      window.Calendly.initPopupWidget({ url: calUrl(), utm: calUtm() });
    }
  });
  function warm() { loadCal().catch(function () {}); }
  document.querySelectorAll('a[href^="https://calendly.com/"]').forEach(function (a) {
    a.addEventListener("pointerenter", warm, { once: true });
    a.addEventListener("touchstart", warm, { once: true, passive: true });
  });
  if (document.querySelector('a[href^="https://calendly.com/"]')) {
    if ("requestIdleCallback" in window) requestIdleCallback(warm, { timeout: 4000 });
    else setTimeout(warm, 2500);
  }

  // A completed booking goes to the confirmation page (the "Call booked" conversion).
  window.addEventListener("message", function (e) {
    if (e.origin !== "https://calendly.com" || !e.data || e.data.event !== "calendly.event_scheduled") return;
    track({ event: "calendly_booked" });
    try { sessionStorage.setItem("amir_booked", "1"); } catch (err) {}
    setTimeout(function () { location.href = "/call-booked"; }, 1200);
  });

  /* ---------- Email clicks (secondary conversion) ---------- */
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href^="mailto:"]');
    if (a) track({ event: "email_click", link_url: a.getAttribute("href") });
  });

  /* ---------- Lead form ---------- */
  function sha256(text) {
    if (!window.crypto || !crypto.subtle || !window.TextEncoder) return Promise.resolve("");
    return crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)).then(function (buf) {
      return Array.prototype.map.call(new Uint8Array(buf), function (b) { return ("0" + b.toString(16)).slice(-2); }).join("");
    }).catch(function () { return ""; });
  }

  document.querySelectorAll("form.lead-form").forEach(function (f) {
    var st = f.querySelector(".form-status"), btn = f.querySelector('button[type="submit"]');
    // Hidden lead-source fields filled from the URL or the saved first visit.
    f.querySelectorAll("input[data-attr]").forEach(function (i) { i.value = (attr || {})[i.name] || ""; });
    function say(msg, cls) { st.textContent = msg; st.className = "form-status" + (cls ? " " + cls : ""); }
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      var bad = null;
      ["name", "email"].forEach(function (n) {
        var el = f.elements[n], v = el.value.trim(), ok = v.length > 0;
        if (n === "email") ok = /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v);
        el.setAttribute("aria-invalid", ok ? "false" : "true");
        if (!ok && !bad) bad = el;
      });
      var ph = f.elements.phone;
      if (ph && ph.value.trim() && !/^[+()\d\s.\-]{7,25}$/.test(ph.value.trim())) {
        ph.setAttribute("aria-invalid", "true");
        if (!bad) bad = ph;
      } else if (ph) ph.setAttribute("aria-invalid", "false");
      if (bad) {
        say(bad === ph ? "Please check your phone number, or leave it blank." : "Please add your name and a valid email.", "err");
        bad.focus();
        return;
      }
      var data = {};
      new FormData(f).forEach(function (v, k) { data[k] = String(v).trim(); });
      data.consent = f.elements.consent && f.elements.consent.checked ? "yes" : "no";
      data.landing_page = (attr && attr.landing_page) || "";
      data.page = location.pathname;
      btn.disabled = true;
      say("Sending…");
      fetch("/api/contact", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
        .then(function (r) {
          return r.json().catch(function () { return {}; }).then(function (j) {
            if (!r.ok) throw new Error(j.error || "Request failed");
            return j;
          });
        })
        .then(function () { return sha256(data.email.toLowerCase()); })
        .then(function (hash) {
          try { sessionStorage.setItem("amir_lead", JSON.stringify({ em: hash, service: data.service || "" })); } catch (err) {}
          location.href = "/thank-you";
        })
        .catch(function (err) {
          var m = err && err.message;
          say(m && m !== "Request failed" && m !== "Failed to fetch" ? m : "Your request could not be sent. Please try again in a moment.", "err");
          btn.disabled = false;
        });
    });
  });

  /* ---------- Conversion events on the confirmation pages ---------- */
  var path = location.pathname.replace(/\.html$/, "").replace(/\/$/, "");
  if (path === "/thank-you") {
    var lead = null;
    try { lead = JSON.parse(sessionStorage.getItem("amir_lead") || "null"); sessionStorage.removeItem("amir_lead"); } catch (e) {}
    var ev = { event: "generate_lead", form_service: lead ? lead.service : "" };
    if (lead && lead.em) ev.user_data = { sha256_email_address: lead.em };
    track(ev);
  }
  if (path === "/call-booked") {
    // Bookings made on this site were already counted by the Calendly event before the redirect.
    // Only count here when the visitor arrived straight from calendly.com (Calendly's own redirect).
    var bookedHere = false;
    try { bookedHere = sessionStorage.getItem("amir_booked") === "1"; sessionStorage.removeItem("amir_booked"); } catch (e) {}
    if (!bookedHere) track({ event: "call_booked_page" });
  }

  /* ---------- Header dropdowns (Services) ---------- */
  function closeDd(dd) { dd.classList.remove("open"); var b = dd.querySelector(".dd-btn"); if (b) b.setAttribute("aria-expanded", "false"); }
  document.querySelectorAll(".dd").forEach(function (dd) {
    var b = dd.querySelector(".dd-btn");
    if (!b) return;
    b.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = !dd.classList.contains("open");
      dd.classList.toggle("open", open);
      b.setAttribute("aria-expanded", open ? "true" : "false");
    });
  });
  document.addEventListener("click", function (e) {
    document.querySelectorAll(".dd.open").forEach(function (dd) { if (!dd.contains(e.target)) closeDd(dd); });
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") document.querySelectorAll(".dd.open").forEach(closeDd);
  });

  /* ---------- Mobile sticky "Book a free call" bar: hidden while a booking area is on screen ---------- */
  var bar = document.querySelector(".sticky-cta");
  if (bar && "IntersectionObserver" in window) {
    var targets = document.querySelectorAll("[data-hide-sticky]"), seen = new Set();
    var io2 = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { en.isIntersecting ? seen.add(en.target) : seen.delete(en.target); });
      bar.classList.toggle("is-hidden", seen.size > 0);
    }, { threshold: 0.05 });
    targets.forEach(function (t) { io2.observe(t); });
  }
})();
