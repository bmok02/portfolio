// Section drop-downs: each section heading becomes a button that folds the section's content.
// Without JavaScript every section stays open. Nav links into a folded section open it first.
(function(){
  var CHEV = '<svg class="sec-chev" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false"><path d="M3.5 6l4.5 4.5L12.5 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  function after(el){ var out = [], n = el && el.nextElementSibling; while(n){ out.push(n); n = n.nextElementSibling; } return out; }
  function q(s){ return document.querySelector(s); }

  // root: element that gets .is-folded; head: element whose text becomes the button; body: elements to hide
  var groups = [
    {key:'work',   root:q('#work'),       head:q('#work-h'),  body:function(r){ return after(r.querySelector('.sec-head')); }, open:true},
    {key:'about',  root:q('#about'),      head:q('#about-h'), body:function(r){ return after(q('#about-h').parentNode); }, open:true},
    {key:'cases',  root:q('#tea-case'),   head:q('#tea-case > .wrap > .eyebrow'), body:function(){ return [].slice.call(document.querySelectorAll('article.case')); }, open:true},
    {key:'more',   root:q('.more'),       head:q('#mb-h'),    body:function(r){ return after(r.querySelector('.sec-head')); }, open:false},
    {key:'quest',  root:q('#side-quest'), head:q('#sq-h'),    body:function(r){ return after(q('#sq-h').parentNode); }, open:false},
    {key:'beyond', root:q('#beyond'),     head:q('#bw-h'),    body:function(r){ return after(q('#bw-h')).concat([r.querySelector('.log')]); }, open:true},
    {key:'skills', root:q('#skills'),     head:q('#sk-h'),    body:function(r){ return after(r.querySelector('.sec-head')); }, open:false},
    {key:'edu',    root:q('#education'),  head:q('#ed-h'),    body:function(r){ return after(r.querySelector('.sec-head')); }, open:false}
  ];

  var all = [];
  groups.forEach(function(g){
    if(!g.root || !g.head) return;
    var body = g.body(g.root).filter(Boolean);
    if(!body.length) return;
    var ids = body.map(function(el, i){ if(!el.id) el.id = 'fold-' + g.key + '-' + i; el.setAttribute('data-fold', g.key); return el.id; });

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'sec-toggle';
    btn.setAttribute('aria-controls', ids.join(' '));
    while(g.head.firstChild) btn.appendChild(g.head.firstChild);
    btn.insertAdjacentHTML('beforeend', CHEV);
    g.head.appendChild(btn);
    g.head.classList.add('has-toggle');

    function set(open){
      btn.setAttribute('aria-expanded', String(open));
      g.root.classList.toggle('is-folded', !open);
      body.forEach(function(el){ el.hidden = !open; });
    }
    btn.addEventListener('click', function(){ set(btn.getAttribute('aria-expanded') !== 'true'); });
    set(g.open);
    all.push({root:g.root, body:body, set:set});
  });

  // Following a link (or arriving with a #hash) into a folded section opens it.
  function reveal(id){
    var t = id && document.getElementById(id);
    if(!t) return;
    all.forEach(function(g){
      var inside = g.root.contains(t) || g.body.some(function(el){ return el.contains(t); });
      if(inside && g.root.classList.contains('is-folded')) g.set(true);
    });
  }
  document.addEventListener('click', function(e){
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if(a) reveal(decodeURIComponent(a.getAttribute('href').slice(1)));
  });
  window.addEventListener('hashchange', function(){ reveal(decodeURIComponent(location.hash.slice(1))); });
  if(location.hash){
    reveal(decodeURIComponent(location.hash.slice(1)));
    var t = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if(t) t.scrollIntoView();
  }
})();
