/* ECSL: mobile menu, contents highlight, publication filter */
(function () {
  'use strict';
  var btn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
  if (btn && nav) {
    btn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { nav.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); btn.focus(); }
    });
  }

  /* highlight the contents entry of the section in view */
  var links = Array.prototype.slice.call(document.querySelectorAll('.toc a'));
  if (links.length && 'IntersectionObserver' in window) {
    var map = {};
    links.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        links.forEach(function (a) { a.classList.remove('on'); });
        var a = map[en.target.id]; if (a) a.classList.add('on');
      });
    }, { rootMargin: '-30% 0px -60% 0px' });
    Object.keys(map).forEach(function (id) { var s = document.getElementById(id); if (s) io.observe(s); });
    links[0].classList.add('on');
  }

  /* publication filter buttons */
  document.addEventListener('click', function (e) {
    var t = e.target.closest ? e.target.closest('.tab[data-filter]') : null;
    if (!t) return;
    var f = t.getAttribute('data-filter');
    Array.prototype.forEach.call(document.querySelectorAll('.tab[data-filter]'), function (b) { b.setAttribute('aria-pressed', b === t ? 'true' : 'false'); });
    Array.prototype.forEach.call(document.querySelectorAll('.pubs[data-live="pubs"] li[data-kind]'), function (li) {
      li.hidden = !(f === 'all' || li.getAttribute('data-kind') === f);
    });
  });

  /* gentle reveal of cards as they scroll into view */
  var cards = document.querySelectorAll('.card, .sec .h');
  if ('IntersectionObserver' in window && !(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) {
    var ro = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); ro.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    Array.prototype.forEach.call(cards, function (c) { c.classList.add('reveal'); ro.observe(c); });
  }
})();

/* Content guard: no right-click menu and no dragging of pictures (form fields excepted) */
(function () {
  function field(t) { return t && t.closest && t.closest('input, textarea, select, [contenteditable="true"]'); }
  document.addEventListener('contextmenu', function (e) { if (!field(e.target)) e.preventDefault(); });
  document.addEventListener('dragstart', function (e) { if (e.target && e.target.tagName === 'IMG') e.preventDefault(); });
})();
