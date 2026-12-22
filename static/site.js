(function () {
  var root = document.documentElement;
  var media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
  var stored = null;
  try {
    stored = localStorage.getItem("theme");
  } catch (error) {
    stored = null;
  }
  var manual = stored === "light" || stored === "dark";
  function apply(theme) {
    root.setAttribute("data-theme", theme);
    var button = document.querySelector(".theme-toggle");
    if (button) {
      var label = theme === "dark" ? "Switch to light" : "Switch to dark";
      button.setAttribute("aria-label", label);
      button.setAttribute("title", label);
    }
  }
  function current() {
    return root.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }
  function bind() {
    var button = document.querySelector(".theme-toggle");
    if (!button) return;
    apply(current());
    button.addEventListener("click", function () {
      var next = current() === "dark" ? "light" : "dark";
      manual = true;
      try {
        localStorage.setItem("theme", next);
      } catch (error) {}
      apply(next);
    });
  }
  apply(manual ? stored : (media && media.matches ? "dark" : "light"));
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bind);
  } else {
    bind();
  }
  function bindTopButton() {
    var topButton = document.querySelector(".back-to-top");
    if (!topButton) return;
    function update() {
      topButton.hidden = window.scrollY < 200;
    }
    topButton.addEventListener("click", function () {
      var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      window.scrollTo({ top: 0, behavior: reduced ? "auto" : "smooth" });
    });
    window.addEventListener("scroll", update, { passive: true });
    update();
  }
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bindTopButton);
  } else {
    bindTopButton();
  }
  if (media && media.addEventListener) {
    media.addEventListener("change", function (event) {
      if (!manual) {
        apply(event.matches ? "dark" : "light");
      }
    });
  }
})();
