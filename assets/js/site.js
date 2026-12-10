// KARYVN Technologies: footer year and phone menu.
(function () {
  "use strict";

  var year = document.querySelector("[data-year]");
  if (year) year.textContent = String(new Date().getFullYear());

  var button = document.querySelector(".bar__menu");
  var menu = document.getElementById("menu");
  if (!button || !menu) return;

  function setOpen(open) {
    menu.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
    button.textContent = open ? "Close" : "Menu";
    document.documentElement.classList.toggle("menu-open", open);
  }

  button.addEventListener("click", function () {
    setOpen(menu.hidden);
  });
  menu.addEventListener("click", function (e) {
    if (e.target.closest("a")) setOpen(false);
  });
  // A tap on the dimmed page behind the menu closes it.
  document.addEventListener("click", function (e) {
    if (!menu.hidden && !e.target.closest(".bar")) setOpen(false);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !menu.hidden) {
      setOpen(false);
      button.focus();
    }
  });

  // Close the phone menu if the window grows to desktop width.
  var wide = window.matchMedia("(min-width: 761px)");
  var onChange = function (mq) { if (mq.matches) setOpen(false); };
  if (wide.addEventListener) wide.addEventListener("change", onChange);
  else if (wide.addListener) wide.addListener(onChange);
})();
