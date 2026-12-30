/* Contact: the sentence on the page becomes a WhatsApp message or an e-mail. Nothing is stored or sent from here;
   the visitor sees the message in their own app and presses send. */
(function () {
  'use strict';
  var f = document.querySelector('[data-lead]');
  if (!f) return;
  var el = f.elements, rule = document.createElement('span');
  rule.setAttribute('aria-hidden', 'true'); rule.style.cssText = 'position:absolute;visibility:hidden;white-space:pre;left:0;top:0'; f.querySelector('.sy-s').appendChild(rule);
  // each gap is as wide as what is in it
  function fit() {
    [el.name, el.business, el.need].forEach(function (x) {
      var s = x.tagName === 'SELECT'; rule.textContent = s ? (x.options[x.selectedIndex] || {}).text : x.value || x.placeholder;
      x.style.width = Math.min(rule.offsetWidth * 1.01 + parseFloat(getComputedStyle(x).fontSize) * (s ? .78 : .06), f.clientWidth) + 'px';
    });
  }
  function text() { return 'Hi Nayeem, I\'m ' + el.name.value.trim() + '. I run ' + el.business.options[el.business.selectedIndex].text + ' and I need ' + el.need.options[el.need.selectedIndex].text + '.'; }
  function ok() { el.name.setCustomValidity(el.name.value.trim() ? '' : 'Please add your name.'); return f.reportValidity(); }
  el.name.addEventListener('input', function () { this.setCustomValidity(''); });
  f.addEventListener('input', fit); f.addEventListener('change', fit); window.addEventListener('resize', fit); fit();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(fit);
  f.addEventListener('submit', function (e) { e.preventDefault(); if (ok()) window.open('https://wa.me/' + f.getAttribute('data-wa') + '?text=' + encodeURIComponent(text()), '_blank', 'noopener'); });
  f.querySelector('[data-by-mail]').addEventListener('click', function () { if (ok()) location.href = 'mailto:' + f.getAttribute('data-mail') + '?subject=' + encodeURIComponent('Website enquiry') + '&body=' + encodeURIComponent(text()); });
})();
