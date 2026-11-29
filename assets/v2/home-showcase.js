/* Homepage work showcase — the four story cards as one tabbed stage.
   Progressive enhancement: without this file all four cards stay stacked
   and readable; the tab strip only exists once this script runs. */
(function () {
  'use strict';

  var stage = document.querySelector('.story-stage');
  var stack = document.querySelector('[data-story-stack]');
  if (!stage || !stack) return;

  var cards = Array.prototype.slice.call(stack.querySelectorAll('[data-story-card]'));
  if (cards.length < 2) return;

  var meterCount = stage.querySelector('[data-story-count]');
  var meterFill = stage.querySelector('[data-story-fill]');

  var strip = document.createElement('div');
  strip.className = 'story-tabs';
  strip.setAttribute('role', 'group');
  strip.setAttribute('aria-label', 'Deliverable categories');

  var live = document.createElement('p');
  live.className = 'sr-only';
  live.setAttribute('aria-live', 'polite');

  var buttons = [];

  function show(index, announce) {
    cards.forEach(function (card, k) {
      var on = k === index;
      card.classList.toggle('is-on', on);
      if (buttons[k]) buttons[k].setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    if (meterCount) meterCount.textContent = '0' + (index + 1);
    if (meterFill) meterFill.style.width = ((index + 1) / cards.length * 100) + '%';
    if (announce) {
      var label = cards[index].querySelector('.storycard__label');
      live.textContent = (label ? label.textContent.trim() + ' — ' : '') + 'panel ' + (index + 1) + ' of ' + cards.length;
    }
  }

  cards.forEach(function (card, index) {
    var label = card.querySelector('.storycard__label');
    var title = card.querySelector('.storycard__title');
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'story-tabs__btn';
    btn.setAttribute('aria-pressed', index === 0 ? 'true' : 'false');
    btn.textContent = label ? label.textContent.trim() : 'Panel ' + (index + 1);
    if (title) btn.setAttribute('aria-controls', title.id);
    btn.addEventListener('click', function () { show(index, true); });
    btn.addEventListener('keydown', function (event) {
      var next = null;
      if (event.key === 'ArrowRight') next = (index + 1) % buttons.length;
      else if (event.key === 'ArrowLeft') next = (index - 1 + buttons.length) % buttons.length;
      else if (event.key === 'Home') next = 0;
      else if (event.key === 'End') next = buttons.length - 1;
      if (next === null) return;
      event.preventDefault();
      buttons[next].focus();
      show(next, true);
    });
    buttons.push(btn);
    strip.appendChild(btn);
  });

  stage.insertBefore(strip, stage.firstChild);
  stage.appendChild(live);
  stage.classList.add('is-tabbed');
  show(0, false);
})();
