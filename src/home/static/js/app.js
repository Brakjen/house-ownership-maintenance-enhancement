// Adds a show/hide toggle beside every password field.
// User-facing labels are Nynorsk; the code is English (Constitution III).
(function () {
  "use strict";

  var SHOW = "Vis";
  var HIDE = "Skjul";

  function addToggle(input) {
    var wrap = document.createElement("div");
    wrap.className = "reveal-wrap";
    input.parentNode.insertBefore(wrap, input);
    wrap.appendChild(input);

    var button = document.createElement("button");
    button.type = "button";
    button.className = "reveal";
    button.textContent = SHOW;
    button.setAttribute("aria-label", SHOW);
    button.addEventListener("click", function () {
      var reveal = input.type === "password";
      input.type = reveal ? "text" : "password";
      button.textContent = reveal ? HIDE : SHOW;
      button.setAttribute("aria-label", reveal ? HIDE : SHOW);
    });
    wrap.appendChild(button);
  }

  var fields = document.querySelectorAll('input[type="password"]');
  Array.prototype.forEach.call(fields, addToggle);

  // Tabbed panels: reveal the [data-panel] matching the clicked [data-tab].
  // The .tabbed-ready class gates panel hiding, so without JS every panel shows.
  function initTabs() {
    var groups = document.querySelectorAll(".tabbed");
    Array.prototype.forEach.call(groups, function (group) {
      group.classList.add("tabbed-ready");
      var tabs = group.querySelectorAll("[data-tab]");
      var panels = group.querySelectorAll("[data-panel]");
      Array.prototype.forEach.call(tabs, function (tab) {
        tab.addEventListener("click", function () {
          var name = tab.getAttribute("data-tab");
          Array.prototype.forEach.call(tabs, function (other) {
            var on = other === tab;
            other.classList.toggle("active", on);
            other.setAttribute("aria-selected", on ? "true" : "false");
          });
          Array.prototype.forEach.call(panels, function (panel) {
            panel.classList.toggle(
              "active",
              panel.getAttribute("data-panel") === name
            );
          });
        });
      });
    });
  }
  initTabs();
})();
