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
})();
