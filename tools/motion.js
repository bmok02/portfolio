(function(){
  var reduced=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  function inView(el, fn, th){
    if(!el) return;
    if(reduced || !('IntersectionObserver' in window)){ fn(); return; }
    var io=new IntersectionObserver(function(ents){
      ents.forEach(function(e){ if(e.isIntersecting){ fn(); io.unobserve(e.target); } });
    },{threshold:th||0});
    io.observe(el);
  }
  function show(sel){ var el=document.querySelector(sel); if(el) el.classList.add('is-in'); }
  function ease(t){
    var lo=0,hi=1,m;
    for(var i=0;i<12;i++){
      m=(lo+hi)/2;
      var x=3*m*(1-m)*(1-m)*0.25+3*m*m*(1-m)*0.5+m*m*m;
      if(x<t) lo=m; else hi=m;
    }
    m=(lo+hi)/2;
    return 3*m*(1-m)*(1-m)*1+3*m*m*(1-m)*1+m*m*m;
  }
  function count(el){
    var final=el.textContent.trim();
    el.style.fontVariantNumeric='tabular-nums';
    el.style.minWidth=el.getBoundingClientRect().width+'px';
    el.style.display='inline-block';
    var parts=final.match(/^(~)?(\d+)(?:([./])(\d+))?$/);
    if(!parts) return;
    var pre=parts[1]||'', a=+parts[2], sep=parts[3]||'', b=parts[4], dec=sep==='.'? (parts[4]||'').length : 0;
    var t0=performance.now();
    function tick(now){
      var p=Math.min(1,(now-t0)/800), v=ease(p);
      if(sep==='/') el.textContent=Math.round(a*v)+'/'+Math.round((+b)*v);
      else if(dec) el.textContent=pre+(a*v).toFixed(dec);
      else el.textContent=pre+Math.round(a*v);
      if(p<1) requestAnimationFrame(tick);
      else el.textContent=final;
    }
    if(sep==='/') el.textContent='0/0';
    else if(dec) el.textContent=pre+(0).toFixed(dec);
    else el.textContent=pre+'0';
    requestAnimationFrame(tick);
  }
  function goHero(){ show('.hero'); }
  if(reduced) goHero();
  else requestAnimationFrame(function(){ requestAnimationFrame(goHero); });
  inView(document.querySelector('.hero .chart'), function(){ show('.hero .chart'); });
  [].forEach.call(document.querySelectorAll('.tile.feature > .big, .tile .stat > .big'), function(el){
    inView(el, function(){ if(!reduced) count(el); }, 0.5);
  });
  inView(document.getElementById('contact'), function(){ show('#contact'); });
  inView(document.querySelector('.life-chart'), function(){ show('.life-chart'); });
})();
