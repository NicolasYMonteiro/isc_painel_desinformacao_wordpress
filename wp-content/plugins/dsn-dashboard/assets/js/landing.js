(function () {
  document.addEventListener("click", function (event) {
    var accBtn = event.target.closest(".lp-acc__btn");
    if (accBtn) {
      var item = accBtn.closest(".lp-acc__item");
      var open = item.classList.toggle("is-open");
      accBtn.setAttribute("aria-expanded", open ? "true" : "false");
      var panel = item.querySelector(".lp-acc__panel");
      if (panel) {
        if (open) {
          panel.removeAttribute("hidden");
        } else {
          panel.setAttribute("hidden", "");
        }
      }
      return;
    }

    var jump = event.target.closest("a[href^='#']");
    if (!jump) {
      return;
    }
    var isSectionJump =
      jump.classList.contains("lp-btn--hero") ||
      jump.classList.contains("lp-nav__link") ||
      jump.classList.contains("lp-logo-link");
    if (!isSectionJump) {
      return;
    }
    var id = jump.getAttribute("href");
    if (!id || id === "#") {
      return;
    }
    var target = document.querySelector(id);
    if (!target) {
      return;
    }
    event.preventDefault();
    target.scrollIntoView({ behavior: "smooth", block: "start" });
    if (history.replaceState) {
      history.replaceState(null, "", id);
    }
  });
})();
