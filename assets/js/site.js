---
layout: none
---
{% include_relative plugins/jquery.greedy-navigation.js %}

(function () {
  var button = document.querySelector('.author__urls-wrapper button');
  if (!button) return;

  function setOpen(open) {
    button.classList.toggle('open', open);
    button.setAttribute('aria-expanded', String(open));
  }

  setOpen(false);
  button.addEventListener('click', function () {
    setOpen(!button.classList.contains('open'));
  });
  document.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && button.classList.contains('open')) {
      setOpen(false);
      button.focus();
    }
  });
})();
