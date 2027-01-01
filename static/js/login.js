// Staff sign-in: show/hide password button. Hidden without JavaScript; the form works either way.
document.addEventListener("DOMContentLoaded", function () {
  "use strict";
  var button = document.querySelector(".pw-toggle");
  var input = document.getElementById("id_password");
  if (!button || !input) { return; }
  button.hidden = false;
  button.addEventListener("click", function () {
    var show = input.type === "password";
    input.type = show ? "text" : "password";
    button.setAttribute("aria-pressed", show ? "true" : "false");
    button.setAttribute("aria-label", show ? button.dataset.hide : button.dataset.show);
    input.focus();
  });
  // Always submit as a password field, so the browser never stores it as plain text.
  input.form.addEventListener("submit", function () { input.type = "password"; });
});
