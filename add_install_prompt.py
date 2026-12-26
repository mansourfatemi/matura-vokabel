# -*- coding: utf-8 -*-
import io
path = "index.html"
html = io.open(path, encoding='utf-8').read()

# 1) Add apple-touch-icon + theme-color consistency in <head>
head_anchor = '<link rel="manifest" href="manifest.json">'
icon_links = '''<link rel="manifest" href="manifest.json">
<link rel="icon" href="icon-192.png" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">'''
assert head_anchor in html
html = html.replace(head_anchor, icon_links, 1)

# 2) Add install banner HTML right after <body>
body_anchor = '<body>'
banner_html = '''<body>
<div id="installBanner" style="display:none;position:fixed;top:0;left:0;right:0;max-width:500px;margin:0 auto;z-index:999;background:linear-gradient(135deg,#1a2d6b,#0f1d4a);color:#fff;padding:14px 16px;display:none;align-items:center;gap:12px;box-shadow:0 4px 16px #0003">
  <img src="icon-192.png" style="width:48px;height:48px;border-radius:12px;flex-shrink:0">
  <div style="flex:1">
    <div style="font-weight:800;font-size:.95em">نصب Vokabeltrainer روی صفحه اصلی</div>
    <div style="font-size:.75em;opacity:.85;margin-top:2px">دسترسی سریع، حتی بدون اینترنت</div>
  </div>
  <button onclick="installPWA()" style="background:#f0e6c8;color:#1a2d6b;border:none;border-radius:10px;padding:8px 16px;font-weight:800;font-size:.85em;cursor:pointer;font-family:inherit;flex-shrink:0">نصب</button>
  <button onclick="dismissInstallBanner()" style="background:none;border:none;color:#fff;font-size:1.3em;cursor:pointer;padding:0 4px;flex-shrink:0">&times;</button>
</div>'''
assert body_anchor in html
html = html.replace(body_anchor, banner_html, 1)

# 3) Fix sw.js registration: REGISTER instead of unregister, and add install prompt JS
sw_anchor = "if('serviceWorker' in navigator){navigator.serviceWorker.getRegistrations().then(function(regs){regs.forEach(function(r){r.unregister();});});caches.keys().then(function(k){k.forEach(function(n){caches.delete(n);});});}"
assert sw_anchor in html
new_sw_block = '''if('serviceWorker' in navigator){
  window.addEventListener('load', function(){
    navigator.serviceWorker.register('sw.js').catch(function(e){console.log('SW reg failed', e);});
  });
}

/* ===== PWA INSTALL PROMPT (Add to Home Screen) ===== */
var deferredInstallPrompt = null;
window.addEventListener('beforeinstallprompt', function(e){
  e.preventDefault();
  deferredInstallPrompt = e;
  if(localStorage.getItem('vk_install_dismissed')!=='1'){
    setTimeout(function(){
      var b = document.getElementById('installBanner');
      if(b) b.style.display='flex';
    }, 1500);
  }
});
function installPWA(){
  var b = document.getElementById('installBanner');
  if(deferredInstallPrompt){
    deferredInstallPrompt.prompt();
    deferredInstallPrompt.userChoice.then(function(choice){
      if(b) b.style.display='none';
      deferredInstallPrompt=null;
    });
  } else if(b){
    b.style.display='none';
  }
}
function dismissInstallBanner(){
  var b = document.getElementById('installBanner');
  if(b) b.style.display='none';
  localStorage.setItem('vk_install_dismissed','1');
}
window.addEventListener('appinstalled', function(){
  var b = document.getElementById('installBanner');
  if(b) b.style.display='none';
  localStorage.setItem('vk_install_dismissed','1');
});'''
html = html.replace(sw_anchor, new_sw_block, 1)

with io.open(path, 'w', encoding='utf-8') as f:
    f.write(html)
print("Install prompt + icon links added. New length:", len(html))
