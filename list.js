(function () {
  var page = document.querySelector("[data-list-page]");
  if (!page) return;
  var section = page.getAttribute("data-section");
  var postsUrl = page.getAttribute("data-posts-url");
  var list = page.querySelector("[data-post-list]");
  var empty = page.querySelector("[data-empty]");
  var status = page.querySelector("[data-filter-status]");
  var summary = page.querySelector("[data-filter-summary]");
  var clear = page.querySelector("[data-clear-filters]");
  var form = document.querySelector(".search-form");
  var input = form ? form.querySelector('input[name="q"]') : null;
  var basePath = "/" + section + "/";
  var state = { tag: "", year: "", month: "", q: "" };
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
  }
  function updateUrl() {
    var params = new URLSearchParams();
    if (state.tag) params.set("tag", state.tag);
    if (state.year) params.set("year", state.year);
    if (state.month) params.set("month", state.month);
    if (state.q) params.set("q", state.q);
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
    if (state.tag) parts.push("标签：" + state.tag);
    if (state.year) parts.push("年份：" + state.year);
    if (state.month) parts.push("月份：" + state.month);
    if (state.q) parts.push("搜索：" + state.q);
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
  function render() {
    syncActive();
    renderStatus();
    if (!loaded) return;
    var filtered = filterPosts();
    list.innerHTML = "";
    filtered.forEach(function (post) {
      list.appendChild(makeItem(post));
    });
    if (!posts.length) {
      empty.textContent = "这里还没有文章。";
      empty.hidden = false;
    } else if (!filtered.length) {
      empty.textContent = "没有符合条件的文章。";
      empty.hidden = false;
    } else {
      empty.hidden = true;
    }
    list.hidden = false;
  }
  function refresh() {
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
        refresh();
      }, 150);
    });
  }
  if (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      window.clearTimeout(searchTimer);
      state.q = input ? input.value.trim() : "";
      refresh();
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
      refresh();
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
    refresh();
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
