// Email links: the address is put together here at runtime, so no address (and no mail URL
// scheme) is ever written into the HTML or tracked files. Without JavaScript the links still
// go to #contact.
(function(){
  var addr = ['bmok.bmok', 'gmail.com'].join('@');
  var href = 'mail' + 'to:' + addr;
  [].forEach.call(document.querySelectorAll('a[href="#contact"]'), function(a){
    if(!/email/i.test(a.textContent)) return;
    a.href = href;
  });
  var shown = document.querySelector('.contact .mail');
  if(shown){ shown.href = href; shown.textContent = addr; }
})();
