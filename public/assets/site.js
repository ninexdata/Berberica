(function () {
  var body = document.body;

  // Menu: opens from the left, closes on X, overlay click and Esc.
  var burger = document.querySelector('.burger');
  var menu = document.getElementById('menu');
  function setMenu(open) {
    body.classList.toggle('menu-open', open);
    if (burger) burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (menu) menu.setAttribute('aria-hidden', open ? 'false' : 'true');
    if (menu) menu.inert = !open;
    if (open && menu) menu.querySelector('.menu-close').focus();
    if (!open && burger && document.activeElement && menu && menu.contains(document.activeElement)) burger.focus();
  }
  if (menu) menu.inert = true;
  if (burger) burger.addEventListener('click', function () { setMenu(true); });
  document.querySelectorAll('[data-close-menu]').forEach(function (el) {
    el.addEventListener('click', function () { setMenu(false); });
  });
  if (menu) menu.querySelectorAll('a').forEach(function (a) {
    a.addEventListener('click', function () { setMenu(false); });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && body.classList.contains('menu-open')) setMenu(false);
  });

  // Open now status and today's row, in Belgrade time.
  var hours = { 1: [9, 19], 2: [9, 19], 3: [9, 19], 4: [9, 19], 5: [9, 19], 6: [9, 16], 0: null };
  var parts = {};
  try {
    new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Belgrade', weekday: 'short', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' })
      .formatToParts(new Date()).forEach(function (p) { parts[p.type] = p.value; });
  } catch (e) {}
  var map = { Sun: 0, Mon: 1, Tue: 2, Wed: 3, Thu: 4, Fri: 5, Sat: 6 };
  var dow = parts.weekday in map ? map[parts.weekday] : new Date().getDay();
  var now = parts.hour ? Number(parts.hour) + Number(parts.minute) / 60 : new Date().getHours();
  var h = hours[dow];
  var open = !!h && now >= h[0] && now < h[1];
  var later = !!h && now < h[0];
  var next = hours[(dow + 1) % 7];
  document.querySelectorAll('.status').forEach(function (el) {
    var d = el.dataset, txt, cls;
    if (open) { txt = d.stOpen.replace('{c}', h[1]); cls = 'on'; }
    else if (later) { txt = d.stLater.replace('{o}', h[0]).replace('{c}', h[1]); cls = 'later'; }
    else if (next) { txt = d.stTomorrow.replace('{o}', next[0]); cls = 'off'; }
    else { txt = d.stMonday.replace('{o}', hours[1][0]); cls = 'off'; }
    el.classList.add(cls);
    var t = el.querySelector('span');
    if (t) t.textContent = txt;
  });
  var row = document.querySelector('.hours li[data-day="' + dow + '"]');
  if (row) row.classList.add('today');

  // Blog filter.
  var chips = document.querySelectorAll('.chipsbar button');
  chips.forEach(function (b) {
    b.addEventListener('click', function () {
      var tag = b.dataset.tag;
      chips.forEach(function (c) { c.setAttribute('aria-pressed', c === b ? 'true' : 'false'); });
      document.querySelectorAll('.plist2 .row').forEach(function (r) {
        r.hidden = tag !== 'sve' && r.dataset.tag !== tag;
      });
    });
  });

  // Reading progress on articles.
  var bar = document.querySelector('.progress');
  var art = document.querySelector('.art');
  if (bar && art) {
    var upd = function () {
      var r = art.getBoundingClientRect();
      var total = r.height - window.innerHeight;
      var p = total > 0 ? Math.min(1, Math.max(0, -r.top / total)) : 1;
      bar.style.width = (p * 100) + '%';
    };
    window.addEventListener('scroll', upd, { passive: true });
    upd();
  }
})();
