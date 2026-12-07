// "Restyle this site": the visitor describes a theme, /api/theme asks Claude to art-direct it
// (palette, typeface, headline voice, shape, lines, texture, portrait, spacing), and this script
// turns those choices into CSS. Only known keys map to CSS here, so the model never writes code.
// The CSS is saved in localStorage; a tiny script in <head> reapplies it before first paint.
(function(){
  var KEY = 'bm-theme-v2-css', NAME = 'bm-theme-v2-name';
  try{ localStorage.removeItem('bm-theme-css'); localStorage.removeItem('bm-theme-name'); }catch(e){}
  var IDEAS = ['matcha latte', '90s arcade', 'Colorado autumn'];
  var reduced = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;

  // family, available weight range, size scale (wide faces run smaller so the name still fits)
  var FONTS = {
    fraunces:         {f:"'Fraunces',Georgia,serif", w:[400,600], s:1, fvs:'"opsz" 144,"SOFT" 0,"WONK" 0', it:1},
    instrument_serif: {f:"'Instrument Serif',Georgia,serif", w:[400,400], s:1.14, it:1},
    bodoni:           {f:"'Bodoni Moda',Didot,Georgia,serif", w:[400,900], s:1},
    young_serif:      {f:"'Young Serif',Georgia,serif", w:[400,400], s:.9},
    bricolage:        {f:"'Bricolage Grotesque',system-ui,sans-serif", w:[200,800], s:.96},
    syne:             {f:"'Syne',system-ui,sans-serif", w:[400,800], s:.84},
    unbounded:        {f:"'Unbounded',system-ui,sans-serif", w:[200,900], s:.72},
    silkscreen:       {f:"'Silkscreen',ui-monospace,monospace", w:[400,700], s:.62},
    instrument_sans:  {f:"'Instrument Sans',system-ui,sans-serif", w:[400,600], s:.96},
    dm_mono:          {f:"'DM Mono',ui-monospace,monospace", w:[400,500], s:.8}
  };
  var BODY = {sans:"'Instrument Sans',system-ui,sans-serif", serif:"Georgia,'Times New Roman',serif", mono:"'DM Mono',ui-monospace,monospace"};
  var WEIGHT = {light:300, regular:400, bold:700, black:900};
  var TRACK = {tight:-.035, normal:-.01, wide:.05};
  var RADIUS = {square:[0,0], soft:[6,4], round:[12,18], pill:[999,24]}; // [controls, surfaces]
  var SPACE = {compact:72, regular:96, airy:136};
  var HEADS = '.hero h1,.sec-head h2,.about h2,.quest h2,.beyond h2,.cases h2,.contact h2,.featured h3,.tile-title,.prow h4,.featured-stats dd,.mark,.case h3';

  function lum(hex){
    var n = parseInt(hex.slice(1), 16);
    return (0.2126*((n>>16)&255) + 0.7152*((n>>8)&255) + 0.0722*(n&255)) / 255;
  }
  function mixv(a, b, p){ return 'color-mix(in srgb,'+a+' '+p+'%,'+b+')'; }

  function texture(kind, dark){
    var line = mixv('var(--ink)', 'transparent', 7);
    switch(kind){
      case 'grain':
        var a = dark ? '1 1 1' : '0 0 0';
        var svg = "<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 "+a.split(' ')[0]+" 0 0 0 0 "+a.split(' ')[1]+" 0 0 0 0 "+a.split(' ')[2]+" 0 0 0 "+(dark?'.07':'.09')+" 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>";
        return 'url("data:image/svg+xml,'+svg.replace(/"/g,"'").replace(/</g,'%3C').replace(/>/g,'%3E')+'")';
      case 'dots': return 'radial-gradient(circle at 1px 1px,'+mixv('var(--ink)','transparent',16)+' 1px,transparent 1.4px) 0 0/22px 22px';
      case 'grid': return 'linear-gradient('+line+' 1px,transparent 1px) 0 0/36px 36px,linear-gradient(90deg,'+line+' 1px,transparent 1px) 0 0/36px 36px';
      case 'ruled': return 'repeating-linear-gradient(to bottom,transparent 0 31px,'+mixv('var(--ink)','transparent',6)+' 31px 32px)';
      case 'scanlines': return 'repeating-linear-gradient(to bottom,'+mixv('var(--ink)','transparent',6)+' 0 1px,transparent 1px 4px)';
    }
    return 'none';
  }

  function css(t){
    var c = t.colors, F = FONTS[t.display_font] || FONTS.fraunces;
    var dark = lum(c.paper) < 0.35;
    var w = Math.min(Math.max(WEIGHT[t.headline_weight] || 600, F.w[0]), F.w[1]);
    var upper = t.headline_case === 'uppercase';
    var track = (TRACK[t.headline_tracking] || 0) + (upper ? .03 : 0);
    var s = F.s * (upper ? .88 : 1);
    var r = RADIUS[t.shape] || RADIUS.square;
    var strong = t.lines === 'strong';
    var out = [];

    out.push(':root{--paper:'+c.paper+';--tile:'+c.tile+';--ink:'+c.ink+';--muted:'+c.muted+';--accent:'+c.accent+';--on-accent:'+c.on_accent+';--rule:'+c.ink+';--hair:'+(strong ? mixv(c.ink, c.paper, 45) : c.hair)+';--f-sans:'+(BODY[t.body_font] || BODY.sans)+';--f-display:'+F.f+'}');
    var band = '--ink:'+c.paper+';--paper:'+c.ink+';--muted:'+mixv(c.paper, c.ink, 78)+';--accent:'+c.accent_on_ink+';--on-accent:'+c.ink+';--tile:'+mixv(c.ink, c.paper, 88)+';--rule:'+c.paper+';--hair:'+mixv(c.paper, c.ink, 30);
    out.push('.band{'+band+'}');
    out.push('body:has(#facts:checked) .band{--paper:'+c.paper+';--tile:'+c.tile+';--ink:'+c.ink+';--muted:'+c.muted+';--accent:'+c.accent+';--on-accent:'+c.on_accent+';--rule:'+c.ink+';--hair:'+c.hair+'}');
    out.push('html{color-scheme:'+(dark ? 'dark' : 'light')+';accent-color:'+c.accent+';scrollbar-color:'+mixv(c.ink, c.paper, 35)+' '+c.paper+'}');
    out.push('body{background-image:'+texture(t.texture, dark)+'}');
    out.push('::selection{background:'+c.accent+';color:'+c.on_accent+'}');
    out.push('input,textarea{caret-color:'+c.accent+'}');

    // headline voice
    out.push(HEADS+'{font-family:var(--f-display);font-weight:'+w+';letter-spacing:'+track.toFixed(3)+'em;text-transform:'+(upper ? 'uppercase' : 'none')+';font-variation-settings:'+(F.fvs || 'normal')+'}');
    out.push('.hero h1{font-size:calc(clamp(56px,7.4vw,104px)*'+s+');line-height:'+(upper ? .95 : .92)+'}');
    out.push('.sec-head h2,.about h2,.quest h2,.beyond h2,.cases h2{font-size:calc(clamp(32px,3.4vw,44px)*'+Math.min(1, s + .12).toFixed(3)+')}');
    out.push('.featured h3{font-size:calc(clamp(36px,4vw,52px)*'+Math.min(1, s + .08).toFixed(3)+')}');
    out.push('@media (max-width:47.99rem){.hero h1{min-width:0;font-size:calc(clamp(44px,13vw,60px)*'+(s * (upper || F.s < .9 ? .8 : 1)).toFixed(3)+')}}');
    out.push('.tile,.featured,.featured-copy{min-width:0}.tile-title,.featured h3,.prow h4,.case h3{overflow-wrap:break-word}');
    out.push('.tile-title{font-size:calc(32px*'+Math.min(1, s + .1).toFixed(3)+')}@media (max-width:47.99rem){.tile-title{font-size:calc(26px*'+Math.min(1, s * (upper ? .85 : 1) + .05).toFixed(3)+')}}');
    if(!F.it) out.push(HEADS+',.featured-sub,.hero h1 em{font-synthesis:none}');

    // shape
    out.push('.btn,.chip,.restyle input,.tea-clip-btn{border-radius:'+r[0]+'px}');
    out.push('.featured,.tile,.bframe,.restyle-panel,.hero-photo picture,.hero-photo img,.beijing-dash img,.featured-media img{border-radius:'+r[1]+'px}');
    out.push('.hero-photo picture,.bframe{overflow:hidden}');

    // lines
    if(strong){
      out.push('.featured,.tile,.btn,.chip,.hero-photo img,.restyle-panel,.restyle input{border-width:2px}');
      out.push('.sec-head{border-top-width:3px}');
    }

    // portrait
    var photo = {
      mono: 'grayscale(1) contrast(1.08)',
      tinted: 'grayscale(1) contrast(1.1) brightness(1.04)',
      warm: 'sepia(.38) saturate(1.25) contrast(1.02)',
      vivid: 'saturate(1.45) contrast(1.08)'
    }[t.photo];
    if(photo) out.push('.hero-photo img{filter:'+photo+'}');
    if(t.photo === 'tinted'){
      out.push('.hero-photo picture{position:relative;display:block}');
      out.push('.hero-photo picture::after{content:"";position:absolute;inset:0;background:'+c.accent+';mix-blend-mode:'+(dark ? 'screen' : 'multiply')+';opacity:.55;pointer-events:none}');
    }

    // spacing (desktop; phones keep their own rhythm)
    out.push('@media (min-width:48rem){:root{--sec:'+(SPACE[t.spacing] || 96)+'px}}');
    return out.join('\n');
  }

  function apply(text){
    var el = document.getElementById('ai-theme');
    if(!text){ if(el) el.remove(); return; }
    if(!el){ el = document.createElement('style'); el.id = 'ai-theme'; document.head.appendChild(el); }
    el.textContent = text;
  }
  function save(text, name){
    try{
      if(text){ localStorage.setItem(KEY, text); localStorage.setItem(NAME, name); }
      else { localStorage.removeItem(KEY); localStorage.removeItem(NAME); }
    }catch(e){}
  }
  function savedName(){ try{ return localStorage.getItem(NAME) || ''; }catch(e){ return ''; } }

  // Wait (briefly) for the theme's typefaces so the reveal shows the finished page.
  function fontsReady(t){
    if(!document.fonts || !document.fonts.load) return Promise.resolve();
    var F = FONTS[t.display_font] || FONTS.fraunces;
    var fam = F.f.split(',')[0];
    var loads = [document.fonts.load('400 1em '+fam), document.fonts.load('700 1em '+fam)];
    var bf = (BODY[t.body_font] || '').split(',')[0];
    if(bf) loads.push(document.fonts.load('400 1em '+bf));
    return Promise.race([Promise.all(loads).catch(function(){}), new Promise(function(r){ setTimeout(r, 1500); })]);
  }

  // One authored moment: the new theme spreads out from the button as a circle.
  function reveal(change){
    if(reduced || !document.startViewTransition){
      if(!reduced){
        document.documentElement.classList.add('theming');
        setTimeout(function(){ document.documentElement.classList.remove('theming'); }, 700);
      }
      change(); return;
    }
    var b = toggle.getBoundingClientRect();
    var x = b.left + b.width / 2, y = b.top + b.height / 2;
    var R = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    var vt = document.startViewTransition(change);
    vt.ready.then(function(){
      document.documentElement.animate(
        {clipPath: ['circle(0px at '+x+'px '+y+'px)', 'circle('+R+'px at '+x+'px '+y+'px)']},
        {duration: 950, easing: 'cubic-bezier(.16,1,.3,1)', pseudoElement: '::view-transition-new(root)'}
      );
    }).catch(function(){});
  }

  // ----- UI -----
  var SPARK = '<svg class="restyle-spark" viewBox="0 0 16 16" width="16" height="16" aria-hidden="true" focusable="false"><path d="M8 1C8.6 5.4 10.6 7.4 15 8 10.6 8.6 8.6 10.6 8 15 7.4 10.6 5.4 8.6 1 8 5.4 7.4 7.4 5.4 8 1Z" fill="currentColor"/></svg>';
  var wrap = document.createElement('div');
  wrap.className = 'restyle';
  wrap.innerHTML =
    '<button type="button" class="restyle-toggle" aria-expanded="false" aria-controls="restyle-panel">'
  + SPARK + '<span class="restyle-label">Restyle this site</span></button>'
  + '<div class="restyle-panel" id="restyle-panel" hidden>'
  + '<form class="restyle-form">'
  + '<label for="restyle-input"><span class="restyle-title">Redecorate this page</span>'
  + '<span class="restyle-sub">Name a mood, a place, a snack, an era. Claude picks the colours, type, shapes and texture.</span></label>'
  + '<div class="restyle-row"><input id="restyle-input" name="prompt" type="text" maxlength="80" autocomplete="off" placeholder="e.g. matcha latte" required>'
  + '<button type="submit" class="btn ink">Restyle</button></div>'
  + '</form>'
  + '<div class="restyle-ideas" role="group" aria-label="Try one"></div>'
  + '<p class="restyle-status" role="status" aria-live="polite"></p>'
  + '<button type="button" class="restyle-reset" hidden>Back to the original</button>'
  + '</div>';
  document.body.appendChild(wrap);

  var toggle = wrap.querySelector('.restyle-toggle');
  var label = wrap.querySelector('.restyle-label');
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

  function setLabel(name){
    label.textContent = name ? name : 'Restyle this site';
    toggle.setAttribute('aria-label', name ? 'Restyle this site (current theme: '+name+')' : 'Restyle this site');
    toggle.classList.toggle('has-theme', !!name);
  }
  function setOpen(open){
    panel.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
    if(open) input.focus();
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
    status.textContent = 'Claude is redecorating for “' + prompt + '”…';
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
      return fontsReady(t).then(function(){
        reveal(function(){ apply(text); });
        save(text, t.name);
        setLabel(t.name);
        status.textContent = t.name + (t.note ? ': ' + t.note : '.');
        reset.hidden = false;
      });
    }).catch(function(err){
      status.textContent = err.message;
    }).then(function(){
      busy = false; go.disabled = false; wrap.classList.remove('is-busy');
    });
  }
  form.addEventListener('submit', function(e){ e.preventDefault(); run(input.value); });
  reset.addEventListener('click', function(){
    reveal(function(){ apply(''); });
    save('');
    setLabel('');
    status.textContent = 'Back to the original.';
    reset.hidden = true;
  });

  var current = savedName();
  if(current){ setLabel(current); reset.hidden = false; }
})();
