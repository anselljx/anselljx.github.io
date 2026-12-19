(function () {
  var article = document.querySelector("article.post");
  if (!article) return;
  var articleBody = article.querySelector(".article-body");
  if (!articleBody) return;
  var foldEnabled = article.getAttribute("data-fold") !== "false";
  var zoomEnabled = article.getAttribute("data-zoom") !== "false";
  var supportsUntilFound = "onbeforematch" in document.createElement("div");
  var hiddenValue = supportsUntilFound ? "until-found" : "";
  var foldContents = [];

  function setFold(content, expanded) {
    if (expanded) {
      content.removeAttribute("hidden");
    } else {
      content.setAttribute("hidden", hiddenValue);
    }
    var heading = content.previousElementSibling;
    if (!heading) return;
    var button = heading.querySelector(".fold-toggle");
    if (!button) return;
    button.setAttribute("aria-expanded", expanded ? "true" : "false");
    button.setAttribute("aria-label", expanded ? "Collapse section" : "Expand section");
    button.textContent = expanded ? "▾" : "▸";
  }

  function revealTarget(target) {
    var node = target;
    while (node && node !== articleBody) {
      if (node.classList && node.classList.contains("fold-content") && node.hasAttribute("hidden")) {
        setFold(node, true);
      }
      node = node.parentElement;
    }
  }

  function setupFold() {
    if (!foldEnabled) return;
    var headings = Array.prototype.slice.call(articleBody.querySelectorAll("h2, h3"));
    headings.forEach(function (heading, index) {
      var level = parseInt(heading.tagName.charAt(1), 10);
      var content = document.createElement("div");
      content.className = "fold-content";
      content.id = "fold-content-" + index;
      var node = heading.nextElementSibling;
      while (node) {
        if (node.matches && node.matches(".footnote, .toc")) break;
        if (node.matches && node.matches("h1, h2, h3, h4, h5, h6")) {
          var nextLevel = parseInt(node.tagName.charAt(1), 10);
          if (nextLevel <= level) break;
        }
        var next = node.nextElementSibling;
        content.appendChild(node);
        node = next;
      }
      heading.parentNode.insertBefore(content, heading.nextSibling);
      var button = document.createElement("button");
      button.type = "button";
      button.className = "fold-toggle";
      button.setAttribute("aria-controls", content.id);
      button.setAttribute("aria-expanded", "true");
      button.setAttribute("aria-label", "Collapse section");
      button.textContent = "▾";
      button.addEventListener("click", function () {
        var expanded = button.getAttribute("aria-expanded") === "true";
        setFold(content, !expanded);
      });
      heading.insertBefore(button, heading.firstChild);
      foldContents.push(content);
    });
    if (!foldContents.length) return;
    var meta = article.querySelector(".post-meta");
    if (meta) {
      var actions = document.createElement("span");
      actions.className = "fold-actions";
      var collapseAll = document.createElement("button");
      collapseAll.type = "button";
      collapseAll.className = "fold-action";
      collapseAll.textContent = "Collapse all";
      collapseAll.addEventListener("click", function () {
        foldContents.forEach(function (content) {
          setFold(content, false);
        });
      });
      var expandAll = document.createElement("button");
      expandAll.type = "button";
      expandAll.className = "fold-action";
      expandAll.textContent = "Expand all";
      expandAll.addEventListener("click", function () {
        foldContents.forEach(function (content) {
          setFold(content, true);
        });
      });
      actions.appendChild(collapseAll);
      actions.appendChild(expandAll);
      meta.appendChild(actions);
    }
    if (supportsUntilFound) {
      articleBody.addEventListener("beforematch", function (event) {
        var target = event.target;
        revealTarget(target);
      }, true);
    }
  }

  function setupToc() {
    var toc = article.querySelector(".article-toc");
    if (!toc) return;
    var links = Array.prototype.slice.call(toc.querySelectorAll('a[href^="#"]'));
    if (!links.length) return;
    var headings = Array.prototype.slice.call(articleBody.querySelectorAll("h2[id], h3[id]"));
    if (!headings.length || !("IntersectionObserver" in window)) return;
    var visible = new Set();
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          visible.add(entry.target);
        } else {
          visible.delete(entry.target);
        }
      });
      if (!visible.size) return;
      var candidates = Array.from(visible).sort(function (a, b) {
        return a.getBoundingClientRect().top - b.getBoundingClientRect().top;
      });
      if (!candidates.length) return;
      var activeId = candidates[0].id;
      links.forEach(function (link) {
        var linkId = decodeURIComponent(link.getAttribute("href").slice(1));
        link.classList.toggle("is-active", linkId === activeId);
      });
    }, { rootMargin: "0px 0px 0px 0px", threshold: 0 });
    headings.forEach(function (heading) {
      observer.observe(heading);
    });
  }

  function setupZoom() {
    if (!zoomEnabled) return;
    var dialog = document.createElement("dialog");
    dialog.className = "image-zoom";
    dialog.setAttribute("aria-label", "Image preview");
    var zoomImage = document.createElement("img");
    dialog.appendChild(zoomImage);
    document.body.appendChild(dialog);
    dialog.addEventListener("click", function (event) {
      if (event.target === dialog) dialog.close();
    });
    var images = Array.prototype.slice.call(articleBody.querySelectorAll("img"));
    images.forEach(function (image) {
      if (image.closest("a")) return;
      image.classList.add("zoomable");
      image.addEventListener("click", function () {
        zoomImage.src = image.currentSrc || image.src;
        zoomImage.alt = image.alt || "";
        dialog.showModal();
      });
    });
  }

  function handleAnchorClick(event) {
    var target = event.target;
    if (!target || !target.closest) return;
    var link = target.closest('a[href^="#"]');
    if (!link || !article.contains(link)) return;
    var href = link.getAttribute("href");
    if (!href || href === "#") return;
    var id = decodeURIComponent(href.slice(1));
    var element = document.getElementById(id);
    if (!element || !article.contains(element)) return;
    event.preventDefault();
    revealTarget(element);
    if (window.history && window.history.pushState) {
      window.history.pushState(null, "", "#" + encodeURIComponent(id));
    } else {
      window.location.hash = id;
    }
    element.scrollIntoView();
  }

  function revealFromHash() {
    if (!window.location.hash) return;
    var id = decodeURIComponent(window.location.hash.slice(1));
    var element = document.getElementById(id);
    if (!element || !article.contains(element)) return;
    revealTarget(element);
    element.scrollIntoView();
  }

  setupFold();
  setupToc();
  setupZoom();
  article.addEventListener("click", handleAnchorClick);
  window.addEventListener("hashchange", revealFromHash);
  revealFromHash();
})();
