/* ==========================================================
   contact.js — contact form validation (FR-07, US-05)
   No data leaves the browser: on success the form builds a
   mailto: link and the visitor's own mail app opens.
   Messages come from i18n.js through window.Site.t().
   ========================================================== */
(function () {
  "use strict";

  var RECIPIENT = "bekiseviskander@gmail.com";
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  var rules = {
    name: function (v) { return v.length >= 2 && v.length <= 80; },
    email: function (v) { return v.length <= 120 && EMAIL_RE.test(v); },
    message: function (v) { return v.length >= 10 && v.length <= 2000; }
  };
  var errorKeys = { name: "form.err.name", email: "form.err.email", message: "form.err.message" };

  function t(key) { return (window.Site && window.Site.t(key)) || ""; }

  function setError(field, show) {
    var error = document.getElementById(field.id + "-error");
    field.setAttribute("aria-invalid", show ? "true" : "false");
    error.textContent = show ? t(errorKeys[field.id]) : "";
    field.dataset.invalid = show ? "1" : "";
  }

  function validateField(field) {
    var ok = rules[field.id](field.value.trim());
    setError(field, !ok);
    return ok;
  }

  document.addEventListener("DOMContentLoaded", function () {
    var form = document.getElementById("contact-form");
    if (!form) { return; }
    var status = document.getElementById("form-status");
    var fields = ["name", "email", "message"].map(function (id) { return document.getElementById(id); });

    // re-check a field when the visitor leaves it, once it has been marked invalid
    fields.forEach(function (field) {
      field.addEventListener("blur", function () {
        if (field.dataset.invalid === "1") { validateField(field); }
      });
    });

    // keep visible error texts in the newly selected language
    document.addEventListener("languagechange", function () {
      fields.forEach(function (field) {
        if (field.dataset.invalid === "1") { setError(field, true); }
      });
      if (status.dataset.state) { status.textContent = t(status.dataset.state); }
    });

    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var firstInvalid = null;
      fields.forEach(function (field) {
        if (!validateField(field) && !firstInvalid) { firstInvalid = field; }
      });

      if (firstInvalid) {
        status.dataset.state = "form.err.summary";
        status.classList.add("is-error");
        status.textContent = t("form.err.summary");
        firstInvalid.focus();
        return;
      }

      var name = fields[0].value.trim();
      var email = fields[1].value.trim();
      var message = fields[2].value.trim();
      var body = message + "\n\n— " + name + " <" + email + ">";
      var href = "mailto:" + RECIPIENT +
        "?subject=" + encodeURIComponent(t("form.subject") + ": " + name) +
        "&body=" + encodeURIComponent(body);

      status.dataset.state = "form.ok";
      status.classList.remove("is-error");
      status.textContent = t("form.ok");
      window.location.href = href;
    });
  });
})();
