/* Short contact form: three answers become a WhatsApp message or an e-mail. Nothing is stored or sent from here;
   the visitor sees the message in their own app and presses send. The form is a ticket: its stub shows the answers. */
(function () {
  'use strict';
  var f = document.querySelector('[data-lead]');
  if (!f) return;
  function text() {
    var need = f.querySelector('[name=need]:checked');
    return 'Hi Nayeem, I\'m ' + f.elements.name.value.trim() + '.\nBusiness: ' + f.elements.business.value +
      '\nI need: ' + (need ? need.value.charAt(0).toLowerCase() + need.value.slice(1) : 'not sure yet');
  }
  function ok() {
    var n = f.elements.name;
    n.setCustomValidity(n.value.trim() ? '' : 'Please add your name.');
    return f.reportValidity();
  }
  f.elements.name.addEventListener('input', function () { this.setCustomValidity(''); });
  // the stub fills itself in while you write
  var stub = f.querySelector('.tk-b');
  function put(k, v) { var el = stub && stub.querySelector('[data-tk=' + k + ']'); if (el) el.textContent = v; }
  function print() {
    var need = f.querySelector('[name=need]:checked');
    put('name', f.elements.name.value.trim() || 'Your name');
    put('what', need ? need.nextElementSibling.textContent : '');
    put('biz', f.elements.business.value);
  }
  f.addEventListener('input', print);
  f.addEventListener('change', print);
  print();
  function tear() { if (!stub) return; f.classList.remove('torn'); void f.offsetWidth; f.classList.add('torn'); setTimeout(function () { f.classList.remove('torn'); }, 2600); }
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!ok()) return;
    var url = 'https://wa.me/' + f.getAttribute('data-wa') + '?text=' + encodeURIComponent(text());
    tear();
    window.open(url, '_blank', 'noopener');
  });
  f.querySelector('[data-by-mail]').addEventListener('click', function () {
    if (ok()) location.href = 'mailto:' + f.getAttribute('data-mail') + '?subject=' + encodeURIComponent('Website enquiry') + '&body=' + encodeURIComponent(text());
  });
})();
