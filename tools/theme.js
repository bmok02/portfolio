// "Restyle this site": the visitor describes a theme, /api/theme asks Claude for colours
// and fonts, and the page restyles itself. The CSS is saved in localStorage; a tiny
// script in <head> reapplies it before first paint on the next visit.
(function(){
  var KEY = 'bm-theme-css', NAME = 'bm-theme-name';
  var IDEAS = ['matcha latte', 'midnight in Tokyo', '90s arcade', 'Colorado autumn', 'newspaper at dawn'];
  var reduced = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  function css(t){
    var c = t.colors, f = t.fonts;
    var band = '--ink:'+c.paper+';--paper:'+c.ink+';--muted:color-mix(in srgb,'+c.paper+' 78%,'+c.ink+');--accent:'+c.accent_on_ink+';--on-accent:'+c.ink+';--tile:color-mix(in srgb,'+c.ink+' 88%,'+c.paper+');--rule:'+c.paper+';--hair:color-mix(in srgb,'+c.paper+' 30%,'+c.ink+')';
    var root = '--paper:'+c.paper+';--tile:'+c.tile+';--ink:'+c.ink+';--muted:'+c.muted+';--accent:'+c.accent+';--on-accent:'+c.on_accent+';--rule:'+c.ink+';--hair:'+c.hair+';--f-display:'+f.display+';--f-sans:'+f.body;
    return ':root{'+root+'}\n.band{'+band+'}\nbody:has(#facts:checked) .band{'+root+'}\nhtml{color-scheme:'+(lum(c.paper) < 0.3 ? 'dark' : 'light')+'}';
  }
  function lum(hex){
    var n = parseInt(hex.slice(1), 16);
    return (0.2126*((n>>16)&255) + 0.7152*((n>>8)&255) + 0.0722*(n&255)) / 255;
  }
  function apply(text){
    var el = document.getElementById('ai-theme');
    if(!text){ if(el) el.remove(); return; }
    if(!el){ el = document.createElement('style'); el.id = 'ai-theme'; document.head.appendChild(el); }
    if(!reduced){
      document.documentElement.classList.add('theming');
      setTimeout(function(){ document.documentElement.classList.remove('theming'); }, 700);
    }
    el.textContent = text;
  }
  function save(text, name){
    try{
      if(text){ localStorage.setItem(KEY, text); localStorage.setItem(NAME, name); }
      else { localStorage.removeItem(KEY); localStorage.removeItem(NAME); }
    }catch(e){}
  }
  function savedName(){ try{ return localStorage.getItem(NAME) || ''; }catch(e){ return ''; } }

  // ----- UI -----
  var wrap = document.createElement('div');
  wrap.className = 'restyle';
  wrap.innerHTML =
    '<button type="button" class="restyle-toggle" aria-expanded="false" aria-controls="restyle-panel">'
  + '<span aria-hidden="true">✦</span> Restyle this site</button>'
  + '<div class="restyle-panel" id="restyle-panel" hidden>'
  + '<form class="restyle-form">'
  + '<label for="restyle-input">Describe a theme and Claude will restyle the page.</label>'
  + '<div class="restyle-row"><input id="restyle-input" name="prompt" type="text" maxlength="80" autocomplete="off" placeholder="e.g. matcha latte" required>'
  + '<button type="submit" class="btn ink">Go</button></div>'
  + '</form>'
  + '<div class="restyle-ideas" role="group" aria-label="Ideas"></div>'
  + '<p class="restyle-status" role="status" aria-live="polite"></p>'
  + '<button type="button" class="restyle-reset link" hidden>Back to the original</button>'
  + '</div>';
  document.body.appendChild(wrap);

  var toggle = wrap.querySelector('.restyle-toggle');
  var panel = wrap.querySelector('.restyle-panel');
  var form = wrap.querySelector('form');
  var input = wrap.querySelector('input');
  var go = form.querySelector('button[type=submit]');
  var status = wrap.querySelector('.restyle-status');
  var reset = wrap.querySelector('.restyle-reset');
  var ideas = wrap.querySelector('.restyle-ideas');

  IDEAS.forEach(function(idea){
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'chip'; b.textContent = idea;
    b.addEventListener('click', function(){ input.value = idea; run(idea); });
    ideas.appendChild(b);
  });

  function setOpen(open){
    panel.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    if(open) input.focus();
  }
  function showCurrent(){
    var n = savedName();
    reset.hidden = !n;
    if(n && !status.textContent) status.textContent = 'Current theme: ' + n + '.';
  }
  toggle.addEventListener('click', function(){ setOpen(panel.hidden); });
  document.addEventListener('keydown', function(e){
    if(e.key === 'Escape' && !panel.hidden){ setOpen(false); toggle.focus(); }
  });
  document.addEventListener('click', function(e){
    if(!panel.hidden && !wrap.contains(e.target)) setOpen(false);
  });

  var busy = false;
  function run(prompt){
    prompt = (prompt || '').trim();
    if(!prompt || busy) return;
    busy = true; go.disabled = true; wrap.classList.add('is-busy');
    status.textContent = 'Asking Claude for “' + prompt + '”…';
    fetch('/api/theme', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({prompt: prompt})
    }).then(function(r){
      return r.json().catch(function(){ return {}; }).then(function(d){
        if(!r.ok || !d.colors) throw new Error(d.error || 'Something went wrong. Try again.');
        return d;
      });
    }).then(function(t){
      var text = css(t);
      apply(text); save(text, t.name);
      status.textContent = 'Now wearing: ' + t.name + '.';
      reset.hidden = false;
    }).catch(function(err){
      status.textContent = err.message;
    }).then(function(){
      busy = false; go.disabled = false; wrap.classList.remove('is-busy');
    });
  }
  form.addEventListener('submit', function(e){ e.preventDefault(); run(input.value); });
  reset.addEventListener('click', function(){
    apply(''); save('');
    status.textContent = 'Back to the original theme.';
    reset.hidden = true;
  });
  showCurrent();
})();
