/* PersonaLayer project site: progressive enhancements only.
   Every page works without this file. No external requests. */
(function () {
  'use strict';

  var doc = document;

  function each(list, fn) {
    Array.prototype.forEach.call(list, fn);
  }

  /* ---------- Mobile navigation ---------- */

  function initNav() {
    var toggle = doc.querySelector('.nav-toggle');
    var nav = doc.getElementById('primary-nav');
    if (!toggle || !nav) return;

    function setOpen(open) {
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      nav.classList.toggle('is-open', open);
    }

    toggle.addEventListener('click', function () {
      setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    });

    doc.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        toggle.focus();
      }
    });

    var wide = window.matchMedia('(min-width: 48em)');
    function onWidthChange() {
      if (wide.matches) setOpen(false);
    }
    if (wide.addEventListener) {
      wide.addEventListener('change', onWidthChange);
    } else if (wide.addListener) {
      wide.addListener(onWidthChange);
    }
  }

  /* ---------- Contents list on long pages ----------
     A small inline script right after the contents list closes it on narrow
     screens before the article is drawn, so the page does not jump. Here we
     only reopen it if the window is widened to the two-column layout. */

  function initToc() {
    var details = doc.querySelector('.toc details');
    if (!details) return;
    var wide = window.matchMedia('(min-width: 64em)');
    function onWidthChange() {
      if (wide.matches) details.open = true;
    }
    if (wide.addEventListener) {
      wide.addEventListener('change', onWidthChange);
    } else if (wide.addListener) {
      wide.addListener(onWidthChange);
    }
  }

  /* ---------- Scrollable regions ----------
     Wide tables and code blocks carry tabindex="0" in the HTML so that keyboard
     users can scroll them, also without JavaScript. Regions that do not scroll
     at the current width are taken out of the tab order, and put back when
     they start to scroll (resize, text zoom). */

  function initScrollRegions() {
    var regions = doc.querySelectorAll('[role="region"][tabindex="0"]');
    if (!regions.length) return;

    function update() {
      each(regions, function (el) {
        if (el.scrollWidth > el.clientWidth + 1) {
          el.setAttribute('tabindex', '0');
        } else if (doc.activeElement !== el) {
          el.removeAttribute('tabindex');
        }
      });
    }

    update();
    window.addEventListener('resize', update);
    if (window.ResizeObserver) {
      var observer = new ResizeObserver(update);
      each(regions, function (el) {
        observer.observe(el);
      });
    }
  }

  /* ---------- Copy buttons ---------- */

  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var area = doc.createElement('textarea');
      area.value = text;
      area.setAttribute('readonly', '');
      area.style.position = 'fixed';
      area.style.top = '-1000px';
      area.style.opacity = '0';
      doc.body.appendChild(area);
      area.select();
      var ok = false;
      try {
        ok = doc.execCommand('copy');
      } catch (err) {
        ok = false;
      }
      doc.body.removeChild(area);
      if (ok) {
        resolve();
      } else {
        reject(new Error('Copy failed'));
      }
    });
  }

  function initCopy() {
    each(doc.querySelectorAll('[data-copy-target]'), function (button) {
      var target = doc.getElementById(button.getAttribute('data-copy-target'));
      var status = doc.getElementById(button.getAttribute('data-copy-status'));
      if (!target || !status) return;

      var wrap = button.closest('.copy-wrap');
      if (wrap) wrap.hidden = false;
      button.hidden = false;

      var timer = null;
      function say(message) {
        status.textContent = '';
        window.setTimeout(function () {
          status.textContent = message;
        }, 60);
        window.clearTimeout(timer);
        timer = window.setTimeout(function () {
          status.textContent = '';
        }, 6000);
      }

      button.addEventListener('click', function () {
        copyText(target.textContent.replace(/\s+$/, '') + '\n').then(
          function () {
            say('Copied');
          },
          function () {
            say('Copy failed. Select the text and copy it manually.');
          }
        );
      });
    });
  }

  /* ---------- Persona explorer ---------- */

  function normalise(value) {
    var text = String(value).toLowerCase();
    if (text.normalize) {
      text = text.normalize('NFD').replace(/[̀-ͯ]/g, '');
    }
    return text.replace(/[‘’]/g, "'").replace(/\s+/g, ' ').trim();
  }

  /* Lower case, letters and digits only, so that search can match the start
     of words: "motion" finds "motion visuals" but not "Emotional". */
  function words(value) {
    return normalise(value).replace(/[^a-z0-9']+/g, ' ').trim();
  }

  function initPersonas() {
    var root = doc.getElementById('persona-explorer');
    if (!root) return;

    var controls = root.querySelector('[data-explorer-controls]');
    var input = doc.getElementById('persona-search');
    var status = doc.getElementById('persona-count');
    var reset = doc.getElementById('persona-reset');
    var empty = doc.getElementById('persona-empty');
    var emptyReset = doc.getElementById('persona-empty-reset');
    var buttons = root.querySelectorAll('.filter-btn');
    var groups = root.querySelectorAll('.persona-group');
    var cards = root.querySelectorAll('.persona');
    if (!controls || !input || !status || !cards.length) return;

    var total = cards.length;
    var category = 'all';
    var announceTimer = null;

    var index = [];
    each(cards, function (card) {
      var group = card.closest('.persona-group');
      var heading = group ? group.querySelector('h3') : null;
      var parts = [
        card.getAttribute('data-id') || '',
        card.querySelector('.persona-title') ? card.querySelector('.persona-title').textContent : '',
        card.querySelector('.persona-desc') ? card.querySelector('.persona-desc').textContent : '',
        card.querySelector('.persona-needs-text') ? card.querySelector('.persona-needs-text').textContent : '',
        heading ? heading.getAttribute('data-name') || '' : ''
      ];
      index.push({
        card: card,
        category: card.getAttribute('data-category'),
        text: ' ' + words(parts.join(' '))
      });
    });

    function categoryName(code) {
      var button = root.querySelector('.filter-btn[data-category="' + code + '"]');
      return button ? button.getAttribute('data-name') : code;
    }

    function message(shown, query) {
      var filtered = category !== 'all' || query;
      if (!filtered) return 'Showing all ' + total + ' personas.';
      var text = shown === 0 ? 'No personas found' : 'Showing ' + shown + ' of ' + total + ' personas';
      if (category !== 'all') text += ' in ' + categoryName(category);
      if (query) text += ' matching “' + query + '”';
      return text + '.';
    }

    function apply(announceNow) {
      var query = input.value.trim();
      var terms = words(query).split(' ').filter(Boolean);
      var shown = 0;

      index.forEach(function (item) {
        var visible = (category === 'all' || item.category === category) &&
          terms.every(function (term) { return item.text.indexOf(' ' + term) !== -1; });
        item.card.hidden = !visible;
        if (visible) shown += 1;
      });

      each(groups, function (group) {
        group.hidden = !group.querySelector('.persona:not([hidden])');
      });

      if (empty) empty.hidden = shown !== 0;
      if (reset) reset.hidden = category === 'all' && terms.length === 0;

      var text = message(shown, query);
      window.clearTimeout(announceTimer);
      if (announceNow) {
        status.textContent = text;
      } else {
        announceTimer = window.setTimeout(function () {
          status.textContent = text;
        }, 450);
      }
    }

    function setCategory(code) {
      category = code;
      each(buttons, function (button) {
        button.setAttribute('aria-pressed', button.getAttribute('data-category') === code ? 'true' : 'false');
      });
    }

    function clearAll() {
      input.value = '';
      setCategory('all');
      apply(true);
      input.focus();
    }

    each(buttons, function (button) {
      button.addEventListener('click', function () {
        setCategory(button.getAttribute('data-category'));
        apply(true);
      });
    });

    input.addEventListener('input', function () {
      apply(false);
    });

    input.addEventListener('keydown', function (event) {
      if (event.key === 'Enter') {
        event.preventDefault();
        apply(true);
      }
    });

    if (reset) reset.addEventListener('click', clearAll);
    if (emptyReset) emptyReset.addEventListener('click', clearAll);

    controls.hidden = false;
    setCategory('all');
    apply(true);
  }

  function init() {
    initScrollRegions();
    initNav();
    initToc();
    initCopy();
    initPersonas();
  }

  if (doc.readyState === 'loading') {
    doc.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
