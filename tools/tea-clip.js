(function(){
  var facts=document.getElementById('facts');
  var reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
  function quiet(){return (facts&&facts.checked)||(reduced&&reduced.matches);}
  function bind(root){
    var video=root.querySelector('video');
    var pauseBtn=root.querySelector('.tea-clip-pause');
    if(!video)return;
    function setPaused(p){
      if(!pauseBtn)return;
      pauseBtn.textContent=p?'Play':'Pause';
      pauseBtn.setAttribute('aria-pressed', p?'false':'true');
    }
    setPaused(true);
    if(pauseBtn)pauseBtn.addEventListener('click',function(){
      if(video.paused){video.play().catch(function(){});}else{video.pause();}
    });
    video.addEventListener('play',function(){setPaused(false);});
    video.addEventListener('pause',function(){setPaused(true);});
    if('IntersectionObserver' in window){
      var io=new IntersectionObserver(function(entries){
        entries.forEach(function(e){
          if(e.isIntersecting){if(!quiet())video.play().catch(function(){});}
          else{video.pause();}
        });
      },{threshold:0.35});
      io.observe(root);
    }
    if(facts)facts.addEventListener('change',function(){if(quiet())video.pause();});
    if(reduced&&reduced.addEventListener)reduced.addEventListener('change',function(){if(quiet())video.pause();});
  }
  [].forEach.call(document.querySelectorAll('.site-clip'), bind);
})();
