(function () {
  var root = document.documentElement;
  var button = document.querySelector(".theme-toggle");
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
    if (button) {
      var label = theme === "dark" ? "Switch to light" : "Switch to dark";
      button.setAttribute("aria-label", label);
      button.setAttribute("title", label);
    }
  }
  function current() {
    return root.getAttribute("data-theme") === "dark" ? "dark" : "light";
  }
  apply(current());
  if (button) {
    button.addEventListener("click", function () {
      var next = current() === "dark" ? "light" : "dark";
      manual = true;
      try {
        localStorage.setItem("theme", next);
      } catch (error) {}
      apply(next);
    });
  }
  if (media && media.addEventListener) {
    media.addEventListener("change", function (event) {
      if (!manual) {
        apply(event.matches ? "dark" : "light");
      }
    });
  }
})();
