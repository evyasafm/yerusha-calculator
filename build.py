#!/usr/bin/env python3
"""Build the public page (index.html) from the full calculator.

Usage: python3 build.py [path-to-full-calculator.html]
Default source: ~/dev/yerusha-tests/yerusha-calculator.html

Changes: the "שונות" section is removed; a notice strip and a small menu are added at the top;
the menu also opens the call script (~/dev/call-script/index.html), which is embedded in the page;
the two scenario sections are hidden until "הצג תרחישים" is chosen in the menu.
"""
import os, re, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser('~/dev/yerusha-tests/yerusha-calculator.html')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index.html')
NOTICE = 'נעשה לשימוש אישי בלבד, יש להתייעץ עם מומחה לפני הגשה'

s = open(SRC, encoding='utf-8').read()

# 1. Remove the "שונות" section: the one <details class="... misc-bar"> block, which has no nested <details>.
m = re.search(r'<details class="[^"]*\bmisc-bar\b[^"]*">.*?</details>\n?', s, re.S)
assert m, 'misc-bar section not found'
block = m.group(0)
assert block.count('<details') == 1 and '<summary>שונות</summary>' in block, 'unexpected misc-bar structure'
s = s[:m.start()] + s[m.end():]
assert 'misc-bar">' not in s

# 2. Notice strip at the top of the page + a small menu (public page only).
#    Menu: hide/show the notice (remembered on this computer via localStorage) and
#    show/hide the two scenario sections (scenario table + grandparents scenarios), hidden by default.
assert s.count('<body>') == 1 and s.count('</head>') == 1 and s.count('</body>') == 1
assert 'class="matrix-bar"' in s and 'id="matrixWrap"' in s and 'class="gp-lib"' in s
head = """<style>
.public-notice{background:#7a1f1f;color:#fff;text-align:center;font-weight:700;font-size:0.95rem;line-height:1.4;padding:9px 52px;margin-bottom:14px;}
body.pub-hide-warn .public-notice{display:none;}
body.pub-hide-scen .matrix-bar,body.pub-hide-scen .matrix-wrap,body.pub-hide-scen .gp-lib{display:none !important;}
.pub-menu{position:absolute;top:6px;left:8px;z-index:50;font-family:inherit;}
.pub-menu > button{width:36px;height:32px;border-radius:8px;border:1px solid #b9a77c;background:#fff;color:#3a2f1a;font-size:1.1rem;line-height:1;cursor:pointer;}
.pub-menu > button:focus-visible,.pub-menu-list button:focus-visible,.pub-menu-list a:focus-visible{outline:2px solid #a87f2c;outline-offset:2px;}
.pub-menu-list{position:absolute;top:38px;left:0;min-width:170px;background:#fff;border:1px solid #b9a77c;border-radius:10px;box-shadow:0 6px 18px rgba(0,0,0,.18);padding:4px;}
.pub-menu-list button,.pub-menu-list a{display:block;width:100%;text-align:right;background:none;border:0;border-radius:6px;padding:9px 12px;font-family:inherit;font-size:0.92rem;color:#3a2f1a;cursor:pointer;text-decoration:none;box-sizing:border-box;}
.pub-menu-list button:hover,.pub-menu-list a:hover{background:#f3ecdc;}
.pub-menu-list a[hidden]{display:none;}
.pub-call[hidden]{display:none;}
.pub-call{position:fixed;inset:0;z-index:1000;display:flex;flex-direction:column;background:#eef1f4;}
.pub-call-bar{flex:none;display:flex;align-items:center;gap:12px;padding:8px 14px;background:#15232e;color:#fff;font-weight:700;}
.pub-call-bar span{flex:1;}
.pub-call-bar button{font-family:inherit;font-size:0.92rem;font-weight:700;border:0;border-radius:8px;padding:7px 14px;background:#fff;color:#15232e;cursor:pointer;}
.pub-call iframe{flex:1;width:100%;border:0;min-height:0;}
@media print{.pub-menu,.pub-call{display:none;}}
</style>
<meta name="robots" content="noindex">
"""
top = """<body>
<div class="pub-menu" id="pubMenu">
  <button type="button" id="pubMenuBtn" aria-label="תפריט" aria-haspopup="true" aria-expanded="false">☰</button>
  <div class="pub-menu-list" id="pubMenuList" hidden>
    <button type="button" id="pubWarnItem"></button>
    <button type="button" id="pubScenItem"></button>
    <button type="button" id="pubCallItem">תסריט שיחה</button>
    <a id="pubDlItem" href="index.html" download="מחשבון שברים לירושה.html">הורדת הקובץ</a>
  </div>
</div>
<div class="public-notice" role="note">""" + NOTICE + """</div>
<script>
(function(){
  var KEY = 'yerusha.public.hideWarning';
  var body = document.body, btn = document.getElementById('pubMenuBtn'), list = document.getElementById('pubMenuList');
  var warnItem = document.getElementById('pubWarnItem'), scenItem = document.getElementById('pubScenItem');
  var hideWarn = false;
  try{ hideWarn = localStorage.getItem(KEY) === '1'; }catch(e){}
  var showScen = false;
  function paint(){
    body.classList.toggle('pub-hide-warn', hideWarn);
    body.classList.toggle('pub-hide-scen', !showScen);
    warnItem.textContent = hideWarn ? 'הצג אזהרה' : 'הסתר אזהרה';
    scenItem.textContent = showScen ? 'הסתר תרחישים' : 'הצג תרחישים';
  }
  function open(on){ list.hidden = !on; btn.setAttribute('aria-expanded', on ? 'true' : 'false'); }
  btn.onclick = function(e){ e.stopPropagation(); open(list.hidden); };
  warnItem.onclick = function(){
    hideWarn = !hideWarn;
    try{ if(hideWarn) localStorage.setItem(KEY, '1'); else localStorage.removeItem(KEY); }catch(e){}
    paint(); open(false);
  };
  scenItem.onclick = function(){
    showScen = !showScen; paint(); open(false);
    if(showScen){ var el = document.querySelector('.matrix-bar'); if(el && el.scrollIntoView) el.scrollIntoView({behavior:'smooth', block:'start'}); }
  };
  // The call script is a page of its own carried inside this file, so it opens with no
  // second file and no network: a full-screen layer over the calculator, which stays as it was.
  document.getElementById('pubCallItem').onclick = function(){
    open(false);
    var layer = document.getElementById('pubCall');
    if(!layer){
      var b64 = document.getElementById('pubCallData').textContent.replace(/\\s+/g, '');
      var bin = atob(b64), bytes = new Uint8Array(bin.length);
      for(var i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      layer = document.createElement('div'); layer.id = 'pubCall'; layer.className = 'pub-call';
      var bar = document.createElement('div'); bar.className = 'pub-call-bar';
      var t = document.createElement('span'); t.textContent = 'תסריט שיחה';
      var back = document.createElement('button'); back.type = 'button'; back.textContent = 'חזרה למחשבון';
      back.onclick = function(){ layer.hidden = true; };
      bar.appendChild(t); bar.appendChild(back);
      var frame = document.createElement('iframe'); frame.title = 'תסריט שיחה';
      frame.srcdoc = new TextDecoder('utf-8').decode(bytes);
      layer.appendChild(bar); layer.appendChild(frame);
      document.body.appendChild(layer);
    }
    layer.hidden = false;
  };
  // Download this very page (it carries the call script too). Only where the page has a web
  // address: a copy opened from disk is already the file.
  var dl = document.getElementById('pubDlItem');
  if(/^https?:$/.test(location.protocol)){ dl.href = location.href.split('#')[0].split('?')[0]; dl.onclick = function(){ open(false); }; }
  else dl.hidden = true;
  document.addEventListener('click', function(e){ if(!list.hidden && !document.getElementById('pubMenu').contains(e.target)) open(false); });
  document.addEventListener('keydown', function(e){ if(e.key === 'Escape') open(false); });
  paint();
})();
</script>"""
s = s.replace('</head>', head + '</head>')
s = s.replace('<body>', top)

# 3. The call script ("תרחיש שיחה מקדימה", a separate project) as a page of its own, linked from the menu.
CALL_SRC = os.path.expanduser('~/dev/call-script/index.html')
CALL_OUT = os.path.join(os.path.dirname(OUT), 'call-script.html')
c = open(CALL_SRC, encoding='utf-8').read()
assert 'const FLOWS' in c and c.count('</title>') == 1 and c.count('<span class="spacer"></span>') == 1
c = c.replace('</title>', '</title>\n<meta name="robots" content="noindex">')
c = c.replace('<span class="spacer"></span>', '<span class="spacer"></span>\n    <a class="btn small" href="call-script.html" download="תרחיש שיחה מקדימה.html" style="text-decoration:none">הורדה</a>\n    <a class="btn small" href="./" style="text-decoration:none">מחשבון ירושה</a>')
open(CALL_OUT, 'w', encoding='utf-8').write(c)
print('wrote', CALL_OUT, len(c), 'chars')
import base64
raw = open(CALL_SRC, encoding='utf-8').read()
data = '<script type="application/octet-stream" id="pubCallData">' + base64.b64encode(raw.encode('utf-8')).decode('ascii') + '</script>\n'
s = s.replace('</body>', data + '</body>')

open(OUT, 'w', encoding='utf-8').write(s)


print('wrote', OUT, len(s), 'chars')
