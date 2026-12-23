/* Greedy Navigation, adapted from http://codepen.io/lukejacksonn/pen/PwmwWV */
(function () {
  var nav = document.getElementById('site-nav');
  if (!nav) return;

  var button = nav.querySelector('button');
  var visible = nav.querySelector('.visible-links');
  var menu = nav.querySelector('.hidden-links');
  var pending = false;
  var widths = [];
  var fontSize;

  function setOpen(open) {
    menu.classList.toggle('hidden', !open);
    button.classList.toggle('close', open);
    button.setAttribute('aria-expanded', String(open));
  }

  function updateNav() {
    pending = false;
    // Responsive typography and web fonts invalidate measured link widths.
    var size = window.getComputedStyle(visible).fontSize;
    if (size !== fontSize) {
      while (menu.firstElementChild) visible.appendChild(menu.firstElementChild);
      widths = [];
      fontSize = size;
    }
    var width = nav.clientWidth;
    var available = width;

    // The last link to return frees the space reserved for the button.
    if (widths.length) available -= button.offsetWidth + 12;
    while (widths.length && widths[widths.length - 1] <= (widths.length === 1 ? width : available)) {
      visible.appendChild(menu.firstElementChild);
      widths.pop();
      if (!widths.length) available = width;
    }

    // Keep the site title visible even at the smallest viewport.
    if (!widths.length && visible.offsetWidth > width) {
      button.classList.remove('hidden');
      available = width - button.offsetWidth - 12;
    }
    while (visible.childElementCount > 1 && visible.offsetWidth > available) {
      widths.push(visible.offsetWidth);
      menu.insertBefore(visible.lastElementChild, menu.firstElementChild);
    }

    button.setAttribute('count', widths.length);
    if (!widths.length) {
      button.classList.add('hidden');
      setOpen(false);
    }
  }

  window.addEventListener('resize', function () {
    if (!pending) {
      pending = true;
      window.requestAnimationFrame(updateNav);
    }
  });
  button.addEventListener('click', function () {
    setOpen(menu.classList.contains('hidden'));
  });
  menu.addEventListener('click', function () {
    setOpen(false);
  });
  nav.addEventListener('keydown', function (event) {
    if (event.key === 'Escape' && !menu.classList.contains('hidden')) {
      setOpen(false);
      button.focus();
    }
  });

  updateNav();
  if (document.fonts) {
    document.fonts.ready.then(function () {
      fontSize = null;
      updateNav();
    });
  }
})();
