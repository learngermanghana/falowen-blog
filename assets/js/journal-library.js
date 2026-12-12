(function () {
  'use strict';
  var root = document.querySelector('[data-journal-library]');
  if (!root) return;
  var input = root.querySelector('#article-library-search');
  var form = root.querySelector('form');
  var cards = Array.from(root.querySelectorAll('[data-article-card]'));
  var filters = Array.from(root.querySelectorAll('[data-journal-filter]'));
  var status = root.querySelector('#article-search-status');
  var empty = root.querySelector('#article-no-results');
  var more = root.querySelector('[data-journal-more]');
  var feature = root.querySelector('.journal-feature');
  var home = root.dataset.home === 'true';
  var index = new Map();
  var params = new URLSearchParams(location.search);
  var keys = filters.map(function (a) { return a.dataset.journalFilter; });
  var topic = keys.includes(params.get('topic')) ? params.get('topic') : 'all';
  var limit = home ? 6 : 18;
  input.value = params.get('q') || '';
  function norm(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, ''); }
  function urlKey(url) { return new URL(url, location.href).pathname.replace(/\/$/, ''); }
  function queryMatch(c, q) {
    var item = index.get(urlKey(c.querySelector('a').href));
    var text = norm(c.dataset.metadata + ' ' + (item ? [item.title,item.excerpt,item.categories,item.tags,item.content].join(' ') : ''));
    return q.split(/\s+/).every(function (word) { return text.includes(word); });
  }
  function topicMatch(c) {
    var m = norm(c.dataset.metadata);
    switch (topic) {
      case 'german': case 'kiswahili': return c.dataset.language === topic;
      case 'grammar': return /grammar|grammatik|dativ|akkusativ|accusative|verb.second|word order|satzbau|konnektor|connector/.test(m);
      case 'vocabulary': return /vocab|wortschatz|greeting|expression|vokabel/.test(m);
      case 'exam': return /exam|prufung|goethe|telc|test preparation/.test(m);
      case 'beginner': return /\b(a1|a2)\b|beginner/.test(m);
      case 'advanced': return /\b(b1|b2|c1|c2)\b|intermediate|advanced/.test(m);
      default: return true;
    }
  }
  function render() {
    var q = norm(input.value.trim());
    var active = q !== '' || topic !== 'all';
    var matched = 0;
    cards.forEach(function(c) {
      var match = topicMatch(c) && (!q || queryMatch(c,q));
      if (match) matched++;
      c.hidden = !match || matched > limit;
    });
    if (feature) feature.hidden = active;
    filters.forEach(function(a) {
      if (a.dataset.journalFilter === topic) a.setAttribute('aria-current','true');
      else a.removeAttribute('aria-current');
    });
    status.textContent = 'Showing ' + Math.min(matched,limit) + ' of ' + matched + ' matching articles' + (active ? '' : ' · ' + cards.length + ' in the library');
    empty.hidden = matched !== 0;
    more.hidden = matched <= limit;
  }
  function reset() { limit = home ? 6 : 18; render(); }
  input.addEventListener('input', reset);
  form.addEventListener('submit', function(e) { e.preventDefault(); reset(); });
  filters.forEach(function(a) {
    a.addEventListener('click', function(e) {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault(); topic = a.dataset.journalFilter;
      if (topic === 'all') input.value = '';
      reset();
    });
  });
  more.addEventListener('click', function() { limit += 18; render(); });
  render();
  if (root.dataset.index) fetch(root.dataset.index).then(function(r) {
    if (!r.ok) throw Error('Search index unavailable');
    return r.json();
  }).then(function(items) {
    items.forEach(function(item) { index.set(urlKey(item.url),item); });
    render();
  }).catch(function() { /* Card metadata remains searchable offline. */ });
})();
