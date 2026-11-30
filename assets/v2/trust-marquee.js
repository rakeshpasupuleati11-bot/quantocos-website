/* Homepage trust marquee — accessible pause control.
   The scroll itself is CSS-only and pauses on hover and focus;
   this script only wires the explicit pause/resume button. */
(function () {
  'use strict';

  var root = document.querySelector('[data-tm]');
  if (!root) return;
  var btn = root.querySelector('[data-tm-pause]');
  if (!btn) return;

  function set(paused) {
    root.setAttribute('data-paused', paused ? 'true' : 'false');
    btn.setAttribute('aria-pressed', paused ? 'true' : 'false');
    btn.setAttribute('aria-label', paused ? 'Resume the trust marquee' : 'Pause the trust marquee');
  }

  btn.addEventListener('click', function () {
    set(root.getAttribute('data-paused') !== 'true');
  });
})();
