// Institution filter for the team page. Without JavaScript every member is shown.
(function () {
  var bar = document.querySelector(".filters");
  if (!bar) return;
  var buttons = bar.querySelectorAll("button[data-filter]");
  var members = document.querySelectorAll(".member");
  var count = document.querySelector(".count");
  bar.hidden = false;

  function apply(filter) {
    var n = 0;
    members.forEach(function (m) {
      var show = filter === "all" || m.getAttribute("data-inst") === filter;
      m.hidden = !show;
      if (show) n++;
    });
    buttons.forEach(function (b) {
      b.setAttribute("aria-pressed", b.getAttribute("data-filter") === filter ? "true" : "false");
    });
    if (count) {
      count.textContent = n === 1 ? count.getAttribute("data-one")
                                  : count.getAttribute("data-many").replace("{n}", n);
    }
  }

  buttons.forEach(function (b) {
    b.addEventListener("click", function () { apply(b.getAttribute("data-filter")); });
  });
})();
