// podcast-writer episode page: theme switch, copy buttons, chart tooltips, fact filter. No network, no data sent anywhere.
(function () {
  var root = document.documentElement, body = document.body;
  var L = { copied: body.getAttribute('data-copied') || 'Copied', auto: body.getAttribute('data-auto') || 'Auto',
            light: body.getAttribute('data-light') || 'Light', dark: body.getAttribute('data-dark') || 'Dark' };

  // theme: auto -> light -> dark
  var themeBtn = document.getElementById('theme');
  var modes = ['auto', 'light', 'dark'];
  function setTheme(m) {
    if (m === 'auto') root.removeAttribute('data-theme'); else root.setAttribute('data-theme', m);
    if (themeBtn) themeBtn.textContent = '◐ ' + L[m];
    try { localStorage.setItem('pw-theme', m); } catch (e) {}
  }
  var saved = 'auto';
  try { saved = localStorage.getItem('pw-theme') || 'auto'; } catch (e) {}
  setTheme(modes.indexOf(saved) >= 0 ? saved : 'auto');
  if (themeBtn) themeBtn.addEventListener('click', function () {
    var cur = root.getAttribute('data-theme') || 'auto';
    setTheme(modes[(modes.indexOf(cur) + 1) % modes.length]);
  });

  // copy buttons: data-copy = id of a textarea or element holding the text
  function copyText(t, btn) {
    var done = function () {
      var old = btn.textContent; btn.textContent = L.copied; btn.classList.add('ok');
      setTimeout(function () { btn.textContent = old; btn.classList.remove('ok'); }, 1400);
    };
    if (navigator.clipboard && window.isSecureContext !== false) {
      navigator.clipboard.writeText(t).then(done, function () { fallback(t); done(); });
    } else { fallback(t); done(); }
  }
  function fallback(t) {
    var ta = document.createElement('textarea'); ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); } catch (e) {}
    document.body.removeChild(ta);
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('.cp[data-copy]') : null;
    if (!b) return;
    var src = document.getElementById(b.getAttribute('data-copy'));
    if (!src) return;
    copyText(src.value !== undefined && src.tagName === 'TEXTAREA' ? src.value : src.innerText, b);
  });

  // tooltips for anything with data-tip (title stays for keyboard and screen readers)
  var tip = document.createElement('div'); tip.className = 'tip'; tip.setAttribute('aria-hidden', 'true');
  document.body.appendChild(tip);
  document.addEventListener('mousemove', function (e) {
    var t = e.target.closest ? e.target.closest('[data-tip]') : null;
    if (!t) { tip.style.opacity = 0; return; }
    tip.textContent = t.getAttribute('data-tip');
    var x = Math.min(e.clientX + 14, window.innerWidth - tip.offsetWidth - 8);
    tip.style.left = Math.max(8, x) + 'px'; tip.style.top = (e.clientY + 16) + 'px'; tip.style.opacity = 1;
  });

  // fact table filter
  var table = document.getElementById('factTable');
  if (table) {
    var mode = 'all', q = '', search = document.getElementById('factSearch');
    var btns = document.querySelectorAll('[data-conf]');
    var draw = function () {
      var rows = table.tBodies[0].rows;
      for (var i = 0; i < rows.length; i++) {
        var r = rows[i];
        var okMode = mode === 'all' || r.getAttribute('data-c') === mode;
        var okQ = !q || r.textContent.toLowerCase().indexOf(q) >= 0;
        r.hidden = !(okMode && okQ);
      }
    };
    for (var i = 0; i < btns.length; i++) btns[i].addEventListener('click', function () {
      mode = this.getAttribute('data-conf');
      for (var j = 0; j < btns.length; j++) btns[j].setAttribute('aria-pressed', btns[j] === this ? 'true' : 'false');
      draw();
    });
    if (search) search.addEventListener('input', function () { q = this.value.trim().toLowerCase(); draw(); });
  }
})();
