/* Portfolio behaviour: theme toggle, purification stepper, chromatogram toy.
   Everything here is progressive enhancement — index.html is complete without it. */
(function () {
  'use strict';

  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ------------------------------------------------------------ theme */

  var root = document.documentElement;
  var toggle = document.getElementById('theme-toggle');
  var label = document.getElementById('theme-label');
  var iconSlot = document.getElementById('theme-icon');

  var SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M19.1 4.9l-1.4 1.4M6.3 17.7l-1.4 1.4"/></svg>';
  var MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z"/></svg>';

  function currentIsDark() {
    if (root.dataset.theme) return root.dataset.theme === 'dark';
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  }

  function paintToggle() {
    if (!toggle) return;
    var dark = currentIsDark();
    // The button offers the *other* theme.
    label.textContent = dark ? 'Light' : 'Dark';
    iconSlot.innerHTML = dark ? SUN : MOON;
    toggle.setAttribute('aria-pressed', dark ? 'true' : 'false');
    toggle.setAttribute('aria-label', 'Switch to ' + (dark ? 'light' : 'dark') + ' theme');
  }

  if (toggle) {
    paintToggle();
    toggle.addEventListener('click', function () {
      var next = currentIsDark() ? 'light' : 'dark';
      root.dataset.theme = next;
      try { localStorage.setItem('theme', next); } catch (e) { /* private mode */ }
      paintToggle();
    });
    window.matchMedia('(prefers-color-scheme: dark)').addEventListener('change', paintToggle);
  }

  /* ------------------------------------------------------------ footer year */

  var yearEl = document.getElementById('year');
  if (yearEl) yearEl.textContent = String(new Date().getFullYear());

  /* ------------------------------------------------------------ resume button */
  /* assets/resume.pdf may not be in place yet; never hand anyone a broken file. */

  var missing = document.querySelectorAll('.resume-missing');
  Array.prototype.forEach.call(missing, function (a) {
    a.addEventListener('click', function (ev) {
      ev.preventDefault();
      // The PDF may have been added without re-running scripts/build.py.
      fetch(a.getAttribute('href'), { method: 'HEAD' })
        .then(function (r) {
          if (r.ok) { window.location.href = a.getAttribute('href'); return; }
          throw new Error('missing');
        })
        .catch(function () {
          var mail = document.querySelector('a[href^="mailto:"]');
          if (mail) mail.focus();
        });
    });
  });

  /* ------------------------------------------------------------ purification stepper */

  var figure = document.getElementById('purif-figure');
  var dotsWrap = document.getElementById('purif-dots');

  if (figure && dotsWrap) {
    var stages = figure.querySelectorAll('.stage-group');
    var dots = dotsWrap.querySelectorAll('button');
    var titleEl = document.getElementById('purif-title');
    var textEl = document.getElementById('purif-text');
    var playBtn = document.getElementById('purif-play');
    var playLabel = document.getElementById('purif-play-label');

    // Captions are read back out of the static fallback list, so content.json
    // stays the only place the words live.
    var steps = Array.prototype.map.call(
      document.querySelectorAll('.purif-static li'),
      function (li) {
        var strong = li.querySelector('strong');
        return {
          title: strong ? strong.textContent.replace(/\.$/, '') : '',
          text: li.textContent.replace(strong ? strong.textContent : '', '').trim()
        };
      }
    );

    var current = 0;
    var timer = null;

    function show(i, announce) {
      current = (i + stages.length) % stages.length;
      Array.prototype.forEach.call(stages, function (g, n) {
        g.classList.toggle('is-active', n === current);
      });
      Array.prototype.forEach.call(dots, function (b, n) {
        b.setAttribute('aria-current', n === current ? 'true' : 'false');
      });
      if (steps[current]) {
        titleEl.textContent = steps[current].title;
        textEl.textContent = steps[current].text;
      }
      if (announce === false) return;
    }

    function stop() {
      if (timer) { clearInterval(timer); timer = null; }
      if (playBtn) {
        playLabel.textContent = 'Play';
        playBtn.setAttribute('aria-label', 'Play the purification walkthrough');
      }
    }

    function start() {
      if (timer) return;
      timer = setInterval(function () { show(current + 1); }, 3200);
      playLabel.textContent = 'Pause';
      playBtn.setAttribute('aria-label', 'Pause the purification walkthrough');
    }

    Array.prototype.forEach.call(dots, function (b) {
      b.addEventListener('click', function () {
        stop();
        show(parseInt(b.dataset.step, 10));
      });
    });

    if (playBtn) {
      playBtn.setAttribute('aria-label', 'Play the purification walkthrough');
      playBtn.addEventListener('click', function () { timer ? stop() : start(); });
    }

    // Autoplay only when the section is on screen, and never under reduced motion.
    if (!reduced.matches && 'IntersectionObserver' in window) {
      var seen = false;
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting && !seen) { seen = true; start(); }
          else if (!en.isIntersecting) { stop(); }
        });
      }, { threshold: 0.4 });
      io.observe(figure);
    }

    show(0);
  }

  /* ------------------------------------------------------------ chromatogram toy */
  /* ILLUSTRATIVE. A toy equation for intuition, not a simulation and not real data.
     This mirrors toy_curves() / toy_path() in scripts/build.py exactly, so the
     server-rendered first frame and the live frame agree. */

  var W = 560, H = 300, PAD_L = 44, PAD_R = 16, PAD_T = 16, PAD_B = 38;
  var PW = W - PAD_L - PAD_R, PH = H - PAD_T - PAD_B;

  var SPECIES = [
    { key: 'mono', rt: 1.00, w: 1.00, h: 1.00 },
    { key: 'agg', rt: 1.26, w: 1.18, h: 0.42 },
    { key: 'hcp', rt: 0.68, w: 1.45, h: 0.30 }
  ];

  function curves(slope, charge) {
    var out = {};
    SPECIES.forEach(function (s) {
      var centre = (0.18 + 0.52 * charge * s.rt) / (0.35 + 0.65 * slope);
      centre = Math.min(Math.max(centre, 0.06), 0.97);
      var width = (0.055 + 0.075 * (1 - slope)) * s.w;
      out[s.key] = { centre: centre, width: width, height: s.h };
    });
    return out;
  }

  function peakPath(c) {
    var pts = [], steps = 160;
    for (var i = 0; i <= steps; i++) {
      var t = i / steps;
      var y = c.height * Math.exp(-Math.pow(t - c.centre, 2) / (2 * c.width * c.width));
      pts.push((PAD_L + t * PW).toFixed(1) + ' ' + (PAD_T + PH - y * PH * 0.82).toFixed(1));
    }
    return 'M ' + pts.join(' L ');
  }

  function saltPath(slope) {
    var hold = 0.12;
    var end = hold + (1 - hold) * (1.05 - 0.75 * slope);
    var pts = [];
    for (var i = 0; i <= 60; i++) {
      var t = i / 60;
      var frac = t <= hold ? 0 : Math.min((t - hold) / Math.max(end - hold, 1e-6), 1);
      pts.push((PAD_L + t * PW).toFixed(1) + ' ' + (PAD_T + PH - frac * PH * 0.9).toFixed(1));
    }
    return 'M ' + pts.join(' L ');
  }

  var slopeIn = document.getElementById('slope');
  var chargeIn = document.getElementById('charge');

  if (slopeIn && chargeIn) {
    var words = ['very shallow', 'shallow', 'medium', 'steep', 'very steep'];
    var chargeWords = ['very low', 'low', 'medium', 'high', 'very high'];
    var refs = {
      mono: document.getElementById('trace-mono'),
      agg: document.getElementById('trace-agg'),
      hcp: document.getElementById('trace-hcp')
    };
    var salt = document.getElementById('trace-salt');
    var rtMono = document.getElementById('rt-mono');
    var rtAgg = document.getElementById('rt-agg');
    var rtGap = document.getElementById('rt-gap');
    var slopeVal = document.getElementById('slope-val');
    var chargeVal = document.getElementById('charge-val');

    function word(list, v) {
      return list[Math.min(list.length - 1, Math.floor(v * list.length))];
    }

    function redraw() {
      var slope = slopeIn.value / 100;
      var charge = chargeIn.value / 100;
      var c = curves(slope, charge);
      Object.keys(refs).forEach(function (k) {
        if (refs[k]) refs[k].setAttribute('d', peakPath(c[k]));
      });
      if (salt) salt.setAttribute('d', saltPath(slope));

      slopeVal.textContent = word(words, slope);
      chargeVal.textContent = word(chargeWords, charge);
      slopeIn.setAttribute('aria-valuetext', word(words, slope) + ' gradient');
      chargeIn.setAttribute('aria-valuetext', word(chargeWords, charge) + ' net positive charge');

      var gap = c.agg.centre - c.mono.centre;
      rtMono.textContent = c.mono.centre.toFixed(2) + ' CV';
      rtAgg.textContent = c.agg.centre.toFixed(2) + ' CV';
      rtGap.textContent = gap.toFixed(2) + ' CV' + (gap < 0.06 ? ' — barely resolved' : '');
    }

    slopeIn.addEventListener('input', redraw);
    chargeIn.addEventListener('input', redraw);
    redraw();
  }
})();
