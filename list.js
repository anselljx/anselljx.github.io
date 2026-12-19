(function () {
  var page = document.querySelector("[data-list-page]");
  if (!page) return;
  var section = page.getAttribute("data-section");
  var postsUrl = page.getAttribute("data-posts-url");
  var pageSize = parseInt(page.getAttribute("data-page-size"), 10) || 10;
  var list = page.querySelector("[data-post-list]");
  var empty = page.querySelector("[data-empty]");
  var status = page.querySelector("[data-filter-status]");
  var summary = page.querySelector("[data-filter-summary]");
  var clear = page.querySelector("[data-clear-filters]");
  var pagination = page.querySelector("[data-pagination]");
  var form = document.querySelector(".search-form");
  var input = form ? form.querySelector('input[name="q"]') : null;
  var basePath = "/" + section + "/";
  var months = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  var state = { tag: "", year: "", month: "", q: "", page: 1 };
  var pageInvalid = false;
  var posts = [];
  var loaded = false;
  var searchTimer = null;
  function readParams() {
    var params = new URLSearchParams(window.location.search);
    state.tag = params.get("tag") || "";
    state.year = params.get("year") || "";
    var month = params.get("month") || "";
    if (/^\d{1,2}$/.test(month)) {
      month = month.padStart(2, "0");
    }
    state.month = month;
    state.q = (params.get("q") || "").trim();
    var rawPage = params.get("page");
    if (rawPage === null || rawPage === "") {
      state.page = 1;
    } else if (/^[1-9]\d*$/.test(rawPage)) {
      state.page = parseInt(rawPage, 10);
    } else {
      state.page = 1;
      pageInvalid = true;
    }
  }
  function updateUrl() {
    var params = new URLSearchParams();
    if (state.tag) params.set("tag", state.tag);
    if (state.year) params.set("year", state.year);
    if (state.month) params.set("month", state.month);
    if (state.q) params.set("q", state.q);
    if (state.page > 1) params.set("page", String(state.page));
    var query = params.toString();
    window.history.replaceState(null, "", basePath + (query ? "?" + query : ""));
  }
  function makeItem(post) {
    var item = document.createElement("li");
    item.className = "post-item";
    var head = document.createElement("div");
    head.className = "post-head";
    var title = document.createElement("a");
    title.className = "post-title";
    title.href = post.url;
    title.textContent = post.title;
    head.appendChild(title);
    var date = document.createElement("time");
    date.className = "post-date";
    date.dateTime = post.date;
    date.textContent = post.date;
    head.appendChild(date);
    item.appendChild(head);
    var summaryNode = document.createElement("p");
    summaryNode.className = "post-summary";
    summaryNode.textContent = post.summary;
    item.appendChild(summaryNode);
    return item;
  }
  function syncActive() {
    var links = document.querySelectorAll("a[data-filter]");
    Array.prototype.forEach.call(links, function (link) {
      var tag = link.getAttribute("data-tag");
      var year = link.getAttribute("data-year");
      var month = link.getAttribute("data-month");
      var active = false;
      if (tag !== null) {
        active = state.tag === tag;
      } else if (month !== null) {
        active = state.year === year && state.month === month;
      } else if (year !== null) {
        active = state.year === year;
      }
      link.classList.toggle("is-active", active);
    });
  }
  function renderStatus() {
    var parts = [];
    if (state.tag) parts.push("Tag: " + state.tag);
    if (state.year) parts.push("Year: " + state.year);
    if (state.month) parts.push("Month: " + (months[parseInt(state.month, 10)] || state.month));
    if (state.q) parts.push("Search: " + state.q);
    if (!parts.length) {
      status.hidden = true;
      summary.textContent = "";
      return;
    }
    summary.textContent = parts.join(" · ");
    status.hidden = false;
  }
  function filterPosts() {
    return posts.filter(function (post) {
      if (state.tag && post.tags.indexOf(state.tag) === -1) return false;
      if (state.year && post.date.slice(0, 4) !== state.year) return false;
      if (state.month && post.date.slice(5, 7) !== state.month) return false;
      if (state.q) {
        var needle = state.q.toLowerCase();
        var fields = [post.title, post.summary, post.tags.join(" "), post.text];
        var matched = fields.some(function (field) {
          return String(field).toLowerCase().indexOf(needle) !== -1;
        });
        if (!matched) return false;
      }
      return true;
    });
  }
  function pageTokens(current, total) {
    var tokens = [];
    if (total <= 7) {
      for (var i = 1; i <= total; i += 1) tokens.push(i);
      return tokens;
    }
    var start = Math.max(2, current - 1);
    var end = Math.min(total - 1, current + 1);
    if (current <= 3) {
      start = 2;
      end = 4;
    }
    if (current >= total - 2) {
      start = total - 3;
      end = total - 1;
    }
    tokens.push(1);
    if (start > 2) tokens.push("ellipsis");
    for (var j = start; j <= end; j += 1) tokens.push(j);
    if (end < total - 1) tokens.push("ellipsis");
    tokens.push(total);
    return tokens;
  }
  function goToPage(target) {
    var totalPages = Math.max(1, Math.ceil(filterPosts().length / pageSize));
    var pageNumber = Math.min(Math.max(1, target), totalPages);
    if (pageNumber === state.page) return;
    state.page = pageNumber;
    updateUrl();
    render();
    if (list) {
      list.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }
  function renderPagination(totalPages) {
    if (!pagination) return;
    pagination.innerHTML = "";
    if (totalPages <= 1) {
      pagination.hidden = true;
      return;
    }
    pagination.hidden = false;
    var prev = document.createElement("button");
    prev.type = "button";
    prev.className = "page-link";
    prev.textContent = "Previous";
    prev.disabled = state.page <= 1;
    prev.addEventListener("click", function () {
      goToPage(state.page - 1);
    });
    pagination.appendChild(prev);
    pageTokens(state.page, totalPages).forEach(function (token) {
      if (token === "ellipsis") {
        var dots = document.createElement("span");
        dots.className = "page-ellipsis";
        dots.textContent = "…";
        pagination.appendChild(dots);
        return;
      }
      if (token === state.page) {
        var current = document.createElement("span");
        current.className = "page-current";
        current.setAttribute("aria-current", "page");
        current.textContent = String(token);
        pagination.appendChild(current);
        return;
      }
      var button = document.createElement("button");
      button.type = "button";
      button.className = "page-link";
      button.textContent = String(token);
      button.setAttribute("aria-label", "Page " + token);
      button.addEventListener("click", function () {
        goToPage(token);
      });
      pagination.appendChild(button);
    });
    var next = document.createElement("button");
    next.type = "button";
    next.className = "page-link";
    next.textContent = "Next";
    next.disabled = state.page >= totalPages;
    next.addEventListener("click", function () {
      goToPage(state.page + 1);
    });
    pagination.appendChild(next);
  }
  function render() {
    syncActive();
    renderStatus();
    if (!loaded) return;
    var filtered = filterPosts();
    var totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
    var pageChanged = false;
    if (state.page > totalPages) {
      state.page = totalPages;
      pageChanged = true;
    }
    if (state.page < 1) {
      state.page = 1;
      pageChanged = true;
    }
    if (pageChanged || pageInvalid) {
      pageInvalid = false;
      updateUrl();
    }
    var start = (state.page - 1) * pageSize;
    var currentPosts = filtered.slice(start, start + pageSize);
    list.innerHTML = "";
    currentPosts.forEach(function (post) {
      list.appendChild(makeItem(post));
    });
    if (!posts.length) {
      empty.textContent = "No posts yet.";
      empty.hidden = false;
    } else if (!filtered.length) {
      empty.textContent = "No posts match your filters.";
      empty.hidden = false;
    } else {
      empty.hidden = true;
    }
    list.hidden = false;
    renderPagination(totalPages);
  }
  function refresh(resetPage) {
    if (resetPage) state.page = 1;
    updateUrl();
    render();
  }
  readParams();
  if (input) {
    input.value = state.q;
  }
  render();
  if (input) {
    input.addEventListener("input", function () {
      window.clearTimeout(searchTimer);
      searchTimer = window.setTimeout(function () {
        state.q = input.value.trim();
        refresh(true);
      }, 150);
    });
  }
  if (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      window.clearTimeout(searchTimer);
      state.q = input ? input.value.trim() : "";
      refresh(true);
    });
  }
  if (clear) {
    clear.addEventListener("click", function () {
      state.tag = "";
      state.year = "";
      state.month = "";
      state.q = "";
      if (input) input.value = "";
      window.clearTimeout(searchTimer);
      refresh(true);
    });
  }
  document.addEventListener("click", function (event) {
    var target = event.target;
    var link = target.closest ? target.closest("a[data-filter]") : null;
    if (!link) return;
    event.preventDefault();
    var tag = link.getAttribute("data-tag");
    var year = link.getAttribute("data-year");
    var month = link.getAttribute("data-month");
    if (tag !== null) {
      state.tag = state.tag === tag ? "" : tag;
    } else if (month !== null) {
      if (state.year === year && state.month === month) {
        state.month = "";
      } else {
        state.year = year;
        state.month = month;
      }
    } else if (year !== null) {
      if (state.year === year) {
        state.year = "";
        state.month = "";
      } else {
        state.year = year;
        state.month = "";
      }
    }
    refresh(true);
  });
  fetch(postsUrl)
    .then(function (response) {
      if (!response.ok) throw new Error("posts");
      return response.json();
    })
    .then(function (data) {
      posts = Array.isArray(data) ? data : [];
      loaded = true;
      render();
    })
    .catch(function () {});
})();
